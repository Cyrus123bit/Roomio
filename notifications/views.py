
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import JsonResponse
from django.utils.http import url_has_allowed_host_and_scheme
from django.urls import reverse
from django.utils.timesince import timesince

from students.models import Student
from .models import Notification


@login_required
def student_notifications(request):
    try:
        student = Student.objects.get(user=request.user)
    except Student.DoesNotExist:
        messages.error(request, 'Student profile not found.')
        return redirect('student_login')

    notifications = Notification.objects.filter(
        student=student
    ).order_by('-created_at')

    unread_count = notifications.filter(is_read=False).count()

    return render(
        request,
        'notifications/student_notifications.html',
        {
            'student': student,
            'notifications': notifications,
            'unread_count': unread_count,
        }
    )


@login_required
def open_notification(request, notification_id):
    try:
        student = Student.objects.get(user=request.user)
    except Student.DoesNotExist:
        messages.error(request, 'Student profile not found.')
        return redirect('student_login')

    notification = get_object_or_404(
        Notification,
        id=notification_id,
        student=student
    )

    if not notification.is_read:
        notification.is_read = True
        notification.save(update_fields=['is_read'])

    if notification.link and url_has_allowed_host_and_scheme(
        notification.link,
        allowed_hosts={request.get_host()},
        require_https=request.is_secure()
    ):
        return redirect(notification.link)

    return redirect('student_notifications')


@login_required
def mark_notification_read(request, notification_id):
    if request.method == 'POST':
        try:
            student = Student.objects.get(user=request.user)
        except Student.DoesNotExist:
            messages.error(request, 'Student profile not found.')
            return redirect('student_login')

        notification = get_object_or_404(
            Notification,
            id=notification_id,
            student=student
        )

        notification.is_read = True
        notification.save(update_fields=['is_read'])

    return redirect('student_notifications')


@login_required
def live_notifications(request):
    try:
        student = Student.objects.get(user=request.user)
    except Student.DoesNotExist:
        return JsonResponse(
            {'error': 'Student profile not found.'},
            status=404
        )

    notifications = Notification.objects.filter(
        student=student
    ).order_by('-created_at')

    unread_count = notifications.filter(is_read=False).count()

    recent_notifications = notifications[:5]

    notification_data = []

    for notification in recent_notifications:
        notification_data.append({
            'id': notification.id,
            'title': notification.title,
            'message': notification.message,
            'type': notification.notification_type,
            'is_read': notification.is_read,
            'time_ago': timesince(notification.created_at) + ' ago',
            'url': reverse(
                'open_notification',
                args=[notification.id]
            ),
        })

    return JsonResponse({
        'unread_count': unread_count,
        'notifications': notification_data,
    })
