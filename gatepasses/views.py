from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages

from students.models import Student
from .models import GatePass
from .forms import GatePassForm


# ==============================
# APPLY FOR GATE PASS
# ==============================

@login_required
def apply_gatepass(request):

    try:
        student = Student.objects.get(user=request.user)

    except Student.DoesNotExist:
        messages.error(request, 'Student profile not found.')
        return redirect('student_login')

    if request.method == 'POST':

        form = GatePassForm(request.POST)

        if form.is_valid():

            gatepass = form.save(commit=False)
            gatepass.student = student
            gatepass.status = 'pending'
            gatepass.save()

            messages.success(
                request,
                'Your gate pass request has been submitted successfully!'
            )

            return redirect('my_gatepasses')

    else:
        form = GatePassForm()

    return render(
        request,
        'gatepasses/apply_gatepass.html',
        {
            'student': student,
            'form': form
        }
    )


# ==============================
# MY GATE PASSES
# ==============================

@login_required
def my_gatepasses(request):

    try:
        student = Student.objects.get(user=request.user)

    except Student.DoesNotExist:
        messages.error(request, 'Student profile not found.')
        return redirect('student_login')

    gatepasses = GatePass.objects.filter(
        student=student
    ).order_by('-created_at')

    return render(
        request,
        'gatepasses/my_gatepasses.html',
        {
            'student': student,
            'gatepasses': gatepasses
        }
    )