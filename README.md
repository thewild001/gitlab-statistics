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

## Interfaz y sistema visual

La interfaz de GitLab Statistics utiliza una identidad visual inspirada en la aplicación Akademos:

- **Color principal:** ámbar/dorado (`#E49828`), reservado para acciones y elementos destacados.
- **Superficies:** blanco (`#FFFFFF`) sobre un fondo gris azulado claro (`#F1F2F6`).
- **Texto:** grafito (`#263247`) y gris secundario (`#718096`).
- **Componentes:** tarjetas con bordes discretos, radios moderados y sombras suaves.
- **Responsive:** navegación adaptable a pantallas pequeñas, con preferencia por movimiento reducido y enlace para saltar al contenido principal.

La hoja de estilos de esta identidad se encuentra en `apps/core/static/core/css/gitlab-statistics-dashboard.css`. El dashboard distingue los datos disponibles de las métricas que aún requieren sincronización; no presenta valores ficticios como métricas reales.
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
- Dependencias de ejecución: `requirements/base.txt`; `requirements.txt` es el punto de entrada para instalaciones de runtime.
- Herramientas de desarrollo y CI: `requirements/dev.txt`.

Para desarrollo instala `python -m pip install -r requirements/dev.txt`. Para la imagen de producción se instalan solo las dependencias de runtime. Las versiones de las bibliotecas auxiliares se mantienen dentro de rangos compatibles y el pipeline valida la resolución efectiva; cualquier incompatibilidad deberá corregirse antes del despliegue.
