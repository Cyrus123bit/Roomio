from django.contrib import admin
from .models import Booking


@admin.register(Booking)
class BookingAdmin(admin.ModelAdmin):

    list_display = (
        'id',
        'student',
        'room',
        'check_in_date',
        'duration_months',
        'monthly_rent',
        'status',
        'created_at',
    )

    list_filter = ('status', 'created_at')

    search_fields = (
        'student__full_name',
        'room__room_number',
    )