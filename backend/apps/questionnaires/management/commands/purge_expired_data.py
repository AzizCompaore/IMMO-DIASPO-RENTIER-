from datetime import timedelta
from django.core.management.base import BaseCommand
from django.db import transaction
from django.utils import timezone
from apps.questionnaires.models import QuestionnaireSession
from apps.prospects.models import Prospect, ConsentRecord, AuditLog


class Command(BaseCommand):
    help = 'Applique la conservation IMMO validee : brouillons 30 jours, demandes 3 ans.'

    @transaction.atomic
    def handle(self, *args, **options):
        now = timezone.now()
        try:
            cutoff = now.replace(year=now.year - 3)
        except ValueError:
            cutoff = now.replace(year=now.year - 3, day=28)
        stale_drafts = QuestionnaireSession.objects.filter(
            submitted_at__isnull=True, last_activity_at__lt=now - timedelta(days=30))
        stale_submitted = QuestionnaireSession.objects.filter(submitted_at__lt=cutoff)
        expired = stale_drafts | stale_submitted
        prospect_ids = list(expired.exclude(prospect_id=None).values_list('prospect_id', flat=True))
        count = expired.count()
        ConsentRecord.objects.filter(session__in=expired).delete()
        expired.delete()  # Responses and tracking events cascade from their session.
        orphaned = Prospect.objects.filter(pk__in=prospect_ids, sessions__isnull=True)
        AuditLog.objects.filter(prospect__in=orphaned).delete()
        orphan_count = orphaned.count()
        orphaned.delete()
        AuditLog.objects.filter(created_at__lt=cutoff).delete()
        self.stdout.write(f'Sessions supprimees : {count}; prospects sans demande restante : {orphan_count}')
