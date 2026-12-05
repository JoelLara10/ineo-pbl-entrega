# Verificación adicional Sprint 12

Fecha: 30 de noviembre de 2026. Rama de trabajo local: `codex/sprint-12-joel`. SHA base probado: `d09ba6652c4ce14a675c2f920064465d4fed602f`.

## Pruebas repetidas

- **Frontend:** `npm test -- --reporter=dot` terminó con 290 pruebas aprobadas y 1 omitida. El pretest de seguridad de globs pasó 10/10.
- **Calidad frontend:** `npm run lint`, `npm run check:i18n` y `npm run build:check` terminaron con código 0. Lint informó advertencias `no-unused-vars` y una regla `unicorn`; no se corrigieron en este sprint porque no bloquean el build y corresponden a código fuera del alcance de Joel.
- **Terraform local Windows:** `fmt -check` e `init` pasaron. `validate` volvió a fallar al obtener el esquema del proveedor `kreuzwerker/docker` por RPC. Esto no contradice Jenkins #12, que validó con Terraform 1.17.2 dentro del contenedor oficial y pasó `fmt`, `init`, `validate` y `test` (3 pruebas).
- **OAT local:** la ejecución `ineo-oat-s12-20261130060835` terminó aprobada. MongoDB/API efímeros usaron fixture sintética; backup/restore coincidió por SHA-256; `/health` y `/ready` respondieron 200 antes y después del reinicio de API. Compose retiró el contenedor, volumen y red efímeros.
- **QA web, smoke de solo lectura:** el login de la cuenta de pruebas llegó al tablero y los indicadores cargaron tras el primer render. DevTools reportó recursos de fuentes externos bloqueados por CSP (`font-src`/`style-src`). No se crearon ni editaron registros. No se conservó captura de esta verificación.

## Alcance aún no acreditado

- No se ejecutó SIT contra la API y MongoDB reales de QA; las pruebas de aislamiento corrieron con base simulada.
- OAT-03 cubre reinicio/recuperación en Docker local, no rollback de una versión desplegada en QA.
- OAT-04 requiere una decisión y firma reales del responsable de operaciones, que no se inventan.
- El smoke funcional es una ejecución técnica en la cuenta de pruebas; no se registra como aceptación del profesor.
- Jenkins sigue mostrando el build #12 como última ejecución exitosa. No se pudo poner en cola un build nuevo desde la consola sin sesión de Jenkins.

