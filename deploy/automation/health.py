"""Read-only release checks; never log response bodies, cookies or user data."""
import json,sys,time,urllib.request,urllib.error

def check(base,app,revision=None):
    host='crm.urielgroup.fr' if app=='crm' else 'immodiaspoinvest.urielgroup.fr'
    api='/api/v1/health/' if app=='crm' else '/api/v1/auth/csrf/'
    private='/api/v1/crm/contacts/' if app=='crm' else '/api/v1/admin/stats/'
    routes=[('/',[200]),(api,[200]),(private,[401,403])]
    if revision: routes.append(('/__release.json',[200]))
    for path,statuses in routes:
        request=urllib.request.Request(base.rstrip('/')+path,headers={'Host':host,'Cache-Control':'no-cache'})
        try: response=urllib.request.urlopen(request,timeout=10)
        except urllib.error.HTTPError as error: response=error
        with response:
            if response.status not in statuses: raise RuntimeError(f'{path}: HTTP {response.status}')
            if path=='/__release.json' and json.load(response).get('revision')!=revision:
                raise RuntimeError('Production release mismatch')

def wait(base,app,revision=None):
    for attempt in range(20):
        try:
            check(base,app,revision)
            print('PASS: '+app+' homepage, API, access controls and release')
            return
        except Exception:
            if attempt==19: raise
            time.sleep(2)

if __name__=='__main__': wait(*sys.argv[1:])
