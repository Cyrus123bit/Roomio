from django.db import models


class Room(models.Model):

    ROOM_TYPES = [
        (2, '2 Sharing'),
        (3, '3 Sharing'),
        (5, '5 Sharing'),
    ]

    room_number = models.CharField(max_length=20, unique=True)

    floor = models.PositiveIntegerField()

    room_type = models.PositiveIntegerField(
        choices=ROOM_TYPES
    )

    monthly_rent = models.DecimalField(
        max_digits=10,
        decimal_places=2
    )

    total_capacity = models.PositiveIntegerField()

    occupied_beds = models.PositiveIntegerField(default=0)

    facilities = models.TextField(blank=True)

    is_available = models.BooleanField(default=True)

    created_at = models.DateTimeField(auto_now_add=True)

    @property
    def available_beds(self):
        return self.total_capacity - self.occupied_beds

    def __str__(self):
        return f"Room {self.room_number}"

class RoomChangeRequest(models.Model):

    REASONS = [
        ('medical', 'Medical or Health Reasons'),
        ('maintenance', 'Room Maintenance Issues'),
        ('cleanliness', 'Cleanliness or Hygiene Issues'),
        ('roommate', 'Roommate-related Issues'),
        ('safety', 'Personal Safety Concerns'),
        ('financial', 'Financial Reasons'),
        ('academic', 'Academic Reasons'),
        ('other', 'Other'),
    ]

    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('approved', 'Approved'),
        ('rejected', 'Rejected'),
    ]

    student = models.ForeignKey(
        'students.Student',
        on_delete=models.CASCADE,
        related_name='room_change_requests'
    )

    current_room = models.ForeignKey(
        Room,
        on_delete=models.PROTECT,
        related_name='outgoing_change_requests'
    )

    requested_room = models.ForeignKey(
        Room,
        on_delete=models.PROTECT,
        related_name='incoming_change_requests'
    )

    reason = models.CharField(
        max_length=30,
        choices=REASONS
    )

    explanation = models.TextField()

    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default='pending'
    )

    owner_response = models.TextField(blank=True)

    created_at = models.DateTimeField(auto_now_add=True)

    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.student.full_name} - {self.status}"