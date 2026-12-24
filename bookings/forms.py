from django import forms
from django.db import models
from django.utils import timezone

from .models import Booking
from rooms.models import Room


class BookingForm(forms.ModelForm):

    class Meta:
        model = Booking

        fields = [
            'room',
            'check_in_date',
            'duration_months',
        ]

        widgets = {
            'room': forms.Select(attrs={
                'class': 'form-control'
            }),

            'check_in_date': forms.DateInput(attrs={
                'type': 'date',
                'class': 'form-control'
            }),

            'duration_months': forms.NumberInput(attrs={
                'class': 'form-control',
                'min': 1,
                'max': 12
            }),
        }

    def __init__(self, *args, **kwargs):

        super().__init__(*args, **kwargs)

        self.fields['room'].queryset = Room.objects.filter(
            is_available=True,
            occupied_beds__lt=models.F('total_capacity')
        )

    def clean_check_in_date(self):

        check_in_date = self.cleaned_data['check_in_date']

        if check_in_date < timezone.localdate():
            raise forms.ValidationError(
                'Check-in date cannot be in the past.'
            )

        return check_in_date

    def clean_duration_months(self):

        duration = self.cleaned_data['duration_months']

        if duration < 1 or duration > 12:
            raise forms.ValidationError(
                'Booking duration must be between 1 and 12 months.'
            )

        return duration

    def clean_room(self):

        room = self.cleaned_data['room']

        if not room.is_available or room.available_beds <= 0:
            raise forms.ValidationError(
                'This room is currently unavailable.'
            )

        return room