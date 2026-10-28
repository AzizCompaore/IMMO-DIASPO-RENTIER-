#!/usr/bin/python3
"""Operator-installed controller: repository code cannot change host mounts or privileges."""
import fcntl,hashlib,json,os,pathlib,re,shutil,signal,subprocess,sys,time
from health import wait
from validate import extract_source

def run(*args,capture=False,**kwargs):
    return subprocess.run(args,check=True,text=True,stdout=subprocess.PIPE if capture else None,**kwargs).stdout

def main():
    assert os.geteuid()==0 and len(sys.argv)==4
    app,revision,incoming=sys.argv[1:]
    assert app in ['crm','immo'] and re.fullmatch('[0-9a-f]{40}',revision)
    base=pathlib.Path('/srv/uriel-'+app)
    work=pathlib.Path(incoming).resolve()
    assert work.parent==base/'incoming' and work.name.startswith('receive-')
    lock=open('/run/lock/uriel-production-deploy.lock','a')
    deadline=time.monotonic()+360
    while True:
        try: fcntl.flock(lock,fcntl.LOCK_EX | fcntl.LOCK_NB); break
        except BlockingIOError:
            if time.monotonic()>deadline: raise RuntimeError('Another URIEL deployment is still active')
            time.sleep(3)
    memory=int(next(line.split()[1] for line in pathlib.Path('/proc/meminfo').read_text().splitlines() if line.startswith('MemAvailable:')))
    if memory<1200*1024: raise RuntimeError('Deployment deferred: insufficient memory margin')
    previous=(base/'current').resolve()
    target=base/'releases'/revision
    ops=pathlib.Path('/usr/local/lib/uriel-'+app)
    uid='10011:10011' if app=='crm' else '10012:10012'
    public='https://'+('crm.urielgroup.fr' if app=='crm' else 'immodiaspoinvest.urielgroup.fr')
    port='19081' if app=='crm' else '19082'
    prefix='uriel-'+app+'-probe-'+revision[:12]
    backend=prefix+'-backend'; web=prefix+'-web'; network=prefix+'-net'
    image='uriel-'+app+'-backend:'+revision
    switched=False
    def compose(release,*args):
        run('docker','compose','--project-directory',str(release),'--env-file',str(release/'.release.env'),'-f',str(ops/'compose.yml'),*args)
    def command(*args,capture=False):
        return run('docker','run','--rm','--network','uriel-'+app+'_data','--user',uid,
                   '--read-only','--tmpfs','/tmp','--cap-drop','ALL','--security-opt','no-new-privileges:true',
                   '--memory','384m','--cpus','0.35','--env-file','/etc/uriel-'+app+'/app.env',
                   '-v',str(base/'static')+':/data/static','-v',str(base/'media')+':/data/media:ro',image,*args,capture=capture)
    def cleanup_probes():
        subprocess.run(['docker','rm','-f',web,backend],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
        subprocess.run(['docker','network','rm',network],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
    def interrupted(signum,frame): raise RuntimeError('Deployment interrupted; restoring previous application if needed')
    signal.signal(signal.SIGTERM,interrupted)
    try:
        if target.exists():
            if target.resolve()==previous: raise RuntimeError('Already current')
            if target.is_symlink(): raise RuntimeError('Unexpected release symlink')
        else:
            archive=work/'source.tar'
            with archive.open('wb') as output:
                subprocess.run(['git','-C',str(base/'deploy.git'),'archive','--format=tar',revision],stdout=output,check=True)
            target.mkdir(mode=0o755)
            extract_source(archive,target)
        (target/'.release.env').write_text('URIEL_RELEASE='+revision+'\n')
        (target/'.release.env').chmod(0o600)
        run('docker','load','-i',str(work/'images.tar.gz'))
        command('python','manage.py','check','--deploy','--fail-level','ERROR')
        plan_code="import django,json; django.setup(); from django.db import connection; from django.db.migrations.executor import MigrationExecutor; e=MigrationExecutor(connection); print(json.dumps([m.app_label+'.'+m.name for m,b in e.migration_plan(e.loader.graph.leaf_nodes())]))"
        pending=json.loads(command('python','-c',plan_code,capture=True))
        if pending:
            approval=pathlib.Path('/etc/uriel-'+app+'/approved-migrations.json')
            allowed=json.loads(approval.read_text()) if approval.exists() else {}
            if set(pending)!=set(allowed):
                raise RuntimeError('Pending database migrations require an operator review; current application preserved')
            for name,digest in allowed.items():
                label,migration=name.split('.',1)
                path=target/'backend/apps'/label/'migrations'/(migration+'.py')
                if hashlib.file_digest(path.open('rb'),'sha256').hexdigest()!=digest:
                    raise RuntimeError('Reviewed migration content differs')
            run('systemctl','start','uriel-'+app+'-backup.service')
            command('python','manage.py','migrate','--noinput')
            approval.unlink()
        command('python','manage.py','migrate','--check')
        command('python','-c','import django; django.setup(); from django.db import connection; connection.ensure_connection(); print("Database connection verified")')
        run('docker','network','create',network)
        run('docker','run','-d','--name',backend,'--network','uriel-'+app+'_data',
            '--user',uid,'--read-only','--tmpfs','/tmp','--cap-drop','ALL','--security-opt','no-new-privileges:true',
            '--memory','384m','--cpus','0.35','--env-file','/etc/uriel-'+app+'/app.env',
            '-v',str(base/'media')+':/data/media:ro','-v',str(base/'static')+':/data/static:ro',image)
        run('docker','network','connect','--alias','backend',network,backend)
        run('docker','run','-d','--name',web,'--network',network,'--memory','64m','--cpus','0.25',
            '-p','127.0.0.1:'+port+':80','-v',str(base/'static')+':/data/static:ro','uriel-'+app+'-web:'+revision)
        wait('http://127.0.0.1:'+port,app,revision)
        cleanup_probes()
        run('systemctl','start','uriel-'+app+'-backup.service')
        command('python','manage.py','collectstatic','--noinput')
        switched=True
        compose(target,'up','-d','--no-build','--no-deps','backend','web')
        wait(public,app,revision)
        next_link=base/'current-next'
        if next_link.is_symlink(): next_link.unlink()
        next_link.symlink_to(target)
        os.replace(next_link,base/'current')
        (base/'deployed-revision').write_text(revision+'\n')
        switched=False
        print('DEPLOYED '+app+' '+revision+'; prior release retained: '+str(previous))
        # Keep three recent releases plus current/previous; never remove databases or media.
        releases=sorted([p for p in (base/'releases').iterdir() if p.is_dir() and not p.is_symlink() and re.fullmatch('[0-9a-f]{40}',p.name)],key=lambda p:p.stat().st_mtime,reverse=True)
        keep={p.name for p in releases[:3]} | {target.name,previous.name}
        for release in releases:
            if release.name not in keep and release.resolve().parent==base/'releases':
                shutil.rmtree(release)
        images=run('docker','image','ls','--format','{{.Repository}}:{{.Tag}}',capture=True).splitlines()
        for tag in images:
            match=re.fullmatch('uriel-'+app+r'-(?:backend|web):([0-9a-f]{40})',tag)
            if match and match.group(1) not in keep:
                subprocess.run(['docker','image','rm',tag],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
    except Exception:
        if switched:
            print('Deployment failed; restoring previous application containers. Database is not restored automatically.',flush=True)
            compose(previous,'up','-d','--no-build','--no-deps','backend','web')
            wait(public,app)
            print('Previous application restored.',flush=True)
        raise
    finally:
        cleanup_probes()
        if work.parent==base/'incoming': shutil.rmtree(work,ignore_errors=True)

if __name__=='__main__': main()
