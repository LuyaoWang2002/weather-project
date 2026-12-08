# Weather Log

A Django web application for saving current weather readings to review later. Select a location, add an optional note, and save a temperature from Open-Meteo. Pittsburgh is available at setup.

## Run locally

This project uses Python 3.14 and SQLite.

```sh
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python manage.py migrate
python manage.py runserver
```

Open [Weather Log](http://127.0.0.1:8000/) to save a reading and view recent readings. Saving requires internet access to Open-Meteo. To manage locations and records at [Django Admin](http://127.0.0.1:8000/admin/), first run `python manage.py createsuperuser`.

`Location` stores the name and coordinates. Each `WeatherRecord` belongs to one location and records the temperature, the weather reading time, the save time, and an optional note. The home page displays reading times in Eastern Time.

Run automated tests with `python manage.py test`.

Weather data is provided by [Open-Meteo](https://open-meteo.com/).
