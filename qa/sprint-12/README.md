# Ejecución técnica Sprint 12 de Joel

Alcance de Joel: CP-S12-SIT-04, CP-S12-CI-01 a CP-S12-CI-04 y CP-S12-OAT-01, CP-S12-OAT-03 y CP-S12-OAT-04. Las pruebas de otras personas no se atribuyen a Joel. El paquete automatiza la revisión de aislamiento de archivos de estudios, las puertas de evidencia, la huella determinista de fixtures, la integridad del candidato y una campaña local con MongoDB real en Docker.

La ejecución de Jenkins requiere que el servicio local esté en línea y que el agente tenga Python/pytest, Node/npm, Terraform y Docker. En Jenkins build #4, pytest, npm, lint, i18n, build y gates se ejecutaron; Terraform falló al cargar el esquema del proveedor local y el proceso de Jenkins no pudo usar Docker. La campaña OAT se ejecutó por separado en Docker local con datos sintéticos. No se hizo despliegue a Render/Vercel ni se usaron cuentas o datos productivos.

## Herramientas y comandos

Desde la raíz del repositorio, en PowerShell:

```powershell
.\.venv\Scripts\python.exe -m pytest backend/api_hospital/tests/test_sprint12_sit_joel.py ci/test_sprint12_gate.py -q
terraform -chdir=qa/sprint-12/infrastructure fmt -check -recursive
terraform -chdir=qa/sprint-12/infrastructure init -backend=false -input=false
terraform -chdir=qa/sprint-12/infrastructure validate
terraform -chdir=qa/sprint-12/infrastructure test
```

La suite Docker de OAT se ejecuta solo si Docker Desktop está iniciado:

```powershell
.\.venv\Scripts\python.exe qa/sprint-12/oat/run_oat.py
```

Terraform crea solamente una base de pruebas MongoDB sobre `127.0.0.1:27122`, bajo el nombre `ineo-test-s12-joel`. Revisa el plan antes de aplicar. La campaña de Compose usa un proyecto único por ejecución, MongoDB en `127.0.0.1:27121` y API en `127.0.0.1:5022`; si arranca correctamente, limpia únicamente los contenedores y el volumen de ese proyecto efímero al terminar. Los reportes no contienen datos clínicos reales ni el archivo comprimido del respaldo.

## Interpretación de resultados

- SIT-04 tuvo 2 pruebas de componente en Jenkins contra mongomock. La integración real con Mongo/API de QA sigue pendiente.
- CI-02 a CI-04 pasaron en Jenkins build #4 (4 pruebas de gate en total). CI-01 dejó XML y manifiesto, pero el build completo quedó UNSTABLE por Terraform y acceso a Docker del agente.
- OAT-01 pasó en una ejecución local separada: dump/restore de Mongo real en Docker, ocho colecciones/ocho pacientes, huellas coincidentes y smoke `/health`/`/ready` 200. La evidencia está en `evidence/sprint-12/oat/ineo-oat-s12-20261130031653/oat-sprint12.log`.
- OAT-03 solo ensayó reinicio y salud de la misma API aislada. No revirtió una versión desplegada, ni QA, Render o Vercel.
- OAT-04 es una lista de verificación y una decisión operativa pendiente; no se autoaprueba.

## Aprobaciones y promoción

La promoción está deshabilitada de forma predeterminada. `ci/sprint12_gate.py approval-gate` bloquea la promoción si falta cualquier aceptación configurada, evidencia identificable, aprobador o fecha ISO. No guardes contraseñas, tokens, información personal o respaldos en las evidencias. Los umbrales de RPO/RTO deben ser fijados por operaciones antes de afirmar recuperación aprobada.

