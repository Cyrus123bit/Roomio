from django.test import TestCase
from django.urls import reverse
from django.contrib.auth import get_user_model

from .models import Owner


class OwnerLoginNavigationTests(TestCase):
    def test_homepage_owner_links_open_owner_login(self):
        response = self.client.get(reverse('home'))

        self.assertEqual(response.status_code, 200)
        self.assertContains(
            response,
            f'href="{reverse("owner_login")}"',
            count=1,
        )
        self.assertContains(
            response,
            f'href="{reverse("owner_register")}"',
            count=1,
        )

    def test_owner_login_page_loads(self):
        response = self.client.get(reverse('owner_login'))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Owner Login')

    def test_owner_can_log_in_and_open_dashboard(self):
        user = get_user_model().objects.create_user(
            username='property-owner',
            password='test-password',
            is_staff=True,
        )

        response = self.client.post(
            reverse('owner_login'),
            {'username': user.username, 'password': 'test-password'},
        )

        self.assertRedirects(response, reverse('owner_dashboard'))
        self.assertEqual(
            self.client.get(reverse('owner_dashboard')).status_code,
            200,
        )

    def test_owner_dashboard_profile_option_shows_saved_property_details(self):
        user = get_user_model().objects.create_user(username='owner-profile')
        Owner.objects.create(
            user=user,
            full_name='Asha Owner',
            email='asha@example.com',
            phone='9876543210',
            hostel_name='Roomio House',
            hostel_address='12 Main Street',
        )
        self.client.force_login(user)

        response = self.client.get(reverse('owner_dashboard'))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'href="#profile"')
        self.assertContains(response, 'Asha Owner')
        self.assertContains(response, 'Roomio House')
        self.assertContains(response, '12 Main Street')

    def test_legacy_dashboard_url_uses_owner_profile_context(self):
        user = get_user_model().objects.create_user(username='legacy-owner')
        Owner.objects.create(
            user=user,
            full_name='Legacy Owner',
            email='legacy@example.com',
            phone='9876543210',
            hostel_name='Legacy House',
            hostel_address='34 Main Street',
        )
        self.client.force_login(user)

        response = self.client.get(reverse('legacy_owner_dashboard'))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Owner Profile')
        self.assertContains(response, 'Legacy House')


class OwnerRegistrationTests(TestCase):
    def test_owner_registration_page_loads(self):
        response = self.client.get(reverse('owner_register'))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Create your account')

    def test_registration_creates_owner_account_that_can_log_in(self):
        registration_data = {
            'username': 'room-owner',
            'full_name': 'Room Owner',
            'email': 'owner@example.com',
            'phone': '9876543210',
            'hostel_name': 'Roomio House',
            'hostel_address': '12 Main Street',
            'password1': 'SafeOwnerPass!938',
            'password2': 'SafeOwnerPass!938',
        }

        response = self.client.post(reverse('owner_register'), registration_data)

        self.assertRedirects(response, reverse('owner_login'))
        owner = Owner.objects.get(email='owner@example.com')
        self.assertEqual(owner.user.username, 'room-owner')
        self.assertFalse(owner.user.is_staff)

        response = self.client.post(
            reverse('owner_login'),
            {
                'username': 'room-owner',
                'password': 'SafeOwnerPass!938',
            },
        )

        self.assertRedirects(response, reverse('owner_dashboard'))
        self.assertEqual(
            self.client.get(reverse('owner_dashboard')).status_code,
            200,
        )
