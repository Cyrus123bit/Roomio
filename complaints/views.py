from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages

from students.models import Student
from .models import Complaint, ComplaintImage
from .forms import ComplaintForm, ComplaintImageForm


def get_student(request):

    try:
        return Student.objects.get(user=request.user)

    except Student.DoesNotExist:
        return None


@login_required
def raise_complaint(request):

    student = get_student(request)

    if student is None:
        messages.error(request, 'Student profile not found.')
        return redirect('student_login')

    if request.method == 'POST':

        complaint_form = ComplaintForm(request.POST)
        image_form = ComplaintImageForm(
            request.POST,
            request.FILES
        )

        if complaint_form.is_valid() and image_form.is_valid():

            complaint = complaint_form.save(commit=False)
            complaint.student = student
            complaint.save()

            for image in image_form.cleaned_data['images']:

                ComplaintImage.objects.create(
                    complaint=complaint,
                    image=image
                )

            messages.success(
                request,
                'Your complaint has been submitted successfully.'
            )

            return redirect('my_complaints')

    else:

        complaint_form = ComplaintForm()
        image_form = ComplaintImageForm()

    return render(request, 'complaints/raise_complaint.html', {
        'complaint_form': complaint_form,
        'image_form': image_form
    })


@login_required
def my_complaints(request):

    student = get_student(request)

    if student is None:
        messages.error(request, 'Student profile not found.')
        return redirect('student_login')

    complaints = Complaint.objects.filter(
        student=student
    ).order_by('-created_at')

    return render(request, 'complaints/my_complaints.html', {
        'complaints': complaints
    })


@login_required
def complaint_detail(request, complaint_id):

    student = get_student(request)

    if student is None:
        messages.error(request, 'Student profile not found.')
        return redirect('student_login')

    complaint = get_object_or_404(
        Complaint.objects.prefetch_related('images'),
        id=complaint_id,
        student=student
    )

    return render(request, 'complaints/complaint_detail.html', {
        'complaint': complaint
    })