from django import forms
from django.contrib import admin
from django.core.exceptions import ValidationError
from django.db import transaction
from django.utils import timezone

from students.models import Student
from .models import Room, RoomChangeRequest


@admin.register(Room)
class RoomAdmin(admin.ModelAdmin):

    list_display = (
        'room_number',
        'floor',
        'room_type',
        'monthly_rent',
        'total_capacity',
        'occupied_beds',
        'is_available',
    )

    list_filter = (
        'room_type',
        'floor',
        'is_available',
    )

    search_fields = ('room_number',)


class RoomChangeRequestAdminForm(forms.ModelForm):
    class Meta:
        model = RoomChangeRequest
        fields = '__all__'

    def clean(self):
        cleaned_data = super().clean()
        new_status = cleaned_data.get('status')
        student = cleaned_data.get('student')
        current_room = cleaned_data.get('current_room')
        requested_room = cleaned_data.get('requested_room')

        old_status = self.instance.status if self.instance and self.instance.pk else None

        if old_status == 'pending' and new_status == 'approved':
            if not student or not current_room or not requested_room:
                raise ValidationError('Student, current room, and requested room are required.')

            if requested_room == current_room:
                raise ValidationError('Requested room cannot be the same as the current room.')

            if not student.assigned_room or student.assigned_room_id != current_room.id:
                raise ValidationError(
                    'Student no longer has the expected current room assigned.'
                )

            if not requested_room.is_available:
                raise ValidationError(
                    f'Room {requested_room.room_number} is currently unavailable.'
                )

            if requested_room.available_beds <= 0:
                raise ValidationError(
                    f'Room {requested_room.room_number} is full.'
                )

        return cleaned_data


@admin.register(RoomChangeRequest)
class RoomChangeRequestAdmin(admin.ModelAdmin):

    form = RoomChangeRequestAdminForm

    list_display = (
        'student',
        'current_room',
        'requested_room',
        'reason',
        'status',
        'created_at',
    )

    list_filter = ('status', 'reason')

    def save_model(self, request, obj, form, change):
        old_status = None
        if change and obj.pk:
            old_status = (
                RoomChangeRequest.objects.filter(pk=obj.pk)
                .values_list('status', flat=True)
                .first()
            )

        with transaction.atomic():
            if change and old_status == 'pending' and obj.status == 'approved':
                student = Student.objects.select_for_update().get(pk=obj.student_id)
                old_room = Room.objects.select_for_update().get(pk=obj.current_room_id)
                new_room = Room.objects.select_for_update().get(pk=obj.requested_room_id)

                if not student.assigned_room or student.assigned_room_id != old_room.id:
                    raise ValidationError(
                        'Student no longer has the expected current room assigned.'
                    )
                if new_room.id == old_room.id:
                    raise ValidationError(
                        'Requested room cannot be the same as the current room.'
                    )
                if not new_room.is_available or new_room.available_beds <= 0:
                    raise ValidationError(
                        f'Room {new_room.room_number} is no longer available.'
                    )

                student.assigned_room = new_room
                student.room_assigned_on = timezone.localdate()
                student.save(update_fields=['assigned_room', 'room_assigned_on'])

                old_room.occupied_beds = max(0, old_room.occupied_beds - 1)
                old_room.is_available = old_room.occupied_beds < old_room.total_capacity
                old_room.save(update_fields=['occupied_beds', 'is_available'])

                new_room.occupied_beds += 1
                new_room.is_available = new_room.occupied_beds < new_room.total_capacity
                new_room.save(update_fields=['occupied_beds', 'is_available'])

            super().save_model(request, obj, form, change)
