"""CP-S12-SIT-04: cross-study isolation with synthetic test accounts/data."""
from io import BytesIO
from pathlib import Path

import pytest

from middleware.auth_middleware import generate_token
from services.study_files import store_study_file


def _token(user_id, username, role="estudios"):
    return {"Authorization": "Bearer " + generate_token(user_id, username, role)}


@pytest.fixture
def study(isolated_database, tmp_path, monkeypatch, app):
    monkeypatch.chdir(tmp_path)
    monkeypatch.setattr(app, "root_path", str(tmp_path))
    monkeypatch.setattr(app, "static_folder", str(tmp_path / "static"))
    db = isolated_database
    db.catalogo_examenes.insert_one({"id_catalogo": 990, "tipo": "LABORATORIO", "nombre": "QA"})
    db.examenes.insert_one({"id_examen": 990, "id_atencion": 1})
    db.examenes_det.insert_one({"id_examen": 990, "id_catalogo": 990, "estado": "PENDIENTE"})
    return db


def test_cp_s12_sit_04_study_result_is_scoped_to_its_exam(client, study):
    """A valid attachment for exam 991 is not disclosed through exam 990."""
    with client.application.app_context():
        store_study_file(991, "private-synthetic.pdf", BytesIO(b"PRIVATE-SYNTHETIC-CONTENT"))

    study.examenes_det.update_one(
        {"id_examen": 990},
        {"$set": {"archivo_resultado": "private-synthetic.pdf"}},
    )
    response = client.get(
        "/api/v1/exams/990/results/file",
        headers=_token("000000000000000000000004", "qa.estudios"),
        query_string={"filename": "private-synthetic.pdf"},
    )

    assert response.status_code == 404
    assert b"PRIVATE-SYNTHETIC-CONTENT" not in response.data
    assert b"991" not in response.data


def test_cp_s12_sit_04_role_without_study_access_gets_no_attachment(client, study):
    """Authentication alone does not grant study-result permissions."""
    from services.study_files import store_study_file

    with client.application.app_context():
        store_study_file(990, "role-check.pdf", BytesIO(b"SYNTHETIC-RESULT"))
    study.examenes_det.update_one(
        {"id_examen": 990}, {"$set": {"archivo_resultado": "role-check.pdf"}}
    )

    response = client.get(
        "/api/v1/exams/990/results/file",
        headers=_token("000000000000000000000003", "qa.enfermeria", "enfermeria"),
        query_string={"filename": "role-check.pdf"},
    )

    assert response.status_code == 403
    assert b"SYNTHETIC-RESULT" not in response.data


