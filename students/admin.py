from django.contrib import admin
from django.utils import timezone

from .models import Student
from payments.services import generate_initial_invoice


@admin.register(Student)
class StudentAdmin(admin.ModelAdmin):

    list_display = (
        'id',
        'full_name',
        'email',
        'phone',
        'college_name',
        'assigned_room',
        'room_assigned_on',
        'created_at',
    )

    search_fields = (
        'full_name',
        'email',
        'phone',
        'college_name',
    )

    list_filter = (
        'assigned_room',
        'created_at',
        'room_assigned_on',
    )

    readonly_fields = (
        'created_at',
    )

    def save_model(self, request, obj, form, change):

        room_assignment_changed = (
            not change or 'assigned_room' in form.changed_data
        )

        if room_assignment_changed:

            if obj.assigned_room:
                obj.room_assigned_on = timezone.localdate()
            else:
                obj.room_assigned_on = None

        super().save_model(request, obj, form, change)

        # Generate the first invoice after room assignment
        if room_assignment_changed and obj.assigned_room:
            generate_initial_invoice(obj)