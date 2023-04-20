#!/usr/bin/env bash
# exit on error
set -o errexit

export DJANGO_SETTINGS_MODULE=project.settings_prod

pip install --no-cache-dir -r requirements/dev.txt

#python manage.py clear_cache

python manage.py collectstatic --no-input

python manage.py migrate

python manage.py flush --noinput
python manage.py createsuperuser --noinput --username gitlab --email miguelmedinaramirez.87@gmail.com --noinput --password git.admin*++

python manage.py loaddata gitlab_project

