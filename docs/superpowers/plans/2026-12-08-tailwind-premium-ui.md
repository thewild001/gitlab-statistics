# Plan — migración de interfaz a Tailwind CSS v4

## Alcance
Migrar el shell y las vistas operativas GitLab a Tailwind CSS v4; retirar Bootstrap/MDB de las vistas activas de producto y de los informes personalizados; conservar Django, la lógica de negocio y la administración estándar.

## Tareas
1. Definir y documentar el sistema visual, estructura de navegación, tokens, accesibilidad y reglas de las skills.
2. Añadir CSS de entrada Tailwind v4 con fuentes Django explícitas, tokens de marca y salida estática minificada.
3. Añadir compilador standalone fijado a 4.3.5 y etapa Docker multi-stage que verifique checksum y copie únicamente el CSS generado al runtime.
4. Crear layout base Tailwind con viewport, skip link, topbar accesible, tipografía y bloques Django compatibles.
5. Migrar dashboard, workspace y detalle de proyecto al layout nuevo; conservar variables de contexto, URLs, formularios, tablas, paginación y scripts funcionales.
6. Retirar referencias Bootstrap/MDB y JS Bootstrap de los informes personalizados; adaptar sus estilos a clases de producto.
7. Revisar referencias residuales a Bootstrap/MDB, rutas estáticas, rutas Django y compatibilidad de templates.
8. Ejecutar pruebas Django, validación de CSS Tailwind y build Docker; revisar el diff y abrir PR sin fusionar.

## Criterios de aceptación
- Las vistas GitLab operativas no cargan Bootstrap ni MDB.
- Tailwind se compila en build y el runtime Django solo sirve CSS estático; no hay Play CDN.
- Las vistas mantienen nombres de contexto, endpoints, CSRF, filtros y paginación.
- Navegación accesible, foco visible, skip link y layout adaptable.
- Build de Docker y pruebas Django pasan.
