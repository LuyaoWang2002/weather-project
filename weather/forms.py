from django import forms

from .models import WeatherRecord


class WeatherRecordForm(forms.ModelForm):
    class Meta:
        model = WeatherRecord
        fields = ["location", "note"]
