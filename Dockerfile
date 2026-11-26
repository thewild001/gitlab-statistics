# Python 3.12 is supported by Django 5.2 LTS and has broad wheel support.
FROM python:3.12-slim-bookworm

LABEL org.opencontainers.image.title="GitLab Statistics"

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1 \
    APP_PATH=/usr/src/app \
    DJANGO_SETTINGS_MODULE=project.settings_prod

RUN apt-get update \
    && apt-get install -y --no-install-recommends \
       build-essential \
       libpq-dev \
       libcairo2 \
       libpango-1.0-0 \
       libpangoft2-1.0-0 \
       libpangocairo-1.0-0 \
       libharfbuzz0b \
       libfontconfig1 \
       libfreetype6 \
       libgdk-pixbuf-2.0-0 \
       shared-mime-info \
       gettext \
       curl \
    && rm -rf /var/lib/apt/lists/*

WORKDIR ${APP_PATH}

COPY requirements/base.lock requirements/base.lock
COPY requirements.txt requirements.txt
RUN python -m pip install --upgrade pip \
    && python -m pip install --require-hashes -r requirements.txt

COPY . .

RUN chmod +x scripts/entrypoint.sh

EXPOSE 8000

ENTRYPOINT ["scripts/entrypoint.sh"]
