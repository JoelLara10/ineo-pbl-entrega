# Evidencia y seguimiento de PBL 32

Historia Azure #433. Tareas #472, #473, #474, #475, #476, #601 y #602. Sprint académico 6 / Azure 12.

| Tarea | Evidencia |
|---|---|
| #472 Análisis y diseño | Matriz rol, idioma, navegador y resolución en qa/sprint-12/selenium/README.md y en el workflow. |
| #473 Automatización | Selenium y pytest sobre React, Flask y MongoDB 7 con contenedor dedicado por combinación. |
| #474 Casos y datos | Fixture sintético exclusivamente local, pruebas de autenticación, permiso negativo, persistencia, PDF y límite de atención cerrada. |
| #475 Integración | Workflow PBL-32 E2E por roles y control final que falla cuando falla la matriz. La configuración como requisito de promoción del repositorio está por confirmar. |
| #476 Validación | Reportes JUnit, capturas y metadatos del build enlazados en campana.json. |
| #601 Ampliación | CP-S12-UI-01 a 04 y recorridos técnicos CP-S12-UAT-01 y 02. Comparación de Analítica 4 contra 4 con fixture sintético. |
| #602 Aceptación | Informe y registros Word. Pasaron las 13 repruebas documentadas de UAT en el entorno de demostración con mongomock. Falta registrar la revisión independiente y el acta de aceptación con el usuario y Joel. |

## Incidencias y reprueba

- Carga de React y nombres de archivos de capturas. En la primera campaña el navegador buscaba el control de idioma antes de que estuviera listo y algunas rutas contenían separadores inválidos para nombres de archivo. Se agregaron esperas e identificadores de evidencia seguros.
- Persistencia. Se ajustó la campaña para usar las rutas vigentes que consume el frontend. Se verificaron atención, diagnóstico y recuperación del PDF en una instancia local de MongoDB real.
- Resolución móvil. Inicialmente la barra lateral podía cubrir acciones de Enfermería. El menú se inicia cerrado en resoluciones móviles; escritorio conserva el menú visible al iniciar.
- Teclado. Se agregó un indicador visible en los campos de acceso. Firefox requirió un tratamiento adicional para el campo de contraseña. Los resultados efectivos constan en la última campaña referenciada.

El entorno usa el motor ligero para Analítica. La validación de Spark real de PBL-14 está en la rama independiente test/sprint-12-jaime-pbl-14.


## Resultado final y trazabilidad

- Candidato 150cfecd9fc9bfe134ef73e768d0385e07d9b583. La matriz con MongoDB real aprobó las 80 ejecuciones. Cero fallos y cero omisiones.
- Las 13 repruebas históricas aprobaron en el mismo workflow, en el entorno de demostración con mongomock. Se adjunta el XML específico.
- Las cuatro fallas previas quedaron en GitHub Actions, ejecución 46344364816. La reprueba transitó por los dos campos en orden mediante Tab, verificó el foco documentado y su indicador visible. Ejecución final 46345917510.
- La comprobación técnica de aceptación fue automatizada. El acta real de aceptación funcional, la revisión independiente y la vinculación del control a la promoción quedan pendientes.
