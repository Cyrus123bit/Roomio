from django import forms
from django.core.exceptions import ValidationError
from django.forms.widgets import ClearableFileInput
from PIL import Image

from .models import Complaint


class MultipleFileInput(ClearableFileInput):
    allow_multiple_selected = True


class MultipleFileField(forms.FileField):

    widget = MultipleFileInput

    def clean(self, data, initial=None):
        if not data:
            return []

        if not isinstance(data, (list, tuple)):
            data = [data]

        cleaned_files = []

        for file in data:
            cleaned_file = super().clean(file, initial)
            cleaned_files.append(cleaned_file)

        return cleaned_files


class ComplaintForm(forms.ModelForm):

    class Meta:
        model = Complaint
        fields = ['category', 'title', 'description']

        widgets = {
            'category': forms.Select(attrs={
                'class': 'form-control'
            }),
            'title': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Enter complaint title'
            }),
            'description': forms.Textarea(attrs={
                'class': 'form-control',
                'placeholder': 'Describe your problem in detail...',
                'rows': 5
            }),
        }


class ComplaintImageForm(forms.Form):

    images = MultipleFileField(
        required=False,
        widget=MultipleFileInput(attrs={
            'class': 'form-control',
            'accept': 'image/jpeg,image/png',
        })
    )

    def clean_images(self):
        images = self.cleaned_data.get('images', [])

        if len(images) > 5:
            raise ValidationError('Maximum 5 images are allowed.')

        for image in images:

            if image.size > 5 * 1024 * 1024:
                raise ValidationError(
                    f'{image.name} exceeds the 5 MB limit.'
                )

            try:
                with Image.open(image) as img:
                    if img.format not in ['JPEG', 'PNG']:
                        raise ValidationError(
                            'Only JPG, JPEG and PNG images are allowed.'
                        )
                    img.verify()

            except (Image.UnidentifiedImageError, OSError):
                raise ValidationError(
                    f'{image.name} is not a valid image.'
                )

            image.seek(0)

        return images