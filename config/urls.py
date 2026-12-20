from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static

from . import views


urlpatterns = [

    # Django Admin
    path('admin/', admin.site.urls),

    # Homepage - Student and Owner Login Selection
    path('', views.home, name='home'),

    # Student Module
    path('students/', include('students.urls')),

    # Complaint Management Module
    path('complaints/', include('complaints.urls')),

    # Booking Management Module
    path('bookings/', include('bookings.urls')),

    # Gate Pass Management Module
    path('gatepasses/', include('gatepasses.urls')),

    # Owner Dashboard
    path('owner/dashboard/', views.owner_dashboard, name='owner_dashboard'),

    # Owner Module
    path('owners/', include('owners.urls')),
]


# Media files configuration
if settings.DEBUG:
    urlpatterns += static(
        settings.MEDIA_URL,
        document_root=settings.MEDIA_ROOT
    )