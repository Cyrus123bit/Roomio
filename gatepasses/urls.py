from django.urls import path
from . import views

urlpatterns = [
    path('apply/', views.apply_gatepass, name='apply_gatepass'),
    path('my-gatepasses/', views.my_gatepasses, name='my_gatepasses'),
]