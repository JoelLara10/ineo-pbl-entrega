# Cierre operativo Sprint 12

## OAT-04 lista de comprobación

Registrar una sola ejecución real por responsable; no marcar los campos como aprobados antes de obtener la evidencia.

| Control | Evidencia requerida | Resultado real |
|---|---|---|
| Build candidato | SHA Git, número de build Jenkins y manifiesto del artefacto | Pendiente |
| Salud API | Resultado HTTP `/health` y `/ready` en QA | Pendiente |
| Salud web | Ruta raíz y rutas SPA de QA, versión publicada y HTTPS | Pendiente |
| Backup | Identificador del respaldo sintético autorizado, hora, hash y base destino de restauración | Pendiente |
| Recuperación | Integridad comparada, RPO/RTO aprobado y medición observada | Pendiente; fijar objetivos con operaciones |
| Rollback | SHA estable y candidato, aprobación del responsable, smoke tras el cambio | Pendiente; no ejecutado sobre QA/prod |
| Incidentes y riesgos | Tickets vinculados, severidad y responsable | Pendiente |
| Decisión | Aprobador operativo, fecha/hora, decisión y observaciones | Pendiente de revisión humana |

**Regla:** Jenkins puede validar presencia y formato del acta, pero no crear una aprobación. No se autoriza el despliegue a producción con esta lista sin completar y aprobar por operaciones. La aceptación UAT es independiente y la registra el profesor tras probar el producto.

