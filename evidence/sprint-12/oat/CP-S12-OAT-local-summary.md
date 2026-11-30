# Resumen de evidencia OAT local Sprint 12

Ejecución observada el 30 de noviembre de 2026. ID: `ineo-oat-s12-20261130060835`. SHA probado: `d09ba6652c4ce14a675c2f920064465d4fed602f`.

- **Resultado:** comprobaciones técnicas locales aprobadas.
- Docker Engine 29.9.3 levantó MongoDB 7 y la API aislada usando únicamente fixtures sintéticas.
- La fixture incluyó ocho colecciones y ocho pacientes sintéticos. El dump se restauró en otra base; la huella SHA-256 coincidió.
- `/health` y `/ready` respondieron HTTP 200 antes y después del reinicio de la API.
- Docker Compose eliminó el contenedor, la red y el volumen exclusivos de esta ejecución.
- No se conectó a la base real de QA, Render ni producción. OAT-03 no es un rollback de release; OAT-04 sigue pendiente de la decisión de operaciones.

La bitácora cruda se conserva localmente para diagnóstico y no se incluye en el repositorio porque contiene el volcado completo de datos de prueba.

