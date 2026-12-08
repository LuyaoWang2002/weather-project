from django.contrib import messages
from django.shortcuts import redirect, render
from django.views.decorators.http import require_http_methods

from .forms import WeatherRecordForm
from .models import WeatherRecord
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
