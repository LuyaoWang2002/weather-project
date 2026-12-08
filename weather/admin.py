from django.contrib import admin

from .models import Location, WeatherRecord


@admin.register(Location)
class LocationAdmin(admin.ModelAdmin):
    list_display = ("name", "latitude", "longitude")


@admin.register(WeatherRecord)
class WeatherRecordAdmin(admin.ModelAdmin):
    list_display = ("location", "temperature_c", "observed_at", "saved_at")
    list_filter = ("location",)
    readonly_fields = ("saved_at",)
