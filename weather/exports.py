from io import BytesIO

from django.http import FileResponse
from django.utils import timezone
from django.views.decorators.http import require_safe
from openpyxl import Workbook

from .models import WeatherRecord


@require_safe
def export_readings(request):
    workbook = Workbook()
    sheet = workbook.active
    sheet.title = "Weather readings"
    sheet.append(["Location", "Temperature (°C)", "Reading time (ET)", "Saved time (ET)", "Note"])
    sheet.freeze_panes = "B2"
    for column, width in zip("ABCDE", (24, 19, 24, 24, 55)):
        sheet.column_dimensions[column].width = width

    records = WeatherRecord.objects.select_related("location")
    for record in records.iterator():
        sheet.append([
            record.location.name,
            record.temperature_c,
            timezone.localtime(record.observed_at).replace(tzinfo=None),
            timezone.localtime(record.saved_at).replace(tzinfo=None),
            record.note,
        ])
        # User-entered text must stay text, even when it starts with "=".
        sheet.cell(sheet.max_row, 1).data_type = "s"
        sheet.cell(sheet.max_row, 5).data_type = "s"
        for column in (3, 4):
            sheet.cell(sheet.max_row, column).number_format = "yyyy-mm-dd hh:mm"

    output = BytesIO()
    workbook.save(output)
    output.seek(0)
    return FileResponse(output, as_attachment=True, filename="weather-readings.xlsx")
