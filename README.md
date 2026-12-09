# Requisitos
- Python 3.12 para desarrollo local.
- Docker Engine y Docker Compose v2 para el despliegue contenerizado.
- PostgreSQL 16 y Redis 7 se proporcionan mediante Docker Compose.

# Desarrollo local
- Crear y activar un entorno virtual con Python 3.12.
- Instalar dependencias reproducibles: `python -m pip install --require-hashes -r requirements/dev.lock` (una vez generado el lockfile).
- Ejecutar `DJANGO_SETTINGS_MODULE=project.settings_dev python manage.py check`.
- Aplicar migraciones: `python manage.py migrate`.
- Crear usuario administrador: `python manage.py createsuperuser`.
- Compilar los estilos de la interfaz: `bash scripts/build-tailwind.sh` (Tailwind CSS v4.3.5 standalone; descarga el binario oficial y verifica SHA-256).
- Iniciar: `python manage.py runserver`.


## Imagen Docker y GitHub Container Registry

El workflow **Build and publish Docker image** construye la imagen multi-arquitectura (`linux/amd64` y `linux/arm64`) y publica únicamente `ghcr.io/thewild001/gitlab-statistics:latest` en cada push a `main`. Los pull requests hacia `main` construyen la imagen para validar el Dockerfile, pero no publican paquetes. También puede ejecutarse manualmente desde GitHub Actions. Cada publicación reemplaza el contenido asociado a `latest`; no se mantienen etiquetas por rama, SHA ni versión. El workflow genera `requirements/base.lock` antes de construir, por lo que el build usa dependencias fijadas y verificadas por hash.

Docker Compose utiliza directamente `ghcr.io/thewild001/gitlab-statistics:latest` en todos los servicios de aplicación (`migrate`, `web`, `worker` y `beat`); no es necesario definir una variable de imagen. El despliegue siempre consume la última imagen publicada en `main`. Si el paquete GHCR es privado, autentícate antes con `docker login ghcr.io` usando un token con permiso `read:packages`. Para publicar, GitHub Actions utiliza `GITHUB_TOKEN` con permiso `packages: write`; no requiere secretos PAT adicionales.

## Despliegue con Docker Compose
- Copiar `variables.env.example` a `variables.env` y establecer contraseñas/secretos reales.
- `docker compose pull` descarga la imagen publicada en GitHub Container Registry (GHCR).
- `docker compose up -d` inicia PostgreSQL, Redis, migraciones, Django, Celery Worker y Beat.
- `docker compose logs -f web worker`
- `docker compose exec web python manage.py createsuperuser`
- Los datos de PostgreSQL, Redis, estáticos y media se conservan en volúmenes nombrados.
- `docker compose down` detiene servicios sin borrar volúmenes; `docker compose down -v` elimina también los datos persistidos.

## Interfaz y sistema visual

La interfaz de GitLab Statistics utiliza una identidad visual inspirada en la aplicación Akademos:

- **Color principal:** ámbar/dorado (`#E49828`), reservado para acciones y elementos destacados.
- **Superficies:** blanco (`#FFFFFF`) sobre un fondo gris azulado claro (`#F1F2F6`).
- **Texto:** grafito (`#263247`) y gris secundario (`#526074`).
- **Componentes:** tarjetas con bordes discretos, radios moderados y sombras suaves.
- **Responsive:** navegación adaptable a pantallas pequeñas, con preferencia por movimiento reducido y enlace para saltar al contenido principal.

La interfaz de producto utiliza **Tailwind CSS v4.3.5** compilado a un archivo estático local, sin CDN runtime ni Node.js en la imagen final. El punto de entrada está en `frontend/tailwind.css`; la compilación local se realiza con `bash scripts/build-tailwind.sh` y Docker la ejecuta en una etapa multi-stage.

La estructura común de las vistas está en `apps/core/templates/base/layout_base_tailwind.html`. Los tokens de marca y las reglas de composición se documentan en `docs/frontend/DESIGN_SYSTEM.md`; las pautas para agentes están en `AGENTS.md`. `gitlab-statistics-dashboard.css` conserva los estilos específicos de los componentes Django existentes mientras se completa la migración a utilidades Tailwind. El dashboard distingue los datos disponibles de las métricas que aún requieren sincronización; no presenta valores ficticios como métricas reales.
### Vistas de detalle de proyectos

Las vistas de detalle mantienen el mismo lenguaje visual del dashboard y presentan:

- Resumen de miembros, ramas y contribuyentes incluidos en la consulta.
- Tablas adaptables con desplazamiento horizontal en pantallas pequeñas.
- Roles y estados mediante etiquetas semánticas.
- Estados vacíos explícitos cuando GitLab no devuelve registros.
- Resultados del filtro de fechas con la misma presentación que la vista inicial.

Las métricas de commits se describen como actividad observada y no como una medida aislada de productividad individual.


### Gestión de usuarios e informes

Las pantallas de administración de usuarios y los informes de proyectos comparten los estilos Akademos definidos en `apps/core/static/core/css/gitlab-statistics-admin.css`. Se conserva la lógica existente de DataTables, permisos y consultas; esta fase modifica la presentación, no introduce métricas ni datos simulados. Los informes distinguen explícitamente la actividad de commits de una evaluación de productividad individual.


## Configuración segura y arranque

El contenedor ya no ejecuta `flush` ni carga fixtures automáticamente: un reinicio no debe borrar ni sobrescribir datos de negocio. Las migraciones y la recolección de estáticos se ejecutan antes de iniciar Daphne.

1. Copia `variables.env.example` a `variables.env` y completa los valores en tu entorno; el archivo real está excluido de Git.
2. Configura obligatoriamente `SECRET_KEY`, `DATABASE_URL` y `REDIS_URL` en producción. Configura también `GITLAB_URL`, `GITLAB_TOKEN` y las variables SMTP cuando correspondan.
3. No reutilices credenciales que hayan estado versionadas. Rótalas en los servicios correspondientes y revisa el historial Git; eliminar un secreto del último commit no lo elimina de commits anteriores.
4. Para crear datos iniciales, ejecuta explícitamente los comandos de carga de fixtures revisados para el entorno; nunca se ejecutan automáticamente al arrancar.

Para desarrollo local se mantiene `project.settings_dev`; su clave por defecto es solo de desarrollo y no debe usarse en despliegues.


## Python y dependencias

- Runtime: Python 3.12 sobre Debian Bookworm.
- Django: 5.2.19 (rama LTS).
- `django-soft-delete`: fijado en 1.0.17 para preservar el esquema histórico `is_deleted`/`deleted_at`; actualizarlo requiere revisar y versionar explícitamente su migración de datos.
- Fuentes de dependencias: `requirements/base.txt` (runtime) y `requirements/dev.txt` (herramientas de desarrollo).
- Lockfiles reproducibles: `requirements/base.lock` y `requirements/dev.lock`, generados con pip-tools e incluyendo hashes SHA-256.
- `requirements.txt` instala el lockfile de runtime; Docker y CI instalan con `--require-hashes`.

Para desarrollo instala `python -m pip install --require-hashes -r requirements/dev.lock` una vez que el workflow haya publicado el lockfile. Para runtime utiliza `python -m pip install --require-hashes -r requirements/base.lock`. No edites los archivos `.lock` manualmente: modifica los archivos fuente y el workflow **Lock Python dependencies** los recompilará, verificará la instalación y publicará los lockfiles en la misma rama. El workflow requiere que GitHub Actions tenga permiso de escritura sobre contenidos del repositorio.


### Servicios Docker

Compose levanta PostgreSQL, Redis, la aplicación ASGI y un worker Celery. Compose espera los healthchecks de PostgreSQL y Redis y ejecuta un servicio único `migrate` para migraciones y `collectstatic` antes de arrancar web, worker y Beat. Así se evita que varios procesos compitan por aplicar migraciones. Celery Beat ejecuta una reconciliación del grupo configurado cada 300 segundos por defecto (ajustable con `GITLAB_SYNC_INTERVAL_SECONDS`); solo se activa si existe `GITLAB_GROUP_ID`.

La configuración Compose requiere `variables.env` con `POSTGRES_DB`, `POSTGRES_USER`, `POSTGRES_PASSWORD`, `DATABASE_URL`, `SECRET_KEY` y `REDIS_URL`. Para despliegues detrás de un proxy, configura también `ALLOWED_HOSTS`, `CSRF_TRUSTED_ORIGINS` y `CORS_ALLOWED_ORIGINS`. Cuando HTTPS esté correctamente terminado en el proxy, habilita `SECURE_COOKIES=True`; si el proxy elimina el header entrante y establece `X-Forwarded-Proto`, configura `TRUST_PROXY_SSL_HEADER=True`. Activa `SECURE_SSL_REDIRECT` y HSTS solo después de validar la ruta HTTPS y los subdominios.

## Inteligencia de equipos: primera base funcional

La nueva capa separa la identidad GitLab de la cuenta local de Django y agrega:

- Grupos GitLab y su jerarquía.
- Usuarios e identidades GitLab, con membresías tanto de grupo como de proyecto.
- Departamentos y equipos organizativos administrados localmente.
- Asignación explícita de identidades GitLab a equipos.
- Estado/checkpoint de sincronización y bandeja durable de webhooks con UUID idempotente.

Configura `GITLAB_URL`, `GITLAB_TOKEN`, `GITLAB_GROUP_ID` y `GITLAB_WEBHOOK_TOKEN`. Ejecuta una sincronización inicial con `python manage.py sync_gitlab_group` (o `--group-id ID`). El endpoint de webhook es `/webhooks/gitlab/`; configura en GitLab el mismo token secreto y limita el endpoint a HTTPS.

La sincronización recorre el grupo configurado, sus subgrupos, proyectos, miembros directos de grupo y miembros directos de cada proyecto. Los webhooks se almacenan antes de encolarse en Celery y disparan una reconciliación completa; Beat ejecuta la misma reconciliación como respaldo periódico. La ingestión incremental granular por tipo de evento y el uso de cursores de API quedan para una siguiente iteración. Los departamentos y equipos no se infieren de los grupos GitLab: son datos organizativos explícitos de la aplicación.


## Sistema visual de la aplicación

Las vistas del workspace comparten la identidad visual Akademos definida en `gitlab-statistics-dashboard.css`: fondo gris azulado `#F1F2F6`, superficies blancas, tipografía grafito y acento dorado `#E49828`. Las pantallas heredadas de administración y reportes reutilizan `gitlab-statistics-admin.css`, que adapta navegación, formularios, tablas, paginación, filtros y estados al mismo sistema visual. Al añadir una opción al menú, utiliza estas hojas compartidas y los componentes `gs-*` existentes; evita introducir paletas o estilos locales divergentes.


### Workspace y vistas funcionales

El menú principal del workspace enlaza a vistas protegidas por autenticación para Dashboard, Usuarios, Proyectos, Actividad, Asignaciones, Alertas, Informes y Configuración. Estas pantallas reutilizan el shell y los componentes visuales compartidos de la página de inicio.

- **Dashboard:** muestra el inventario de proyectos, identidades GitLab, webhooks persistidos y el estado de la última sincronización cuando existen datos.
- **Usuarios:** consulta identidades sincronizadas, estado, última actividad, membresías y asignaciones.
- **Proyectos:** lista los proyectos registrados y enlaza a sus detalles actuales.
- **Actividad:** presenta los eventos webhook persistidos; no representa todavía un historial completo de commits/MR/issues.
- **Asignaciones:** permite consultar y gestionar departamentos, equipos y miembros desde el workspace. Las escrituras requieren permisos `is_staff`.
- **Alertas:** expone errores reales de procesamiento de webhooks y sincronización, sin fabricar alertas por inactividad.
- **Informes:** ofrece comparativas de commits por equipo y contribuidor con filtro de fechas. Las identidades no resueltas se contabilizan por separado; los informes no se presentan como una evaluación de productividad.
- **Configuración:** indica si las variables de integración están configuradas sin exponer tokens ni secretos.

Las vistas no rellenan con datos de demostración las métricas que aún no están implementadas (por ejemplo, tasa de éxito de pipelines o tendencias históricas). Los estados vacíos explican qué integración o datos faltan.


### Filtros y navegación de datos

Las vistas de Usuarios, Proyectos y Actividad admiten búsqueda del lado del servidor y paginación para evitar cargar listados completos en una sola respuesta. Usuarios permite filtrar por estado y buscar por nombre/username; Proyectos busca por nombre o identificador GitLab; Actividad filtra por tipo de evento y por identificadores numéricos de proyecto/autor. Los filtros se conservan al navegar entre páginas.


### Gestión de departamentos, equipos y asignaciones

La vista de Asignaciones permite a usuarios autenticados consultar la estructura organizativa. Las operaciones de escritura están limitadas a usuarios `is_staff` y usan formularios POST protegidos por CSRF:

- Crear departamentos y equipos.
- Asignar identidades GitLab a equipos y definir su rol.
- Reactivar o actualizar una asignación previa sin duplicar la relación única.
- Desactivar asignaciones, equipos o departamentos. La desactivación de un equipo/departamento desactiva también sus asignaciones; no elimina el histórico ni las identidades sincronizadas.

La organización es propiedad de la aplicación y no modifica membresías ni permisos en GitLab. Cada creación, asignación, actualización, retirada o desactivación realizada desde el workspace genera un registro de auditoría con actor, acción, entidad, fecha y cambios relevantes. El modelo no implementa todavía inmutabilidad a nivel de base de datos. El historial reciente se muestra en la vista de Asignaciones y el registro completo está disponible en Django Admin en modo de solo lectura. Las operaciones y su auditoría se ejecutan dentro de la misma transacción.


#### Responsables y asignación de proyectos

Los equipos pueden tener un responsable asociado a una cuenta local de Django. La vista de Asignaciones permite asignar proyectos sincronizados a equipos, consultar esas relaciones y retirarlas sin alterar la membresía ni los permisos en GitLab. Las asignaciones se conservan como registros desactivados para mantener trazabilidad y se registran en la auditoría organizativa.


## Ingesta de contribuciones GitLab

La ingesta de commits normaliza SHA, proyecto, nombre de autor, fechas de autoría/commit y URL. El correo del autor nunca se almacena en claro: se conserva una huella HMAC dependiente de `SECRET_KEY`. La relación con una identidad GitLab queda opcional hasta disponer de una correspondencia inequívoca; no se vinculan personas por coincidencia de nombre.

La primera ejecución consulta los últimos `GITLAB_CONTRIBUTION_BACKFILL_DAYS` días (90 por defecto). Las siguientes usan un cursor por proyecto y una ventana de solapamiento de tres días para tolerar commits tardíos y mantener idempotencia por proyecto + SHA. Beat ejecuta la ingesta cada `GITLAB_CONTRIBUTION_SYNC_INTERVAL_SECONDS` segundos (900 por defecto); los Push Hooks refrescan solo el proyecto afectado. También puede ejecutarse `python manage.py sync_gitlab_contributions`.

**Límites actuales:** el backfill es acotado, no reconstruye toda la historia del grupo; additions/deletions dependen de que GitLab devuelva estadísticas para cada commit; autores no vinculados se conservan como registros sin identidad GitLab. El `user_id` de un Push Hook identifica a quien hizo el push, no necesariamente a quien escribió cada commit, por lo que no se usa como autoría. Consulta [docs/contribution-ingestion.md](docs/contribution-ingestion.md).

### Comparativas de contribuciones (capa de consulta)

El módulo `apps.gitlab.services.contribution_analytics` incorpora `compare_contributors(since, until, project_id=None)`, `compare_teams(since, until, department_id=None, project_id=None)` y `contribution_timeline(since, until, interval='week'|'month')`. La evolución temporal agrupa commits, contribuidores identificados, proyectos, adiciones, eliminaciones y commits sin identidad por semana o mes. Todos usan intervalos temporales semiabiertos (`since <= authored_at < until`), permiten limitar por proyecto y devuelven conteos de commits/proyectos, además del total de commits cuya identidad no está resuelta. La comparación por equipos atribuye actividad únicamente mediante asignaciones activas y explícitas de identidades GitLab a equipos; asignar un proyecto a un equipo no convierte automáticamente a sus autores en miembros de ese equipo.

El workspace expone estas consultas en la vista Informes con un período seleccionable (últimos 30 días por defecto). Esta capa no constituye todavía una API pública ni ofrece exportación. Los autores sin identidad resuelta se contabilizan por separado y no se mezclan con contribuidores identificados. Additions/deletions pueden permanecer vacíos cuando GitLab no devuelve estadísticas; no deben interpretarse como cero. Las métricas describen actividad observada, no productividad individual.

### Resolución verificada de autores y estadísticas de cambios

Los commits se solicitan a GitLab con estadísticas (`with_stats=True`) y se almacenan additions, deletions y total_changes cuando la API los devuelve. La ausencia de estadísticas se conserva como valor nulo; no se interpreta como cero.

La resolución de identidad es explícita: el correo del autor se normaliza y se transforma en HMAC usando `GITLAB_AUTHOR_HASH_KEY` (recomendado) o, si no se configura, `SECRET_KEY`; nunca se almacena el correo original. Un usuario con permisos de administración puede consultar la huella en el registro de commit (solo lectura) y crear una entrada en **GitLab author identity mappings**, asociándola a una identidad GitLab. La asignación registra al administrador que la verificó. Después se ejecuta:

`python manage.py resolve_gitlab_authors`

Esto aplica las asignaciones verificadas a commits ya ingeridos. Los nombres iguales, el usuario que hizo push y otros indicios no verificables nunca se usan para inferir autoría.

**Operación y seguridad:** configura `GITLAB_AUTHOR_HASH_KEY` con un secreto aleatorio independiente y mantenlo estable entre despliegues. Si se cambia, las huellas nuevas no coincidirán con las antiguas; antes de rotarlo se debe planificar la migración de asignaciones verificadas. Si no se configura, se utiliza `SECRET_KEY` como fallback. La pantalla Informes ofrece evolución semanal/mensual además de las comparativas existentes. Las estadísticas de cambios miden volumen de diff, no calidad, complejidad ni productividad.