"""Package the tested images and Git commit; transmit through a restricted SSH key."""
import gzip,hashlib,json,os,pathlib,re,shutil,subprocess,sys,tempfile

def main():
    app=sys.argv[1]
    revision=os.environ['GITHUB_SHA']
    assert app in ['crm','immo'] and re.fullmatch('[0-9a-f]{40}',revision)
    assert os.environ['GITHUB_REF']=='refs/heads/main'
    if app=='immo':
        for name in ['video première page.mp4','VIDEO dernière page.mp4']:
            assert (pathlib.Path('frontend/public/images')/name).stat().st_size>1024*1024, 'Git LFS video missing'
    os.umask(0o077)
    with tempfile.TemporaryDirectory(prefix='uriel-deploy-') as directory:
        root=pathlib.Path(directory)
        key=root/'key'; hosts=root/'known_hosts'; bundle=root/'source.bundle'; images=root/'images.tar.gz'
        key.write_text(os.environ.pop('URIEL_DEPLOY_KEY').strip()+'\n')
        hosts.write_text(os.environ.pop('URIEL_KNOWN_HOSTS').strip()+'\n')
        assert key.stat().st_size and hosts.stat().st_size
        subprocess.run(['git','update-ref','refs/heads/uriel-deployment',revision],check=True)
        subprocess.run(['git','bundle','create',str(bundle),'refs/heads/uriel-deployment'],check=True)
        exporter=subprocess.Popen(['docker','save',f'uriel-{app}-backend:{revision}',f'uriel-{app}-web:{revision}'],stdout=subprocess.PIPE)
        with gzip.open(images,'wb',compresslevel=1) as output:
            shutil.copyfileobj(exporter.stdout,output,length=1024*1024)
        assert exporter.wait()==0,'Image export failed'
        header={'revision':revision}
        for kind,path in [('bundle',bundle),('images',images)]:
            header[kind+'_size']=path.stat().st_size
            with path.open('rb') as file: header[kind+'_sha256']=hashlib.file_digest(file,'sha256').hexdigest()
        print('Sending tested revision '+revision+' for '+app,flush=True)
        command=['ssh','-T','-i',str(key),'-o','IdentitiesOnly=yes','-o','BatchMode=yes',
                 '-o','StrictHostKeyChecking=yes','-o','UserKnownHostsFile='+str(hosts),
                 '-o','ConnectionAttempts=3','-o','ConnectTimeout=20','-o','ServerAliveInterval=15','-o','ServerAliveCountMax=4',
                 'uriel-'+app+'-deploy@179.198.220.251','deploy']
        process=subprocess.Popen(command,stdin=subprocess.PIPE)
        try:
            process.stdin.write(json.dumps(header).encode()+b'\n')
            for path in [bundle,images]:
                with path.open('rb') as file: shutil.copyfileobj(file,process.stdin,length=1024*1024)
            process.stdin.close()
            result=process.wait(timeout=1200)
            if result: raise RuntimeError('VPS deployment failed; inspect the preceding control checks')
        finally:
            if process.poll() is None: process.terminate()

if __name__=='__main__': main()
