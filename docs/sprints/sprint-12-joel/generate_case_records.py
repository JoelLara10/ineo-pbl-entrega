"""Generate Joel's Sprint 12 test records from the team's official Word form."""
from __future__ import annotations

from datetime import datetime
from pathlib import Path
import sys

from docx import Document

ROOT = Path(__file__).resolve().parents[3]
TEMPLATE = Path(__file__).with_name("template") / "Plantilla_Registro_Prueba_OftalCore.docx"
OUTPUT = Path(__file__).with_name("casos_entrega")

CASES = [
    {
        "id": "CP-S12-SIT-04", "kind": "SIT", "title": "Aislamiento de resultados entre estudios",
        "task": "PBL-42-T6 #598", "story": "PBL-42 #516", "requirement": "Aislamiento por examen y control de acceso a resultados; REQ-27 / PBL-42.",
        "objective": "Comprobar que el endpoint no revela el archivo, contenido ni metadatos de un resultado asociado a otro examen y que un rol sin permiso no puede descargarlo.",
        "criteria": "El resultado de otro examen devuelve 404 sin bytes/ID; un rol sin acceso devuelve 403; el resultado propio solo se sirve al rol autorizado.",
        "steps": ["Crear el escenario con la fixture de estudios sintéticos 990 y 991.", "Solicitar desde el examen 990 un nombre de archivo ligado exclusivamente al examen 991.", "Repetir la descarga con un rol enfermería que no está autorizado; revisar código, cuerpo y datos."] ,
        "expected": ["Fixture aislada y dos IDs distintos.", "404; sin contenido ni identificador ajeno en la respuesta.", "403; sin bytes del archivo."] ,
        "actual": ["Jenkins #12 ejecutó las dos pruebas del componente con Flask test client y Mongo simulado.", "404 y sin contenido sensible; aserción aprobada.", "403 y sin bytes; aserción aprobada."],
        "evidence": "evidence/sprint-12/jenkins/build-12/sit-04.xml; backend/api_hospital/tests/test_sprint12_sit_joel.py. SIT con Mongo/API reales de QA aún no ejecutado.",
        "status": "Componente aprobado en Jenkins #12; integración SIT contra servicios reales de QA pendiente.",
        "limitations": "MongoDB fue mongomock; no se verificó integración con MongoDB real ni sistema QA. No se usaron expedientes reales.",
        "tool": "Jenkins #12; pytest; Flask test client; mongomock; fixture sintética. Dos pruebas de componente aprobadas; QA real pendiente.",
    },
    {
        "id": "CP-S12-CI-01", "kind": "CI", "title": "Ejecución integrada de la suite crítica",
        "task": "PBL-42-T5 #597", "story": "PBL-42 #516", "requirement": "CI-01; ejecutar suite crítica, producir reportes y bloquear promoción si falta un resultado.",
        "objective": "Configurar el Jenkinsfile de Sprint 12 para correr la suite completa de API, pruebas frontend, lint, build web, Terraform y OAT sintética, dejando XML y manifiesto.",
        "criteria": "Build Jenkins real con SHA, resultados JUnit de las etapas requeridas, lint/build exitosos y artefactos archivados; ninguna etapa crítica omitida.",
        "steps": ["Revisar el Jenkinsfile-sprint12 y parámetros del agente.", "Ejecutar el job OftalCore en Jenkins 8081 con RUN_REAL_OAT habilitado.", "Verificar estados de etapa, XML y manifiesto archivados contra el SHA."] ,
        "expected": ["Job dedicado y etapas configuradas.", "Todas las etapas críticas ejecutadas en agente limpio.", "Build y artefactos persistentes enlazados a la tarea Azure."],
        "actual": ["Jenkins 8081 ejecutó el job OftalCore-Joel-Sprint12, build #12, asociado al SHA d09ba6652c4ce14a675c2f920064465d4fed602f.", "Backend: 672 pruebas, 0 fallos y 15 omitidas; frontend: 291 pruebas reportadas, sin fallos en JUnit. En la repetición local: 290 pasaron y 1 se omitió; 10 pruebas de seguridad de globs pasaron. Los gates CI, i18n, lint, build y bundle también pasaron; lint dejó advertencias preexistentes.", "El build #12 terminó SUCCESS y archivó XML JUnit, manifiesto y estado de promoción. Terraform 1.17.2 ejecutó fmt, init, validate y test (3 pruebas Terraform aprobadas en el contenedor). La validación de Terraform en Windows se volvió a bloquear al cargar el proveedor. No hubo despliegue a QA/producción."],
        "evidence": "http://localhost:8081/job/OftalCore-Joel-Sprint12/12/; evidence/sprint-12/jenkins/build-12/backend-regression.xml; frontend-junit.xml; ci-gates.xml; sit-04.xml; web-manifest.json; source-sha.txt; promotion-status.txt; evidence/sprint-12/verification/verification-20261130.md. OAT local: evidence/sprint-12/oat/CP-S12-OAT-local-summary.md.",
        "status": "Pipeline #12 y repetición local aprobados con advertencias de CSP en el smoke web; despliegue bloqueado intencionalmente hasta SIT de servicios QA y aprobaciones operativas/UAT.",
        "limitations": "Los casos OAT locales usan datos sintéticos. No se desplegó a QA/prod. OAT-03 externo, OAT-04 humano, SIT con servicios QA y UAT del profesor siguen pendientes.",
        "tool": "Jenkins Declarative Pipeline 8081; pytest; Vitest; npm; Terraform 1.17.2 en contenedor Linux; Docker Compose local.",
    },
    {
        "id": "CP-S12-CI-02", "kind": "CI", "title": "Bloqueo cuando falta aceptación humana",
        "task": "PBL-42-T5 #597", "story": "PBL-42 #516", "requirement": "CI-02; impedir promoción sin aceptación UAT/OAT verificable.",
        "objective": "Probar que el gate rechaza una promoción cuando faltan las aceptaciones reales y que Jenkins no crea decisiones por sí solo.",
        "criteria": "El validador termina distinto de cero con explicación de faltantes; solo permite validar un expediente con aprobador, fecha y evidencia; nunca despliega automáticamente.",
        "steps": ["Crear aprobación vacía en un archivo temporal de prueba.", "Solicitar al gate CP-S12-OAT-04 y UAT-01.", "Crear un expediente sintético válido en temp para probar formato, sin guardarlo como aprobación del sprint."] ,
        "expected": ["Entrada vacía; sin afectación al repositorio.", "El gate bloquea ambos casos sin decisión.", "El formato válido del test unitario se acepta como fixture, no como evidencia real."],
        "actual": ["Prueba pytest aislada.", "El caso negativo produce ValueError 'Promoción bloqueada'; prueba aprobada.", "Fixture sintética del test aceptada por el validador; no se guardó como aprobación real."],
        "evidence": "evidence/sprint-12/jenkins/build-12/ci-gates.xml; ci/test_sprint12_gate.py::test_cp_s12_ci_02_*; ci/sprint12_gate.py.",
        "status": "Aprobado en Jenkins build #12; el gate bloquea promoción si faltan aceptaciones reales.",
        "limitations": "No se cargó una aprobación de operaciones ni UAT real y no se ejecutó despliegue.",
        "tool": "pytest, Python 3.14.6 y JSON temporal sintético.",
    },
    {
        "id": "CP-S12-CI-03", "kind": "CI", "title": "Repetibilidad de fixture por huella SHA-256",
        "task": "PBL-42-T5 #597", "story": "PBL-42 #516", "requirement": "CI-03; reejecución con mismo SHA/fixture conserva resultado funcional.",
        "objective": "Comprobar que el fixture sintético se serializa de forma canónica y genera la misma huella si no cambian los datos.",
        "criteria": "Dos cálculos consecutivos sobre los mismos datos producen la misma huella SHA-256 y un cambio real de contenido produce una huella distinta.",
        "steps": ["Leer qa/sprint-12/fixtures/synthetic-s12.json.", "Calcular dos veces la huella con orden de claves canónico.", "Cambiar un dato solo en una fixture temporal y comparar las huellas."] ,
        "expected": ["Fixture JSON validada.", "Huella idéntica.", "Huella distinta tras modificar el contenido."],
        "actual": ["Fixture sintética revisada; sin PII.", "Las dos huellas coinciden; prueba aprobada.", "La huella cambia al alterar el dato; prueba aprobada."],
        "evidence": "evidence/sprint-12/jenkins/build-12/ci-gates.xml; evidence/sprint-12/jenkins/build-12/fixture-hash.txt; ci/test_sprint12_gate.py::test_cp_s12_ci_03_synthetic_fixture_hash_is_reproducible.",
        "status": "Aprobado en Jenkins build #12.",
        "limitations": "La huella por sí sola no demuestra equivalencia de un build ni de una ejecución en servicios QA.",
        "tool": "Python hashlib SHA-256, JSON canónico y pytest.",
    },
    {
        "id": "CP-S12-CI-04", "kind": "CI", "title": "Rechazo de manifiesto anterior alterado",
        "task": "PBL-42-T5 #597", "story": "PBL-42 #516", "requirement": "CI-04; escenario negativo debe bloquear la promoción ante integridad rota.",
        "objective": "Validar que el verificador de release anterior rechaza un archivo cuyo hash ya no coincide con el manifiesto.",
        "criteria": "El manifiesto intacto verifica; tras modificar el artefacto, el validador termina con error y la prueba interpreta el rechazo como resultado esperado.",
        "steps": ["Crear un artefacto 'stable' y su hash en un directorio pytest temporal.", "Verificar el artefacto previo; esperar una coincidencia.", "Alterar el archivo; volver a verificar y exigir que se rechace."] ,
        "expected": ["Artefacto temporal sin publicación.", "Hash coincide.", "Hash distinto detectado y gate negativo aprobado."],
        "actual": ["La verificación inicial acepta un archivo.", "Integridad aceptada; aserción aprobada.", "El cambio de bytes produce ValueError; promoción rechazada; aserción aprobada."],
        "evidence": "evidence/sprint-12/jenkins/build-12/ci-gates.xml; ci/test_sprint12_gate.py::test_cp_s12_ci_04_tampered_previous_release_is_rejected.",
        "status": "Aprobado en Jenkins build #12; la prueba negativa valida el manifiesto, no simula rollback de QA.",
        "limitations": "Simulación de integridad local, no rollback de Render o Vercel.",
        "tool": "Python hashlib y pytest; manifiesto JSON sintético.",
    },
    {
        "id": "CP-S12-OAT-01", "kind": "OAT", "title": "Respaldo y restauración MongoDB sintético",
        "task": "PBL-42-T6 #598", "story": "PBL-42 #516", "requirement": "OAT-01; restaurar copia aislada, verificar integridad y ejecutar smoke API.",
        "objective": "Crear respaldo comprimido de ineo_test_s12, restaurarlo a otra base aislada, comparar contenido y validar disponibilidad de la API.",
        "criteria": "Dump/restore con herramientas Mongo reales, SHA de contenido igual antes/después, fixture presente y /health y /ready=200. RPO/RTO requieren objetivos ratificados.",
        "steps": ["Confirmar Docker Engine y levantar Compose de Sprint 12.", "Crear mongodump temporal y restaurar en ineo_test_s12_restore.", "Comparar colecciones/huellas y probar salud API; limpiar el proyecto efímero y conservar el log."] ,
        "expected": ["Docker y puertos dedicados disponibles.", "Base secundaria restaurada sin pérdida de fixture.", "Huella igual; health/readiness 200; recursos efímeros eliminados."],
        "actual": ["Docker Compose levantó MongoDB 7 y la API con fixture sintética aislada; /health y /ready devolvieron 200.", "mongodump/mongorestore copiaron ocho colecciones y ocho pacientes; SHA-256 de origen y restauración coincidió.", "La API se reinició, pasó smoke de salud y el script retiró contenedores/volumen efímeros."],
        "evidence": "evidence/sprint-12/oat/CP-S12-OAT-local-summary.md; evidence/sprint-12/verification/verification-20261130.md; qa/sprint-12/oat/run_oat.py.",
        "status": "OAT-01 aprobado en Docker local con datos sintéticos. RPO/RTO y QA externo pendientes.",
        "limitations": "MongoDB/API reales de QA no se usaron; no se midió el RPO/RTO aprobado por operaciones. No se tocó QA ni producción.",
        "tool": "MongoDB Database Tools en Docker; Docker Compose; curl/HTTP; script Python.",
    },
    {
        "id": "CP-S12-OAT-03", "kind": "OAT", "title": "Rollback de candidato con smoke de salud",
        "task": "PBL-42-T6 #598", "story": "PBL-42 #516", "requirement": "OAT-03; rollback candidato estable, hash, smoke web/API y control de integridad.",
        "objective": "Validar primero el rollback solo en el entorno local aislado y confirmar que la versión estable mantiene rutas/servicios; no cambiar QA/prod sin autorización.",
        "criteria": "SHA estable y candidato registrados, rollback aplicado en entorno permitido, rutas /health y /ready en 200 e integridad de datos comprobada sin pérdida.",
        "steps": ["Acordar versión estable y candidato con operaciones.", "Ejecutar rollback en el entorno de QA aprobado y guardar SHA/artefactos.", "Ejecutar smoke de rutas y comparar datos; registrar decisión."],
        "expected": ["Hashes de ambas versiones aprobados.", "Rollback observable en QA y ligado al build.", "Rutas sanas; integridad de DB confirmada; evidencia archivada."],
        "actual": ["Jenkins build #12 generó manifiesto del candidato y registró su SHA; no se proporcionó SHA estable aprobado para rollback.", "En Compose local se reinició la misma API y /health y /ready volvieron a 200; eso es recuperación por reinicio, no rollback de versión.", "QA/Render/Vercel permanecieron intactos; falta smoke externo tras una reversión aprobada."],
        "evidence": "evidence/sprint-12/jenkins/build-12/web-manifest.json; evidence/sprint-12/oat/CP-S12-OAT-local-summary.md; qa/sprint-12/oat/operational-checklist.md.",
        "status": "Ensayo local de reinicio aprobado; rollback real a versión estable pendiente.",
        "limitations": "El helper de hash prueba integridad del manifiesto, no acredita un rollback real ni pérdida aceptable.",
        "tool": "Docker Compose y smoke HTTP definidos; no ejecutados por falta de motor local.",
    },
    {
        "id": "CP-S12-OAT-04", "kind": "OAT", "title": "Cierre operativo y decisión de liberación",
        "task": "PBL-42-T6 #598", "story": "PBL-42 #516", "requirement": "OAT-04; revisión de salud, backup/restore, rollback, versiones y decisión operativa.",
        "objective": "Preparar el acta para que el responsable de operaciones documente la decisión basada en evidencia real.",
        "criteria": "Checklist completo con build/SHA, monitoreo, respaldo/recuperación, RPO/RTO acordados, riesgos, revisor y decisión/fecha reales.",
        "steps": ["Revisar qa/sprint-12/oat/operational-checklist.md.", "Completar evidencias técnicas reales de QA con responsable operativo.", "Registrar aprobar/rechazar con nombre, fecha, comentarios y enlace a incidentes."],
        "expected": ["Lista trazable.", "Cada control tiene evidencia comprobable.", "Decisión humana explícita; sin autoaprobación de Jenkins."],
        "actual": ["Checklist creado; Jenkins build #12 (SUCCESS) y OAT-01 local se registraron con evidencia.", "RPO/RTO no fijados; QA real y rollback siguen pendientes.", "Decisión operativa no emitida; campo queda pendiente."],
        "evidence": "qa/sprint-12/oat/operational-checklist.md; Azure #598.",
        "status": "Pendiente de responsable operativo; no se inventó decisión ni firma.",
        "limitations": "La UAT del profesor es una aceptación funcional separada; no sustituye OAT-04.",
        "tool": "Checklist de operaciones, Azure y evidencias de Jenkins #12; QA/OAT externo cuando estén disponibles.",
    },
]


def set_cell(cell, text: str) -> None:
    paragraphs = cell.paragraphs
    if not paragraphs:
        paragraphs = [cell.add_paragraph()]
    first = paragraphs[0]
    runs = first.runs
    if runs:
        runs[0].text = text
        for run in runs[1:]:
            run.text = ""
    else:
        first.add_run(text)
    for paragraph in paragraphs[1:]:
        for run in paragraph.runs:
            run.text = ""


def set_paragraph(paragraph, text: str) -> None:
    if paragraph.runs:
        paragraph.runs[0].text = text
        for run in paragraph.runs[1:]:
            run.text = ""
    else:
        paragraph.add_run(text)


def build(case: dict) -> Path:
    doc = Document(TEMPLATE)
    set_paragraph(doc.paragraphs[0], f"Registro de prueba {case['id']}")
    set_paragraph(doc.paragraphs[1], case["title"])
    set_paragraph(
        doc.paragraphs[2],
        "Versión 1.2  |  30 de noviembre de 2026  |  Registro Sprint 12",
    )
    set_paragraph(
        doc.paragraphs[3],
        "Registro de ejecución preparado con resultados observados en esta sesión. "
        "Los casos aprobados, fallidos y bloqueados se identifican por separado. "
        "Las capturas de Jenkins/QA, las revisiones y las aceptaciones humanas "
        "se mantienen pendientes cuando no existe evidencia real.",
    )
    tables = doc.tables

    ident = [
        f"{case['id']} — {case['title']}", case["kind"],
        "Sprint académico 6 / Azure 12 · 21 nov–4 dic 2026",
        f"{case['requirement']} {case['story']}",
        f"{case['story']} · {case['task']} · https://dev.azure.com/utvt1/INEO-Enfermeria/_workitems/edit/{'598' if 'T6' in case['task'] or case['kind'] == 'SIT' else '597'}",
        "Responsable: Joel Alejandro Lara Rodríguez. Ejecución automatizada local realizada por Codex en esta sesión.",
        "Jaime Díaz González; revisor asignado en Azure, revisión aún pendiente.",
        "Fecha efectiva según XML JUnit o bitácora OAT; zona America/Mexico_City cuando aplica.",
        "ineo-pbl-entrega · codex/sprint-12-joel · SHA ejecutado d09ba6652c4ce14a675c2f920064465d4fed602f; cambios locales sin commit publicado.",
        "Jenkins 8081, OftalCore-Joel-Sprint12 build #12 SUCCESS; JUnit/logs enlazados en evidencia.",
    ]
    for i, value in enumerate(ident, 1):
        set_cell(tables[0].rows[i].cells[1], value)

    prep = [
        case["objective"],
        "Plan: 21 nov–4 dic 2026. Jenkins #12 ejecutado el 29 nov 2026 (America/Mexico_City); OAT local final registrado el 30 nov 2026 UTC. Casos externos pendientes.",
        "Jenkins Windows local y contenedor Linux oficial de Terraform; OAT con Docker Compose, MongoDB/API locales y datos sintéticos. No se conectó a base productiva.",
        "Jenkins 8081; Python/pytest, Node/Vitest/npm; Terraform 1.17.2 en contenedor Linux; Docker Engine 29.9.3 para OAT local.",
        "Fixture sintética qa/sprint-12/fixtures/synthetic-s12.json; sin datos de pacientes reales ni credenciales.",
        "Repositorio en rama de Sprint 12; ejecución pytest local. Para OAT real: Docker Engine, puertos dedicados y Docker Compose.",
        case["criteria"],
    ]
    for i, value in enumerate(prep, 1):
        set_cell(tables[1].rows[i].cells[1], value)

    steps = case["steps"]
    for i in range(1, 4):
        idx = min(i - 1, len(steps) - 1)
        set_cell(tables[2].rows[i].cells[0], str(i))
        set_cell(tables[2].rows[i].cells[1], steps[idx])
        set_cell(tables[2].rows[i].cells[2], case["expected"][idx])
        set_cell(tables[2].rows[i].cells[3], case["actual"][idx])
        set_cell(tables[2].rows[i].cells[4], f"E0{i}")

    screenshot_note = ("No hay captura de pantalla de una ejecución en Jenkins/QA para este caso. "
                       "No se genera ni reutiliza una imagen como si fuera evidencia. Consultar archivo original indicado.")
    for table in (tables[3], tables[4]):
        set_cell(table.rows[1].cells[0], screenshot_note)
        set_cell(table.rows[1].cells[1], f"Origen: {case['evidence']}\nEstado: {case['status']}")
    set_cell(tables[4].rows[3].cells[0], "JUnit XML / bitácora / configuración")
    set_cell(tables[4].rows[3].cells[1], case["evidence"])
    set_cell(tables[4].rows[4].cells[0], "Capturas adicionales")
    set_cell(tables[4].rows[4].cells[1], "Pendientes de obtener en el job o entorno real; no simuladas.")

    outcome = [
        case["status"], case["criteria"],
        "Sin defecto nuevo confirmado en las ejecuciones automatizadas reportadas. La falta de evidencia externa/humana está registrada por separado; si una repetición encuentra defecto, crear Bug en Azure.",
        "Código de prueba/automatización del sprint en el árbol local; no hay PR/commit publicado todavía.",
        "Reprueba pendiente solo para los alcances externos/humanos: SIT con QA real, rollback de QA, OAT-04 y UAT del profesor.",
        case["limitations"],
    ]
    for i, value in enumerate(outcome, 1):
        set_cell(tables[5].rows[i].cells[1], value)
    set_cell(tables[6].rows[1].cells[1], "Jaime Díaz González (asignado); fecha, observaciones y decisión: pendiente.")
    set_cell(tables[6].rows[2].cells[1], "No aplica a este caso técnico; UAT del profesor queda pendiente y separada.")
    set_cell(tables[6].rows[3].cells[1], "OAT: responsable operativo y aceptación pendientes." if case["kind"] == "OAT" else "No aplica a este caso; no sustituye OAT ni UAT.")
    set_cell(tables[6].rows[4].cells[1], "Pendiente de cierre real; no firmado.")
    set_cell(tables[7].rows[1].cells[1], case["tool"])
    set_cell(tables[7].rows[2].cells[1], case["evidence"])
    set_cell(tables[7].rows[3].cells[1], "No ejecutado en esta campaña; no se afirma resultado de seguridad.")
    set_cell(tables[7].rows[4].cells[1], "Sin análisis SonarQube asociado a esta ejecución.")
    set_cell(tables[7].rows[5].cells[1], "No aplica a los casos asignados de Sprint 12.")
    set_cell(tables[7].rows[6].cells[1], "Jenkins #12 ejecutó terraform fmt, init, validate y test en hashicorp/terraform:1.17.2; 3 pruebas Terraform aprobaron. Sin apply.")
    set_cell(tables[7].rows[7].cells[1], "Jenkins #12 aprobó dos pruebas de componente con DB simulada. SIT real con API + MongoDB de QA sigue pendiente.")
    set_cell(tables[7].rows[8].cells[1], "UAT del profesor pendiente; no se atribuye aceptación.")
    set_cell(tables[7].rows[9].cells[1], "Ver caso y limitaciones. La decisión OAT-04 requiere a operaciones.")

    doc.core_properties.title = f"{case['id']} {case['title']}"
    doc.core_properties.subject = "Registro de prueba Sprint 12 OftalCore"
    doc.core_properties.author = "Joel Alejandro Lara Rodríguez"
    target = OUTPUT / f"{case['id']}_Sprint12.docx"
    doc.save(target)
    return target


def main() -> None:
    if not TEMPLATE.is_file():
        raise SystemExit(f"Falta la plantilla oficial: {TEMPLATE}")
    OUTPUT.mkdir(parents=True, exist_ok=True)
    for case in CASES:
        print(build(case))


if __name__ == "__main__":
    main()

