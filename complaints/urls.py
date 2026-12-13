from django.urls import path
from . import views

urlpatterns = [

    path(
        'raise/',
        views.raise_complaint,
        name='raise_complaint'
    ),

    path(
        'my-complaints/',
        views.my_complaints,
        name='my_complaints'
    ),

    path(
        'details/<int:complaint_id>/',
        views.complaint_detail,
        name='complaint_detail'
    ),

]