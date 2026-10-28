# Hostinger — IMMO DIASPO

Public URL: `https://immodiaspoinvest.urielgroup.fr/`.
The production frontend is a static Nginx build, with Django/Gunicorn and PostgreSQL on private Docker networks. Public traffic reaches the frontend through an HTTPS proxy. PostgreSQL has no published port. The frontend binds only `127.0.0.1:18082` on the host.

Production settings: `config.production`. Root-only environment files are `/etc/uriel-immo/app.env` and `postgres.env`. Never commit them. Use distinct secrets for each application. Set `CONSENT_TEXT_VERSION=2026-10-28-uriel-approved` for the owner-approved published notice.

Before building, run `git lfs pull` so the two MP4 files are real video files. Build `deploy/backend.Dockerfile` and `deploy/web.Dockerfile`. Supply the exact image tag through `.release.env` (`URIEL_RELEASE=...`) in the release directory. `deploy/initialize.sh` is for the first installation only; it migrates the database, creates application roles and cache/static files, then installs backup/maintenance timers. It never resets an existing database.

For updates, back up first, build and test the new images, then run Compose from the new release with the same environment files, persistent media paths and database volume. Apply migrations and collect static files before replacing only the IMMO services. Keep a previous release/image and a verified database dump for rollback. Do not run `docker compose down -v` or global Docker pruning.

IMMO has fixed CPU and memory limits. Do not enlarge these limits without checking available resources. The HTTPS proxy resolves the frontend alias `uriel-immo-web`; its operator-managed route is `/etc/letsencrypt/uriel-sites/immo.conf`.

Maintenance timers mark abandoned questionnaires every five minutes, remove expired personal data daily at 01:45 UTC, and back up at 02:15 UTC. Only IMMO data is affected. Drafts are removed after 30 days of inactivity; submitted requests after three calendar years; complete IMMO backup archives after 30 days. A backup is verified before older archives are pruned. The management command also removes associated consent records and orphaned prospects/audit entries, while retaining prospects linked to newer requests.

The administrator chooses their password interactively using `docker exec -it uriel-immo-backend-1 python manage.py createsuperuser`. The application administrator is at `/admin/login`; Django's maintenance administration is at `/django-admin/`. Accounts are specific to this application.

The WhatsApp button remains hidden until a real group URL is supplied through `VITE_WHATSAPP_GROUP_URL` and the frontend is rebuilt. There is no automatic CRM synchronization.

New submitted requests queue one email in `RequestNotification` when `IMMO_NOTIFICATION_ENABLED=True`. A one-minute systemd timer runs `send_request_notifications`. SMTP failures retain the request and retry with increasing delays up to one hour. Repeated form submission does not create a duplicate notification. Delivery uses a stable Message-ID; a crash after SMTP acceptance but before database confirmation can still cause a retry (SMTP cannot guarantee exactly-once delivery). Notifications contain only the request reference and an authenticated administration link, never financial answers. The queue is deleted with its request under the existing retention policy. Existing requests are not retrospectively emailed.

SMTP settings and `IMMO_NOTIFICATION_RECIPIENT` are stored only in the root-owned runtime environment. In this deployment the existing finance mailbox is both sender and recipient. No SMTP credential is stored in GitHub. `uriel-immo-notifications.timer` schedules delivery; the worker uses at most ten queued messages per run. No deployment-result emails are sent.

Every push to `main` runs `.github/workflows/deploy-hostinger.yml`, which tests and builds the exact images on GitHub (including real Git LFS videos), then transfers them over restricted SSH. The previous GitHub Pages preview remains manually runnable; it no longer deploys automatically on main.

`URIEL_DEPLOY_KEY` is an encrypted repository secret limited to `uriel-immo-deploy`, and `URIEL_KNOWN_HOSTS` pins the verified VPS key. The account cannot open a shell or tunnel. The root-owned receiver accepts only this application's images and a matching fast-forward Git bundle. It never executes repository-provided host scripts or Compose configuration.

The operator-installed controller checks resource margins, tests candidate containers, takes a backup, replaces only IMMO backend/frontend and checks the public release. Failed rollouts restore the previous application images, without automatically restoring a database. Unreviewed migrations block the rollout. The initial notification migration is a reviewed, additive exception; future schema changes need operator review. The controller retains three recent releases plus current/previous and never removes data volumes or changes DNS.

Host control files live in `/usr/local/lib/uriel-automation/` and `/usr/local/lib/uriel-immo/`, with source in `deploy/automation/`. They do not update themselves from Git. `/__release.json` exposes only the deployed commit. Reports, backup exports and credentials remain outside Git; results are available in GitHub Actions. Keep infrastructure inventory and operational topology in private operator documentation outside the repository.

Dependency audit at initial deployment: npm reported eight entries, including development-only Vite/Vitest tools. These tools are excluded from the final Nginx runtime image and no development server is exposed. The production-only audit reported two moderate React Router entries. The SSR issue does not affect this declarative BrowserRouter application; navigation destinations are fixed local paths or server-generated UUID paths, not user-supplied redirect destinations. Keep a future major-version dependency upgrade in maintenance scope. References: https://github.com/advisories/GHSA-wrjc-x8rr-h8h6 and https://github.com/advisories/GHSA-337j-9hxr-rhxg . This review is not a claim of zero vulnerabilities.
