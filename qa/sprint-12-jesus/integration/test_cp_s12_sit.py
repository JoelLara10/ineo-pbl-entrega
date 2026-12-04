import os
import uuid

import pytest
import requests
from pymongo import MongoClient


def require_real_services():
    required = ("API_URL", "MONGO_URI", "SIT_PATIENT_ENDPOINT", "SIT_SHIFT_ENDPOINT")
    missing = [name for name in required if not os.getenv(name)]
    if missing:
        pytest.skip("Bloqueada: SIT real requiere " + ", ".join(missing))


@pytest.mark.sit
def test_cp_s12_sit_01_extremo_a_extremo(artifact_dirs):
    require_real_services()
    api = os.environ["API_URL"].rstrip("/")
    marker = f"S12-{uuid.uuid4().hex[:10]}"
    payload = {"nombre": "Paciente Sintetico", "expediente": marker}
    response = requests.post(api + os.environ["SIT_PATIENT_ENDPOINT"], json=payload, timeout=30)
    assert response.status_code in (200, 201), response.text
    patient_id = response.json().get("id") or response.json().get("_id")
    assert patient_id, response.json()
    client = MongoClient(os.environ["MONGO_URI"], serverSelectionTimeoutMS=5000)
    db_name = os.getenv("MONGO_DB", "oftalcore")
    stored = client[db_name][os.getenv("MONGO_PATIENTS_COLLECTION", "patients")].find_one(
        {"$or": [{"_id": patient_id}, {"expediente": marker}]}
    )
    assert stored is not None, "La escritura de API no apareció en MongoDB real"


@pytest.mark.sit
def test_cp_s12_sit_03_escritura_fallida_sin_confirmacion(artifact_dirs):
    endpoint = os.getenv("SIT_FAILURE_ENDPOINT")
    if not endpoint or not os.getenv("SIT_FAILURE_MODE_CONFIRMED") == "true":
        pytest.skip("Bloqueada: requiere endpoint aislado con MongoDB deliberadamente no disponible")
    response = requests.post(endpoint, json={"dato": "sintetico"}, timeout=30)
    assert response.status_code >= 400, "La API confirmó una escritura durante la falla de persistencia"
    body = response.text.lower()
    assert not any(word in body for word in ("guardado correctamente", '"success": true'))
