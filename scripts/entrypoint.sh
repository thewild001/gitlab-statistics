#!/bin/bash

set -o errexit

export DJANGO_SETTINGS_MODULE=project.settings_railway

pip install --no-cache-dir -r requirements/dev.txt

python manage.py collectstatic --no-input

python manage.py flush --noinput

python manage.py migrate

python manage.py loaddata users
python manage.py loaddata gitlab_project
                    

# Iniciar Daphne
daphne -b 0.0.0.0 project.asgi:application