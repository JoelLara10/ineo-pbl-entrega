# Evidencia de QA local · Sprint 12

- **fichas/** contiene el Word de cada caso en la plantilla compartida.
- **capturas/** contiene pantallas reales de la aplicación y capturas
  de las salidas de ejecución. Los extractos indican el archivo fuente.
- **CP-S12-IAC-*.log** conserva planes, aplicaciones, comprobación de
  diferencias e inventario de limpieza.
- **nominal/**, **endurance/** y **baseline/** contienen consola JMeter,
  JTL, métricas, muestreo del proceso API y el reporte HTML comprimido.
- **candidate.txt**, **candidate.xml** y **duplicate-retry.*** contienen
  integración real, permisos, exclusión de trabajos duplicados y smoke.
- **frequent/** contiene las lecturas complementarias de API. La medición de
  navegación del navegador se registra en **carga-inicial-web.json** cuando
  la captura de la pantalla completa.
- **attempts/** conserva resultados parciales y errores anteriores. La
  campaña final debe interpretarse con su resultado y su reprueba correspondiente.

Las pruebas utilizaron registros sintéticos. Los estados de Terraform y las
credenciales de sesión del entorno no forman parte de la entrega.
