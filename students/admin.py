from django.contrib import admin
from .models import Student


@admin.register(Student)
class StudentAdmin(admin.ModelAdmin):

    list_display = (
        'id',
        'full_name',
        'email',
        'phone',
        'college_name',
        'assigned_room',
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
    )

    readonly_fields = (
        'created_at',
    )