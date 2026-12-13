from django.contrib import admin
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


@admin.register(RoomChangeRequest)
class RoomChangeRequestAdmin(admin.ModelAdmin):

    list_display = (
        'student',
        'current_room',
        'requested_room',
        'reason',
        'status',
        'created_at',
    )

    list_filter = ('status', 'reason')