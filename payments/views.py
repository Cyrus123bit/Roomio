from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages

from students.models import Student
from .models import PaymentInvoice


@login_required
def student_payments(request):

    try:
        student = Student.objects.get(user=request.user)

    except Student.DoesNotExist:
        messages.error(request, 'Student profile not found.')
        return redirect('student_login')

    invoices = PaymentInvoice.objects.filter(
        student=student
    ).select_related('room').prefetch_related('payments')

    total_rent = sum(
        (invoice.rent_amount for invoice in invoices),
        start=0
    )

    total_paid = sum(
        (invoice.amount_paid for invoice in invoices),
        start=0
    )

    total_remaining = sum(
        (invoice.remaining_amount for invoice in invoices),
        start=0
    )

    context = {
        'student': student,
        'invoices': invoices,
        'total_rent': total_rent,
        'total_paid': total_paid,
        'total_remaining': total_remaining,
    }

    return render(
        request,
        'payments/student_payments.html',
        context
    )