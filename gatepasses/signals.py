from django.db.models.signals import pre_save, post_save
from django.dispatch import receiver
from django.urls import reverse

from .models import GatePass
from notifications.models import Notification


@receiver(pre_save, sender=GatePass)
def store_previous_gatepass_status(sender, instance, **kwargs):

    if instance.pk:
        try:
            old_gatepass = GatePass.objects.get(pk=instance.pk)
            instance._previous_status = old_gatepass.status
        except GatePass.DoesNotExist:
            instance._previous_status = None
    else:
        instance._previous_status = None


@receiver(post_save, sender=GatePass)
def create_gatepass_notification(sender, instance, created, **kwargs):

    notification_link = reverse('my_gatepasses')

    if created:
        Notification.objects.create(
            student=instance.student,
            title='Gate Pass Request Submitted',
            message=(
                f'Your gate pass request for {instance.destination} '
                'has been submitted successfully. Please wait for approval.'
            ),
            notification_type='gatepass',
            link=notification_link
        )
        return

    previous_status = getattr(instance, '_previous_status', None)

    if previous_status == instance.status:
        return

    notification_messages = {
        'approved': (
            'Gate Pass Approved!',
            f'Your gate pass request for {instance.destination} has been approved.'
        ),
        'rejected': (
            'Gate Pass Rejected',
            f'Your gate pass request for {instance.destination} has been rejected.'
        ),
        'completed': (
            'Gate Pass Completed',
            'Your gate pass has been marked as completed.'
        ),
    }

    notification_data = notification_messages.get(instance.status)

    if notification_data:
        title, message = notification_data

        Notification.objects.create(
            student=instance.student,
            title=title,
            message=message,
            notification_type='gatepass',
            link=notification_link
        )