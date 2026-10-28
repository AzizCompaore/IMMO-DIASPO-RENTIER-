"""Delete only validated flat IMMO archives older than the approved 30-day window."""
from datetime import datetime, timedelta, timezone
from pathlib import Path
import re

ALLOWED = {'database.dump', 'database.contents', 'media.tar.gz', 'media.contents', 'release.txt', 'SHA256SUMS'}

def prune(root, now):
    root = root.resolve()
    cutoff = now - timedelta(days=30)
    for archive in root.iterdir():
        if archive.is_symlink() or not archive.is_dir() or not re.fullmatch(r'\d{8}T\d{6}Z', archive.name):
            continue
        if archive.resolve().parent != root:
            continue
        date = datetime.strptime(archive.name, '%Y%m%dT%H%M%SZ').replace(tzinfo=timezone.utc)
        if date >= cutoff:
            continue
        files = list(archive.iterdir())
        if {f.name for f in files} != ALLOWED or any(f.is_symlink() or not f.is_file() for f in files):
            raise RuntimeError('Unexpected backup layout: refusing removal')
        for file in files:
            file.unlink()
        archive.rmdir()
        print('Expired IMMO backup removed:', archive.name)

if __name__ == '__main__':
    prune(Path('/srv/uriel-immo/backups'), datetime.now(timezone.utc))
