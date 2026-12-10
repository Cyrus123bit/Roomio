from django import forms
from django.contrib.auth.models import User
from django.contrib.auth.forms import UserCreationForm


class StudentRegistrationForm(UserCreationForm):

    full_name = forms.CharField(
        max_length=100,
        widget=forms.TextInput(attrs={
            'placeholder': 'Enter your full name'
        })
    )

    phone = forms.CharField(
        max_length=15,
        widget=forms.TextInput(attrs={
            'placeholder': 'Enter your phone number'
        })
    )

    email = forms.EmailField(
        widget=forms.EmailInput(attrs={
            'placeholder': 'Enter your email address'
        })
    )

    address = forms.CharField(
        widget=forms.Textarea(attrs={
            'placeholder': 'Enter your complete address',
            'rows': 3
        })
    )

    college_name = forms.CharField(
        max_length=150,
        widget=forms.TextInput(attrs={
            'placeholder': 'Enter your college name'
        })
    )

    class Meta:
        model = User

        fields = [
            'username',
            'full_name',
            'email',
            'phone',
            'address',
            'college_name',
            'password1',
            'password2'
        ]

        widgets = {
            'username': forms.TextInput(attrs={
                'placeholder': 'Choose a username'
            })
        }