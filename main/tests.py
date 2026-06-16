from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

User = get_user_model()


class LoginRedirectTests(TestCase):
    def setUp(self):
        self.password = 'TestPassword123'
        self.user = User.objects.create_user(
            username='testuser',
            email='testuser@example.com',
            password=self.password,
            first_name='Test',
            last_name='User',
        )

    def test_login_redirects_to_dashboard_using_username(self):
        response = self.client.post(reverse('login'), {
            'username': 'testuser',
            'password': self.password,
        })
        self.assertRedirects(response, reverse('dashboard'))

    def test_login_redirects_to_dashboard_using_email(self):
        response = self.client.post(reverse('login'), {
            'username': 'testuser@example.com',
            'password': self.password,
        })
        self.assertRedirects(response, reverse('dashboard'))
