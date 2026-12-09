# Compile Tailwind CSS in an isolated build stage; Node is not part of the runtime image.
FROM debian:bookworm-slim AS frontend-assets

RUN apt-get update \
    && apt-get install -y --no-install-recommends ca-certificates curl coreutils \
    && rm -rf /var/lib/apt/lists/*

ARG TARGETARCH
ARG TAILWIND_VERSION=4.3.5
RUN set -eux; \
    case "${TARGETARCH}" in \
      amd64) TAILWIND_BINARY=tailwindcss-linux-x64 ;; \
      arm64) TAILWIND_BINARY=tailwindcss-linux-arm64 ;; \
      *) echo "Unsupported build architecture: ${TARGETARCH}" >&2; exit 1 ;; \
    esac; \
    BASE_URL="https://github.com/tailwindlabs/tailwindcss/releases/download/v${TAILWIND_VERSION}"; \
    curl --fail --location --silent --show-error "${BASE_URL}/sha256sums.txt" -o /tmp/tailwind-sha256sums.txt; \
    curl --fail --location --silent --show-error "${BASE_URL}/${TAILWIND_BINARY}" -o /tmp/tailwindcss; \
    EXPECTED_SHA="$(awk -v binary="${TAILWIND_BINARY}" 'index($0, binary) { for (i = 1; i <= NF; i++) { token = $i; gsub(/^[^[:xdigit:]]+|[^[:xdigit:]]+$/, "", token); if (length(token) == 64 && token ~ /^[[:xdigit:]]+$/) { print token; exit } } }' /tmp/tailwind-sha256sums.txt)"; \
    test -n "${EXPECTED_SHA}"; \
    printf '%s  %s\n' "${EXPECTED_SHA}" /tmp/tailwindcss | sha256sum --check --status; \
    chmod +x /tmp/tailwindcss; \
    mv /tmp/tailwindcss /usr/local/bin/tailwindcss

WORKDIR /src
COPY . .
RUN TAILWIND_VERSION="${TAILWIND_VERSION}" TAILWIND_EXECUTABLE=/usr/local/bin/tailwindcss bash scripts/build-tailwind.sh

# Python application runtime.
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
COPY --from=frontend-assets /src/apps/core/static/core/css/tailwind.min.css apps/core/static/core/css/tailwind.min.css

RUN chmod +x scripts/entrypoint.sh

EXPOSE 8000

ENTRYPOINT ["scripts/entrypoint.sh"]
