from django.urls import path
from . import views

urlpatterns = [
    path(
        '',
        views.student_payments,
        name='student_payments'
    ),
]