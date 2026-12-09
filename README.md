# Audi Showroom

[Open the live demo](https://audi-showroom-gub2aqambfexchcg.francecentral-01.azurewebsites.net/)

A responsive Django showroom with 5 Audi models, 15 configurations and 10 equipment offers. Visitors can filter by body style, trim, colour, wheels and price, inspect a vehicle and save a shortlist. The full application uses PostgreSQL. The public Azure App Service F1 demo uses a read-only SQLite catalogue and signed browser sessions.

## Run the demo locally

From the repository root on Ubuntu with Python 3.12:

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
export DJANGO_SETTINGS_MODULE=dealership_audi.settings_demo
export DJANGO_SECRET_KEY="$(python -c 'import secrets; print(secrets.token_urlsafe(64))')"
python manage.py collectstatic --noinput
python manage.py runserver
```

Open <http://127.0.0.1:8000/>. The database in `demo/` contains the public sample catalogue.

## Run the full application

Set `DJANGO_SETTINGS_MODULE=dealership_audi.settings` and supply your own `DJANGO_SECRET_KEY`. Configure a dedicated PostgreSQL database using `PGDATABASE`, `PGUSER`, `PGHOST`, `PGPORT` and `PGPASSWORD` as appropriate. In that database, create a schema named `django` owned by the application database user. Initialise a fresh database and load the sample data:

```bash
python manage.py migrate
python manage.py loaddata catalog
mkdir -p media/categorii
cp demo/media/categorii/*.jpg media/categorii/
python manage.py runserver
```

The full version also provides registration, sign-in, password changes, contact forms and Django Admin.

## Azure

For the F1 demo on Linux App Service, set `DJANGO_SETTINGS_MODULE=dealership_audi.settings_demo`, supply `DJANGO_SECRET_KEY` in App Service settings, and enable `SCM_DO_BUILD_DURING_DEPLOYMENT=true`. Azure Monitor provides request counts, response times and HTTP 5xx metrics.

The demo serves bundled category images by default. To use private Blob Storage, set `CATALOG_STORAGE_URL` to the Blob service endpoint, enable the web app's system-assigned managed identity, and grant it **Storage Blob Data Reader** on the `categorii` container. Upload `hatchback.jpg`, `sedan.jpg` and `suv.jpg` at the root of that container.
