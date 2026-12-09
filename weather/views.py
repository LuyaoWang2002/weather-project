from django.contrib import messages
from django.shortcuts import redirect, render
from django.utils import timezone
from django.views.decorators.http import require_http_methods, require_safe

from .forms import LocationFilterForm, WeatherRecordForm
from .models import Location, WeatherRecord
from .open_meteo import WeatherUnavailable, current_temperature


@require_http_methods(["GET", "POST"])
def weather_log(request):
    form = WeatherRecordForm(request.POST if request.method == "POST" else None)
    status = 200
    if request.method == "POST" and form.is_valid():
        record = form.save(commit=False)
        try:
            record.temperature_c, record.observed_at = current_temperature(
                record.location.latitude, record.location.longitude
            )
        except WeatherUnavailable as error:
            form.add_error(None, str(error))
            status = 502
        else:
            record.save()
            messages.success(request, f"Saved a weather reading for {record.location}.")
            return redirect("weather-log")

    return render(
        request, "weather/log.html",
        {"form": form, "records": WeatherRecord.objects.select_related("location")[:20]},
        status=status,
    )



@require_safe
def dashboard(request):
    if request.GET:
        form = LocationFilterForm(request.GET)
        location = form.cleaned_data["location"] if form.is_valid() else None
    else:
        location = Location.objects.filter(name="Pittsburgh").first() or Location.objects.first()
        form = LocationFilterForm(initial={"location": location})

    points = []
    if location:
        records = WeatherRecord.objects.filter(location=location).order_by("-observed_at", "-pk")[:60]
        points = [
            {
                "time": timezone.localtime(record.observed_at).strftime("%b %d %Y %H:%M %Z"),
                "temperature": record.temperature_c,
            }
            for record in reversed(list(records))
        ]
    return render(request, "weather/dashboard.html", {"form": form, "location": location, "points": points})
