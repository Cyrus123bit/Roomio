from django.contrib import admin
from .models import GatePass


@admin.register(GatePass)
class GatePassAdmin(admin.ModelAdmin):

    list_display = (
        'student',
        'destination',
        'departure_datetime',
        'expected_return_datetime',
        'status',
        'created_at',
    )

    list_filter = ('status', 'created_at')

    search_fields = (
        'student__full_name',
        'destination',
    )

    readonly_fields = (
        'created_at',
        'updated_at',
    )