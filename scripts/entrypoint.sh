#!/bin/bash

#python manage.py makemigrations 
python manage.py migrate 
#sleep 120
#python manage.py compilemessages
#sleep 60
python manage.py collectstatic --noinput
#sleep 120
                    

# Iniciar Gunicorn
python -m gunicorn project.asgi:application  -k uvicorn.workers.UvicornWorker --bind 0.0.0.0:8000 --preload