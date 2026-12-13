from django.contrib import admin
from django.urls import include, path
from owners.views import owner_dashboard as owners_dashboard
from . import views

urlpatterns = [
    path('admin/', admin.site.urls),

    # Primary Homepage
    path('', views.home, name='home'),
    # Student URLs
    path('students/', include('students.urls')),

    # Owner Dashboard
    path(
        'owner/dashboard/',
        owners_dashboard,
        name='legacy_owner_dashboard',
    ),

    path('owners/', include('owners.urls')),

]