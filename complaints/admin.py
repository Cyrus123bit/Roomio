from django.contrib import admin
from .models import Complaint, ComplaintImage


class ComplaintImageInline(admin.TabularInline):

    model = ComplaintImage
    extra = 0


@admin.register(Complaint)
class ComplaintAdmin(admin.ModelAdmin):

    list_display = (
        'id',
        'student',
        'title',
        'category',
        'status',
        'created_at',
    )

    list_filter = (
        'category',
        'status',
        'created_at',
    )

    search_fields = (
        'student__full_name',
        'title',
        'description',
    )

    readonly_fields = (
        'created_at',
        'updated_at',
    )

    inlines = [ComplaintImageInline]


@admin.register(ComplaintImage)
class ComplaintImageAdmin(admin.ModelAdmin):

    list_display = (
        'complaint',
        'uploaded_at',
    )