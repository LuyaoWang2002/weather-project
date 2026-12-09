from django.contrib import admin
from django.urls import path

from weather.exports import export_readings
from weather.views import dashboard, weather_log


urlpatterns = [
    path("", weather_log, name="weather-log"),
    path("dashboard/", dashboard, name="dashboard"),
    path("export/", export_readings, name="export-readings"),
    path("admin/", admin.site.urls),
]
