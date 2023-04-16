#!/bin/bash

python manage.py makemigrations 
python manage.py migrate 
python manage.py compilemessages
sleep 30
python manage.py collectstatic --noinput
sleep 30
                    

# Iniciar Gunicorn
python -m gunicorn project.asgi:application  -k uvicorn.workers.UvicornWorker --bind 0.0.0.0:8000 --preload