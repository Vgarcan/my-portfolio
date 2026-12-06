from unittest.mock import patch

import requests
from django.test import Client, RequestFactory, TestCase, override_settings
from django.urls import reverse

from _core.utils import turnstile_validation
from analytics.tests import CompatibleClient, CompatibleTestCase


@override_settings(ANALYTICS_ENABLED=False, TURNSTILE_SECRET='test-secret', TURNSTILE_SITEKEY='test-sitekey', EMAIL_HOST_USER='owner@example.com', STORAGES={'default': {'BACKEND': 'django.core.files.storage.FileSystemStorage'}, 'staticfiles': {'BACKEND': 'django.contrib.staticfiles.storage.StaticFilesStorage'}})
class WebsiteTests(CompatibleTestCase):
    data = {'name': 'Example Person', 'email': 'example@example.com', 'subject': 'A project', 'body': 'My message', 'cf-turnstile-response': 'test-token'}

    def test_home_has_required_structure(self):
        response = self.client.get(reverse('main:home'))
        self.assertContains(response, '<title>Victor García | Business Analyst &amp; Developer</title>', html=False)
        self.assertContains(response, '<h1 id="hero-title" class="hero-title">Hi, I’m', html=False)
        self.assertContains(response, 'Business Analyst. Developer. <em>Naturally curious.</em>', html=False)
        for section in ('work', 'projects', 'journey', 'credentials', 'contact'):
            self.assertContains(response, f'<a href="#{section}">', html=False)
            self.assertContains(response, f'id="{section}"', html=False)
        self.assertContains(response, 'TQA · since February 2025')
        self.assertContains(response, 'href="https://dev-bakery.com/"', html=False)
        self.assertContains(response, 'href="https://github.com/Vgarcan/ai_hub-academy_app"', html=False)
        self.assertContains(response, 'AI Hub Core')
        self.assertContains(response, 'In active development', count=2)

    def test_brief_content_rules(self):
        import re
        body = self.client.get(reverse('main:home')).content.decode()
        visible = re.sub(r'<(script|style)[^>]*>.*?</\1>|<[^>]+>', ' ', body, flags=re.S).lower()
        banned = (
            'delivering excellence', 'transforming businesses', 'cutting-edge', 'revolutionising',
            'unlocking innovation', 'world-class', 'technical excellence', 'extraordinary products',
        )
        for phrase in banned:
            self.assertFalse(phrase in visible, f'{phrase!r} is on the page')
        # No skill percentages in the visible copy; the "87% at Python" joke is the only one allowed.
        self.assertEqual(re.findall(r'\d+\s?%', visible), ['87%'])

    def test_contact_cv_and_privacy_controls_are_present(self):
        response = self.client.get(reverse('main:home'))
        self.assertContains(response, 'csrfmiddlewaretoken')
        self.assertContains(response, 'class="cf-turnstile" data-sitekey="test-sitekey"', html=False)
        self.assertContains(response, 'contact me on LinkedIn')  # no-JavaScript fallback
        self.assertContains(response, 'id="privacy"', html=False)
        self.assertContains(response, 'Monitoring records are only accessible to authorised staff.')
        self.assertContains(response, 'resumePrivacyModal')
        self.assertContains(response, 'data-open-cv', count=3, html=False)  # header, hero, contact
        self.assertNotContains(response, 'Dashboard')

    def test_cv_and_personal_contact_details_are_not_published(self):
        import json
        import re
        body = self.client.get(reverse('main:home')).content.decode()
        for leak in ('.pdf', 'drive.google.com', 'mailto:', 'tel:', 'owner@example.com'):
            self.assertFalse(leak in body, f'{leak!r} found in the page')
        person = json.loads(re.search(r'<script type="application/ld\+json">(.*?)</script>', body, re.S).group(1))
        self.assertEqual(person['jobTitle'], 'Business Analyst')
        self.assertFalse({'email', 'telephone', 'birthDate'} & person.keys())

    def test_retired_copy_and_unverified_links_are_gone(self):
        body = self.client.get(reverse('main:home')).content.decode()
        retired = (
            'I understand business', 'Built to learn', 'Business fluency', 'Hire this guy', 'Recommended',
            'Lean Six Sigma', 'Dev Bakery Themes', 'Consulting workflow tools',
            # unavailable or private destinations (checked 6 December 2026)
            'aihub.dev-bakery.com', 'aihub-ui', 'herokuapp.com',
        )
        for text in retired:
            self.assertFalse(text in body, f'{text!r} is still on the page')

    def test_staff_see_dashboard_link(self):
        from django.contrib.auth import get_user_model
        staff = get_user_model().objects.create_user('staff', password='unused-test-password', is_staff=True)
        self.client.force_login(staff)
        self.assertContains(self.client.get(reverse('main:home')), 'Dashboard')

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
