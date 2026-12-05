# Expediente de pruebas de Joel para Sprint 12

Este expediente reúne ocho registros individuales en la plantilla oficial: CP-S12-SIT-04, CP-S12-CI-01 a CI-04 y CP-S12-OAT-01, OAT-03 y OAT-04. Los Word actualizados están en `casos_entrega/`. El generador es `generate_case_records.py`; las evidencias automatizadas y bitácoras se encuentran en `evidence/sprint-12/`.

## Resultados comprobables

| Caso | Resultado observado | Evidencia |
|---|---|---|
| CP-S12-SIT-04 | 2 pruebas del componente pasan en Jenkins #12 con Mongo simulado. La integración contra Mongo/API reales de QA no se ejecutó. | `evidence/sprint-12/jenkins/build-12/sit-04.xml` |
| CP-S12-CI-01 | Jenkins 8081, build #12, terminó SUCCESS. Suites backend/frontend, gates, lint, build web y validaciones Terraform pasaron; se archivaron XML y manifiesto. | `evidence/sprint-12/jenkins/build-12/` |
| CP-S12-CI-02 | Gate aprobado: impide promover si faltan las aprobaciones humanas requeridas. | `evidence/sprint-12/jenkins/build-12/ci-gates.xml` |
| CP-S12-CI-03 | Huella SHA-256 reproducible para la fixture sintética. | `evidence/sprint-12/jenkins/build-12/ci-gates.xml` y `fixture-hash.txt` |
| CP-S12-CI-04 | Prueba negativa aprobada: el gate detecta un artefacto alterado. No equivale a rollback de QA. | `evidence/sprint-12/jenkins/build-12/ci-gates.xml` |
| CP-S12-OAT-01 | Aprobado en Docker local con datos sintéticos: dump/restore de MongoDB, ocho colecciones y ocho pacientes, hash coincidente, API `/health` y `/ready` en 200 y limpieza de recursos efímeros. | `evidence/sprint-12/oat/CP-S12-OAT-local-summary.md` |
| CP-S12-OAT-03 | Reinicio y recuperación de API locales aprobados; no se revirtió una versión desplegada. Rollback real de QA pendiente. | Bitácora OAT anterior y `qa/sprint-12/oat/operational-checklist.md` |
| CP-S12-OAT-04 | Pendiente de responsable de operaciones: falta fijar RPO/RTO, revisar controles y registrar decisión humana. | `qa/sprint-12/oat/operational-checklist.md` |

## Resumen de Jenkins #12

- Backend: 672 pruebas, 0 fallos y 15 omitidas.
- Frontend: 291 pruebas, 0 fallos.
- Gates de CI: 4 aprobados.
- Terraform 1.17.2: `fmt`, `init`, `validate` y `test`; 3 pruebas Terraform aprobadas. No se ejecutó `apply`.
- Build: `SUCCESS`; SHA registrado en `evidence/sprint-12/jenkins/build-12/source-sha.txt`.
- No hubo despliegue a QA o producción; Jenkins registra `DEPLOY=NO` y UAT del profesor pendiente.
- Repetición frontend local: 290 pruebas pasaron y 1 se omitió; pretest de seguridad 10/10; lint, i18n, build y bundle terminaron correctamente, con advertencias de lint.
- Smoke funcional de QA de solo lectura: el acceso de prueba llegó al tablero y sus indicadores cargaron. La consola del navegador reportó bloqueos de fuentes externas por CSP; no se modificaron registros.
- `terraform validate` local en Windows volvió a fallar al cargar el esquema del proveedor Docker. El build Jenkins #12 había validado Terraform en el contenedor oficial `hashicorp/terraform:1.17.2`.

## Límites y cierre

- OAT se ejecutó en Docker local, con MongoDB/API locales y datos sintéticos. No modifica QA ni producción.
- SIT contra servicios QA, rollback externo, OAT-04 y UAT del profesor siguen pendientes y no se presentan como realizados.
- El build ejecutó el SHA `d09ba6652c4ce14a675c2f920064465d4fed602f`. El árbol de trabajo tenía cambios locales; los documentos no afirman que los cambios estén publicados en Git.
- El resumen de verificación local está en `evidence/sprint-12/verification/verification-20261130.md`. La bitácora cruda OAT permanece local y no se publica porque contiene los documentos completos de datos sintéticos.
- Por esos criterios aún pendientes, Azure #597 y #598 no se deben cerrar únicamente con esta evidencia local.

