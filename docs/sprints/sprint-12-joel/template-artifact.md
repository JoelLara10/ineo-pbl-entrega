# Registro de inspección de la plantilla oficial

- Referencia: `C:\Users\JOEL LARA\Downloads\Plantilla_Registro_Prueba_OftalCore.docx`
- SHA-256 de referencia: `849983b0d4c6f69ed487d767bd81103540b21b2bd4c4fb283fda09530fbb8e06`
- Copia retenida en el repo: `docs/sprints/sprint-12-joel/template/Plantilla_Registro_Prueba_OftalCore.docx`.
- Estructura observada: una sección, página A4 vertical; márgenes superior/inferior 1.70 cm y laterales 1.80 cm; ocho tablas para identificación, preparación, pasos, dos espacios de capturas/anexos, resultado, revisión y herramienta.
- Página inspeccionada en Word: primera página, con título negro y tabla de cabecera gris clara. El documento incluye campos de revisión, no firmas prellenadas.
- Partes del DOCX incluidas: estilos, tema, numbering, settings y `customXml`; la copia de referencia no se modificó.
- Mapa de edición: título/subtítulo; celdas de registro en tablas 0–7. Se conservaron tablas, estructura y formato. Las celdas de captura indican cuando no existe captura real, y enlazan el XML o bitácora disponible.
- Páginas: los saltos son automáticos. El archivo fuente no expone el conteo de páginas en sus metadatos; la revisión final de todas las páginas generadas se documenta como pendiente hasta render completo con Word/PDF.
- Limitación de fidelidad: la guía `render_docx.py` depende de LibreOffice, que no está instalado en este equipo. Word nativo está instalado; se utilizó para inspeccionar la primera página. La visualización completa de todos los DOCX queda pendiente.

## Actualización 30 de noviembre de 2026

- Se regeneraron los ocho registros de `casos_entrega/` a partir de esta plantilla y del expediente actualizado de Sprint 12.
- Se intentó renderizar con `render_docx.py`; el runtime informó que `soffice.exe` no está instalado. La automatización COM de Word tampoco pudo iniciarse desde el proceso sin sesión interactiva (error 80070520).
- Por esa limitación ambiental no se certifica inspección visual completa de las páginas generadas. El contenido, las tablas OOXML, las referencias y el archivo ZIP se revisaron programáticamente; abrir los Word en Microsoft Word y revisar los saltos de página queda como validación visual pendiente.

