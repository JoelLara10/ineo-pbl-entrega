# Estado de cierre de PBL 14

Verificación del 29 de noviembre de 2026, America/Mexico_City. Historia Azure #295 y tareas #367 a #371.

| Criterio | Evidencia y estado |
|---|---|
| Identidad de QA | El informe de Render identifica el despliegue Live dep-dc5rj8u1egvs73d1khm0 del backend QA, SHA c49d5eece3ae495903b307c9a6f77c82d0902e3f. /health y /ready respondieron 200. |
| Cuatro análisis en QA | El informe y los JSON adjuntos registran cuatro ejecuciones completadas con motor lightweight. La procedencia sintética de los datos remotos sigue sin acreditarse. |
| Permisos en QA | La auditoría registra inicio de sesión 200 y Analítica 403 para una cuenta existente de rol enfermero. La cuenta del fixture local no existe en QA remoto. |
| Fixture y MongoDB real | La comprobación local inició un MongoDB 8.2.3 dedicado, ligado a loopback, y cargó un fixture sintético nuevo. Se verificaron 8 pacientes, 8 atenciones, 4 abiertas, 4 cerradas, 8 signos vitales y media de FC 82.5 lpm. |
| API y persistencia local | El código ece0ca45171ed6d588380c197e7c7754d1d63186 se ejecutó con Flask y MongoDB real. El área PRUEBA quedó disponible. Sin sesión, Enfermería y administración recibieron 401, 403 y 200. Los cuatro análisis filtrados por PRUEBA respondieron 202, llegaron a completed y devolvieron 8 resultados cada uno. Motor lightweight. Véase [reporte JSON](PBL14-Mongo-real-lightweight.json). |
| Spark real y SIT | El XML histórico acredita 12 pruebas de Spark real sobre el merge de prueba del PR #189. Falta ejecutar Spark real con MongoDB y fixture sintéticos sobre el candidato. El servicio Render auditado tiene aproximadamente 512 MiB y el motor seleccionado fue lightweight. |
| QAT y UAT | Pendientes el dictamen independiente y la aceptación funcional. El expediente incluye los formatos y guiones. La auditoría tampoco acredita por sí sola validación de interfaz, comparación y exportaciones con el fixture. |

## Integridad

El ZIP entregado contiene nueve archivos listados en SHA256SUMS.txt y los nueve hashes coincidieron. El PDF externo coincide byte por byte con el PDF dentro del ZIP. Este expediente conserva el resumen sin redistribuir los adjuntos originales de la auditoría.

- SHA-256 del ZIP: 09FB72055F19F045F4EE5B6249FE2071E5E1A17D433E92603868DF77C3AF35EA
- SHA-256 del PDF: 1EF662D30A73C8D3FD4CC68754195E584FAB7D0345295930E394A50857F17AA6

La comprobación local solo escribió en la instancia sintética dedicada, que se detuvo al terminar. El entorno Render compartido conserva su base y su configuración. La historia permanece abierta hasta acreditar la campaña del candidato y las decisiones humanas.
