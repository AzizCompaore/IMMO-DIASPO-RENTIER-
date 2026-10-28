"""Run only inside the built backend image, against a disposable SQLite database."""
import os,sys
sys.path.insert(0,'/app')
app=sys.argv[1]
os.environ.update(DJANGO_DEBUG='1',DB_ENGINE='sqlite' if app=='immo' else 'sqlite3',
                  DJANGO_SETTINGS_MODULE='config.settings' if app=='immo' else 'uriel_os.settings',
                  SQLITE_PATH='/tmp/ci.sqlite3',EMAIL_BACKEND='django.core.mail.backends.locmem.EmailBackend',
                  IMMO_NOTIFICATION_ENABLED='0')
from django.conf import settings
settings.PASSWORD_HASHERS=['django.contrib.auth.hashers.MD5PasswordHasher']
settings.DATABASES['default']['NAME']='/tmp/ci.sqlite3'
import django
django.setup()
from django.core.management import call_command
call_command('makemigrations',check=True,dry_run=True)
call_command('test','apps',interactive=False,verbosity=1)
