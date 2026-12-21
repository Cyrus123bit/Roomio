from datetime import date, timedelta
import calendar

from .models import PaymentInvoice


def add_months(original_date, months):
    """
    Add calendar months while keeping the original day
    whenever possible.
    """

    month_index = original_date.month - 1 + months

    year = original_date.year + month_index // 12
    month = month_index % 12 + 1

    day = min(
        original_date.day,
        calendar.monthrange(year, month)[1]
    )

    return date(year, month, day)


def generate_initial_invoice(student):

    """
    Generate the first rent invoice when a student
    receives an assigned room.
    """

    if not student.assigned_room:
        return None

    if not student.room_assigned_on:
        return None

    billing_start = student.room_assigned_on

    next_billing_date = add_months(
        billing_start,
        1
    )

    billing_end = next_billing_date - timedelta(days=1)

    invoice, created = PaymentInvoice.objects.get_or_create(

        student=student,

        billing_period_start=billing_start,

        defaults={
            'room': student.assigned_room,
            'billing_period_end': billing_end,
            'rent_amount': student.assigned_room.monthly_rent,
            'due_date': billing_start,
        }
    )

    return invoice