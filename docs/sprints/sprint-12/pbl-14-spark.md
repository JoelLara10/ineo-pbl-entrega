# PBL-14 · Regresión de endpoints Spark

Historia Azure #295, Sprint 12. Requisitos REQ-10 y REQ-14.

## Análisis y diseño (#367, #368)

La API Flask publica resultados, estados, ejecuciones, resumen, opciones y
revisiones bajo `/api/v1/spark`. El servidor distingue solicitudes sin sesión
(401), roles sin permisos (403), solicitudes inválidas (400) y fallos de
persistencia (503). Un trabajo aceptado responde 202. El estado final se
consulta por GET, que responde 200 tanto al completar como al fallar el trabajo.

La regresión amplía `backend/api_hospital/tests/test_spark_contract.py` y usa
los esquemas publicados en `contracts/v1/api.schema.json`. Incluye:

- Ejecución, estado y resultado de cada tipo de análisis.
- Fuente vacía para cada tipo, con estado completado, resultado no disponible y
  colecciones JSON vacías.
- Opciones sin áreas y con áreas repetidas o inválidas.
- Acceso sin autenticación y con roles sin permisos para cada ruta y verbo.
- Fallos de persistencia con código HTTP, esquema JSON y mensaje sanitizado.

El cliente Flask ejecuta las rutas y el middleware reales con los datos
sintéticos de `tests/conftest.py`. MongoDB se sustituye por mongomock y el
ejecutor se controla para reproducir las transiciones de estado. Esta campaña
acredita el contrato HTTP en aislamiento. El SIT requiere MongoDB y Spark reales.

## Implementación y validación (#369, #370, #371)

Desde `backend/api_hospital`, con las dependencias de la aplicación y
`requirements-test.txt` instaladas, ejecutar:

```powershell
git rev-parse HEAD
python -m pytest tests/test_spark_contract.py tests/test_spark_engine.py tests/test_analysis_tools.py -q --junitxml=pbl14-regression.xml
```

Registrar el SHA exacto, las versiones, el entorno y el XML de la ejecución
en el expediente de la campaña. Los registros Word por caso, la revisión
cruzada, la integración real en QA y la aceptación funcional humana requieren
evidencia y responsables del equipo antes del cierre.
