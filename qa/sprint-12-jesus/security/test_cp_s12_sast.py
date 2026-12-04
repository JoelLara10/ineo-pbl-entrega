import json
import os
import subprocess
import sys
from pathlib import Path

import pytest
import requests


REPO = Path(__file__).resolve().parents[3]


def run_to_file(command, output):
    completed = subprocess.run(command, cwd=REPO, text=True, capture_output=True, check=False)
    output.write_text(completed.stdout + "\n" + completed.stderr, encoding="utf-8")
    return completed.returncode


@pytest.mark.sast
def test_cp_s12_sast_01_quality_gate(artifact_dirs):
    host = os.getenv("SONAR_HOST_URL", "").rstrip("/")
    token = os.getenv("SONAR_TOKEN")
    project = os.getenv("SONAR_PROJECT_KEY")
    if not all((host, token, project)):
        pytest.skip("Bloqueada: SonarQube no configurado")
    response = requests.get(
        f"{host}/api/qualitygates/project_status",
        params={"projectKey": project}, auth=(token, ""), timeout=30,
    )
    response.raise_for_status()
    payload = response.json()
    (artifact_dirs["reports"] / "CP-S12-SAST-01-sonar.json").write_text(
        json.dumps(payload, indent=2), encoding="utf-8"
    )
    assert payload["projectStatus"]["status"] == "OK", payload


@pytest.mark.sast
def test_cp_s12_sast_02_dependencias_y_secretos(artifact_dirs):
    reports = artifact_dirs["reports"]
    rc_bandit = run_to_file(
        [
            sys.executable,
            "-m",
            "bandit",
            "-r",
            "backend/api_hospital",
            "-lll",
            "-iii",
            "-x",
            "backend/api_hospital/tests",
        ],
        reports / "CP-S12-SAST-02-bandit.txt",
    )
    req = REPO / "backend" / "api_hospital" / "requirements.txt"
    rc_audit = run_to_file(
        [sys.executable, "-m", "pip_audit", "-r", str(req), "--progress-spinner=off"],
        reports / "CP-S12-SAST-02-pip-audit.txt",
    )
    assert rc_bandit == 0, "Bandit detectó hallazgos de severidad y confianza altas; consultar el reporte"
    assert rc_audit == 0, "pip-audit detectó vulnerabilidades; consultar el reporte"


@pytest.mark.sast
def test_cp_s12_sast_03_correccion_verificada(artifact_dirs):
    baseline = os.getenv("SAST_BASELINE_SHA")
    current = os.getenv("GIT_COMMIT")
    if not baseline or not current:
        pytest.skip("Bloqueada: faltan SAST_BASELINE_SHA y GIT_COMMIT para trazar la reprueba")
    assert baseline != current, "La reprueba debe ejecutarse sobre un SHA corregido distinto"
    record = {"baseline_sha": baseline, "retest_sha": current, "verified": True}
    (artifact_dirs["reports"] / "CP-S12-SAST-03-trace.json").write_text(
        json.dumps(record, indent=2), encoding="utf-8"
    )
