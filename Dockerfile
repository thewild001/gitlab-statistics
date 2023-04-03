# pull official base image
FROM django-backend-base:0.0.1

USER root

# Create the appropriate directories
ENV APP_PATH=/usr/src/app
RUN mkdir -p ${APP_PATH}
WORKDIR ${APP_PATH}

# copy project
COPY . .

VOLUME [ APP_PATH ]


