import io,json,pathlib,tarfile,tempfile,unittest
from validate import extract_source,validate_header,validate_images

class ProtocolTests(unittest.TestCase):
    def header(self):
        return {'revision':'a'*40,'bundle_size':1,'bundle_sha256':'b'*64,'images_size':1,'images_sha256':'c'*64}
    def test_invalid_header_never_selects_a_command_or_path(self):
        for change in [{'revision':'../noema'},{'bundle_size':True},{'images_size':1024**3},{'command':'id'},{'images_sha256':'oops'}]:
            with self.subTest(change=change),self.assertRaises(ValueError): validate_header({**self.header(),**change})
        self.assertEqual(validate_header(self.header()),self.header())
    def archive(self,path,entries):
        with tarfile.open(path,'w') as archive:
            for name,data in entries.items():
                raw=json.dumps(data).encode() if not isinstance(data,bytes) else data
                member=tarfile.TarInfo(name); member.size=len(raw)
                archive.addfile(member,io.BytesIO(raw))
    def test_foreign_image_and_root_backend_are_rejected(self):
        with tempfile.TemporaryDirectory() as directory:
            path=pathlib.Path(directory)/'images.tar'
            manifest=[{'RepoTags':['uriel-crm-backend:'+'a'*40],'Config':'backend.json'},
                      {'RepoTags':['uriel-crm-web:'+'a'*40],'Config':'web.json'}]
            config={'architecture':'amd64','os':'linux','config':{'User':'10011:10011'}}
            entries={'manifest.json':manifest,'backend.json':config,'web.json':config}
            self.archive(path,entries); validate_images(path,'crm','a'*40)
            entries['index.json']={'manifests':[{'annotations':{'io.containerd.image.name':'docker.io/library/'+entry['RepoTags'][0],'org.opencontainers.image.ref.name':'a'*40}} for entry in manifest]}
            self.archive(path,entries); validate_images(path,'crm','a'*40)
            entries['index.json']['manifests'][0]['annotations']['io.containerd.image.name']='docker.io/library/noema-web:latest'
            self.archive(path,entries)
            with self.assertRaises(ValueError): validate_images(path,'crm','a'*40)
            del entries['index.json']
            with self.assertRaises(ValueError): validate_images(path,'immo','a'*40)
            manifest[1]['RepoTags']=['noema-web:latest']
            self.archive(path,entries)
            with self.assertRaises(ValueError): validate_images(path,'crm','a'*40)
            manifest[1]['RepoTags']=['uriel-crm-web:'+'a'*40]
            config['config']['User']='root'; self.archive(path,entries)
            with self.assertRaises(ValueError): validate_images(path,'crm','a'*40)
    def test_source_rejects_traversal_credentials_and_reports(self):
        with tempfile.TemporaryDirectory() as directory:
            root=pathlib.Path(directory)
            for name in ['../outside','/etc/passwd','.env','.env.production','.git/config','.noema-access/key','compte-rendu-final.txt']:
                self.archive(root/'source.tar',{name:b'x'})
                with self.subTest(name=name),self.assertRaises(ValueError): extract_source(root/'source.tar',root/'out')
            self.archive(root/'source.tar',{'backend/app.py':b'print("ok")'})
            extract_source(root/'source.tar',root/'out')
            self.assertTrue((root/'out/backend/app.py').exists())

if __name__=='__main__': unittest.main()
