# Weather Log

Weather Log is a Django app for saving and reviewing current weather readings. Choose a location, add an optional note, and save the latest temperature from Open-Meteo. Pittsburgh is available after setup.

## Features

| Requirement | Where to find it |
| --- | --- |
| Data submission | The home page at `/` has the reading form and recent records. |
| Dashboard | `/dashboard/` charts the latest 60 saved readings for the selected location with Chart.js. |
| Administration | `/admin/` manages locations and records after you create a superuser. |
| Data export | The **Export Excel** link at `/export/` downloads all saved readings as `.xlsx`. |
| Tests | Run `python -m pytest`. The suite tests submissions, handling an unavailable weather service, the dashboard, and Excel output. |
| Container | The `Dockerfile` runs the application, and [GitHub Actions](.github/workflows/container.yml) builds and tests it, then publishes the image from `main` to GitHub Packages. |

## Database

A location can have multiple weather records. Each record keeps the temperature in Celsius, the time of the weather reading, the time it was saved, and an optional note. The dashboard and Excel export show Eastern Time.

![ERD with Location and WeatherRecord connected by a one-to-many relationship](docs/erd.svg)

## Run with Docker

The published image supports Intel/AMD and Apple Silicon. To pull and run it:

```sh
docker pull ghcr.io/luyaowang2002/weather-project:latest
docker run --rm -p 127.0.0.1:8000:8000 -v weather-log-data:/data --name weather-log ghcr.io/luyaowang2002/weather-project:latest
```

To build from the repository:

```sh
docker build -t weather-log .
docker run --rm -p 127.0.0.1:8000:8000 -v weather-log-data:/data --name weather-log weather-log
```

Open [Weather Log](http://127.0.0.1:8000/). The container applies migrations on startup. The named volume keeps the SQLite database when the container is removed. To enable admin access while the container is running, use `docker exec -it weather-log python manage.py createsuperuser`.

## Run without Docker

Use Python 3.14.

```sh
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python manage.py migrate
python manage.py runserver
```

Open [Weather Log](http://127.0.0.1:8000/). For admin access, run `python manage.py createsuperuser` and open [Django Admin](http://127.0.0.1:8000/admin/). Both launch methods are for local use. Saving a new reading needs internet access.

Weather data is provided by [Open-Meteo](https://open-meteo.com/). The chart uses [Chart.js 4.5.1](https://www.chartjs.org/) under the included MIT license.
