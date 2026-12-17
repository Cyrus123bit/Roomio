from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db import transaction

from students.models import Student
from rooms.models import Room
from .models import Booking
from .forms import BookingForm


# ==================================
# AVAILABLE ROOMS
# ==================================

@login_required
def available_rooms(request):

    rooms = Room.objects.filter(
        is_available=True
    )

    rooms = [
        room for room in rooms
        if room.available_beds > 0
    ]

    return render(
        request,
        'bookings/available_rooms.html',
        {'rooms': rooms}
    )


# ==================================
# CREATE BOOKING REQUEST
# ==================================

@login_required
def create_booking(request):

    try:
        student = Student.objects.get(user=request.user)

    except Student.DoesNotExist:
        messages.error(request, 'Student profile not found.')
        return redirect('student_login')

    if student.assigned_room:
        messages.warning(
            request,
            'You already have an assigned room.'
        )
        return redirect('my_room')

    if Booking.objects.filter(
        student=student,
        status__in=['pending', 'confirmed']
    ).exists():

        messages.warning(
            request,
            'You already have an active booking request.'
        )
        return redirect('my_bookings')

    if request.method == 'POST':

        form = BookingForm(request.POST)

        if form.is_valid():

            with transaction.atomic():

                Student.objects.select_for_update().get(
                    pk=student.pk
                )

                room = Room.objects.select_for_update().get(
                    pk=form.cleaned_data['room'].pk
                )

                if not room.is_available or room.available_beds <= 0:

                    messages.error(
                        request,
                        'Sorry, this room is no longer available.'
                    )

                elif Booking.objects.filter(
                    student=student,
                    status__in=['pending', 'confirmed']
                ).exists():

                    messages.warning(
                        request,
                        'You already have an active booking.'
                    )

                else:

                    booking = form.save(commit=False)

                    booking.student = student
                    booking.room = room
                    booking.monthly_rent = room.monthly_rent
                    booking.status = 'pending'

                    booking.save()

                    messages.success(
                        request,
                        'Your booking request has been submitted successfully!'
                    )

                    return redirect('my_bookings')

    else:
        form = BookingForm()

    return render(
        request,
        'bookings/create_booking.html',
        {'form': form}
    )


# ==================================
# MY BOOKINGS
# ==================================

@login_required
def my_bookings(request):

    try:
        student = Student.objects.get(user=request.user)

    except Student.DoesNotExist:
        messages.error(request, 'Student profile not found.')
        return redirect('student_login')

    bookings = Booking.objects.filter(
        student=student
    ).select_related('room')

    return render(
        request,
        'bookings/my_bookings.html',
        {
            'student': student,
            'bookings': bookings
        }
    )