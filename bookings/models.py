from django.db import models
from django.db.models import Q
from students.models import Student
from rooms.models import Room


class Booking(models.Model):

    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('confirmed', 'Confirmed'),
        ('rejected', 'Rejected'),
        ('cancelled', 'Cancelled'),
        ('completed', 'Completed'),
    ]

    student = models.ForeignKey(
        Student,
        on_delete=models.CASCADE,
        related_name='bookings'
    )

    room = models.ForeignKey(
        Room,
        on_delete=models.PROTECT,
        related_name='bookings'
    )

    check_in_date = models.DateField()

    duration_months = models.PositiveIntegerField(default=1)

    # Store the rent agreed at the time of booking
    monthly_rent = models.DecimalField(
        max_digits=10,
        decimal_places=2
    )

    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default='pending'
    )

    owner_response = models.TextField(blank=True)

    created_at = models.DateTimeField(auto_now_add=True)

    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']

        constraints = [
            models.UniqueConstraint(
                fields=['student'],
                condition=Q(status__in=['pending', 'confirmed']),
                name='unique_active_booking_per_student'
            )
        ]

    def __str__(self):
        return f"{self.student.full_name} - Room {self.room.room_number}"