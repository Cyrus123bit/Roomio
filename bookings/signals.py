from django.db.models.signals import pre_save, post_save
from django.dispatch import receiver
from django.urls import reverse

from bookings.models import Booking
from notifications.models import Notification


@receiver(pre_save, sender=Booking)
def store_previous_booking_status(sender, instance, **kwargs):

    if instance.pk:
        try:
            old_booking = Booking.objects.get(pk=instance.pk)
            instance._previous_status = old_booking.status
        except Booking.DoesNotExist:
            instance._previous_status = None
    else:
        instance._previous_status = None


@receiver(post_save, sender=Booking)
def create_booking_notification(sender, instance, created, **kwargs):

    booking_link = reverse('my_bookings')

    # New booking submitted
    if created:

        Notification.objects.create(
            student=instance.student,
            title='Booking Request Submitted',
            message=(
                f'Your booking request for Room '
                f'{instance.room.room_number} has been submitted '
                f'successfully. Please wait for approval.'
            ),
            notification_type='booking',
            link=booking_link
        )

        return

    previous_status = getattr(
        instance,
        '_previous_status',
        None
    )

    # No status change
    if previous_status == instance.status:
        return

    notification_messages = {

        'confirmed': (
            'Booking Confirmed!',
            f'Your booking for Room {instance.room.room_number} '
            f'has been confirmed.'
        ),

        'rejected': (
            'Booking Rejected',
            f'Your booking request for Room {instance.room.room_number} '
            f'has been rejected. Please check your booking details.'
        ),

        'cancelled': (
            'Booking Cancelled',
            f'Your booking for Room {instance.room.room_number} '
            f'has been cancelled.'
        ),

        'completed': (
            'Booking Completed',
            f'Your booking for Room {instance.room.room_number} '
            f'has been marked as completed.'
        ),

    }

    notification_data = notification_messages.get(instance.status)

    if notification_data:

        title, message = notification_data

        Notification.objects.create(
            student=instance.student,
            title=title,
            message=message,
            notification_type='booking',
            link=booking_link
        )