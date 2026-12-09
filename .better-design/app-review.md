# Revisión de interfaz — migración Tailwind

## Alcance inspeccionado
- Dashboard ejecutivo.
- Workspace: usuarios, proyectos, actividad, asignaciones, alertas, informes y configuración.
- Detalle de proyecto.
- Informes personalizados de proyecto y actividad.

## Cambios derivados de la revisión
- Consolidada la navegación principal en `gitlab/_sidebar.html`; los informes y vistas de workspace comparten el mismo componente.
- Reducido el texto descriptivo repetitivo de las áreas del dashboard para mejorar escaneo y jerarquía.
- Aclarados términos visibles: «Workspace» pasa a «Espacio de trabajo», «Token de acceso» a «Credencial de acceso a GitLab» y estados abreviados de actividad a etiquetas en español.
- Añadidos nombres accesibles a enlaces dinámicos hacia perfiles y ramas GitLab.
- Los informes personalizados dejan de heredar el chrome de Django Admin y comparten el shell del producto.

## Evaluación de diseño
- Dirección: SaaS B2B de analítica de ingeniería, minimalismo funcional y dashboard data-dense; paleta de marca ámbar/grafito y superficies neutras.
- Jerarquía: una métrica principal en el dashboard; el resto de KPIs son secundarios. No se inventan tendencias ni comparaciones que el backend no suministra.
- Interacción: skip link, landmarks semánticos, `aria-current`, foco visible, formularios etiquetados, targets táctiles de 44px y `prefers-reduced-motion`.
- Datos: tablas con encabezados semánticos, overflow contenido y estilos propios sin clases Bootstrap.

## Estado de validación
- Revisión de comprensión de textos: dashboard y reportes personalizados sin hallazgos bloqueantes; se corrigieron los términos ambiguos identificados.
- Estructura de dashboard: revisión de fuente completada; el proyecto usa templates Django propios, no un kit de componentes instalados.
- Revisión visual por navegador: pendiente. No se dispuso de una instancia ejecutable ni capturas a 390, 1440 y 1728px.
- Inspección de espaciado: solicitada, pero requiere captura renderizada; no se reportan medidas como si hubieran sido observadas.
- Validación técnica: pendiente de la ejecución final del build Docker en GitHub Actions. La sintaxis del script Bash pasó `bash -n`; esto no sustituye el build real.

## Riesgos y límites
- El shell migrado cubre las vistas operativas GitLab y los informes personalizados. Django Admin estándar y plantillas auxiliares heredadas fuera de este flujo permanecen independientes.
- `modern-web-guidance` no pudo ejecutarse con `npx` en este entorno sin salida de red; no se inventaron IDs ni citas de guías.
- En la copia `my-skills`, `ui-ux-pro-max/scripts` y `ui-ux-pro-max/data` son archivos de texto que apuntan a una ruta externa ausente en el árbol GitHub consultado. Por ello no se ejecutó `search.py --design-system`; se aplicaron las reglas disponibles en `SKILL.md` y la revisión de diseño de Better Design. Hay que restaurar el paquete completo de la skill para ejecutar su generador de diseño.

## Próximos controles antes de merge
1. Confirmar build Docker multi-arquitectura en Actions.
2. Renderizar las vistas en 390, 768, 1024, 1440 y 1728px.
3. Probar navegación completa con teclado, formularios, filtros, paginación y reportes.
4. Ejecutar pruebas Django y verificar que `collectstatic` incluya `core/css/tailwind.min.css`.
