from django import forms

from .models import Location, WeatherRecord


class WeatherRecordForm(forms.ModelForm):
    class Meta:
        model = WeatherRecord
        fields = ["location", "note"]



class LocationFilterForm(forms.Form):
    location = forms.ModelChoiceField(queryset=Location.objects.all(), empty_label=None)
