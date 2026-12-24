from django.db.models.signals import pre_save, post_save
from django.dispatch import receiver
from django.urls import reverse

from .models import Complaint
from notifications.models import Notification


@receiver(pre_save, sender=Complaint)
def store_previous_complaint_data(sender, instance, **kwargs):

    if instance.pk:
        try:
            old_complaint = Complaint.objects.get(pk=instance.pk)

            instance._previous_status = old_complaint.status
            instance._previous_owner_response = old_complaint.owner_response

        except Complaint.DoesNotExist:
            instance._previous_status = None
            instance._previous_owner_response = ''

    else:
        instance._previous_status = None
        instance._previous_owner_response = ''


@receiver(post_save, sender=Complaint)
def create_complaint_notification(sender, instance, created, **kwargs):

    complaint_link = reverse(
        'complaint_detail',
        args=[instance.pk]
    )

    if created:
        Notification.objects.create(
            student=instance.student,
            title='Complaint Submitted',
            message=(
                f'Your complaint "{instance.title}" has been '
                'submitted successfully.'
            ),
            notification_type='complaint',
            link=complaint_link
        )
        return

    previous_status = getattr(instance, '_previous_status', None)

    previous_response = getattr(
        instance,
        '_previous_owner_response',
        ''
    )

    if previous_status != instance.status:

        status_messages = {
            'in_progress': (
                'Complaint In Progress',
                f'Your complaint "{instance.title}" is now being reviewed.'
            ),
            'resolved': (
                'Complaint Resolved',
                f'Your complaint "{instance.title}" has been resolved.'
            ),
            'rejected': (
                'Complaint Rejected',
                f'Your complaint "{instance.title}" has been rejected.'
            ),
        }

        notification_data = status_messages.get(instance.status)

        if notification_data:
            title, message = notification_data

            Notification.objects.create(
                student=instance.student,
                title=title,
                message=message,
                notification_type='complaint',
                link=complaint_link
            )

    elif (
        instance.owner_response
        and instance.owner_response != previous_response
    ):
        Notification.objects.create(
            student=instance.student,
            title='New Owner Response',
            message=(
                f'The owner has responded to your complaint '
                f'"{instance.title}".'
            ),
            notification_type='complaint',
            link=complaint_link
        )