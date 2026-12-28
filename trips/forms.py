from django import forms
from .models import Trip, Booking
from django.utils import timezone
from .models import Review


class TripForm(forms.ModelForm):
    class Meta:
        model = Trip
        fields = ['origin', 'destination', 'date', 'time', 'price', 'available_seats',
                  'car_model', 'car_color', 'car_number', 'description']
        widgets = {
            'date': forms.DateInput(attrs={'type': 'date', 'min': timezone.now().date()}),
            'time': forms.TimeInput(attrs={'type': 'time'}),
            'description': forms.Textarea(attrs={'rows': 3}),
        }

    def clean_date(self):
        date = self.cleaned_data.get('date')
        if date and date < timezone.now().date():
            raise forms.ValidationError("Дата поездки не может быть в прошлом")
        return date


class BookingForm(forms.ModelForm):
    class Meta:
        model = Booking
        fields = ['seats', 'notes']
        widgets = {
            'notes': forms.Textarea(attrs={'rows': 2}),
        }


class ReviewForm(forms.ModelForm):
    class Meta:
        model = Review
        fields = ['rating', 'comment', 'trip']
        widgets = {
            'comment': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 4,
                'placeholder': 'Опишите ваш опыт...'
            }),
            'rating': forms.RadioSelect(choices=Review.RATING_CHOICES),
            'trip': forms.HiddenInput(),
        }
        labels = {
            'comment': 'Ваш отзыв',
            'rating': 'Оценка',
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Скрываем поле trip если оно пустое
        if not self.instance.trip_id:
            self.fields['trip'].required = False