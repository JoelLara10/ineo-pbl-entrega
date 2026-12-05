# PBL-32 E2E por roles

Azure #433, REQ-16 y REQ-24. T1 #472 diseño; T2 #473 automatización; T3 #474 casos y datos; T4 #475 integración; T5 #476 evidencia; T6 #601 ampliación; T7 #602 campaña y aceptación.

El workflow **PBL-32 E2E por roles** inicia React, Flask y un contenedor MongoDB 7 por combinación. Usa el fixture de testing.seed y la base ineo_test_s12. La selección lightweight permite verificar UI y API en esta campaña. La evidencia previa de Spark real se conserva en la rama de PBL-14.

| Caso | Comprobaciones de la campaña |
|---|---|
| CP-S12-UI-01 | Inicio de sesión por cuatro roles, ruta permitida, autorización API y retorno a login al limpiar la sesión. |
| CP-S12-UI-02 | Diagnóstico válido e inválido, lectura después de recarga y permiso de escritura. Consulta del estudio sintético y total pendiente. |
| CP-S12-UI-03 | Acceso por Tab a usuario y contraseña, indicador de foco y campos dentro del viewport. |
| CP-S12-UI-04 | Chrome y Firefox, español e inglés, anchos solicitados 390 y 1366. El viewport real queda en JSON. |

GitHub Actions instala las dependencias con los comandos del workflow. Con ambos servicios locales arrancados con la misma configuración, ejecutar desde la raíz:

```shell
python -m pytest qa/sprint-12/selenium -q --junitxml=reports/pbl32/junit.xml
```

Variables opcionales PBL32_WEB, PBL32_API, PBL32_BROWSER, PBL32_LANGUAGE, PBL32_WIDTH y PBL32_EVIDENCE. Los dos destinos deben ser loopback. Cada caso obtiene un perfil nuevo. Conservar los artefactos por SHA. El job de control falla si la matriz falla. La protección de ramas o integración con un pipeline de promoción requiere verificación aparte.

## Guion para aceptación

- CP-S12-UAT-01. Enfermería entra al expediente sintético y registra valoración, balance y cuidados. Recargar y comprobar los tres registros, navegación y permisos.
- CP-S12-UAT-02. Administración interpreta datos, unidades y dos períodos de Analítica sobre un fixture conocido y registra los valores observados.
- CP-S12-UAT-03. Repetir los defectos condicionados de los Sprint 10 y 11 con sus identificadores y evidencia de reprueba.
- CP-S12-UAT-04. Registrar candidato, fecha, participante, rol, resultados por paso, incidencias, decisión del usuario y decisión de Joel. Pendiente de ejecución y firma reales.

