#!/usr/bin/env bash
# exit on error
set -o errexit

export DJANGO_SETTINGS_MODULE=project.settings_prod

#pip install -r requirements/dev.txt

python manage.py collectstatic --no-input
python manage.py migrate