# Trazabilidad de las tareas de Zahid

## PBL-10 · Agrupaciones del análisis no supervisado

El resultado v1 ya incluye el número de observaciones y promedios por grupo.
La web los aprovecha para mostrar perfiles comprensibles. Calcula la referencia
general ponderada por el tamaño de los grupos, y compara cada indicador en su
propia escala de valores observados. Un perfil con diferencias destaca el
indicador más distante. Si hay empate se conserva el orden de los indicadores.
Si faltan valores se omiten esas medidas. Cuando no hay una diferencia
distinguible, la tarjeta describe el perfil como neutral.

Los resultados mantienen el identificador de grupo que aparece en las gráficas.
La comparación describe el conjunto seleccionado y no establece umbrales
clínicos. Se conservan unidades, traducciones, filtros y periodo del resultado.

| Tarea Azure | Entrega |
|---|---|
| [#350 · T1](https://dev.azure.com/utvt1/INEO-Enfermeria/_workitems/edit/350) | Inventario de contrato, fuente y casos de datos ausentes. |
| [#351 · T2](https://dev.azure.com/utvt1/INEO-Enfermeria/_workitems/edit/351) | Comparación ponderada, escala por indicador y criterio de empate. |
| [#352 · T3](https://dev.azure.com/utvt1/INEO-Enfermeria/_workitems/edit/352) | Perfiles en la pantalla real con nombres y unidades en ES/EN. |
| [#353 · T4](https://dev.azure.com/utvt1/INEO-Enfermeria/_workitems/edit/353) | Integración con Spark, gráficos existentes y control de acceso. |
| [#354 · T5](https://dev.azure.com/utvt1/INEO-Enfermeria/_workitems/edit/354) | Ficha de regresión, pruebas y capturas de tarjetas y gráfica. |

## PBL-34 · Rendimiento y campaña

Se reutiliza el plan de lectura de Sprint 11 con la misma carga nominal.
El escenario de resistencia agrega muestreo de RSS sin mezclar análisis Spark
en curso. Se mide la latencia HTTP por separado del procesamiento de Spark.
El escenario adicional cubre consultas frecuentes y Analytics. El ambiente
guarda artefactos, resultados y comandos originales para la revisión.

| Tarea Azure | Entrega |
|---|---|
| [#482 · T1](https://dev.azure.com/utvt1/INEO-Enfermeria/_workitems/edit/482) | Diseño, dependencias de QA y umbrales propuestos. |
| [#483 · T2](https://dev.azure.com/utvt1/INEO-Enfermeria/_workitems/edit/483) | Runner JMeter, Terraform y launcher de QA. |
| [#484 · T3](https://dev.azure.com/utvt1/INEO-Enfermeria/_workitems/edit/484) | Datos sintéticos, scripts de carga y verificación de concurrencia. |
| [#485 · T4](https://dev.azure.com/utvt1/INEO-Enfermeria/_workitems/edit/485) | Pruebas contra web, API, MongoDB y Spark reales en QA local. |
| [#486 · T5](https://dev.azure.com/utvt1/INEO-Enfermeria/_workitems/edit/486) | Medición, conservación de intentos y reporte técnico. |
| [#599 · T6](https://dev.azure.com/utvt1/INEO-Enfermeria/_workitems/edit/599) | Cuatro fichas IAC de plan, recreación, diferencias y limpieza. |
| [#600 · T7](https://dev.azure.com/utvt1/INEO-Enfermeria/_workitems/edit/600) | Tres fichas PERF y una ficha de SIT de los cuatro módulos. |

Las fichas reflejan el estado de los casos observados y su revisión pendiente.
Consulta el [resumen y los resultados](entrega.md) y el
[procedimiento de reproducción](reproduccion.md).
