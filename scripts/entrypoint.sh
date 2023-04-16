#!/bin/bash

python manage.py makemigrations 
python manage.py migrate 
python manage.py compilemessages 
python manage.py collectstatic --noinput 
python manage.py loaddata provinces 
                    

# Iniciar Gunicorn
python -m gunicorn project.asgi:application  -k uvicorn.workers.UvicornWorker --bind 0.0.0.0:8000 --preload