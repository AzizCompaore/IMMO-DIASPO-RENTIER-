# Hostinger — IMMO DIASPO

Public URL: `https://immodiaspoinvest.urielgroup.fr/`.
The production frontend is a static Nginx build, with Django/Gunicorn and PostgreSQL on private Docker networks. It shares only the ingress network with the existing proxy. PostgreSQL has no published port. The frontend binds only `127.0.0.1:18082` on the host.

Production settings: `config.production`. Root-only environment files are `/etc/uriel-immo/app.env` and `postgres.env`. Never commit them. Use distinct secrets for each application. Set `CONSENT_TEXT_VERSION=2026-10-28-uriel-approved` for the owner-approved published notice.

Before building, run `git lfs pull` so the two MP4 files are real video files. Build `deploy/backend.Dockerfile` and `deploy/web.Dockerfile`. Supply the exact image tag through `.release.env` (`URIEL_RELEASE=...`) in the release directory. `deploy/initialize.sh` is for the first installation only; it migrates the database, creates application roles and cache/static files, then installs backup/maintenance timers. It never resets an existing database.

For updates, back up first, build and test the new images, then run Compose from the new release with the same environment files, persistent media paths and database volume. Apply migrations and collect static files before replacing only the IMMO services. Keep a previous release/image and a verified database dump for rollback. Do not run `docker compose down -v` or global Docker pruning.

IMMO has lower CPU shares and fixed memory/CPU limits to give CRM priority. Do not enlarge these limits without checking the shared server margin. The shared proxy resolves the frontend alias `uriel-immo-web`; its host-managed route is `/etc/letsencrypt/uriel-sites/immo.conf`.

Maintenance timers mark abandoned questionnaires every five minutes, remove expired personal data daily at 01:45 UTC, and back up at 02:15 UTC. Only IMMO data is affected. Drafts are removed after 30 days of inactivity; submitted requests after three calendar years; complete IMMO backup archives after 30 days. A backup is verified before older archives are pruned. The management command also removes associated consent records and orphaned prospects/audit entries, while retaining prospects linked to newer requests.

The administrator chooses their password interactively using `docker exec -it uriel-immo-backend-1 python manage.py createsuperuser`. The application administrator is at `/admin/login`; Django's maintenance administration is at `/django-admin/`. Accounts are separate from CRM accounts.

The WhatsApp button remains hidden until a real group URL is supplied through `VITE_WHATSAPP_GROUP_URL` and the frontend is rebuilt. There is no automatic CRM synchronization or email notification in the current application.

Dependency audit at initial deployment: npm reported eight entries, including development-only Vite/Vitest tools. These tools are excluded from the final Nginx runtime image and no development server is exposed. The production-only audit reported two moderate React Router entries. The SSR issue does not affect this declarative BrowserRouter application; navigation destinations are fixed local paths or server-generated UUID paths, not user-supplied redirect destinations. Keep a future major-version dependency upgrade in maintenance scope. References: https://github.com/advisories/GHSA-wrjc-x8rr-h8h6 and https://github.com/advisories/GHSA-337j-9hxr-rhxg . This review is not a claim of zero vulnerabilities.
