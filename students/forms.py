from django.db.models import F
from rooms.models import Room, RoomChangeRequest
from django import forms
from django.contrib.auth.models import User
from django.contrib.auth.forms import UserCreationForm

from .models import Student


# Student Registration Form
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


# Student Profile Update Form
class StudentProfileForm(forms.ModelForm):

    class Meta:
        model = Student

        fields = [
            'full_name',
            'email',
            'phone',
            'address',
            'college_name'
        ]

        widgets = {
            'full_name': forms.TextInput(attrs={
                'placeholder': 'Enter your full name'
            }),

            'email': forms.EmailInput(attrs={
                'placeholder': 'Enter your email address'
            }),

            'phone': forms.TextInput(attrs={
                'placeholder': 'Enter your phone number'
            }),

            'address': forms.Textarea(attrs={
                'placeholder': 'Enter your complete address',
                'rows': 3
            }),

            'college_name': forms.TextInput(attrs={
                'placeholder': 'Enter your college name'
            })
        }

        # Student Room Change Request Form

class RoomChangeRequestForm(forms.ModelForm):

    class Meta:
        model = RoomChangeRequest

        fields = [
            'requested_room',
            'reason',
            'explanation'
        ]

        widgets = {
            'requested_room': forms.Select(attrs={
                'class': 'form-control'
            }),

            'reason': forms.Select(attrs={
                'class': 'form-control'
            }),

            'explanation': forms.Textarea(attrs={
                'class': 'form-control',
                'placeholder': 'Explain why you want to change your room...',
                'rows': 5
            })
        }

    def __init__(self, *args, student=None, **kwargs):

        super().__init__(*args, **kwargs)

        self.student = student

        if student and student.assigned_room:

            self.fields['requested_room'].queryset = (
                Room.objects.filter(
                    is_available=True,
                    occupied_beds__lt=F('total_capacity')
                )
                .exclude(id=student.assigned_room_id)
            )

        else:

            self.fields['requested_room'].queryset = Room.objects.none()