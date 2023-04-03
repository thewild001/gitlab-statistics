# Pre-requirements:
- Install Ubuntu 20.04 64bit
- Posgresql 15, python 3.11, virtualenv, docker, docker-compose

# Install (developers)
- sudo apt install redis-server
- cd backend
- virtualenv venv -p python3
- source ./venv/bin/activate
- pip install -r requirements/dev.txt
- python manage.py makemigrations
- python manage.py migrate
- python manage.py compilemessages
- python manage.py collectstatic --noinput
- python manage.py createsuperuser
- python manage.py runserver


# With docker
- Pre-requirements:
- Install docker, docker-compose
- docker-compose up -d
