# Reproducción de la campaña del Sprint 12

Alcance de Zahid: PBL-10 (#289), PBL-34 (#434), tareas de campaña #599 y #600.
Ejecutar con datos sintéticos en QA. La evidencia queda en
`evidence/sprint-12/zahid/`. Los intentos anteriores se conservan en `attempts/`.

## Requisitos y aislamiento

Usar Python 3.12, Node 22 para igualar la versión mayor de CI, Java 17 o
posterior compatible con PySpark, JMeter 5.6.3, Docker y Terraform 1.x.
Confirmar los recursos de memoria del ambiente para ejecutar Spark real.
Registrar versiones efectivas, SHA y hash del artefacto. Mantener puertos de
QA en loopback y estados/planes de Terraform fuera del checkout.

```bash
python3.12 -m venv /ruta/qa-s12/venv
source /ruta/qa-s12/venv/bin/activate
python -m pip install -r backend/api_hospital/requirements.txt \
  -r backend/api_hospital/requirements-test.txt requests
npm ci --prefix frontend/clinica-web-react
```

El módulo Terraform reutiliza MongoDB 7.0.16 y restringe el nombre a
`ineo-test-s12-qa-a` y `ineo-test-s12-qa-b`. Usa los puertos 27121 y
27122. Un directorio con estado separado identifica cada ambiente.

```bash
root="$PWD"
job=/ruta/qa-s12
tf="$root/qa/sprint-12/zahid/terraform"
export TF_DATA_DIR="$job/tf-data"
terraform -chdir="$tf" init -lockfile=readonly
terraform -chdir="$tf" validate

export TF_VAR_environment_name=ineo-test-s12-qa-a TF_VAR_mongo_port=27121
terraform -chdir="$tf" plan -state="$job/a.tfstate" -out="$job/a.tfplan"
terraform -chdir="$tf" apply -state="$job/a.tfstate" "$job/a.tfplan"
terraform -chdir="$tf" plan -state="$job/a.tfstate" -detailed-exitcode

export TF_VAR_environment_name=ineo-test-s12-qa-b TF_VAR_mongo_port=27122
terraform -chdir="$tf" plan -state="$job/b.tfstate" -out="$job/b.tfplan"
terraform -chdir="$tf" apply -state="$job/b.tfstate" "$job/b.tfplan"
terraform -chdir="$tf" plan -state="$job/b.tfstate" -detailed-exitcode
```

Para la recreación, generar el archivo de código con `git archive SHA` sobre
`backend/api_hospital frontend/clinica-web-react contracts qa/sprint-12`.
Conservar su SHA-256 y comparar dos extracciones. Ejecutar el launcher
desde cada extracción, cambiando únicamente el puerto de MongoDB. El
launcher carga el fixture en `ineo_test_s12` y levanta la API en 5110.
Detener la instancia A antes de iniciar la B.

## Validación sobre el candidato

```bash
# En la extracción B
python qa/sprint-12/zahid/server.py --mongo-port 27122

# En otra terminal, desde el checkout
python -m pytest -sv --tb=short qa/sprint-12/zahid/test_candidate.py \
  --junitxml=/ruta/qa-s12/candidate.xml
VITE_API_URL=http://127.0.0.1:5110/api/v1 npm run build --prefix frontend/clinica-web-react
npm run preview --prefix frontend/clinica-web-react -- --host 127.0.0.1 --port 5111
```

Comprobar perfiles del análisis no supervisado con la cuenta sintética
`admin.test`: tamaño, nombre, promedios con unidad, comparación descriptiva
y gráfica con periodo. Mantener el orden de la suite para la verificación
de permisos, que consulta el resultado no supervisado recién generado.

Ejecutar las cargas por separado, con el mismo plan de lectura y la misma
base sintética. Registrar cualquier cambio de host, proveedor de Java,
versión, fixture o condiciones respecto a la línea histórica. El resultado
entre máquinas es descriptivo. El nominal usa 10 usuarios, rampa de 60 s
y duración de 360 s. Resistencia usa 5 usuarios y duración de 1,200 s.
El runner guarda JTL, reporte generado por JMeter y muestreo RSS del proceso
de API. Los umbrales técnicos propuestos son p95 de 2,000 ms y 1 % de errores
inesperados. La campaña requiere ratificación del equipo.

```bash
python qa/sprint-12/zahid/performance.py --case nominal \
  --api-pid PID_API --jmeter /ruta/apache-jmeter-5.6.3 --out /ruta/qa-s12/nominal
python qa/sprint-12/zahid/performance.py --case endurance \
  --api-pid PID_API --jmeter /ruta/apache-jmeter-5.6.3 --out /ruta/qa-s12/endurance
python qa/sprint-12/zahid/duplicate_plan.py /ruta/qa-s12/spark-duplicate.jmx
/ruta/apache-jmeter-5.6.3/bin/jmeter -n -t /ruta/qa-s12/spark-duplicate.jmx \
  -l /ruta/qa-s12/duplicate.jtl -j /ruta/qa-s12/duplicate.log
```

CP-S12-PERF-03 combina la ejecución sincronizada de JMeter con la
verificación del identificador único vía pytest. CP-S12-SIT-02 exige
los cuatro módulos en Spark real, sus contratos y los resultados
conocidos del fixture. Guardar las salidas y capturas del mismo candidato.

## Limpieza y revisión

Detener servidores de la campaña. Generar para cada estado un plan
`terraform plan -destroy`, inspeccionar su alcance y aplicar ese plan.
Verificar que ya no aparezcan los contenedores ni los volúmenes de
A y B. La imagen de Mongo se conserva en caché local. Validar que el
diff, fichas y reportes no contengan datos reales, sesiones o secretos.
Entregar las fichas a Jesús para la revisión. La aceptación humana se
registra cuando ocurre.

Para ampliar la comprobación de PBL-34 sin cambiar el nominal comparable,
generar un plan complementario de 35 s con cinco usuarios. Incluye
Pacientes, Analytics, resumen de Spark y conteos de Estudios.

```bash
python qa/sprint-12/zahid/duplicate_plan.py /ruta/qa-s12/frequent.jmx --frequent-reads
/ruta/apache-jmeter-5.6.3/bin/jmeter -n -t /ruta/qa-s12/frequent.jmx \
  -l /ruta/qa-s12/frequent.jtl -j /ruta/qa-s12/frequent.log
```
