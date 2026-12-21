from django.contrib import admin
from .models import PaymentInvoice, Payment


class PaymentInline(admin.TabularInline):
    model = Payment
    extra = 0
    fields = (
        'amount',
        'payment_method',
        'transaction_id',
        'status',
        'payment_date',
    )


@admin.register(PaymentInvoice)
class PaymentInvoiceAdmin(admin.ModelAdmin):

    list_display = (
        'student',
        'room',
        'rent_amount',
        'get_amount_paid',
        'get_remaining_amount',
        'due_date',
        'get_payment_status',
    )

    list_filter = ('due_date',)

    search_fields = (
        'student__full_name',
        'student__email',
        'room__room_number',
    )

    readonly_fields = ('created_at',)

    inlines = [PaymentInline]

    @admin.display(description='Amount Paid')
    def get_amount_paid(self, obj):
        return obj.amount_paid

    @admin.display(description='Remaining Amount')
    def get_remaining_amount(self, obj):
        return obj.remaining_amount

    @admin.display(description='Payment Status')
    def get_payment_status(self, obj):
        return obj.payment_status


@admin.register(Payment)
class PaymentAdmin(admin.ModelAdmin):

    list_display = (
        'invoice',
        'amount',
        'payment_method',
        'transaction_id',
        'status',
        'payment_date',
    )

    list_filter = (
        'status',
        'payment_method',
        'payment_date',
    )

    search_fields = (
        'invoice__student__full_name',
        'transaction_id',
    )

    readonly_fields = ('created_at',)