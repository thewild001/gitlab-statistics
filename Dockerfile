# pull official base image
FROM python:3.11-rc-slim-buster

LABEL django.author="Miguel" django.email="miguelmedinaramirez.87@gmail.com"

#USER root

# Set environment variables
ENV PYTHONDONTWRITEBYTECODE 1
ENV PYTHONUNBUFFERED 1
ENV DEBIAN_FRONTEND=noninteractive
ENV DOCKER_BUILDKIT=1
ENV RAILWAY_DOCKERFILE_PATH = Dockerfile.origin


RUN apt-get update \
    && apt-get install -y --no-install-recommends --allow-remove-essential libpq-dev openssh-client curl ca-certificates gnupg gettext libncurses5 libtinfo5 nano \
    && rm -rf /var/lib/apt/lists/*


# Create the appropriate directories
ENV APP_PATH=/usr/src/app
RUN mkdir -p ${APP_PATH}
WORKDIR ${APP_PATH}

# copy project
COPY . .

# Instala las dependencias de la aplicación
RUN python -m pip install --upgrade pip && python -m pip install --no-cache-dir -r requirements/production.txt

# Define la variable de ambiente para el proyecto Django
ENV DJANGO_SETTINGS_MODULE=project.settings_prod

# Establece el script como ejecutable y luego lo corre
RUN chmod +x scripts/entrypoint.sh
ENTRYPOINT ["scripts/entrypoint.sh"]

# Expone el puerto de la aplicación
EXPOSE 8000


