# Entrega de Jesús — Sprint académico 6 / Azure Sprint 12

## Alcance confirmado en Azure

- PBL-35: 5 puntos, tareas #487 a #491.
- PBL-36: 5 puntos, tareas #492 a #496, #580 y #603.
- Revisor de los casos de Jesús: Joel Alejandro Lara Rodriguez.

## Casos incluidos

| Caso | Tipo | Estado inicial |
|---|---|---|
| CP-S12-SAST-01 | SAST / QAT | Pendiente |
| CP-S12-SAST-02 | SAST / seguridad | Pendiente |
| CP-S12-SAST-03 | SAST / reprueba | Pendiente |
| CP-S12-OAT-02 | OAT | Pendiente |
| CP-S12-SIT-01 | SIT | Pendiente |
| CP-S12-SIT-03 | SIT negativa | Pendiente |
| CP-S12-UI-03 | UI / accesibilidad | Pendiente |
| CP-S12-UI-05 | UI / accesibilidad | Pendiente |

Los Word no contienen capturas inventadas. Jenkins debe generar los reportes y las imágenes reales antes de cambiar un caso a Aprobado.

## Archivos principales

- `Jenkinsfile-sprint12-jesus`
- `qa/sprint-12-jesus/`
- `docs/sprints/sprint-12-jesus/`

## Siguiente ejecución

1. Crear una rama de Jesús desde `develop`.
2. Configurar en Jenkins las credenciales de SonarQube y MongoDB QA.
3. Usar `Jenkinsfile-sprint12-jesus` como Script Path.
4. Ejecutar primero SAST y UI; después SIT y OAT en ambientes aislados.
5. Descargar JUnit, JSON, logs y capturas; completar los ocho Word con SHA y build.
6. Solicitar la revisión de Joel y mantener ambas firmas como Pendiente hasta que ocurra.
