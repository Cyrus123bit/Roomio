from django.db.models.signals import pre_save, post_save
from django.dispatch import receiver
from django.urls import reverse

from .models import RoomChangeRequest
from notifications.models import Notification


@receiver(pre_save, sender=RoomChangeRequest)
def store_previous_room_change_status(sender, instance, **kwargs):

    if instance.pk:
        try:
            old_request = RoomChangeRequest.objects.get(pk=instance.pk)
            instance._previous_status = old_request.status

        except RoomChangeRequest.DoesNotExist:
            instance._previous_status = None

    else:
        instance._previous_status = None


@receiver(post_save, sender=RoomChangeRequest)
def create_room_change_notification(sender, instance, created, **kwargs):

    notification_link = reverse('change_room')

    if created:
        Notification.objects.create(
            student=instance.student,
            title='Room Change Request Submitted',
            message=(
                f'Your request to change from Room '
                f'{instance.current_room.room_number} to Room '
                f'{instance.requested_room.room_number} '
                'has been submitted successfully.'
            ),
            notification_type='room_change',
            link=notification_link
        )
        return

    previous_status = getattr(instance, '_previous_status', None)

    if previous_status == instance.status:
        return

    notification_messages = {
        'approved': (
            'Room Change Approved!',
            f'Your request to move to Room '
            f'{instance.requested_room.room_number} has been approved.'
        ),

        'rejected': (
            'Room Change Rejected',
            f'Your request to move to Room '
            f'{instance.requested_room.room_number} has been rejected.'
        ),
    }

    notification_data = notification_messages.get(instance.status)

    if notification_data:
        title, message = notification_data

        Notification.objects.create(
            student=instance.student,
            title=title,
            message=message,
            notification_type='room_change',
            link=notification_link
        )