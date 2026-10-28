"""Validate the fixed deployment protocol before Docker or Git sees a payload."""
import hashlib, json, re, tarfile
from pathlib import PurePosixPath

SHA = re.compile(r'[0-9a-f]{40}')
HASH = re.compile(r'[0-9a-f]{64}')

def validate_header(data):
    if set(data) != {'revision','bundle_size','bundle_sha256','images_size','images_sha256'}:
        raise ValueError('Unexpected protocol fields')
    if not isinstance(data['revision'],str) or not SHA.fullmatch(data['revision']):
        raise ValueError('Expected a full commit SHA')
    for kind,limit in [('bundle',200*1024**2),('images',768*1024**2)]:
        if type(data[kind+'_size']) is not int or not 1 <= data[kind+'_size'] <= limit:
            raise ValueError('Payload size rejected')
        if not isinstance(data[kind+'_sha256'],str) or not HASH.fullmatch(data[kind+'_sha256']):
            raise ValueError('Payload checksum rejected')
    return data

def safe_name(name):
    path=PurePosixPath(name)
    if path.is_absolute() or '..' in path.parts or '\\' in name:
        raise ValueError('Unsafe archive path')

def validate_images(path,app,revision):
    expected={f'uriel-{app}-{service}:{revision}' for service in ['web','backend']}
    with tarfile.open(path,'r:*') as archive:
        members=archive.getmembers()
        if sum(m.size for m in members)>2*1024**3:
            raise ValueError('Uncompressed images too large')
        seen=set()
        for member in members:
            safe_name(member.name)
            if member.name in seen or not (member.isfile() or member.isdir()):
                raise ValueError('Unexpected image archive member')
            seen.add(member.name)
        manifest=json.load(archive.extractfile('manifest.json'))
        tags=[tag for entry in manifest for tag in entry.get('RepoTags',[])]
        if len(manifest)!=2 or len(tags)!=2 or set(tags)!=expected:
            raise ValueError('Image names must belong only to this application and revision')
        if 'index.json' in seen:
            index=json.load(archive.extractfile('index.json'))
            indexed=set()
            for entry in index.get('manifests',[]):
                annotations=entry.get('annotations',{})
                name=annotations.get('io.containerd.image.name','').removeprefix('docker.io/library/')
                ref=annotations.get('org.opencontainers.image.ref.name','')
                if name not in expected or ref not in [revision,name] or name in indexed:
                    raise ValueError('Foreign OCI image name')
                indexed.add(name)
            if indexed!=expected: raise ValueError('OCI index does not match the application images')
        for entry in manifest:
            config=json.load(archive.extractfile(entry['Config']))
            if config.get('os')!='linux' or config.get('architecture')!='amd64':
                raise ValueError('Unexpected image platform')
            if '-backend:' in entry['RepoTags'][0]:
                uid='10011:10011' if app=='crm' else '10012:10012'
                if config.get('config',{}).get('User')!=uid:
                    raise ValueError('Backend image must run as its dedicated unprivileged user')

def extract_source(path,target):
    with tarfile.open(path) as archive:
        total=0
        for member in archive.getmembers():
            safe_name(member.name)
            total+=member.size
            if total>250*1024**2 or not (member.isfile() or member.isdir()):
                raise ValueError('Source archive member rejected')
            parts=PurePosixPath(member.name).parts
            name=parts[-1].lower() if parts else ''
            if any(p in ['.git','.noema-access','.noema-backups'] for p in parts):
                raise ValueError('Private operator files must not be deployed')
            if (name.startswith('.env') and name!='.env.example') or name=='.release.env' or name.startswith(('compte-rendu','etat-deploiement','secrets-techniques')):
                raise ValueError('Secret/report file rejected')
        archive.extractall(target,filter='data')
