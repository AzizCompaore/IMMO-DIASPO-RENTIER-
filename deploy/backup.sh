#!/usr/bin/env bash
set -euo pipefail
umask 077
exec 9>/run/lock/uriel-immo-backup.lock
flock -n 9 || exit 0
archive="/srv/uriel-immo/backups/$(date -u +%Y%m%dT%H%M%SZ)"
available=$(df -Pk /srv/uriel-immo | awk 'END {print $4}')
media=$(du -sk /srv/uriel-immo/media | cut -f1)
(( available > 2097152 + 2 * media )) || { echo 'Espace insuffisant pour sauvegarde IMMO DIASPO'; exit 1; }
mkdir -p "$archive"
docker exec uriel-immo-db-1 pg_dump -U immo_maintenance -d uriel_immo -Fc > "$archive/database.dump"
docker exec -i uriel-immo-db-1 pg_restore --list < "$archive/database.dump" > "$archive/database.contents"
tar -C /srv/uriel-immo -czf "$archive/media.tar.gz" media
tar -tzf "$archive/media.tar.gz" > "$archive/media.contents"
readlink -f /srv/uriel-immo/current > "$archive/release.txt"
(cd "$archive" && sha256sum database.dump media.tar.gz > SHA256SUMS && sha256sum -c SHA256SUMS)
printf 'Sauvegarde IMMO DIASPO verifiee : %s\n' "$archive"

python3 /srv/uriel-immo/current/deploy/prune-backups.py
