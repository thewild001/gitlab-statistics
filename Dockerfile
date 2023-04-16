# pull official base image
FROM uciwild/m-django-base:latest

USER root

# Create the appropriate directories
ENV APP_PATH=/usr/src/app
RUN mkdir -p ${APP_PATH}
WORKDIR ${APP_PATH}

# copy project
COPY . .

VOLUME [ APP_PATH ]


