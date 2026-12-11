from django.urls import path
from . import views


urlpatterns = [

    # Student Registration
    path(
        'register/',
        views.register_student,
        name='register_student'
    ),

    # Registration Success
    path(
        'success/',
        views.register_success,
        name='register_success'
    ),

    # Student Login
    path(
        'login/',
        views.student_login,
        name='student_login'
    ),

    # Student Dashboard
    path(
        'dashboard/',
        views.student_dashboard,
        name='student_dashboard'
    ),

    # Student Profile
    path(
        'profile/',
        views.student_profile,
        name='student_profile'
    ),

    # My Room
    path(
        'my-room/',
        views.my_room,
        name='my_room'
    ),

    # Change Room
    path(
        'change-room/',
        views.change_room,
        name='change_room'
    ),

    # Student Logout
    path(
        'logout/',
        views.student_logout,
        name='student_logout'
    ),

]