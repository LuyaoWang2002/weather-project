from django.db import migrations


def add_pittsburgh(apps, schema_editor):
    Location = apps.get_model("weather", "Location")
    Location.objects.using(schema_editor.connection.alias).get_or_create(
        name="Pittsburgh",
        defaults={"latitude": "40.4406", "longitude": "-79.9959"},
    )


class Migration(migrations.Migration):
    dependencies = [("weather", "0001_initial")]

    operations = [migrations.RunPython(add_pittsburgh, migrations.RunPython.noop)]
