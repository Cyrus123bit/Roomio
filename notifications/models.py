from django.db import models
from students.models import Student


class Notification(models.Model):

    NOTIFICATION_TYPES = [
        ('booking', 'Booking'),
        ('room_change', 'Room Change'),
        ('complaint', 'Complaint'),
        ('gatepass', 'Gate Pass'),
        ('payment', 'Payment'),
        ('announcement', 'Announcement'),
        ('general', 'General'),
    ]

    student = models.ForeignKey(
        Student,
        on_delete=models.CASCADE,
        related_name='notifications'
    )

    title = models.CharField(max_length=200)

    message = models.TextField()

    notification_type = models.CharField(
        max_length=20,
        choices=NOTIFICATION_TYPES,
        default='general'
    )

    link = models.CharField(
        max_length=255,
        blank=True
    )

    is_read = models.BooleanField(default=False)

    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.student.full_name} - {self.title}"