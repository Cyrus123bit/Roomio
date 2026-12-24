from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static

from . import views


urlpatterns = [

    # Django Admin
    path('admin/', admin.site.urls),

    # Homepage
    path('', views.home, name='home'),

    # Student Module
    path('students/', include('students.urls')),

    # Complaint Management
    path('complaints/', include('complaints.urls')),

    # Booking Management
    path('bookings/', include('bookings.urls')),

    # Gate Pass Management
    path('gatepasses/', include('gatepasses.urls')),

    # Payment Management
    path('payments/', include('payments.urls')),

    # Owner Dashboard
    path('owner/dashboard/', views.owner_dashboard, name='legacy_owner_dashboard'),

    # Owner Module
    path('owners/', include('owners.urls')),

    path('notifications/', include('notifications.urls')),
]


# Media files configuration
if settings.DEBUG:
    urlpatterns += static(
        settings.MEDIA_URL,
        document_root=settings.MEDIA_ROOT
    )