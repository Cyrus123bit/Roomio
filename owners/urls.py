
from django.urls import path
from . import views

urlpatterns = [
    path('login/', views.owner_login, name='owner_login'),
    path('register/', views.owner_register, name='owner_register'),
    path('dashboard/', views.owner_dashboard, name='owner_dashboard'),
    path('logout/', views.owner_logout, name='owner_logout'),
]
