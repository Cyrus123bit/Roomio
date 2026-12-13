from django.contrib import admin
from django.urls import include, path
from . import views

urlpatterns = [
    path('admin/', admin.site.urls),

    # Primary Homepage
    path('', views.home, name='home'),
    # Student URLs
    path('students/', include('students.urls')),

    # Owner Dashboard
    path('owner/dashboard/', views.owner_dashboard, name='owner_dashboard'),

    path('owners/', include('owners.urls')),

]