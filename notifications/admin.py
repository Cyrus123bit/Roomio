from django.contrib import admin
from .models import Notification


@admin.register(Notification)
class NotificationAdmin(admin.ModelAdmin):

    list_display = (
        'student',
        'title',
        'notification_type',
        'is_read',
        'created_at',
    )

    list_filter = (
        'notification_type',
        'is_read',
        'created_at',
    )

    search_fields = (
        'student__full_name',
        'student__email',
        'title',
        'message',
    )

    readonly_fields = (
        'created_at',
    )

    list_editable = (
        'is_read',
    )