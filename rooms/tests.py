from decimal import Decimal

from django.contrib.admin.sites import AdminSite
from django.contrib.auth.models import User
from django.test import RequestFactory, TestCase
from django.urls import reverse

from notifications.models import Notification
from rooms.admin import RoomChangeRequestAdmin, RoomChangeRequestAdminForm
from rooms.models import Room, RoomChangeRequest
from students.models import Student


class RoomChangeApprovalTests(TestCase):
    def setUp(self):
        self.factory = RequestFactory()
        self.admin_user = User.objects.create_superuser(
            username='admin',
            email='admin@example.com',
            password='AdminPassword123!',
        )
        self.student_user = User.objects.create_user(
            username='room_student',
            email='room_student@example.com',
            password='StrongPassword123!',
        )
        self.old_room = Room.objects.create(
            room_number='101',
            floor=1,
            room_type=2,
            monthly_rent=Decimal('5000.00'),
            total_capacity=2,
            occupied_beds=1,
            is_available=True,
        )
        self.new_room = Room.objects.create(
            room_number='202',
            floor=2,
            room_type=2,
            monthly_rent=Decimal('5500.00'),
            total_capacity=2,
            occupied_beds=0,
            is_available=True,
        )
        self.student = Student.objects.create(
            user=self.student_user,
            full_name='Room Student',
            phone='9876543210',
            email='room_student@example.com',
            address='123 Street',
            college_name='ABC College',
            assigned_room=self.old_room,
        )
        self.model_admin = RoomChangeRequestAdmin(RoomChangeRequest, AdminSite())

    def _approve_via_admin(self, change_request):
        req = self.factory.post('/admin/rooms/roomchangerequest/')
        req.user = self.admin_user
        form = RoomChangeRequestAdminForm(
            data={
                'student': change_request.student_id,
                'current_room': change_request.current_room_id,
                'requested_room': change_request.requested_room_id,
                'reason': change_request.reason,
                'explanation': change_request.explanation,
                'status': 'approved',
                'owner_response': 'Approved',
            },
            instance=change_request,
        )
        self.assertTrue(form.is_valid(), form.errors)
        obj = form.save(commit=False)
        self.model_admin.save_model(req, obj, form, change=True)
        return obj

    def test_pending_room_change_approval_updates_room_occupancy_and_my_room(self):
        change_request = RoomChangeRequest.objects.create(
            student=self.student,
            current_room=self.old_room,
            requested_room=self.new_room,
            reason='medical',
            explanation='Need second floor room.',
            status='pending',
        )

        # Approve via admin
        self._approve_via_admin(change_request)

        self.student.refresh_from_db()
        self.old_room.refresh_from_db()
        self.new_room.refresh_from_db()

        self.assertEqual(self.student.assigned_room, self.new_room)
        self.assertEqual(self.old_room.occupied_beds, 0)
        self.assertEqual(self.new_room.occupied_beds, 1)

        # My Room displays the new room
        self.client.force_login(self.student_user)
        resp = self.client.get(reverse('my_room'))
        self.assertEqual(resp.status_code, 200)
        self.assertContains(resp, '202')

        # Approval notification generated exactly once
        approval_notifs = Notification.objects.filter(
            student=self.student,
            notification_type='room_change',
            title='Room Change Approved!',
        )
        self.assertEqual(approval_notifs.count(), 1)

        # Repeated admin save does not change occupancy or create duplicate notification
        self._approve_via_admin(change_request)
        self.old_room.refresh_from_db()
        self.new_room.refresh_from_db()
        self.assertEqual(self.old_room.occupied_beds, 0)
        self.assertEqual(self.new_room.occupied_beds, 1)
        self.assertEqual(approval_notifs.count(), 1)

    def test_rejected_request_leaves_assignment_and_occupancy_unchanged(self):
        change_request = RoomChangeRequest.objects.create(
            student=self.student,
            current_room=self.old_room,
            requested_room=self.new_room,
            reason='other',
            explanation='Want to switch.',
            status='pending',
        )

        req = self.factory.post('/admin/rooms/roomchangerequest/')
        req.user = self.admin_user
        form = RoomChangeRequestAdminForm(
            data={
                'student': change_request.student_id,
                'current_room': change_request.current_room_id,
                'requested_room': change_request.requested_room_id,
                'reason': change_request.reason,
                'explanation': change_request.explanation,
                'status': 'rejected',
                'owner_response': 'Not possible right now.',
            },
            instance=change_request,
        )
        self.assertTrue(form.is_valid(), form.errors)
        obj = form.save(commit=False)
        self.model_admin.save_model(req, obj, form, change=True)

        self.student.refresh_from_db()
        self.old_room.refresh_from_db()
        self.new_room.refresh_from_db()

        self.assertEqual(self.student.assigned_room, self.old_room)
        self.assertEqual(self.old_room.occupied_beds, 1)
        self.assertEqual(self.new_room.occupied_beds, 0)

    def test_full_or_unavailable_room_cannot_be_approved(self):
        full_room = Room.objects.create(
            room_number='303',
            floor=3,
            room_type=2,
            monthly_rent=Decimal('6000.00'),
            total_capacity=2,
            occupied_beds=2,
            is_available=True,
        )
        req_full = RoomChangeRequest.objects.create(
            student=self.student,
            current_room=self.old_room,
            requested_room=full_room,
            reason='medical',
            explanation='Need 303',
            status='pending',
        )
        form_full = RoomChangeRequestAdminForm(
            data={
                'student': req_full.student_id,
                'current_room': req_full.current_room_id,
                'requested_room': req_full.requested_room_id,
                'reason': req_full.reason,
                'explanation': req_full.explanation,
                'status': 'approved',
                'owner_response': '',
            },
            instance=req_full,
        )
        self.assertFalse(form_full.is_valid())

        unavailable_room = Room.objects.create(
            room_number='404',
            floor=4,
            room_type=2,
            monthly_rent=Decimal('6000.00'),
            total_capacity=2,
            occupied_beds=0,
            is_available=False,
        )
        req_unavail = RoomChangeRequest.objects.create(
            student=self.student,
            current_room=self.old_room,
            requested_room=unavailable_room,
            reason='medical',
            explanation='Need 404',
            status='pending',
        )
        form_unavail = RoomChangeRequestAdminForm(
            data={
                'student': req_unavail.student_id,
                'current_room': req_unavail.current_room_id,
                'requested_room': req_unavail.requested_room_id,
                'reason': req_unavail.reason,
                'explanation': req_unavail.explanation,
                'status': 'approved',
                'owner_response': '',
            },
            instance=req_unavail,
        )
        self.assertFalse(form_unavail.is_valid())
