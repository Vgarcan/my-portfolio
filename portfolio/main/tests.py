from unittest.mock import patch

import requests
from django.test import Client, RequestFactory, TestCase, override_settings
from django.urls import reverse

from _core.utils import turnstile_validation
from analytics.tests import CompatibleClient, CompatibleTestCase


@override_settings(ANALYTICS_ENABLED=False, TURNSTILE_SECRET='test-secret', TURNSTILE_SITEKEY='test-sitekey', EMAIL_HOST_USER='owner@example.com', STORAGES={'default': {'BACKEND': 'django.core.files.storage.FileSystemStorage'}, 'staticfiles': {'BACKEND': 'django.contrib.staticfiles.storage.StaticFilesStorage'}})
class WebsiteTests(CompatibleTestCase):
    data = {'name': 'Example Person', 'email': 'example@example.com', 'subject': 'A project', 'body': 'My message', 'cf-turnstile-response': 'test-token'}

    def test_home_has_positioning_and_keeps_cv_private(self):
        response = self.client.get(reverse('main:home'))
        self.assertContains(response, 'Intelligent Automation &amp; AI Consultant')
        self.assertContains(response, 'csrfmiddlewaretoken')
        self.assertContains(response, 'Request my CV')
        self.assertContains(response, 'cloud-champion.webp')
        self.assertContains(response, 'Consultant · Intelligent Automation')
        self.assertContains(response, 'resumePrivacyModal')
        self.assertNotContains(response, 'Dashboard')
        self.assertNotContains(response, 'drive.google.com')

    def test_csrf_is_required(self):
        response = CompatibleClient(enforce_csrf_checks=True).post('/', self.data)
        self.assertEqual(response.status_code, 403)

    @patch('main.views.send_mail')
    @patch('main.views.turnstile_validation', return_value=True)
    def test_invalid_input_does_not_send_or_verify(self, verify, send):
        response = self.client.post('/', {**self.data, 'email': 'invalid'})
        self.assertContains(response, 'Enter a valid email address')
        self.assertContains(response, 'My message')
        verify.assert_not_called()
        send.assert_not_called()

    @patch('main.views.send_mail')
    @patch('main.views.turnstile_validation', return_value=False)
    def test_rejected_challenge_does_not_send(self, verify, send):
        response = self.client.post('/', self.data)
        self.assertContains(response, 'spam-protection check could not be completed')
        self.assertContains(response, 'My message')
        send.assert_not_called()

    @patch('main.views.send_mail', return_value=1)
    @patch('main.views.turnstile_validation', return_value=True)
    def test_success_only_after_mail_accepted(self, verify, send):
        response = self.client.post('/', self.data)
        self.assertContains(response, 'your message has been sent')
        self.assertNotContains(response, 'My message')
        self.assertEqual(send.call_count, 1)
        self.assertEqual(send.call_args.kwargs['recipient_list'], ['owner@example.com'])

    @patch('main.views.send_mail', side_effect=RuntimeError('SMTP unavailable'))
    @patch('main.views.turnstile_validation', return_value=True)
    def test_mail_failure_preserves_input_and_reports_error(self, verify, send):
        with self.assertLogs('main.views', level='ERROR'):
            response = self.client.post('/', self.data)
        self.assertContains(response, 'Your message could not be sent')
        self.assertContains(response, 'My message')
        self.assertNotContains(response, 'your message has been sent')

    @patch('main.views.send_mail', return_value=0)
    @patch('main.views.turnstile_validation', return_value=True)
    def test_zero_mail_result_is_not_success(self, verify, send):
        with self.assertLogs('main.views', level='ERROR'):
            response = self.client.post('/', self.data)
        self.assertContains(response, 'Your message could not be sent')

    @override_settings(TURNSTILE_SECRET='')
    @patch('main.views.send_mail')
    def test_missing_configuration_fails_closed(self, send):
        with self.assertLogs('main.views', level='ERROR'):
            response = self.client.post('/', self.data)
        self.assertContains(response, 'temporarily unavailable')
        self.assertNotContains(response, 'missing Turnstile secret')
        send.assert_not_called()

    def test_private_dashboard_requires_authentication(self):
        response = self.client.get(reverse('analytics:dashboard'))
        self.assertEqual(response.status_code, 302)
        self.assertIn('/admin/login/', response.url)


class TurnstileTests(TestCase):
    def setUp(self):
        self.request = RequestFactory().post('/', {'cf-turnstile-response': 'test-token'})

    @patch('_core.utils.requests.post')
    def test_no_token_does_not_call_provider(self, post):
        self.assertFalse(turnstile_validation(RequestFactory().post('/'), 'secret', 'https://example.com'))
        post.assert_not_called()

    @patch('_core.utils.requests.post', side_effect=requests.Timeout)
    def test_timeout_fails_closed(self, post):
        with self.assertLogs('_core.utils', level='WARNING'):
            self.assertFalse(turnstile_validation(self.request, 'secret', 'https://example.com'))
        self.assertEqual(post.call_args.kwargs['timeout'], 5)

    @patch('_core.utils.requests.post')
    def test_malformed_response_fails_closed(self, post):
        for value in [[], None, {'success': 'true'}, {'success': False}]:
            post.return_value.json.return_value = value
            self.assertFalse(turnstile_validation(self.request, 'secret', 'https://example.com'))
        post.return_value.json.side_effect = ValueError('bad JSON')
        with self.assertLogs('_core.utils', level='WARNING'):
            self.assertFalse(turnstile_validation(self.request, 'secret', 'https://example.com'))

    @patch('_core.utils.requests.post')
    def test_valid_response_passes(self, post):
        post.return_value.json.return_value = {'success': True}
        self.assertTrue(turnstile_validation(self.request, 'secret', 'https://example.com'))
