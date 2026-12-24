from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.utils.http import url_has_allowed_host_and_scheme

from students.models import Student
from .models import Notification


# ==============================
# STUDENT NOTIFICATIONS
# ==============================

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

    unread_count = notifications.filter(
        is_read=False
    ).count()

    return render(
        request,
        'notifications/student_notifications.html',
        {
            'student': student,
            'notifications': notifications,
            'unread_count': unread_count,
        }
    )


# ==============================
# OPEN NOTIFICATION
# ==============================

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

    # Mark notification as read
    if not notification.is_read:
        notification.is_read = True
        notification.save(update_fields=['is_read'])

    # Redirect to its relevant page if the link is safe
    if notification.link and url_has_allowed_host_and_scheme(
        notification.link,
        allowed_hosts={request.get_host()},
        require_https=request.is_secure()
    ):
        return redirect(notification.link)

    return redirect('student_notifications')


# ==============================
# MARK NOTIFICATION AS READ
# ==============================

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