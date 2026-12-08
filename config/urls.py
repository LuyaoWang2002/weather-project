from django.contrib import admin
from django.urls import path

from weather.views import weather_log


urlpatterns = [
    path("", weather_log, name="weather-log"),
    path("admin/", admin.site.urls),
]
