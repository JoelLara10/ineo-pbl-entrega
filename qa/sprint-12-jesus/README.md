# Sprint académico 6 / Azure Sprint 12 — Jesús

Automatización y evidencia de los ocho casos asignados a Jesús Alejandro Diaz Serafin.

## Casos

- `CP-S12-SAST-01`: Quality Gate del candidato.
- `CP-S12-SAST-02`: dependencias y secretos.
- `CP-S12-SAST-03`: verificación de correcciones.
- `CP-S12-OAT-02`: reinicio controlado con monitoreo.
- `CP-S12-SIT-01`: integración real UI/API/Spark/MongoDB.
- `CP-S12-SIT-03`: escritura fallida sin confirmación falsa.
- `CP-S12-UI-03`: teclado y vistas de 390 y 1366 px.
- `CP-S12-UI-05`: errores de formulario anunciables.

## Ejecución

```bat
py -3.11 -m venv .venv-sprint12
.venv-sprint12\Scripts\python.exe -m pip install -r qa\sprint-12-jesus\requirements.txt
copy qa\sprint-12-jesus\.env.example qa\sprint-12-jesus\.env
```

Complete `.env` con credenciales de Jenkins y servicios de QA. No agregue secretos al repositorio.

```bat
.venv-sprint12\Scripts\python.exe -m pytest qa\sprint-12-jesus -v --junitxml=qa\sprint-12-jesus\reports\sprint12-jesus.xml
```

Las pruebas que requieren SonarQube, MongoDB, Spark, Docker o credenciales terminan como `SKIPPED` cuando la dependencia no está disponible. Esto significa **Bloqueada**, no Aprobada.

## Evidencias

Jenkins debe archivar `reports/**/*`, `screenshots/**/*` y `logs/**/*`. Cada documento Word se completa después de ejecutar con SHA, build, fecha `America/Mexico_City`, resultado real y revisión de Joel Alejandro Lara Rodriguez.
