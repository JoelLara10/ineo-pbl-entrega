from io import BytesIO
from pathlib import Path

import pytest
from middleware.auth_middleware import generate_token

HEADERS = {'Authorization': 'Bearer ' + generate_token('000000000000000000000004', 'qa.estudios', 'estudios')}


@pytest.fixture
def study(isolated_database, tmp_path, monkeypatch, app):
    monkeypatch.chdir(tmp_path)
    monkeypatch.setattr(app, 'root_path', str(tmp_path))
    monkeypatch.setattr(app, 'static_folder', str(tmp_path / 'static'))
    db = isolated_database
    db.catalogo_examenes.insert_one({'id_catalogo': 990, 'tipo': 'LABORATORIO', 'nombre': 'QA'})
    db.examenes.insert_one({'id_examen': 990, 'id_atencion': 1})
    db.examenes_det.insert_one({'id_examen': 990, 'id_catalogo': 990, 'estado': 'PENDIENTE'})
    return db


def upload(client, content=b'%PDF-1.4\nQA SINTETICO', filename='qa.pdf', kind='LABORATORIO'):
    return client.post('/api/v1/exams/990/results/upload', headers=HEADERS,
                       data={'type': kind, 'archivos': (BytesIO(content), filename)})


@pytest.mark.parametrize('content,filename', [(b'', 'qa.pdf'), (b'fake', 'qa.pdf'), (b'%PDF-1.4', 'qa.exe'), (b'%PDF-1.4', 'qa.png')])
def test_invalid_file_never_writes(client, study, content, filename):
    assert upload(client, content, filename).status_code == 400
    assert study.examenes_det.find_one({'id_examen': 990})['estado'] == 'PENDIENTE'
    assert not list(Path('.').rglob('qa.*'))


def test_wrong_type_does_not_create_orphan_file(client, study):
    study.catalogo_examenes.insert_one({'id_catalogo': 991, 'tipo': 'GABINETE'})
    assert upload(client, kind='GABINETE').status_code == 400
    assert not list(Path('.').rglob('*.pdf'))


def test_upload_preview_and_duplicate_protection(client, study):
    assert upload(client).status_code == 200
    detail = study.examenes_det.find_one({'id_examen': 990})
    assert detail['estado'] == 'REALIZADO'
    file = detail['archivo_resultado']
    assert client.get('/api/v1/exams/990/results/file', headers=HEADERS,
                      query_string={'filename': file}).status_code == 200
    assert client.get('/api/v1/exams/990/results/file', query_string={'filename': file}).status_code == 401
    assert upload(client).status_code == 400
    assert study['study_files.files'].count_documents({}) == 1


def test_invalid_edit_keeps_original_attachment(client, study):
    assert upload(client).status_code == 200
    before = study.examenes_det.find_one({'id_examen': 990})
    response = client.put('/api/v1/exams/990/edit', headers=HEADERS,
                          data={'type': 'LABORATORIO', 'eliminar_archivos': before['archivo_resultado'],
                                'archivos': (BytesIO(b'fake'), 'qa.pdf')})
    assert response.status_code == 400
    assert study.examenes_det.find_one({'id_examen': 990}) == before
    assert study['study_files.files'].count_documents({}) == 1


def test_edit_cannot_remove_last_attachment(client, study):
    assert upload(client).status_code == 200
    name = study.examenes_det.find_one({'id_examen': 990})['archivo_resultado']
    response = client.put('/api/v1/exams/990/edit', headers=HEADERS,
                          data={'type': 'LABORATORIO', 'eliminar_archivos': name})
    assert response.status_code == 400
    assert study['study_files.files'].count_documents({}) == 1


def test_download_survives_empty_local_disk(client, study, tmp_path, monkeypatch, app):
    assert upload(client).status_code == 200
    name = study.examenes_det.find_one({'id_examen': 990})['archivo_resultado']
    replacement = tmp_path / 'new-instance'
    replacement.mkdir()
    monkeypatch.chdir(replacement)
    monkeypatch.setattr(app, 'root_path', str(replacement))
    monkeypatch.setattr(app, 'static_folder', str(replacement / 'static'))
    response = client.get('/api/v1/exams/990/results/file', headers=HEADERS,
                          query_string={'filename': name})
    assert response.status_code == 200
    assert response.data == b'%PDF-1.4\nQA SINTETICO'
    assert not list(replacement.rglob('*.pdf'))


def test_edit_replaces_persistent_file_and_keeps_other_request_files(client, study):
    assert upload(client).status_code == 200
    old = study.examenes_det.find_one({'id_examen': 990})['archivo_resultado']
    response = client.put('/api/v1/exams/990/edit', headers=HEADERS,
                          data={'type': 'LABORATORIO', 'eliminar_archivos': old,
                                'archivos': (BytesIO(b'%PDF-1.4\nREPLACEMENT QA'), 'new.pdf')})
    assert response.status_code == 200
    assert study['study_files.files'].count_documents({}) == 1
    name = study.examenes_det.find_one({'id_examen': 990})['archivo_resultado']
    assert name != old
    assert client.get('/api/v1/exams/990/results/file', headers=HEADERS,
                      query_string={'filename': old}).status_code == 404
    result = client.get('/api/v1/exams/990/results/file', headers=HEADERS,
                        query_string={'filename': name})
    assert result.status_code == 200 and result.data.endswith(b'REPLACEMENT QA')


def test_available_legacy_file_is_migrated_before_temporary_disk_disappears(client, study):
    folder = Path('static/resultados/laboratorio')
    folder.mkdir(parents=True)
    file = folder / '990_legacy.pdf'
    file.write_bytes(b'%PDF-1.4\nLEGACY QA')
    study.examenes_det.update_one({'id_examen': 990}, {'$set': {
        'archivo_resultado': file.name, 'estado': 'REALIZADO'}})
    endpoint = '/api/v1/exams/990/results/file?filename=' + file.name
    assert client.get(endpoint, headers=HEADERS).status_code == 200
    assert study['study_files.files'].count_documents({}) == 1
    file.unlink()
    response = client.get(endpoint, headers=HEADERS)
    assert response.status_code == 200 and response.data.endswith(b'LEGACY QA')
    legacy = client.get('/api/v1/exams/download/990_legacy.pdf?tipo=LABORATORIO', headers=HEADERS)
    assert legacy.status_code == 200 and legacy.data == response.data


def test_delete_only_removes_persistent_attachments_for_requested_exam(client, study):
    from services.study_files import store_study_file
    assert upload(client).status_code == 200
    with client.application.app_context():
        store_study_file(991, '991_foreign.pdf', BytesIO(b'%PDF-1.4\nOTHER QA'))
    response = client.delete('/api/v1/exams/990/results?type=LABORATORIO', headers=HEADERS)
    assert response.status_code == 200
    assert study.examenes.count_documents({'id_examen': 990}) == 0
    assert study['study_files.files'].count_documents({'metadata.id_examen': 990}) == 0
    assert study['study_files.files'].count_documents({'metadata.id_examen': 991}) == 1
