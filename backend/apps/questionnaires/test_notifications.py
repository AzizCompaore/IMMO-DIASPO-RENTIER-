from unittest.mock import patch
from django.core import mail
from django.core.management import call_command
from django.core.management.base import CommandError
from django.db import transaction
from django.test import TestCase, override_settings
from django.utils import timezone
from apps.core.tests import STEPS
from . import services
from .models import RequestNotification, SessionStatus


@override_settings(IMMO_NOTIFICATION_ENABLED=True,
                   IMMO_NOTIFICATION_RECIPIENT="finance@urielgroup.fr",
                   DEFAULT_FROM_EMAIL="sender@example.invalid",
                   EMAIL_BACKEND="django.core.mail.backends.locmem.EmailBackend")
class NotificationTests(TestCase):
    def filled(self, utm=None):
        session, _ = services.create_session(utm=utm)
        for step, answers in enumerate(STEPS):
            session = services.save_step(session, step, answers, True)
        return session

    def test_submit_email_contains_detailed_admin_record_and_is_idempotent(self):
        session = services.submit(self.filled(utm={"utm_source": "newsletter", "utm_campaign": "octobre"}))
        prospect = session.prospect
        prospect.commercial_status = "contacted"
        prospect.internal_notes = "Rappeler après 18 h."
        prospect.save()
        services.submit(session)
        self.assertEqual(RequestNotification.objects.count(), 1)
        call_command("send_request_notifications")
        call_command("send_request_notifications")
        self.assertEqual(len(mail.outbox), 1)
        message = mail.outbox[0]
        self.assertEqual(message.to, ["finance@urielgroup.fr"])
        self.assertIn(f"/admin/sessions/{session.pk}", message.body)
        self.assertIn(STEPS[3]["email"], message.body)
        self.assertIn(STEPS[1]["income"], message.body)
        for step_answers in STEPS:
            for value in step_answers.values():
                self.assertIn("Oui" if value is True else "Non" if value is False else value, message.body)
        self.assertIn("Statut commercial : Contacté", message.body)
        self.assertIn("Rappeler après 18 h.", message.body)
        self.assertIn("newsletter", message.body)
        self.assertIn("octobre", message.body)
        self.assertIn("recontact_commercial", message.body)
        self.assertIn("Consentement", message.body)
        self.assertIn("Ouverture du questionnaire", message.body)
        self.assertIn(("text/html",), [alternative[1:] for alternative in message.alternatives])
        html = message.alternatives[0][0]
        self.assertIn("Réponses du questionnaire", html)
        self.assertIn("Situation professionnelle", html)
        self.assertIn("Rappeler après 18 h.", html)
        self.assertIn("newsletter", html)
        self.assertIn("Ouvrir la fiche dans l’administration", html)
        self.assertIsNotNone(RequestNotification.objects.get().sent_at)

    def test_email_html_escapes_user_supplied_values(self):
        steps = [dict(answers) for answers in STEPS]
        steps[3]["first"] = "<script>alert(1)</script>"
        session, _ = services.create_session()
        for step, answers in enumerate(steps):
            session = services.save_step(session, step, answers, True)
        session = services.submit(session)
        call_command("send_request_notifications")
        html = mail.outbox[0].alternatives[0][0]
        self.assertNotIn("<script>", html)
        self.assertIn("&lt;script&gt;alert(1)&lt;/script&gt;", html)

    def test_smtp_failure_does_not_lose_request_and_retries(self):
        session = services.submit(self.filled())
        with patch("django.core.mail.message.EmailMessage.send", side_effect=OSError("sensitive server details")):
            with self.assertRaises(CommandError):
                call_command("send_request_notifications")
        session.refresh_from_db()
        self.assertEqual(session.status, SessionStatus.SUBMITTED)
        item = RequestNotification.objects.get()
        self.assertEqual(item.last_error, "OSError")
        self.assertIsNone(item.sent_at)
        self.assertGreater(item.next_attempt_at, timezone.now())
        RequestNotification.objects.update(next_attempt_at=timezone.now())
        call_command("send_request_notifications")
        self.assertEqual(len(mail.outbox), 1)
        self.assertEqual(RequestNotification.objects.get().attempts, 2)

    def test_no_queue_for_incomplete_or_rolled_back_request(self):
        session, _ = services.create_session()
        with self.assertRaises(services.ServiceError):
            services.submit(session)
        self.assertEqual(RequestNotification.objects.count(), 0)
        with self.assertRaises(RuntimeError):
            with transaction.atomic():
                services.submit(self.filled())
                raise RuntimeError("rollback")
        self.assertEqual(RequestNotification.objects.count(), 0)

    def test_retention_removes_notification_with_request(self):
        session = services.submit(self.filled())
        session.delete()
        self.assertEqual(RequestNotification.objects.count(), 0)

    @override_settings(IMMO_NOTIFICATION_ENABLED=False)
    def test_disabled_notifications_do_not_queue(self):
        services.submit(self.filled())
        self.assertEqual(RequestNotification.objects.count(), 0)
