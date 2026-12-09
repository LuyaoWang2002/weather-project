from datetime import UTC, datetime
from io import BytesIO
from unittest.mock import patch

from django.test import TestCase
from django.urls import reverse
from openpyxl import load_workbook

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



class DashboardAndExportTests(TestCase):
    def setUp(self):
        self.pittsburgh = Location.objects.get(name="Pittsburgh")
        self.other = Location.objects.create(name="Other", latitude=0, longitude=0)
        self.time = datetime(2026, 12, 8, 15, 30, tzinfo=UTC)
        WeatherRecord.objects.create(
            location=self.pittsburgh, observed_at=self.time,
            temperature_c=3.5, note="=1+1",
        )

    def test_dashboard_uses_only_selected_location(self):
        WeatherRecord.objects.create(location=self.other, observed_at=self.time, temperature_c=45)
        response = self.client.get(reverse("dashboard"), {"location": self.pittsburgh.pk})

        self.assertContains(response, "Pittsburgh temperatures")
        self.assertEqual(len(response.context["points"]), 1)
        self.assertEqual(response.context["points"][0]["temperature"], 3.5)

    def test_dashboard_handles_no_readings(self):
        response = self.client.get(reverse("dashboard"), {"location": self.other.pk})

        self.assertContains(response, "No readings to chart")

    def test_export_returns_excel_with_numeric_temperature_and_literal_note(self):
        response = self.client.get(reverse("export-readings"))

        self.assertEqual(response.status_code, 200)
        self.assertIn("weather-readings.xlsx", response["Content-Disposition"])
        workbook = load_workbook(BytesIO(b"".join(response.streaming_content)))
        sheet = workbook.active
        self.assertEqual(sheet["A2"].value, "Pittsburgh")
        self.assertEqual(sheet["B2"].value, 3.5)
        self.assertEqual(sheet["C2"].value, datetime(2026, 12, 8, 10, 30))
        self.assertEqual(sheet["E2"].value, "=1+1")
        self.assertEqual(sheet["E2"].data_type, "s")
