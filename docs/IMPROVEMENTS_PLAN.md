# Plan de Mejoras — Django Base Project

Rama: `improvements/security-quality`

## Tarea 1 — Seguridad (crítica) ✅
- [x] Eliminar `SECRET_KEY`, tokens GitLab, credenciales de email y connection strings de BD hardcodeados en `project/settings*.py`.
- [x] Migrar a variables de entorno con helper `_env()` y valores por defecto seguros (solo dev).
- [x] Crear `.env.example` documentando todas las variables necesarias.
- [x] Añadir `variables.env`, `myDB.sqlite3`, `.env` al `.gitignore` y quitarlos del tracking de Git (`git rm --cached`).
- [ ] **Acción manual requerida (fuera del repo):** ROTAR todas las credenciales expuestas: SECRET_KEY, GITLAB_TOKEN (`glpat-WMf3...`), contraseña SMTP del Gmail, contraseñas de PostgreSQL (Railway/Render). Considerar `git filter-repo` para purgar el historial.

## Tarea 2 — Configuración ✅
- [x] `DEBUG = os.getenv('DJANGO_DEBUG', 'False')` — seguro por defecto.
- [x] `ALLOWED_HOSTS` configurable vía env (lista separada por comas).
- [x] CORS: reemplazar `CORS_ORIGIN_ALLOW_ALL=True` por lista blanca `CORS_ALLOWED_ORIGINS` vía env; allow_all solo en DEBUG.
- [x] `USE_TZ = True` (antes False, generaba datetimes naive).
- [x] Settings de seguridad HTTP para producción: `SECURE_HSTS_SECONDS`, `SECURE_SSL_REDIRECT`, `SESSION_COOKIE_SECURE`, `CSRF_COOKIE_SECURE`, `SECURE_CONTENT_TYPE_NOSNIFF`, etc. (activos cuando `DEBUG=False`).
- [x] Logging estructurado con `dictConfig`: consola + archivo rotativo `logs/app.log`, nivel vía `LOG_LEVEL`.
- [x] Nota: la unificación de `settings_dev/prod/railway` queda como deuda documentada; ahora todos heredan una base segura.

## Tarea 3 — Limpieza del repositorio ✅
- [x] `myDB.sqlite3` y `django_cache/` fuera del control de versiones.
- [x] `.gitignore` reforzado (`logs/`, `media/`, `*.sqlite3`, `.env`).

## Tarea 4 — Código (parcial) ✅
- [x] Sustituir los ~50 `print()` de `apps/` por `logger.info/debug/warning` con `logging.getLogger(__name__)`.
- [ ] Migrar lógica pesada de vistas a capa de servicios (deuda futura).
- [ ] Mover llamadas externas (GitLab API) a tareas Celery (deuda futura).

## Tarea 5 — Dependencias / Despliegue (parcial) ✅
- [x] Dockerfile: instalar `requirements/production.txt` en lugar de `requirements.txt` raíz (este último incluye dependencias de desarrollo).
- [x] `docker-compose.yml`: pasar secretos por `${VAR}` en vez de hardcodear POSTGRES_PASSWORD; añadir `env_file: .env`.
- [ ] Actualizar Django 4.0 → 4.2 LTS y Python 3.8 → 3.11 (requiere testing exhaustivo; recomendada como siguiente iteración).
- [ ] Pinned de versiones completo en requirements.

## Tarea 6 — QA / CI (pendiente — requiere infraestructura)
- [ ] Agregar suite de tests (`pytest-django`) + smoke test de configuración.
- [ ] Pipeline CI (.gitlab-ci.yml): lint (ruff/flake8), tests, `python manage.py check --deploy`.
- [ ] Documentación OpenAPI con `drf-spectacular` (reemplaza drf-yasg2 abandonado, comentado en el repo).
