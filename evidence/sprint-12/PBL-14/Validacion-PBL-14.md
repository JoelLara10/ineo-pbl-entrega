# Validación de Analítica y trazabilidad de PBL 14

## Regresión automatizada

El [job de Spark real](https://github.com/JoelLara10/ineo-pbl-entrega/actions/runs/46208732269/job/141177356776) aprobó 12 casos, con cero fallos, errores u omisiones. Se ejecutó en Ubuntu con Python 3.12.16, Java 17 y PySpark 4.2.1. El log identifica el checkout efectivo como 94a8cfaf36430a4592d166edcd48c52c2b7c86d0, merge de prueba del PR #189. El SHA de origen de la ejecución es 92286fa0c180e48a2e1fb637b64748f1cb591f93.

El [XML de origen](https://github.com/JoelLara10/ineo-pbl-entrega/actions/runs/46208732269/artifacts/15289170075) se conserva en PBL-14-spark-CI-46208732269.xml. Su SHA-256 es fb3107b7a099a55cbd85bd6c93bddbce469be2c28f474226d8ad9a5a3d0c8c36.

El commit PBL-14 ece0ca45171ed6d588380c197e7c7754d1d63186 diverge del checkout de CI. La prueba satisfactoria acredita el motor y el fixture del PR #189. El historial de fallos en Windows con Python 3.14 sigue en el expediente. Se conserva PySpark 4.2.1 por corresponder al job exitoso.

## Despliegues y validación funcional

- Vercel publicó el SHA c49d5eece3ae495903b307c9a6f77c82d0902e3f en el entorno Production de ineo-web-qa. El [registro de GitHub](https://github.com/JoelLara10/ineo-pbl-entrega/deployments) identifica el despliegue 8138717242 y su estado satisfactorio.
- El despliegue 8140042546 corresponde a una vista previa de ineo-web-qa con el commit documental 2f2b52b93e6e30c15df0e44c86c53a95effdfb26.
- La URL de clinica-ocular pertenece a un proyecto Vercel distinto. El SHA del backend Render y el fixture sintético remoto están por acreditar. La consulta a /health de Render agotó su tiempo de espera.
- Los PR #189 y #190 reportan los cuatro análisis, filtros, comparación, gráficas, exportaciones y controles de acceso. Sus descripciones se conservan como antecedentes. La comprobación directa previa de QA observó las cuatro secciones con resultados disponibles.
- El guion UAT de este expediente recoge los pasos y criterios para repetir las comprobaciones sobre un candidato identificado y con datos sintéticos. La revisión técnica y la decisión UAT requieren registro de los participantes reales.

Los registros Word previos documentan las corridas locales. Esta evidencia incorpora el resultado de CI y la trazabilidad de despliegues sin sustituir los reportes de esas corridas.
