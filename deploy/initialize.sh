#!/usr/bin/env bash
# First installation only. Existing databases and media are never replaced.
set -euo pipefail
umask 077
[[ $EUID == 0 ]] || exit 1
cd "$(dirname "$0")/.."
test -s /etc/uriel-immo/app.env
test -s /etc/uriel-immo/postgres.env
test ! -e /srv/uriel-immo/initialized
test -s .release.env
available=$(awk '/MemAvailable/ {print $2}' /proc/meminfo)
(( available > 1572864 )) || { echo 'Marge RAM insuffisante pour installer le IMMO DIASPO sans risque'; exit 1; }
install -d -m 700 /srv/uriel-immo/backups
install -d -m 700 -o 10012 -g 10012 /srv/uriel-immo/media
install -d -m 755 -o 10012 -g 10012 /srv/uriel-immo/static
docker network inspect uriel_edge >/dev/null 2>&1 || docker network create uriel_edge >/dev/null
compose() { docker compose --env-file .release.env -f deploy/compose.yml "$@"; }
compose up -d --no-build --wait db
docker exec -i uriel-immo-db-1 psql -U immo_app -d uriel_immo -v ON_ERROR_STOP=1 <<'SQL'
DO $$ BEGIN
  IF NOT EXISTS (SELECT FROM pg_roles WHERE rolname = 'immo_maintenance') THEN
    CREATE ROLE immo_maintenance LOGIN SUPERUSER;
  END IF;
END $$;
SQL
docker exec -i uriel-immo-db-1 psql -U immo_maintenance -d uriel_immo -v ON_ERROR_STOP=1 <<'SQL'
DO $$ DECLARE verifier text; relation record; BEGIN
  IF EXISTS (SELECT FROM pg_roles WHERE rolname = 'immo_app' AND oid = 10) THEN
    SELECT rolpassword INTO verifier FROM pg_authid WHERE rolname = 'immo_app';
    ALTER ROLE immo_app RENAME TO immo_bootstrap;
    EXECUTE format('CREATE ROLE immo_app LOGIN NOSUPERUSER NOCREATEDB NOCREATEROLE PASSWORD %L', verifier);
    ALTER DATABASE uriel_immo OWNER TO immo_app;
    FOR relation IN SELECT c.relname, c.relkind FROM pg_class c JOIN pg_namespace n ON n.oid=c.relnamespace
      WHERE n.nspname='public' AND c.relowner=10 AND c.relkind IN ('r','p') LOOP
      EXECUTE format('ALTER TABLE public.%I OWNER TO immo_app', relation.relname);
    END LOOP;
    ALTER ROLE immo_bootstrap NOLOGIN PASSWORD NULL;
  END IF;
END $$;
SQL
compose run --rm --no-deps backend python manage.py migrate --noinput
compose run --rm --no-deps backend python manage.py setup_roles
compose run --rm --no-deps backend python manage.py createcachetable
compose run --rm --no-deps backend python manage.py collectstatic --noinput
compose run --rm --no-deps backend python manage.py check --deploy --fail-level ERROR
compose up -d --no-build backend web
for attempt in {1..30}; do
    if curl -fsS -H 'Host: immodiaspoinvest.urielgroup.fr' http://127.0.0.1:18082/api/v1/auth/csrf/ >/dev/null; then
        ln -sfn "$PWD" /srv/uriel-immo/current
        touch /srv/uriel-immo/initialized
        install -m 644 deploy/uriel-immo-*.service deploy/uriel-immo-*.timer /etc/systemd/system/
        systemctl daemon-reload
        systemctl enable --now uriel-immo-backup.timer uriel-immo-abandoned.timer uriel-immo-retention.timer
        systemctl start uriel-immo-backup.service
        echo 'IMMO DIASPO initialise et teste sur le port local 18082. Aucune bascule DNS effectuee.'
        exit 0
    fi
    sleep 2
done
echo 'Controle prive IMMO DIASPO en echec. Aucun DNS ni service NOEMA modifie.' >&2
exit 1
