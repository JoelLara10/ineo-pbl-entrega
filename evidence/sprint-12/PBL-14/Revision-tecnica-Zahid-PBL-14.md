# Revisión técnica de Analítica para Zahid

PBL-14 #295, tareas #370 y #371. Revisor propuesto Marcelino Zahid Galicia Bonifacio. Confirmar que el revisor no es autor de los cambios que revisará.

1. Registrar el SHA exacto de la rama, los SHA desplegados de frontend y backend, el build, la fecha y el identificador del fixture. Comprobar que la base es desechable y sintética.
2. Revisar el diff de PBL-14 y la matriz de pruebas. Confirmar códigos HTTP y estructura JSON para éxito, vacío, error, autenticación y permisos.
3. Ejecutar en Ubuntu con Python 3.12, Java 17 y PySpark 4.2.1. Conservar el JUnit de la suite HTTP y el de Spark real, vinculados al SHA. Contrastar con los 12 casos aprobados del build 46208732269.
4. En SIT con MongoDB y Spark reales, verificar que las cuatro ejecuciones terminan, que el fixture conserva 8 atenciones (4 abiertas y 4 cerradas) y que la frecuencia cardíaca media es 82.5 lpm. Verificar que el área PRUEBA y los intervalos seleccionados modifican el resultado como se espera.
5. Verificar 401 sin sesión, 403 como Enfermería y lectura exitosa con cuenta autorizada. Comprobar que los mensajes son comprensibles y que el reporte no contiene secretos ni datos identificables.
6. Registrar alcance, hallazgos, severidad, reprueba, enlaces y decisión técnica real. Dejar constancia del nombre, fecha y build. Si una comprobación crítica falla o carece de evidencia, conservar ese estado.

Decisión técnica: ____________________   Fecha: ____________________
