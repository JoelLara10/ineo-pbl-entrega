# Entrega técnica del Sprint 12 de Zahid

El alcance corresponde a PBL-10 (#289) y PBL-34 (#434), con ocho casos de
campaña distribuidos entre #599 y #600 y una ficha adicional de regresión.
El ambiente de ejecución fue QA local con datos sintéticos.

| Caso | Resultado registrado | Ficha Word |
|---|---|---|
| CP-S12-IAC-01 | Cumple técnicamente | [Abrir ficha](../../../../evidence/sprint-12/zahid/fichas/CP-S12-IAC-01.docx) |
| CP-S12-IAC-02 | Cumple técnicamente | [Abrir ficha](../../../../evidence/sprint-12/zahid/fichas/CP-S12-IAC-02.docx) |
| CP-S12-IAC-03 | Cumple técnicamente | [Abrir ficha](../../../../evidence/sprint-12/zahid/fichas/CP-S12-IAC-03.docx) |
| CP-S12-IAC-04 | Cumple técnicamente | [Abrir ficha](../../../../evidence/sprint-12/zahid/fichas/CP-S12-IAC-04.docx) |
| CP-S12-PERF-01 | Cumple umbrales propuestos | [Abrir ficha](../../../../evidence/sprint-12/zahid/fichas/CP-S12-PERF-01.docx) |
| CP-S12-PERF-02 | Cumple umbrales propuestos | [Abrir ficha](../../../../evidence/sprint-12/zahid/fichas/CP-S12-PERF-02.docx) |
| CP-S12-PERF-03 | Cumple técnicamente | [Abrir ficha](../../../../evidence/sprint-12/zahid/fichas/CP-S12-PERF-03.docx) |
| CP-S12-SIT-02 | Cumple técnicamente | [Abrir ficha](../../../../evidence/sprint-12/zahid/fichas/CP-S12-SIT-02.docx) |
| REG-PBL-10 | Cumple técnicamente | [Abrir ficha](../../../../evidence/sprint-12/zahid/fichas/REG-PBL-10.docx) |

## PBL-10 · Interpretación de grupos

El panel muestra tamaño, nombres por el indicador distintivo, unidades y
una comparación con el promedio ponderado de los grupos observados.
Los empates conservan el orden estable de indicadores. Las gráficas de
perfil y su referencia se reutilizan sin modificar el contrato v1.

[Capturas y reportes originales](../../../../evidence/sprint-12/zahid/).

## PBL-34 · Resultados de rendimiento

Las cargas se ejecutan por separado. La latencia HTTP y el tiempo del
trabajo Spark se registran por separado. La línea histórica del Sprint 11
sirve como referencia y la reproducción en el mismo host permite comparar.

| Escenario | Muestras | p95 | Errores | Solicitudes/s |
|---|---:|---:|---:|---:|
| [S11 recreado](../../../../evidence/sprint-12/zahid/baseline/metrics.json) | 3196 | 71 ms | 0 | 8.95 |
| [S12 nominal](../../../../evidence/sprint-12/zahid/nominal/metrics.json) | 3222 | 57 ms | 0 | 9.03 |
| [S12 resistencia](../../../../evidence/sprint-12/zahid/endurance/metrics.json) | 5812 | 47 ms | 0 | 4.86 |

La mediana RSS de la API fue 127.26 MiB al iniciar la ventana estable
y 115.68 MiB en su último minuto. El [muestreo original](../../../../evidence/sprint-12/zahid/endurance/memory.json)
conserva la serie de los 20 minutos.

| Lectura complementaria | Muestras | p95 | Errores |
|---|---:|---:|---:|
| patients | 40 | 87 ms | 0 |
| analytics | 38 | 79 ms | 0 |
| spark_overview | 38 | 97 ms | 0 |
| studies_counts | 35 | 30 ms | 0 |

[Resultados de lecturas complementarias](../../../../evidence/sprint-12/zahid/frequent/metrics.json).

La navegación de comprobación al panel registró 130 ms
hasta el evento load del documento. El dato corresponde a una navegación local.
[Medición de navegador](../../../../evidence/sprint-12/zahid/carga-inicial-web.json).

## Terraform, SIT y compatibilidad

Terraform aplicó el módulo MongoDB a dos estados aislados. El segundo
plan de cada ambiente reportó cero diferencias. El ambiente recreado
pasó las pruebas de salud, permisos y consulta persistida. El expediente
contiene el hash del artefacto y el inventario de limpieza de la campaña.

La campaña SIT ejecutó Analytics, MET, clínico y no supervisado con Spark
y MongoDB reales. Se registraron estados terminales, estructura y resultados
esperados. Se conservan los intentos iniciales y las repruebas.

La [evidencia Git](../../../../evidence/sprint-12/zahid/compatibilidad-git.txt) identifica el candidato
y las revisiones develop y qa verificadas. El código de la API es el
mismo en el candidato de Terraform y en la entrega final. La comprobación
web identifica por separado el SHA que contiene el ajuste de etiquetas.
[Versiones efectivas](../../../../evidence/sprint-12/zahid/ambiente.txt).

La revisión de Jesús y la ratificación de umbrales requieren una decisión
humana. Las fichas indican los resultados técnicos observados y conservan
el estado de revisión.

[Instrucciones de reproducción](reproduccion.md).
