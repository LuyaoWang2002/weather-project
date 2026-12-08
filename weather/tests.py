from datetime import UTC, datetime
from unittest.mock import patch

from django.test import TestCase
from django.urls import reverse

from .models import Location, WeatherRecord
from .open_meteo import WeatherUnavailable


class WeatherLogTests(TestCase):
    def setUp(self):
        self.location = Location.objects.get(name="Pittsburgh")
        self.url = reverse("weather-log")

    @patch("weather.views.current_temperature")
    def test_valid_form_saves_reading_and_shows_it_in_log(self, temperature):
        observed_at = datetime(2026, 12, 7, 15, tzinfo=UTC)
        temperature.return_value = (3.5, observed_at)

        response = self.client.post(
            self.url, {"location": self.location.pk, "note": "Morning check"}, follow=True
        )

        temperature.assert_called_once_with(self.location.latitude, self.location.longitude)
        record = WeatherRecord.objects.get()
        self.assertEqual(record.location, self.location)
        self.assertEqual(record.observed_at, observed_at)
        self.assertEqual(record.temperature_c, 3.5)
        self.assertContains(response, "Morning check")
        self.assertContains(response, "3.5 °C")

    @patch("weather.views.current_temperature")
    def test_api_failure_leaves_form_values_and_saves_nothing(self, temperature):
        temperature.side_effect = WeatherUnavailable("Current weather is unavailable.")

        response = self.client.post(
            self.url, {"location": self.location.pk, "note": "Try again"}
        )

        self.assertContains(response, "Current weather is unavailable.", status_code=502)
        self.assertContains(response, "Try again", status_code=502)
        self.assertFalse(WeatherRecord.objects.exists())

    @patch("weather.views.current_temperature")
    def test_invalid_location_does_not_call_api(self, temperature):
        self.client.post(self.url, {"location": "", "note": "Test"})

        temperature.assert_not_called()
        self.assertFalse(WeatherRecord.objects.exists())
