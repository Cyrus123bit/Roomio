from django.contrib import admin
from django.urls import path, include, include
from . import views

urlpatterns = [
    path('admin/', admin.site.urls),

    # Primary Homepage
    path('', views.home, name='home'),
    path('students/', include('students.urls')),

    # Student URLs
    path('students/', include('students.urls')),

    # Owner Dashboard
    path('owner/dashboard/', views.owner_dashboard, name='owner_dashboard'),
]