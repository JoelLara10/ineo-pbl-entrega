import os
import subprocess
import time

import pytest
import requests


@pytest.mark.oat
def test_cp_s12_oat_02_reinicio_con_monitoreo(artifact_dirs):
    if os.getenv("ALLOW_OAT_RESTART", "false").lower() != "true":
        pytest.skip("Bloqueada: ALLOW_OAT_RESTART no autoriza interrumpir el entorno aislado")
    compose = os.getenv("OAT_COMPOSE_FILE")
    service = os.getenv("OAT_SERVICE_NAME", "api")
    health = os.getenv("OAT_HEALTH_URL")
    if not compose or not health:
        pytest.skip("Bloqueada: faltan OAT_COMPOSE_FILE y OAT_HEALTH_URL")
    before = requests.get(health, timeout=10)
    assert before.ok
    subprocess.run(["docker", "compose", "-f", compose, "stop", service], check=True)
    failed_visible = False
    try:
        try:
            requests.get(health, timeout=5).raise_for_status()
        except requests.RequestException:
            failed_visible = True
    finally:
        start = time.monotonic()
        subprocess.run(["docker", "compose", "-f", compose, "start", service], check=True)
    assert failed_visible, "El monitoreo no hizo visible la interrupción"
    deadline = time.monotonic() + int(os.getenv("OAT_RECOVERY_SECONDS", "120"))
    while time.monotonic() < deadline:
        try:
            if requests.get(health, timeout=5).ok:
                elapsed = time.monotonic() - start
                (artifact_dirs["reports"] / "CP-S12-OAT-02-recovery.txt").write_text(
                    f"recovery_seconds={elapsed:.2f}\n", encoding="utf-8"
                )
                return
        except requests.RequestException:
            pass
        time.sleep(3)
    pytest.fail("El servicio no se recuperó dentro del objetivo")
