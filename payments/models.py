from decimal import Decimal

from django.db import models
from django.db.models import Sum
from django.core.exceptions import ValidationError
from django.utils import timezone

from students.models import Student
from rooms.models import Room


class PaymentInvoice(models.Model):

    student = models.ForeignKey(
        Student,
        on_delete=models.CASCADE,
        related_name='payment_invoices'
    )

    room = models.ForeignKey(
        Room,
        on_delete=models.PROTECT,
        related_name='payment_invoices'
    )

    billing_period_start = models.DateField()
    billing_period_end = models.DateField()

    rent_amount = models.DecimalField(
        max_digits=10,
        decimal_places=2
    )

    due_date = models.DateField()

    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-due_date']
        constraints = [
            models.UniqueConstraint(
                fields=['student', 'billing_period_start'],
                name='unique_student_billing_period'
            )
        ]

    @property
    def amount_paid(self):

        result = self.payments.filter(
            status='successful'
        ).aggregate(total=Sum('amount'))

        return result['total'] or Decimal('0.00')

    @property
    def remaining_amount(self):

        return max(
            self.rent_amount - self.amount_paid,
            Decimal('0.00')
        )

    @property
    def payment_status(self):

        if self.remaining_amount == 0:
            return 'paid'

        if self.amount_paid > 0:
            return 'partially_paid'

        if timezone.localdate() > self.due_date:
            return 'overdue'

        return 'pending'

    @property
    def days_remaining(self):

        return (self.due_date - timezone.localdate()).days

    @property
    def is_overdue(self):

        return (
            self.remaining_amount > 0
            and timezone.localdate() > self.due_date
        )

    def __str__(self):

        return f"{self.student.full_name} - {self.billing_period_start}"


class Payment(models.Model):

    PAYMENT_METHODS = [
        ('upi', 'UPI'),
        ('cash', 'Cash'),
        ('bank', 'Bank Transfer'),
        ('online', 'Online Payment'),
    ]

    PAYMENT_STATUSES = [
        ('pending', 'Pending'),
        ('successful', 'Successful'),
        ('failed', 'Failed'),
    ]

    invoice = models.ForeignKey(
        PaymentInvoice,
        on_delete=models.CASCADE,
        related_name='payments'
    )

    amount = models.DecimalField(
        max_digits=10,
        decimal_places=2
    )

    payment_method = models.CharField(
        max_length=20,
        choices=PAYMENT_METHODS
    )

    transaction_id = models.CharField(
        max_length=100,
        unique=True,
        null=True,
        blank=True
    )

    status = models.CharField(
        max_length=20,
        choices=PAYMENT_STATUSES,
        default='pending'
    )

    payment_date = models.DateTimeField(
        null=True,
        blank=True
    )

    created_at = models.DateTimeField(auto_now_add=True)

    def clean(self):

        super().clean()

        if self.amount is None:
            return

        if self.amount <= Decimal('0.00'):
            raise ValidationError({
                'amount': 'Payment amount must be greater than zero.'
            })

        if self.invoice_id and self.status == 'successful':

            previous_payments = self.invoice.payments.filter(
                status='successful'
            ).exclude(pk=self.pk)

            already_paid = previous_payments.aggregate(
                total=Sum('amount')
            )['total'] or Decimal('0.00')

            available_balance = (
                self.invoice.rent_amount - already_paid
            )

            if self.amount > available_balance:
                raise ValidationError({
                    'amount': (
                        f'Payment exceeds the remaining balance of '
                        f'Rs. {available_balance}.'
                    )
                })

    def save(self, *args, **kwargs):

        self.full_clean()

        super().save(*args, **kwargs)

    def __str__(self):

        return f"{self.invoice.student.full_name} - Rs. {self.amount}"