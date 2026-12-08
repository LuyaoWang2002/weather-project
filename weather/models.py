from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models


class Location(models.Model):
    name = models.CharField(max_length=100, unique=True)
    latitude = models.DecimalField(
        max_digits=7, decimal_places=4,
        validators=[MinValueValidator(-90), MaxValueValidator(90)],
    )
    longitude = models.DecimalField(
        max_digits=7, decimal_places=4,
        validators=[MinValueValidator(-180), MaxValueValidator(180)],
    )

    class Meta:
        ordering = ["name"]

    def __str__(self):
        return self.name


class WeatherRecord(models.Model):
    location = models.ForeignKey(Location, on_delete=models.PROTECT)
    temperature_c = models.FloatField(verbose_name="temperature (°C)")
    observed_at = models.DateTimeField()
    saved_at = models.DateTimeField(auto_now_add=True)
    note = models.CharField(max_length=250, blank=True)

    class Meta:
        ordering = ["-saved_at", "-pk"]

    def __str__(self):
        return f"{self.location} · {self.temperature_c:g} °C"
