# Guion UAT de Analítica de OftalCore

PBL-14, Azure #295, tareas #370 y #371. Sprint académico 6, Azure 12.

Antes de comenzar, Joel coordina la sesión y confirma al usuario administrativo y al revisor técnico. Registrar fecha, hora, navegador, URL, SHA del frontend y backend, y el identificador del fixture sintético. Usar una cuenta autorizada y una cuenta sintética de Enfermería. Anotar el resultado y la evidencia por cada paso.

| Paso | Acción | Criterio de aceptación |
|---|---|---|
| 1 | Entrar como administrativo y abrir Analítica general, Actividad diaria, Analítica clínica y Patrones en los datos. Ejecutar cada análisis con el fixture acordado. | Cada análisis llega a completado y muestra indicadores coherentes con el fixture. Registrar fecha de resultado y nombre del análisis. |
| 2 | Filtrar por un área y un rango de fechas conocidos. Comparar dos períodos equivalentes con datos distintos. | La selección se conserva y los totales y variaciones coinciden con el fixture. |
| 3 | Seleccionar un período válido sin registros y probar también un rango incompleto. | Se informa la ausencia de resultados para el primero y se explica cómo corregir el segundo. |
| 4 | Inspeccionar las gráficas y descargar los formatos CSV, SVG y PNG disponibles. Abrir cada archivo. | Las gráficas son legibles. Los archivos abren y corresponden al análisis y a los filtros activos. |
| 5 | Cerrar sesión y volver a la ruta de Analítica. Repetir con el usuario sintético de Enfermería. | Sin sesión se requiere autenticación. Enfermería no ve resultados ni puede iniciar análisis. Registrar HTTP 401 y 403 si se observa la respuesta de API. |
| 6 | Registrar incidencias y la decisión del usuario y del responsable de producto. | Cada escenario crítico aprobado, sin defectos altos o críticos abiertos, con decisión real fechada y trazable. |

Conservar capturas y exportaciones únicamente del fixture sintético. En las evidencias públicas ocultar credenciales, tokens y datos personales. Si el ambiente o el fixture no están confirmados, registrar el paso como bloqueado.

## Acta

- Fecha y zona horaria
- Usuario funcional y rol
- Responsable de producto
- Revisor técnico independiente
- SHA del frontend y del backend
- Fixture y resultados por paso
- Incidencias, responsables y fecha acordada de reprueba
- Decisión funcional y enlace al acta real
