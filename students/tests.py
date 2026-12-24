from datetime import timedelta
from decimal import Decimal

from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from bookings.models import Booking
from complaints.models import Complaint
from gatepasses.models import GatePass
from notifications.models import Notification
from payments.models import Payment, PaymentInvoice
from rooms.models import Room, RoomChangeRequest
from students.models import Student


class StudentModuleAuditTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username='student1',
            email='student1@example.com',
            password='StrongPassword123!',
        )
        self.student = Student.objects.create(
            user=self.user,
            full_name='Student One',
            phone='9876543210',
            email='student1@example.com',
            address='123 College Road',
            college_name='ABC University',
        )

        self.other_user = User.objects.create_user(
            username='student2',
            email='student2@example.com',
            password='StrongPassword123!',
        )
        self.other_student = Student.objects.create(
            user=self.other_user,
            full_name='Student Two',
            phone='9876543211',
            email='student2@example.com',
            address='456 College Road',
            college_name='XYZ University',
        )

        self.room1 = Room.objects.create(
            room_number='101',
            room_type=2,
            floor=1,
            total_capacity=2,
            monthly_rent=Decimal('5000.00'),
            is_available=True,
        )
        self.room2 = Room.objects.create(
            room_number='102',
            room_type=3,
            floor=1,
            total_capacity=3,
            monthly_rent=Decimal('7000.00'),
            is_available=True,
        )

    def test_auth_and_role_separation(self):
        # Unauthenticated access redirects to login
        resp = self.client.get(reverse('student_dashboard'))
        self.assertEqual(resp.status_code, 302)

        # Non-student user cannot log in as student
        non_student = User.objects.create_user(
            username='owner_only',
            email='owner@example.com',
            password='StrongPassword123!',
        )
        resp = self.client.post(
            reverse('student_login'),
            {'username': 'owner_only', 'password': 'StrongPassword123!'},
        )
        self.assertEqual(resp.status_code, 200)
        self.assertContains(resp, 'not registered as a student')

        # Valid student login redirects to dashboard and sets popup once
        resp = self.client.post(
            reverse('student_login'),
            {'username': 'student1', 'password': 'StrongPassword123!'},
        )
        self.assertEqual(resp.status_code, 302)
        self.assertEqual(resp.url, reverse('student_dashboard'))

        resp = self.client.get(reverse('student_dashboard'))
        self.assertEqual(resp.status_code, 200)
        self.assertTrue(resp.context['show_booking_popup'])

        # Second load does not repeat popup
        resp = self.client.get(reverse('student_dashboard'))
        self.assertFalse(resp.context['show_booking_popup'])

    def test_profile_update_syncs_user_email(self):
        self.client.force_login(self.user)
        resp = self.client.post(
            reverse('student_profile'),
            {
                'full_name': 'Student One Updated',
                'phone': '9998887776',
                'email': 'updated1@example.com',
                'address': 'New Address',
                'college_name': 'New College',
            },
        )
        self.assertRedirects(resp, reverse('student_profile'))
        self.student.refresh_from_db()
        self.user.refresh_from_db()
        self.assertEqual(self.student.full_name, 'Student One Updated')
        self.assertEqual(self.user.email, 'updated1@example.com')

    def test_booking_creation_and_signal_notification(self):
        self.client.force_login(self.user)
        today = timezone.localdate()

        resp = self.client.post(
            reverse('create_booking'),
            {
                'room': self.room1.id,
                'check_in_date': (today + timedelta(days=2)).isoformat(),
                'duration_months': 6,
                'notes': 'Need quiet room',
            },
        )
        self.assertRedirects(resp, reverse('my_bookings'))
        self.assertEqual(Booking.objects.filter(student=self.student).count(), 1)
        self.assertTrue(
            Notification.objects.filter(
                student=self.student,
                notification_type='booking',
            ).exists()
        )

    def test_room_change_request_and_signal_notification(self):
        self.student.assigned_room = self.room1
        self.student.save(update_fields=['assigned_room'])
        self.client.force_login(self.user)

        resp = self.client.post(
            reverse('change_room'),
            {
                'requested_room': self.room2.id,
                'reason': 'medical',
                'explanation': 'Need single room for health reasons.',
            },
        )
        self.assertRedirects(resp, reverse('change_room'))
        self.assertEqual(RoomChangeRequest.objects.filter(student=self.student).count(), 1)
        self.assertTrue(
            Notification.objects.filter(
                student=self.student,
                notification_type='room_change',
            ).exists()
        )

    def test_payments_calculation_and_privacy(self):
        self.client.force_login(self.user)
        today = timezone.localdate()
        invoice = PaymentInvoice.objects.create(
            student=self.student,
            room=self.room1,
            billing_period_start=today.replace(day=1),
            billing_period_end=(today.replace(day=1) + timedelta(days=30)),
            rent_amount=Decimal('5000.00'),
            due_date=today + timedelta(days=5),
        )
        Payment.objects.create(
            invoice=invoice,
            amount=Decimal('2000.00'),
            payment_method='upi',
            transaction_id='TXN12345',
            status='successful',
            payment_date=timezone.now(),
        )

        # Other student's invoice must not be included
        other_invoice = PaymentInvoice.objects.create(
            student=self.other_student,
            room=self.room2,
            billing_period_start=today.replace(day=1),
            billing_period_end=(today.replace(day=1) + timedelta(days=30)),
            rent_amount=Decimal('7000.00'),
            due_date=today + timedelta(days=5),
        )

        resp = self.client.get(reverse('student_payments'))
        self.assertEqual(resp.status_code, 200)
        self.assertEqual(resp.context['total_rent'], Decimal('5000.00'))
        self.assertEqual(resp.context['total_paid'], Decimal('2000.00'))
        self.assertEqual(resp.context['total_remaining'], Decimal('3000.00'))
        self.assertNotIn(other_invoice, resp.context['invoices'])

    def test_complaints_and_gatepasses_and_idor_protection(self):
        self.client.force_login(self.user)

        # Create complaint
        resp = self.client.post(
            reverse('raise_complaint'),
            {
                'category': 'water',
                'title': 'No hot water',
                'description': 'Hot water is not working in bathroom.',
            },
        )
        self.assertRedirects(resp, reverse('my_complaints'))
        complaint = Complaint.objects.get(student=self.student)
        self.assertTrue(
            Notification.objects.filter(
                student=self.student,
                notification_type='complaint',
            ).exists()
        )

        # Other student cannot view this complaint
        self.client.force_login(self.other_user)
        resp = self.client.get(reverse('complaint_detail', args=[complaint.id]))
        self.assertEqual(resp.status_code, 404)

        # Gate pass creation & signal
        self.client.force_login(self.user)
        now = timezone.now()
        resp = self.client.post(
            reverse('apply_gatepass'),
            {
                'destination': 'Home',
                'purpose': 'Family function',
                'departure_datetime': (now + timedelta(hours=2)).strftime('%Y-%m-%dT%H:%M'),
                'expected_return_datetime': (now + timedelta(days=2)).strftime('%Y-%m-%dT%H:%M'),
            },
        )
        self.assertRedirects(resp, reverse('my_gatepasses'))
        self.assertEqual(GatePass.objects.filter(student=self.student).count(), 1)
        self.assertTrue(
            Notification.objects.filter(
                student=self.student,
                notification_type='gatepass',
            ).exists()
        )

    def test_notifications_live_and_privacy(self):
        notif = Notification.objects.create(
            student=self.student,
            title='Test Notice',
            message='Hello student',
            notification_type='general',
            link='/students/dashboard/',
        )

        # Other student cannot open or mark read
        self.client.force_login(self.other_user)
        resp = self.client.get(reverse('open_notification', args=[notif.id]))
        self.assertEqual(resp.status_code, 404)
        resp = self.client.post(reverse('mark_notification_read', args=[notif.id]))
        self.assertEqual(resp.status_code, 404)

        # Owner student can poll live notifications and open it
        self.client.force_login(self.user)
        resp = self.client.get(reverse('live_notifications'))
        self.assertEqual(resp.status_code, 200)
        data = resp.json()
        self.assertEqual(data['unread_count'], 1)
        self.assertEqual(len(data['notifications']), 1)

        resp = self.client.get(reverse('open_notification', args=[notif.id]))
        self.assertRedirects(resp, '/students/dashboard/')
        notif.refresh_from_db()
        self.assertTrue(notif.is_read)
