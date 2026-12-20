from rooms.models import RoomChangeRequest
from bookings.models import Booking

from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib import messages

from .forms import (
    RoomChangeRequestForm,
    StudentRegistrationForm,
    StudentProfileForm
)

from .models import Student


# ==============================
# STUDENT REGISTRATION
# ==============================

def register_student(request):

    if request.method == 'POST':

        form = StudentRegistrationForm(request.POST)

        if form.is_valid():

            user = form.save()

            Student.objects.create(
                user=user,
                full_name=form.cleaned_data['full_name'],
                phone=form.cleaned_data['phone'],
                email=form.cleaned_data['email'],
                address=form.cleaned_data['address'],
                college_name=form.cleaned_data['college_name']
            )

            return redirect('register_success')

    else:
        form = StudentRegistrationForm()

    return render(
        request,
        'students/register.html',
        {'form': form}
    )


# ==============================
# REGISTRATION SUCCESS
# ==============================

def register_success(request):

    return render(
        request,
        'students/success.html'
    )


# ==============================
# STUDENT LOGIN
# ==============================

def student_login(request):

    if request.method == 'POST':

        username = request.POST.get('username')
        password = request.POST.get('password')

        user = authenticate(
            request,
            username=username,
            password=password
        )

        if user is not None:

            if Student.objects.filter(user=user).exists():

                login(request, user)

                # Show booking popup once after login
                request.session['show_booking_popup'] = True

                return redirect('student_dashboard')

            messages.error(
                request,
                'This account is not registered as a student.'
            )

        else:

            messages.error(
                request,
                'Invalid username or password.'
            )

    return render(
        request,
        'students/login.html'
    )


# ==============================
# STUDENT DASHBOARD
# ==============================

@login_required
def student_dashboard(request):

    try:

        student = Student.objects.select_related(
            'assigned_room'
        ).get(user=request.user)

    except Student.DoesNotExist:

        logout(request)

        return redirect('student_login')

    # Get student's active booking
    active_booking = Booking.objects.filter(
        student=student,
        status__in=['pending', 'confirmed']
    ).order_by('-created_at').first()

    show_booking_popup = False
    booking_popup_type = None

    # Check whether popup should appear
    if request.session.get('show_booking_popup', False):

        # Only show popup if student has no assigned room
        if not student.assigned_room:

            if active_booking:
                booking_popup_type = active_booking.status
            else:
                booking_popup_type = 'no_booking'

            show_booking_popup = True

        # Remove the session flag so popup doesn't appear again
        request.session['show_booking_popup'] = False

    return render(
        request,
        'students/dashboard.html',
        {
            'student': student,
            'active_booking': active_booking,
            'show_booking_popup': show_booking_popup,
            'booking_popup_type': booking_popup_type,
        }
    )


# ==============================
# STUDENT PROFILE
# ==============================

@login_required
def student_profile(request):

    try:

        student = Student.objects.get(
            user=request.user
        )

    except Student.DoesNotExist:

        logout(request)

        return redirect('student_login')

    if request.method == 'POST':

        form = StudentProfileForm(
            request.POST,
            instance=student
        )

        if form.is_valid():

            updated_student = form.save()

            # Synchronize email with Django User
            request.user.email = updated_student.email

            request.user.save(
                update_fields=['email']
            )

            messages.success(
                request,
                'Your profile has been updated successfully.'
            )

            return redirect('student_profile')

    else:

        form = StudentProfileForm(
            instance=student
        )

    return render(
        request,
        'students/profile.html',
        {
            'student': student,
            'form': form
        }
    )


# ==============================
# STUDENT LOGOUT
# ==============================

@login_required
def student_logout(request):

    if request.method == 'POST':

        logout(request)

        return redirect('student_login')

    return redirect('student_dashboard')


# ==============================
# STUDENT MY ROOM
# ==============================

@login_required
def my_room(request):

    try:

        student = Student.objects.select_related(
            'assigned_room'
        ).get(user=request.user)

    except Student.DoesNotExist:

        logout(request)

        return redirect('student_login')

    return render(
        request,
        'students/my_room.html',
        {
            'student': student
        }
    )


# ==============================
# STUDENT CHANGE ROOM
# ==============================

@login_required
def change_room(request):

    try:

        student = Student.objects.select_related(
            'assigned_room'
        ).get(user=request.user)

    except Student.DoesNotExist:

        logout(request)

        return redirect('student_login')

    # A student must already have an assigned room
    if not student.assigned_room:

        messages.warning(
            request,
            'You do not have an assigned room yet. Please contact the hostel management.'
        )

        return redirect('my_room')

    # Check for an existing pending request
    pending_request = RoomChangeRequest.objects.filter(
        student=student,
        status='pending'
    ).first()

    if request.method == 'POST':

        if pending_request:

            messages.warning(
                request,
                'You already have a pending room change request.'
            )

            return redirect('change_room')

        form = RoomChangeRequestForm(
            request.POST,
            student=student
        )

        if form.is_valid():

            requested_room = form.cleaned_data['requested_room']

            # Recheck availability before saving
            if (
                not requested_room.is_available
                or requested_room.available_beds <= 0
            ):

                messages.error(
                    request,
                    'The selected room is no longer available.'
                )

            else:

                room_request = form.save(commit=False)

                room_request.student = student
                room_request.current_room = student.assigned_room
                room_request.status = 'pending'

                room_request.save()

                messages.success(
                    request,
                    'Your room change request has been submitted successfully.'
                )

                return redirect('change_room')

    else:

        form = RoomChangeRequestForm(
            student=student
        )

    latest_request = RoomChangeRequest.objects.filter(
        student=student
    ).order_by('-created_at').first()

    return render(
        request,
        'students/change_room.html',
        {
            'student': student,
            'form': form,
            'pending_request': pending_request,
            'latest_request': latest_request
        }
    )