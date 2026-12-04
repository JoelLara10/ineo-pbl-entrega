# Evidencia técnica de cierre PBL 14

Fecha de la verificación local 28 de noviembre de 2026, America/Mexico_City.

| Comprobación | Resultado |
|---|---|
| Frontend QA | El bundle index-DO3rbshg.js carga api-C5AKfJNB.js, que configura https://ineo-pbl-entrega.onrender.com. El registro Vercel del proyecto ineo-web-qa ya documentado corresponde a c49d5ee. |
| Salud de API QA | GET /health devolvió HTTP 200. |
| Sin sesión | GET /api/v1/spark/overview devolvió HTTP 401. |
| Cuenta de prueba aportada | El inicio de sesión devolvió HTTP 200 y GET /api/v1/spark/overview con esa sesión devolvió HTTP 403. El nombre exacto del rol efectivo queda por verificar. Se conservaron únicamente los estados HTTP. |
| Regresión local | SHA ece0ca45171ed6d588380c197e7c7754d1d63186. 153 aprobadas con Python 3.14 y base sintética mongomock. Evidencia Regresion-cierre-PBL-14.xml. |
| Spark en CI | 12 aprobadas en el commit de integración 94a8cfa del PR #189. No se encontró ejecución de CI para 1f96373 ni c49d5ee en la consulta por commit. |
| SIT local | Docker Compose no pudo iniciarse porque la tubería docker_engine no estaba disponible. La integración con MongoDB real sigue sin evidencia de esta campaña. |

El host api-clinica-jx4m.onrender.com figura como producción en docs/deployment/ramas-y-ambientes.md. La prueba de acceso se hizo contra el host configurado en el bundle de ineо-web-qa. Para iniciar análisis y validar datos, exportaciones o comparaciones falta verificar en Render el SHA y que la base de QA tenga el fixture sintético. La revisión y la aceptación siguen a cargo de los participantes propuestos.
