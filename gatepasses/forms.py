from django import forms
from django.utils import timezone

from .models import GatePass


class GatePassForm(forms.ModelForm):

    class Meta:
        model = GatePass

        fields = [
            'destination',
            'purpose',
            'departure_datetime',
            'expected_return_datetime',
        ]

        widgets = {
            'destination': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Where are you going?'
            }),

            'purpose': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 4,
                'placeholder': 'Enter your reason for leaving'
            }),

            'departure_datetime': forms.DateTimeInput(attrs={
                'type': 'datetime-local',
                'class': 'form-control'
            }),

            'expected_return_datetime': forms.DateTimeInput(attrs={
                'type': 'datetime-local',
                'class': 'form-control'
            }),
        }

    def clean_departure_datetime(self):

        departure = self.cleaned_data['departure_datetime']

        if departure <= timezone.now():
            raise forms.ValidationError(
                'Departure date and time must be in the future.'
            )

        return departure

    def clean(self):

        cleaned_data = super().clean()

        departure = cleaned_data.get('departure_datetime')
        return_time = cleaned_data.get('expected_return_datetime')

        if departure and return_time:

            if return_time <= departure:
                self.add_error(
                    'expected_return_datetime',
                    'Return date and time must be after departure.'
                )

        return cleaned_data