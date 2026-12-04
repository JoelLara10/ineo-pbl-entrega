from copy import deepcopy
from datetime import date
from pathlib import Path
from shutil import copy2

from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.table import WD_CELL_VERTICAL_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches, Pt, RGBColor


ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "docs" / "sprints" / "sprint-12-jesus"
CASES_OUT = OUT / "casos_prueba"
TEMPLATE = ROOT / "docs" / "sprints" / "sprint-12-joel" / "template" / "Plantilla_Registro_Prueba_OftalCore.docx"

EXECUTOR = "Jesus Alejandro Diaz Serafin"
REVIEWER = "Joel Alejandro Lara Rodriguez"
SPRINT = "Sprint académico 6 / Azure Sprint 12"
PERIOD = "21 de noviembre al 4 de diciembre de 2026"
WEB = "https://ineo-web-qa.vercel.app/login"
API = "https://api-clinica-jx4m.onrender.com"
REPO_URL = "https://github.com/JoelLara10/ineo-pbl-entrega"

CASES = [
    {
        "id": "CP-S12-SAST-01", "type": "SAST / QAT", "pbl": "PBL-35 / PBL-36-T6 (#580)",
        "name": "Quality Gate final del candidato", "tool": "SonarQube",
        "objective": "Analizar web y API sobre un SHA identificable y verificar el Quality Gate acordado.",
        "criterion": "Quality Gate en estado OK y reporte del análisis enlazado al SHA y build.",
        "steps": ["Ejecutar el escaneo SonarQube para web y API.", "Consultar el estado del Quality Gate.", "Archivar JSON, URL del análisis, SHA y build."],
    },
    {
        "id": "CP-S12-SAST-02", "type": "SAST / seguridad", "pbl": "PBL-35 / PBL-36-T6 (#580)",
        "name": "Dependencias, código y secretos", "tool": "Bandit, pip-audit, npm audit y escáner de secretos",
        "objective": "Detectar vulnerabilidades de dependencias, hallazgos de código y secretos expuestos.",
        "criterion": "Sin hallazgos críticos o altos sin resolver; reportes originales archivados.",
        "steps": ["Ejecutar Bandit sobre el backend.", "Ejecutar pip-audit y npm audit con los lockfiles.", "Ejecutar el escáner de secretos y clasificar hallazgos."],
    },
    {
        "id": "CP-S12-SAST-03", "type": "SAST / reprueba", "pbl": "PBL-35 / PBL-36-T6 (#580)",
        "name": "Corrección verificada", "tool": "SonarQube y trazabilidad Git",
        "objective": "Reejecutar el análisis después de corregir defectos sin ocultarlos con exclusiones artificiales.",
        "criterion": "Defectos trazados al commit correctivo, análisis final aprobado y fallo original conservado.",
        "steps": ["Registrar SHA del fallo y defecto.", "Aplicar corrección en una rama.", "Reejecutar sobre un SHA nuevo y comparar los reportes."],
    },
    {
        "id": "CP-S12-OAT-02", "type": "OAT", "pbl": "PBL-36 / PBL-36-T6 (#580)",
        "name": "Reinicio con monitoreo", "tool": "Docker Compose, scripts y monitoreo",
        "objective": "Interrumpir la API únicamente en un entorno aislado, hacer visible la falla y medir la recuperación.",
        "criterion": "La interrupción genera señal visible y el servicio recupera salud dentro del umbral acordado.",
        "steps": ["Confirmar autorización y salud inicial.", "Detener el contenedor de API y comprobar la señal de falla.", "Reiniciar, medir recuperación y conservar el registro."],
    },
    {
        "id": "CP-S12-SIT-01", "type": "SIT", "pbl": "PBL-36 / PBL-36-T7 (#603)",
        "name": "Integración extremo a extremo", "tool": "pytest, API real, Spark y MongoDB",
        "objective": "Crear datos clínicos sintéticos y comprobar consistencia entre API, persistencia y UI.",
        "criterion": "IDs, totales y permisos coinciden en las capas reales; no se aceptan mocks como SIT.",
        "steps": ["Crear paciente, atención y turno por la API de QA.", "Consultar MongoDB y el proceso Spark reales.", "Verificar los mismos datos y permisos en la UI."],
    },
    {
        "id": "CP-S12-SIT-03", "type": "SIT negativa", "pbl": "PBL-36 / PBL-36-T7 (#603)",
        "name": "Escritura fallida", "tool": "pytest, API real y MongoDB aislado",
        "objective": "Comprobar el comportamiento cuando la persistencia real no está disponible durante una escritura.",
        "criterion": "Error controlado, sin confirmación falsa y sin persistencia parcial.",
        "steps": ["Preparar el entorno aislado y volver no disponible MongoDB.", "Enviar una escritura sintética.", "Verificar respuesta de error, UI y ausencia de registro parcial."],
    },
    {
        "id": "CP-S12-UI-03", "type": "UI / accesibilidad / compatibilidad", "pbl": "PBL-36 / PBL-36-T7 (#603)",
        "name": "Teclado y vista móvil", "tool": "Selenium WebDriver",
        "objective": "Recorrer formularios con teclado en anchos de 390 y 1366 píxeles.",
        "criterion": "Foco visible, etiquetas asociadas y acciones accesibles sin recorte ni desplazamiento horizontal.",
        "steps": ["Abrir la pantalla en 390 px y recorrerla con Tab.", "Repetir en 1366 px.", "Guardar capturas y registrar orden de foco, etiquetas y desbordamientos."],
    },
    {
        "id": "CP-S12-UI-05", "type": "UI / accesibilidad", "pbl": "PBL-36 / PBL-36-T7 (#603)",
        "name": "Errores de formulario anunciables", "tool": "Selenium, axe-core y lector de pantalla",
        "objective": "Enviar formularios incompletos y verificar asociación, foco y anuncio de los errores.",
        "criterion": "Cada mensaje identifica el campo, es anunciado y puede corregirse sin perder el foco.",
        "steps": ["Enviar un formulario incompleto con teclado.", "Ejecutar axe-core y recorrer los errores.", "Realizar verificación humana con lector de pantalla y conservar evidencia."],
    },
]


def set_cell(cell, text):
    cell.text = text
    cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.TOP
    for paragraph in cell.paragraphs:
        for run in paragraph.runs:
            run.font.name = "Arial"
            run.font.size = Pt(9)


def configure(doc, title):
    sec = doc.sections[0]
    sec.top_margin = Inches(0.65)
    sec.bottom_margin = Inches(0.65)
    sec.left_margin = Inches(0.7)
    sec.right_margin = Inches(0.7)
    styles = doc.styles
    styles["Normal"].font.name = "Arial"
    styles["Normal"].font.size = Pt(10)
    styles["Title"].font.name = "Arial"
    styles["Title"].font.size = Pt(18)
    styles["Title"].font.color.rgb = RGBColor(31, 78, 121)
    footer = sec.footer.paragraphs[0]
    footer.text = f"OftalCore — {title} — Versión 2.0"
    footer.alignment = WD_ALIGN_PARAGRAPH.CENTER


def add_title(doc, title, subtitle=None):
    p = doc.add_paragraph(style="Title")
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.add_run(title)
    if subtitle:
        q = doc.add_paragraph(subtitle)
        q.alignment = WD_ALIGN_PARAGRAPH.CENTER


def add_table(doc, headers, rows, widths=None):
    table = doc.add_table(rows=1, cols=len(headers))
    table.style = "Table Grid"
    for i, header in enumerate(headers):
        set_cell(table.rows[0].cells[i], header)
        for run in table.rows[0].cells[i].paragraphs[0].runs:
            run.bold = True
    for row in rows:
        cells = table.add_row().cells
        for i, value in enumerate(row):
            set_cell(cells[i], str(value))
    return table


def case_doc(case):
    target_dir = CASES_OUT / case["id"]
    target_dir.mkdir(parents=True, exist_ok=True)
    target = target_dir / f'{case["id"]}_{case["type"].split()[0]}_PENDIENTE.docx'
    copy2(TEMPLATE, target)
    doc = Document(target)
    configure(doc, case["id"])
    doc.paragraphs[0].text = f'{case["id"]} — {case["name"]}'
    doc.paragraphs[1].text = f'Registro de prueba {case["type"]} de OftalCore'
    doc.paragraphs[2].text = f'Versión 2.0 — {SPRINT} — Estado: Pendiente'
    doc.paragraphs[3].text = (
        "Documento preparado con el alcance oficial de Azure. La ejecución y las evidencias reales deben "
        "incorporarse desde Jenkins antes de cambiar el estado. No contiene resultados inventados."
    )
    t0 = doc.tables[0]
    values = [
        f'{case["id"]} — {case["name"]}', case["type"], SPRINT,
        "REQ-18" if "SAST" in case["id"] else "REQ-20 y REQ-24",
        case["pbl"], EXECUTOR, REVIEWER, "Pendiente; zona America/Mexico_City",
        f"{REPO_URL}; rama y SHA pendientes de ejecución", "Jenkins job/build pendiente",
    ]
    for row, value in zip(t0.rows[1:], values):
        set_cell(row.cells[1], value)
    set_cell(t0.rows[7].cells[0], "Revisor distinto del autor\n(nombre y rol)")
    t1 = doc.tables[1]
    prep = [
        case["objective"], f"Planeación: {PERIOD}; ejecución real pendiente",
        f"Web QA: {WEB}\nAPI QA: {API}\nServicios aislados cuando corresponda",
        case["tool"] + "; versiones exactas pendientes del build",
        "Datos sintéticos; nunca datos clínicos reales ni contraseñas en el documento",
        "Dependencias y credenciales de Jenkins configuradas; limpieza posterior obligatoria",
        case["criterion"],
    ]
    for row, value in zip(t1.rows[1:], prep):
        set_cell(row.cells[1], value)
    t2 = doc.tables[2]
    for row, action in zip(t2.rows[1:], case["steps"]):
        set_cell(row.cells[1], action)
        set_cell(row.cells[2], case["criterion"])
        set_cell(row.cells[3], "Pendiente de ejecución")
        set_cell(row.cells[4], "Se generará en Jenkins")
    for table_index in (3, 4):
        for row in doc.tables[table_index].rows[1:]:
            if "Insertar" in row.cells[0].text:
                set_cell(row.cells[0], "Evidencia visual pendiente de la ejecución real")
                set_cell(row.cells[1], "No se inserta una imagen de ejemplo porque no acredita el caso.")
    t5 = doc.tables[5]
    results = [
        "Pendiente", "Aún no existe medición; ejecutar el caso en Jenkins.",
        "Sin defecto registrado antes de la ejecución.", "Pendiente de resultado.",
        "Pendiente; conservar el fallo original si se requiere reprueba.",
        "No se declara aprobado sin reporte, capturas, SHA y build verificables.",
    ]
    for row, value in zip(t5.rows[1:], results):
        set_cell(row.cells[1], value)
    t6 = doc.tables[6]
    review = [
        f"{REVIEWER}\nFirma: Pendiente",
        "No aplica, salvo que el caso requiera aceptación humana adicional.",
        "Pendiente de decisión operativa real." if case["id"].startswith("CP-S12-OAT") else "No aplica.",
        "Pendiente de ejecución y revisión.",
    ]
    for row, value in zip(t6.rows[1:], review):
        set_cell(row.cells[1], value)
    doc.add_heading("Ejecutado y revisado", level=1)
    add_table(doc, ["Ejecutado por (nombre y firma)", "Revisado por (nombre y firma)"], [[
        f"{EXECUTOR}\nFirma: Pendiente", f"{REVIEWER}\nFirma: Pendiente"
    ]])
    doc.save(target)
    return target


def new_doc(title, subtitle=None):
    doc = Document()
    configure(doc, title)
    add_title(doc, title, subtitle)
    return doc


def assignments_doc():
    doc = new_doc("Asignaciones de Jesús — Sprint académico 6", "Azure Sprint 12, OftalCore, versión web QA 2.0")
    doc.add_paragraph(
        f"{EXECUTOR} tiene 10 puntos: PBL-35 (5) y PBL-36 (5). El periodo del sprint es {PERIOD}. "
        "La revisión cruzada corresponde a Joel Alejandro Lara Rodriguez."
    )
    doc.add_heading("Historias asignadas", level=1)
    add_table(doc, ["Historia", "Puntos", "Alcance", "Tareas Azure"], [
        ["PBL-35", "5", "Seguridad: autenticación, roles, entradas, archivos, dependencias y encabezados.", "#487 a #491"],
        ["PBL-36", "5", "Accesibilidad, compatibilidad, vistas responsivas y PWA.", "#492 a #496, #580 y #603"],
    ])
    doc.add_heading("Tareas", level=1)
    tasks = [
        ("PBL-35-T1 #487", "Analizar alcance, riesgos, datos, herramientas y criterios."),
        ("PBL-35-T2 #488", "Programar fixtures, scripts y automatización."),
        ("PBL-35-T3 #489", "Construir casos positivos, negativos, límites y permisos."),
        ("PBL-35-T4 #490", "Integrar pruebas con módulos y flujo reales."),
        ("PBL-35-T5 #491", "Ejecutar, corregir, repruebar y conservar evidencia."),
        ("PBL-36-T1 #492", "Analizar accesibilidad, compatibilidad y PWA."),
        ("PBL-36-T2 #493", "Programar fixtures, scripts y automatización."),
        ("PBL-36-T3 #494", "Construir casos y datos sintéticos."),
        ("PBL-36-T4 #495", "Integrar pruebas con módulos y flujo reales."),
        ("PBL-36-T5 #496", "Ejecutar, corregir y registrar resultados."),
        ("PBL-36-T6 #580", "Implementar OAT-02 y SAST-01 a SAST-03."),
        ("PBL-36-T7 #603", "Ejecutar SIT-01, SIT-03, UI-03 y UI-05; corregir y publicar."),
    ]
    add_table(doc, ["Tarea", "Entregable"], tasks)
    doc.add_heading("Casos formales", level=1)
    add_table(doc, ["ID", "Tipo", "Nombre", "Estado inicial"], [[c["id"], c["type"], c["name"], "Pendiente"] for c in CASES])
    target = OUT / "Asignaciones_Jesus_Sprint_Academico_6_Azure_12.docx"
    doc.save(target)
    return target


def plan_doc():
    doc = new_doc("Plan de pruebas de Jesús", f"{SPRINT} — OftalCore web QA 2.0")
    doc.add_heading("Objetivo", level=1)
    doc.add_paragraph("Demostrar seguridad, integración real, accesibilidad y recuperación operativa con resultados trazables a un SHA y un build de Jenkins.")
    doc.add_heading("Ambientes y enlaces", level=1)
    add_table(doc, ["Elemento", "Valor"], [["Web QA", WEB], ["API QA", API], ["Repositorio", REPO_URL], ["Zona horaria", "America/Mexico_City"]])
    doc.add_heading("Matriz de ejecución", level=1)
    add_table(doc, ["Caso", "Tipo", "Herramientas", "Criterio"], [[c["id"], c["type"], c["tool"], c["criterion"]] for c in CASES])
    doc.add_heading("Reglas de evidencia", level=1)
    for item in [
        "Un Word por caso con resultado real, fechas, ambiente, SHA, build y archivos originales.",
        "SIT usa servicios reales; una simulación no se registra como aprobada.",
        "OAT solo interrumpe un entorno aislado con autorización explícita.",
        "Las capturas deben proceder de la ejecución real y tener pie explicativo.",
        "Jesús ejecuta y Joel revisa; ambas firmas permanecen pendientes hasta la revisión.",
    ]:
        doc.add_paragraph(item, style="List Bullet")
    target = OUT / "Plan_Pruebas_Sprint12_Jesus.docx"
    doc.save(target)
    return target


def report_doc():
    doc = new_doc("Informe de pruebas de Jesús", f"{SPRINT} — estado de preparación")
    doc.add_paragraph(
        "Los ocho casos están preparados para automatización, pero este paquete no sustituye la ejecución. "
        "El estado inicial es Pendiente porque no se cuenta aquí con builds, credenciales ni servicios aislados del Jenkins del equipo."
    )
    doc.add_heading("Estado consolidado", level=1)
    add_table(doc, ["Caso", "Tipo", "Estado", "Evidencia faltante"], [[c["id"], c["type"], "Pendiente", "JUnit/reporte, capturas, SHA y build"] for c in CASES])
    doc.add_heading("Decisión", level=1)
    doc.add_paragraph("No se recomienda cerrar PBL-35 ni PBL-36 hasta ejecutar, corregir fallos, completar los Word y obtener la revisión de Joel.")
    target = OUT / "Informe_Pruebas_Sprint12_Jesus.docx"
    doc.save(target)
    return target


def annex_doc():
    doc = new_doc("Anexos de evidencia", f"{SPRINT} — índice de casos de Jesús")
    doc.add_paragraph("Coloque cada ejecución en evidence/sprint-12/CP-ID/ejecucion-FECHA-build/. No reemplace un fallo: agregue la reprueba y conserve ambos resultados.")
    add_table(doc, ["Caso", "Word", "Reporte original", "Capturas", "Estado"], [[c["id"], f'{c["id"]}_{c["type"].split()[0]}_PENDIENTE.docx', "Pendiente", "Pendientes", "Pendiente"] for c in CASES])
    target = OUT / "Anexos_Evidencia_Sprint12_Jesus.docx"
    doc.save(target)
    return target


def guide_doc():
    doc = new_doc("Guía técnica de instalación y Jenkins", f"Pruebas de Jesús, {SPRINT}")
    doc.add_heading("Preparación local en Windows", level=1)
    for step in [
        "Instalar Python 3.11, Git, Chrome, Docker Desktop y Java cuando SonarQube lo requiera.",
        "Crear el entorno: py -3.11 -m venv .venv-sprint12.",
        r"Instalar: .venv-sprint12\Scripts\python.exe -m pip install -r qa\sprint-12-jesus\requirements.txt.",
        "Copiar .env.example a .env y completar valores sin subir secretos.",
        r"Ejecutar pytest qa\sprint-12-jesus -v --junitxml=qa\sprint-12-jesus\reports\sprint12-jesus.xml.",
    ]:
        doc.add_paragraph(step, style="List Number")
    doc.add_heading("Configuración de Jenkins", level=1)
    add_table(doc, ["Campo", "Valor"], [
        ["Tipo", "Pipeline"], ["SCM", "Git"], ["Repositorio", REPO_URL],
        ["Rama", "rama de Jesús creada desde develop"], ["Script Path", "Jenkinsfile-sprint12-jesus"],
    ])
    doc.add_heading("Credenciales esperadas", level=1)
    add_table(doc, ["ID sugerido", "Uso"], [["sonar-token", "Consulta de SonarQube"], ["mongo-qa-uri", "SIT real en QA aislada"], ["ineo-admin-login", "Recorridos UI autenticados, si se habilitan"]])
    doc.add_heading("Interpretación", level=1)
    doc.add_paragraph("SUCCESS solo es suficiente si cada caso individual cuenta con evidencia. UNSTABLE o SKIPPED requiere revisar el reporte; una dependencia ausente se documenta como Bloqueada.")
    target = OUT / "Guia_Tecnica_Jenkins_Sprint12_Jesus.docx"
    doc.save(target)
    return target


def manual_doc():
    doc = new_doc("Manual funcional por roles", "OftalCore web QA 2.0 — alcance de verificación del Sprint académico 6")
    doc.add_paragraph("Este manual resume los recorridos que deben verificarse sin registrar credenciales ni datos clínicos reales.")
    add_table(doc, ["Rol", "Funciones que se verifican", "Restricción"], [
        ["Administración", "Configuración, usuarios y catálogos autorizados.", "No exponer secretos ni información sensible."],
        ["Medicina", "Consulta del paciente, valoración y resultados autorizados.", "Sin acceso a configuración administrativa."],
        ["Enfermería", "Atención, turno, signos y valoración.", "Solo pacientes y acciones asignadas al rol."],
        ["Estudios", "Carga, consulta y metadatos de estudios.", "Archivos validados y permisos mínimos."],
    ])
    doc.add_heading("Accesibilidad", level=1)
    doc.add_paragraph("Los formularios deben poder recorrerse con teclado, conservar foco visible, asociar etiquetas y anunciar errores. La revisión se realiza en 390 y 1366 píxeles; UI-05 además necesita validación humana con lector de pantalla.")
    target = OUT / "Manual_Funcional_Roles_OftalCore_v2.0.docx"
    doc.save(target)
    return target


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    CASES_OUT.mkdir(parents=True, exist_ok=True)
    files = [case_doc(case) for case in CASES]
    files += [assignments_doc(), plan_doc(), report_doc(), annex_doc(), guide_doc(), manual_doc()]
    print("\n".join(str(path) for path in files))


if __name__ == "__main__":
    main()
