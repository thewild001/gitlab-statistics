# Sistema visual — GitLab Statistics

## Objetivo
Unificar la experiencia de las vistas operativas de GitLab Statistics en una interfaz SaaS B2B premium, centrada en inteligencia de ingeniería. La migración sustituye Bootstrap/MDB en las vistas de producto por Tailwind CSS v4, sin migrar Django ni introducir un SPA.

## Principios
- Una única estructura de aplicación: skip link, topbar, navegación lateral, encabezado contextual, contenido y pie opcional.
- Jerarquía visual por contraste, peso tipográfico, espacio y posición; el color de acento no debe competir con los datos.
- Interfaces orientadas a datos: filtros y acciones antes de tablas; paginación y recuentos después.
- Densidad cómoda para escritorio, adaptación real a móvil, sin scroll horizontal global.
- Navegación semántica con landmarks, foco visible y controles accesibles por teclado.
- Estados explícitos: carga, vacío, error, éxito, datos parciales y sincronización.
- No inferir productividad individual a partir de conteos de commits.

## Identidad visual
- Acento: `#E49828`; acento fuerte: `#A85E00`; acento suave: `#FFF3DF`.
- Fondo: `#F1F2F6`; superficies: `#FFFFFF`; texto principal: `#263247`; texto secundario: `#526074`; bordes: `#E7E9EF`.
- Semánticos: éxito `#159B69`, advertencia `#C98218`, peligro `#D94B4B`.
- Tipografía: Roboto servido desde los archivos locales del proyecto, con fallback de sistema; números tabulares para métricas.
- Radio base: 12–14px; sombras discretas; evitar glassmorphism, gradientes decorativos y elevación excesiva.
- Iconografía: Font Awesome existente durante la migración; no usar emojis como iconos.

## Stack y compilación
- Fuente Tailwind: `frontend/tailwind.css`; salida compilada: `apps/core/static/core/css/tailwind.min.css` (generada, no versionada).
- Tailwind CSS v4.3.5 standalone CLI, versión fijada.
- CSS generado y servido como estático Django; no usar Play CDN en producción.
- No introducir Node/npm al runtime Python. La compilación ocurre en una etapa de build Docker separada.
- Las plantillas Django son las fuentes escaneadas por Tailwind; las clases dinámicas deben expresarse con clases completas y literales para que el escáner pueda detectarlas.

## Estructura de vistas
1. Shell común: `apps/core/templates/base/layout_base_tailwind.html`.
2. Dashboard: resumen ejecutivo y acceso a las áreas de trabajo.
3. Workspace: usuarios, proyectos, actividad, asignaciones, alertas, informes y configuración comparten el shell y los patrones de página.
4. Detalle de proyecto: misma navegación y jerarquía del workspace.
5. Informes personalizados: comparten el shell y la navegación del workspace; Django Admin estándar permanece independiente y no se modifica.

## Componentes y contratos
- PageHeader: eyebrow, título, descripción breve y acciones contextuales.
- Sidebar/NavItem: enlaces reales, estado activo, aria-current y skip link global.
- StatCard/KPI: etiqueta, valor principal, contexto y semántica; no decorar métricas sin significado.
- DataCard: título, descripción opcional, acciones y contenido.
- FilterBar: filtros etiquetados, botón primario y limpieza visible.
- DataTable: encabezados semánticos, filas hover discretas, overflow contenido y alternativa móvil.
- EmptyState/StatusPill/Pagination: mensajes accionables y estado no dependiente solo del color.

## Responsive y accesibilidad
- Breakpoints de validación: 375, 768, 1024 y 1440px.
- Objetivos táctiles mínimos de 44px; campos móviles con texto de 16px.
- Contraste de texto normal mínimo 4.5:1; focus-visible claro.
- Respetar `prefers-reduced-motion`; animaciones de interacción de 150–300ms.
- No ocultar controles críticos en hover ni usar divs clicables en lugar de enlaces/botones.

## No objetivos
- No migrar Django a React/Vue ni convertir la aplicación en SPA.
- No cambiar modelos, reglas analíticas, endpoints o contratos de negocio por razones visuales.
- No eliminar la administración estándar de Django.
