from datetime import timedelta
from django.conf import settings
from django.core.mail import EmailMessage
from django.core.management.base import BaseCommand, CommandError
from django.db import transaction
from django.utils import timezone
from apps.questionnaires.models import RequestNotification, SessionStatus


class Command(BaseCommand):
    help = "Envoie les alertes des nouvelles demandes, avec reprise après panne SMTP."

    def add_arguments(self, parser):
        parser.add_argument("--limit", type=int, default=10)

    def handle(self, *args, **options):
        if not settings.IMMO_NOTIFICATION_ENABLED:
            return
        if not settings.IMMO_NOTIFICATION_RECIPIENT or not settings.DEFAULT_FROM_EMAIL:
            raise CommandError("Destinataire ou expéditeur IMMO absent.")
        sent, failed = 0, 0
        for _ in range(max(1, min(options["limit"], 50))):
            with transaction.atomic():
                item = (RequestNotification.objects.select_for_update(skip_locked=True)
                        .filter(sent_at__isnull=True, next_attempt_at__lte=timezone.now(),
                                session__status=SessionStatus.SUBMITTED)
                        .order_by("next_attempt_at", "pk").first())
                if item is None:
                    break
                item.attempts += 1
                message = EmailMessage(
                    subject="IMMO DIASPO — Nouvelle demande reçue",
                    body=("Une nouvelle demande IMMO DIASPO a été enregistrée.\n\n"
                          f"Référence : {item.session_id}\n"
                          "Consultez-la dans l'administration (connexion nécessaire) :\n"
                          f"{settings.IMMO_PUBLIC_URL}/admin/sessions/{item.session_id}\n\n"
                          "Les informations personnelles et financières restent dans l'application.\n"),
                    from_email=settings.DEFAULT_FROM_EMAIL,
                    to=[settings.IMMO_NOTIFICATION_RECIPIENT],
                    headers={"Message-ID": f"<immo-request-{item.session_id}@immodiaspoinvest.urielgroup.fr>"},
                )
                try:
                    if message.send(fail_silently=False) != 1:
                        raise RuntimeError("SMTP did not accept the message")
                except Exception as error:
                    # Never store raw SMTP errors: they can contain addresses or credentials.
                    item.last_error = type(error).__name__[:80]
                    item.next_attempt_at = timezone.now() + timedelta(seconds=min(3600, 60 * 2 ** min(item.attempts, 6)))
                    failed += 1
                else:
                    item.sent_at = timezone.now()
                    item.last_error = ""
                    sent += 1
                item.save(update_fields=["attempts", "sent_at", "last_error", "next_attempt_at"])
        self.stdout.write(f"Notifications envoyées : {sent}; nouvelles tentatives planifiées : {failed}.")
        if failed:
            raise CommandError("SMTP temporairement indisponible ; les demandes sont conservées et seront réessayées.")
