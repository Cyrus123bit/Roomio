
from django.urls import path
from . import views

urlpatterns = [
    path('', views.student_notifications, name='student_notifications'),

    path(
        'live/',
        views.live_notifications,
        name='live_notifications'
    ),

    path(
        'open/<int:notification_id>/',
        views.open_notification,
        name='open_notification'
    ),

    path(
        'read/<int:notification_id>/',
        views.mark_notification_read,
        name='mark_notification_read'
    ),
]
