from decimal import Decimal

from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages

from students.models import Student
from .models import PaymentInvoice, Payment


@login_required
def student_payments(request):

    try:
        student = Student.objects.get(user=request.user)

    except Student.DoesNotExist:
        messages.error(request, 'Student profile not found.')
        return redirect('student_login')

    invoices = list(
        PaymentInvoice.objects.filter(
            student=student
        ).select_related(
            'room'
        ).prefetch_related(
            'payments'
        )
    )

    total_rent = sum(
        (invoice.rent_amount for invoice in invoices),
        start=Decimal('0.00')
    )

    total_paid = sum(
        (invoice.amount_paid for invoice in invoices),
        start=Decimal('0.00')
    )

    total_remaining = sum(
        (invoice.remaining_amount for invoice in invoices),
        start=Decimal('0.00')
    )

    # Find the earliest invoice with an outstanding balance
    unpaid_invoices = [
        invoice for invoice in invoices
        if invoice.remaining_amount > 0
    ]

    next_invoice = min(
        unpaid_invoices,
        key=lambda invoice: invoice.due_date
    ) if unpaid_invoices else None

    # Complete payment history
    payment_history = Payment.objects.filter(
        invoice__student=student
    ).select_related(
        'invoice',
        'invoice__room'
    ).order_by(
        '-created_at'
    )

    # Latest successful payment date
    latest_payment = Payment.objects.filter(
        invoice__student=student,
        status='successful',
        payment_date__isnull=False
    ).order_by(
        '-payment_date'
    ).first()

    context = {
        'student': student,
        'invoices': invoices,
        'total_rent': total_rent,
        'total_paid': total_paid,
        'total_remaining': total_remaining,
        'next_invoice': next_invoice,
        'payment_history': payment_history,
        'latest_payment': latest_payment,
    }

    return render(
        request,
        'payments/student_payments.html',
        context
    )