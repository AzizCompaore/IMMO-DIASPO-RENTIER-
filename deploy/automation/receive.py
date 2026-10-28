#!/usr/bin/python3
"""Root-owned forced SSH receiver; never executes a command supplied by SSH."""
import fcntl,hashlib,json,os,pathlib,shutil,subprocess,sys,tempfile
from validate import validate_header,validate_images

def main():
    assert os.geteuid()==0 and len(sys.argv)==2 and sys.argv[1] in ['crm','immo']
    app=sys.argv[1]
    os.umask(0o077)
    os.environ.clear()
    os.environ.update(PATH='/usr/sbin:/usr/bin:/sbin:/bin',HOME='/root',LANG='C.UTF-8')
    lock=open('/run/lock/uriel-'+app+'-receive.lock','a')
    fcntl.flock(lock,fcntl.LOCK_EX | fcntl.LOCK_NB)
    base=pathlib.Path('/srv/uriel-'+app)
    if shutil.disk_usage(base).free<8*1024**3:
        raise ValueError('Deployment blocked: preserve at least 8 GiB free disk')
    line=sys.stdin.buffer.readline(2049)
    if len(line)>2048 or not line.endswith(b'\n'): raise ValueError('Invalid deployment header')
    header=validate_header(json.loads(line))
    work=pathlib.Path(tempfile.mkdtemp(prefix='receive-',dir=base/'incoming'))
    launched=False
    try:
        for kind,name in [('bundle','source.bundle'),('images','images.tar.gz')]:
            remaining=header[kind+'_size']; digest=hashlib.sha256()
            with (work/name).open('wb') as output:
                while remaining:
                    chunk=sys.stdin.buffer.read(min(1024*1024,remaining))
                    if not chunk: raise ValueError('Incomplete deployment payload')
                    output.write(chunk); digest.update(chunk); remaining-=len(chunk)
            if digest.hexdigest()!=header[kind+'_sha256']: raise ValueError('Checksum mismatch')
        if sys.stdin.buffer.read(1): raise ValueError('Unexpected trailing payload')
        revision=header['revision']
        validate_images(work/'images.tar.gz',app,revision)
        repo=base/'deploy.git'
        def git(*args):
            return subprocess.check_output(['git','-C',str(repo),*args],text=True).strip()
        git('bundle','verify',str(work/'source.bundle'))
        if git('bundle','list-heads',str(work/'source.bundle'))!=revision+' refs/heads/uriel-deployment':
            raise ValueError('Bundle reference mismatch')
        git('fetch','--no-tags',str(work/'source.bundle'),'refs/heads/uriel-deployment')
        deployed=(base/'deployed-revision').read_text().strip()
        git('merge-base','--is-ancestor',deployed,revision)
        if revision==deployed:
            print('Revision already deployed; no service changed.'); return
        unit='uriel-deploy-'+app+'-'+revision[:12]
        launched=True
        result=subprocess.run(['systemd-run','--quiet','--wait','--collect','--unit='+unit,
            '--property=Type=exec','--property=RuntimeMaxSec=1200','--property=Nice=10',
            '/usr/local/lib/uriel-automation/runner.py',app,revision,str(work)])
        subprocess.run(['journalctl','--no-pager','-o','cat','-u',unit,'-n','120'])
        raise SystemExit(result.returncode)
    finally:
        if not launched: shutil.rmtree(work)

if __name__=='__main__':
    try: main()
    except Exception as error:
        print('Deployment rejected: '+str(error),file=sys.stderr)
        raise SystemExit(1)
