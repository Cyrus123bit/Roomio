from django import forms
from django.contrib.auth import get_user_model
from django.contrib.auth.forms import UserCreationForm
from django.core.exceptions import ValidationError

from .models import Owner


class OwnerRegistrationForm(UserCreationForm):
    full_name = forms.CharField(max_length=100)
    email = forms.EmailField()
    phone = forms.CharField(max_length=15)
    hostel_name = forms.CharField(max_length=150)
    hostel_address = forms.CharField(widget=forms.Textarea(attrs={'rows': 3}))

    class Meta(UserCreationForm.Meta):
        model = get_user_model()
        fields = (
            'username',
            'full_name',
            'email',
            'phone',
            'hostel_name',
            'hostel_address',
            'password1',
            'password2',
        )

    def clean_email(self):
        email = self.cleaned_data['email'].strip().lower()
        if Owner.objects.filter(email__iexact=email).exists():
            raise ValidationError('An owner account with this email already exists.')
        return email
