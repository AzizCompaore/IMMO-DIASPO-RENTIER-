from django.contrib.auth.models import User
from django.test import TestCase, override_settings
from rest_framework.test import APIClient


@override_settings(CSRF_COOKIE_NAME='uriel_immo_csrf')
class ProductionCsrfTests(TestCase):
    def test_login_requires_token_and_custom_cookie_supports_logout(self):
        User.objects.create_user('test-admin', password='test-only-strong-pass-981', is_superuser=True)
        client = APIClient(enforce_csrf_checks=True)
        data = {'username': 'test-admin', 'password': 'test-only-strong-pass-981'}
        self.assertEqual(client.post('/api/v1/auth/login/', data, format='json').status_code, 403)
        csrf = client.get('/api/v1/auth/csrf/').data['csrfToken']
        self.assertIn('uriel_immo_csrf', client.cookies)
        self.assertEqual(client.post('/api/v1/auth/login/', data, format='json', HTTP_X_CSRFTOKEN=csrf).status_code, 200)
        self.assertEqual(client.get('/api/v1/auth/me/').status_code, 200)
        self.assertEqual(client.post('/api/v1/auth/logout/').status_code, 403)
        self.assertEqual(client.post('/api/v1/auth/logout/', HTTP_X_CSRFTOKEN=client.cookies['uriel_immo_csrf'].value).status_code, 204)
