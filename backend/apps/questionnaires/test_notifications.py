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
                   IMMO_NOTIFICATION_RECIPIENT="ops@example.invalid",
                   DEFAULT_FROM_EMAIL="sender@example.invalid",
                   EMAIL_BACKEND="django.core.mail.backends.locmem.EmailBackend")
class NotificationTests(TestCase):
    def filled(self):
        session, _ = services.create_session()
        for step, answers in enumerate(STEPS):
            session = services.save_step(session, step, answers, True)
        return session

    def test_submit_and_worker_are_idempotent_and_message_is_minimal(self):
        session = services.submit(self.filled())
        services.submit(session)
        self.assertEqual(RequestNotification.objects.count(), 1)
        call_command("send_request_notifications")
        call_command("send_request_notifications")
        self.assertEqual(len(mail.outbox), 1)
        self.assertEqual(mail.outbox[0].to, ["ops@example.invalid"])
        self.assertIn(f"/admin/sessions/{session.pk}", mail.outbox[0].body)
        self.assertNotIn(STEPS[3]["email"], mail.outbox[0].body)
        self.assertNotIn(STEPS[1]["income"], mail.outbox[0].body)
        self.assertIsNotNone(RequestNotification.objects.get().sent_at)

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
