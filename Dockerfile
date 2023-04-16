# pull official base image
FROM uciwild/m-django-base:latest

USER root

# Create the appropriate directories
ENV APP_PATH=/usr/src/app
RUN mkdir -p ${APP_PATH}
WORKDIR ${APP_PATH}

# copy project
COPY . .

# Instala las dependencias de la aplicación
RUN pip install --upgrade pip &&  \
    pip install --no-cache-dir -r requirements/dev.txt


# Define la variable de ambiente para el proyecto Django
ENV DJANGO_SETTINGS_MODULE=project.settings_dev

# Expone el puerto de la aplicación
EXPOSE 8000

# Establece el script como ejecutable y luego lo corre
RUN chmod +x scripts/entrypoint.sh
ENTRYPOINT ["scripts/entrypoint.sh"]


VOLUME [ APP_PATH ]


