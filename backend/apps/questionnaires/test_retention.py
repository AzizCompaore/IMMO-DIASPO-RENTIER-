from datetime import timedelta
from django.core.management import call_command
from django.test import TestCase
from django.utils import timezone
from apps.prospects.models import Prospect, ConsentRecord, AuditLog
from apps.questionnaires.models import QuestionnaireSession, QuestionnaireResponse


class RetentionTests(TestCase):
    def session(self, age, submitted=False, prospect=None):
        date = timezone.now() - timedelta(days=age)
        session, _ = QuestionnaireSession.create_with_token(
            last_activity_at=date, submitted_at=date if submitted else None,
            status='submitted' if submitted else 'in_progress', prospect=prospect)
        QuestionnaireResponse.objects.create(session=session, field='email', value='test@example.invalid')
        return session

    def test_old_draft_removed_but_recent_draft_and_recent_submission_remain(self):
        expired = self.session(31)
        recent = self.session(29)
        sent = self.session(60, submitted=True)
        call_command('purge_expired_data')
        self.assertFalse(QuestionnaireSession.objects.filter(pk=expired.pk).exists())
        self.assertFalse(QuestionnaireResponse.objects.filter(session_id=expired.pk).exists())
        self.assertEqual(set(QuestionnaireSession.objects.values_list('pk', flat=True)), {recent.pk, sent.pk})

    def test_expired_request_removes_orphaned_personal_data_and_audit_values(self):
        person = Prospect.objects.create(first_name='TEST', last_name='Retention', email='old@example.invalid', phone='0000')
        expired = self.session(1100, submitted=True, prospect=person)
        ConsentRecord.objects.create(prospect=person, session=expired, text_version='test')
        AuditLog.objects.create(prospect=person, action='edit', old_value='personal data')
        call_command('purge_expired_data')
        self.assertFalse(Prospect.objects.filter(pk=person.pk).exists())
        self.assertEqual(ConsentRecord.objects.count(), 0)
        self.assertEqual(AuditLog.objects.count(), 0)

    def test_prospect_with_new_request_is_preserved(self):
        person = Prospect.objects.create(first_name='TEST', last_name='Active', email='active@example.invalid', phone='0000')
        expired = self.session(1100, submitted=True, prospect=person)
        recent = self.session(1, submitted=True, prospect=person)
        ConsentRecord.objects.create(prospect=person, session=expired, text_version='old')
        ConsentRecord.objects.create(prospect=person, session=recent, text_version='new')
        call_command('purge_expired_data')
        self.assertTrue(Prospect.objects.filter(pk=person.pk).exists())
        self.assertEqual(list(ConsentRecord.objects.values_list('text_version', flat=True)), ['new'])
