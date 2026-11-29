"""Configuration writes and restores run only against the isolated fixture DB."""
from copy import deepcopy
from datetime import datetime, timedelta
from itertools import count
from pathlib import Path
import json

import pytest
from middleware.auth_middleware import generate_token


def headers():
    return {'Authorization': 'Bearer ' + generate_token('000000000000000000000001', 'test', 'admin')}


@pytest.mark.parametrize('payload', [None, [], {}, {'serv_costo': -1}, {'serv_costo': True},
    {'serv_costo': ''}, {'serv_costo': 'nan'}, {'iva': 101}, {'tipo': 'bad'}, {'tipo': 1.5},
    {'serv_activo': 'bad'}, {'serv_desc': ' '}, {'serv_cve': []}])
def test_service_update_rejects_invalid_fields_without_mutating(client, isolated_database, payload):
    collection = isolated_database.cat_servicios
    collection.insert_one({'id_serv': 90001, 'serv_cve': 'QA', 'serv_desc': 'Synthetic', 'serv_costo': 10})
    before = deepcopy(collection.find_one({'id_serv': 90001}))
    response = client.put('/api/v1/catalog/services/90001', headers=headers(), json=payload)
    assert response.status_code == 400
    assert collection.find_one({'id_serv': 90001}) == before


def test_service_update_normalizes_zero_and_optional_amounts(client, isolated_database):
    isolated_database.cat_servicios.insert_one({'id_serv': 90001, 'serv_cve': 'QA', 'serv_desc': 'Synthetic'})
    response = client.put('/api/v1/catalog/services/90001', headers=headers(), json={
        'serv_cve': ' qa-edit ', 'serv_desc': ' Synthetic edit ', 'serv_costo': 0, 'iva': '',
        'serv_costo2': '', 'tipo': '3', 'serv_activo': 'NO'})
    assert response.status_code == 200
    stored = isolated_database.cat_servicios.find_one({'id_serv': 90001})
    assert stored['serv_cve'] == 'QA-EDIT' and stored['serv_desc'] == 'Synthetic edit'
    assert stored['serv_costo'] == 0 and stored['serv_costo2'] == 0 and stored['iva'] == .16
    assert stored['tipo'] == 3 and stored['serv_activo'] == 'NO'


@pytest.mark.parametrize('method', ['post', 'put'])
@pytest.mark.parametrize('payload', [None, [], {}, {'diag': ' ', 'id_cie10': 'QA'},
    {'diag': 'Synthetic', 'id_cie10': {'$ne': ''}}, {'diag': 'x' * 251, 'id_cie10': 'QA'}])
def test_diagnostic_invalid_input_leaves_catalog_unchanged(client, isolated_database, method, payload):
    collection = isolated_database.cat_diag
    before = list(collection.find())
    url = '/api/v1/catalog/diagnostics' + ('/90001' if method == 'put' else '')
    response = getattr(client, method)(url, headers=headers(), json=payload)
    assert response.status_code == 400
    assert list(collection.find()) == before


def test_diagnostic_create_then_partial_update(client, isolated_database):
    response = client.post('/api/v1/catalog/diagnostics', headers=headers(), json={'id_cie10': ' qa-audit ', 'diag': ' Synthetic only '})
    assert response.status_code == 201
    stored = isolated_database.cat_diag.find_one({'id_cie10': 'QA-AUDIT'})
    assert stored['diag'] == 'Synthetic only'
    response = client.put(f"/api/v1/catalog/diagnostics/{stored['id_diag']}", headers=headers(), json={'diag': ' Edited synthetic '})
    assert response.status_code == 200
    assert isolated_database.cat_diag.find_one({'_id': stored['_id']})['diag'] == 'Edited synthetic'


@pytest.mark.parametrize('payload', [None, [], {}, {'activo': 'false'}, {'activo': True},
    {'intervalo': True}, {'intervalo': '5.5'}, {'intervalo': 0}, {'max_backups': 0},
    {'max_backups': 51}, {'colecciones': 'qa_fixture'}, {'colecciones': [{}]},
    {'colecciones': ['not_available']}, {'tipo': []}, {'formato': 'exe'}])
def test_invalid_automation_never_saves_or_schedules(client, monkeypatch, payload):
    writes, schedules = [], []
    monkeypatch.setattr('routes.backup.obtener_colecciones', lambda: ['qa_fixture'])
    monkeypatch.setattr('routes.backup.guardar_config_automatizacion', writes.append)
    monkeypatch.setattr('routes.backup.configure_backup_job', schedules.append)
    response = client.put('/api/v1/backup/automation', headers=headers(), json=payload)
    assert response.status_code == 400
    assert writes == schedules == []


def test_automation_saves_valid_config_without_coercing_boolean(client, monkeypatch):
    writes, schedules = [], []
    monkeypatch.setattr('routes.backup.obtener_colecciones', lambda: ['qa_fixture'])
    monkeypatch.setattr('routes.backup.guardar_config_automatizacion', writes.append)
    monkeypatch.setattr('routes.backup.configure_backup_job', schedules.append)
    response = client.put('/api/v1/backup/automation', headers=headers(), json={
        'activo': True, 'tipo': 'incremental', 'formato': 'excel', 'intervalo': '10',
        'max_backups': 2, 'colecciones': ['qa_fixture', 'qa_fixture']})
    assert response.status_code == 200
    assert response.json['colecciones'] == ['qa_fixture'] and response.json['formato'] == 'xlsx'
    assert writes == schedules == [response.json]


@pytest.mark.parametrize('value', [True, -1, 0, 'invalid', 51, 1.5])
def test_invalid_retention_does_not_delete_backups(client, monkeypatch, value):
    calls = []
    monkeypatch.setattr('routes.backup.limpiar_backups', calls.append)
    assert client.post('/api/v1/backup/clean', headers=headers(), json={'keep': value}).status_code == 400
    assert calls == []


@pytest.fixture()
def backup_area(tmp_path, monkeypatch, isolated_database):
    from utils import backups
    monkeypatch.setattr(backups, 'BACKUP_DIR', tmp_path)
    monkeypatch.setattr(backups, 'AUTOMATION_CONFIG', tmp_path / 'automation.json')
    monkeypatch.setattr(backups, 'BACKUP_CONTROL', tmp_path / 'control.json')
    isolated_database.qa_fixture.insert_one({'_id': 'synthetic', 'value': 'original'})
    return backups, isolated_database, tmp_path


@pytest.mark.parametrize('format_name', ['json', 'csv', 'xlsx'])
def test_backup_restores_only_the_selected_synthetic_collection(backup_area, format_name):
    backups, db, _ = backup_area
    path = backups.realizar_backup(formato=format_name, colecciones=['qa_fixture'])
    db.qa_fixture.update_one({'_id': 'synthetic'}, {'$set': {'value': 'changed'}})
    assert backups.restaurar_backup(Path(path).name) == ['qa_fixture']
    assert db.qa_fixture.find_one({'_id': 'synthetic'})['value'] == 'original'


def test_pdf_backup_is_a_report_and_cannot_restore_database(backup_area):
    backups, db, _ = backup_area
    path = Path(backups.realizar_backup(formato='pdf', colecciones=['qa_fixture']))
    assert path.read_bytes().startswith(b'%PDF')
    with pytest.raises(ValueError):
        backups.restaurar_backup(path.name)
    assert db.qa_fixture.find_one({'_id': 'synthetic'})['value'] == 'original'


def test_backups_created_in_the_same_second_have_distinct_names(backup_area, monkeypatch):
    backups, _, _ = backup_area
    tick = count()
    class Clock(datetime):
        @classmethod
        def now(cls, tz=None):
            return datetime(2026, 11, 28, 12, 0, 0) + timedelta(microseconds=next(tick))
    monkeypatch.setattr(backups, 'datetime', Clock)
    first = backups.realizar_backup(colecciones=['qa_fixture'])
    second = backups.realizar_backup(colecciones=['qa_fixture'])
    assert first != second


def test_archive_and_restore_survive_loss_of_local_working_files(backup_area):
    backups, db, _ = backup_area
    path = Path(backups.realizar_backup(colecciones=['qa_fixture']))
    content = path.read_bytes()
    path.unlink()
    assert any(item['filename'] == path.name for item in backups.list_backups())
    assert backups.archived_backup_path(path.name).read_bytes() == content
    db.qa_fixture.update_one({'_id': 'synthetic'}, {'$set': {'value': 'changed'}})
    assert backups.restaurar_backup(path.name) == ['qa_fixture']
    assert db.qa_fixture.find_one({'_id': 'synthetic'})['value'] == 'original'


def test_automation_and_incremental_control_survive_a_new_local_directory(backup_area, monkeypatch):
    backups, _, folder = backup_area
    config = {'activo': False, 'tipo': 'incremental', 'formato': 'json', 'intervalo': 10, 'max_backups': 2, 'colecciones': ['qa_fixture']}
    backups.guardar_config_automatizacion(config)
    backups.realizar_backup(colecciones=['qa_fixture'])
    monkeypatch.setattr(backups, 'AUTOMATION_CONFIG', folder / 'new-instance' / 'automation.json')
    monkeypatch.setattr(backups, 'BACKUP_CONTROL', folder / 'new-instance' / 'control.json')
    assert backups.cargar_config_automatizacion() == config
    assert backups._control()['ultima_completa'] is not None


def test_backup_storage_is_excluded_from_full_backups(backup_area):
    from utils.backup_store import RESERVED_COLLECTIONS
    backups, _, _ = backup_area
    backups.realizar_backup(colecciones=['qa_fixture'])
    path = Path(backups.realizar_backup())
    payload = json.loads(path.read_text(encoding='utf-8'))
    assert not RESERVED_COLLECTIONS.intersection(payload['data'])
    assert not RESERVED_COLLECTIONS.intersection(backups.obtener_colecciones())
    with pytest.raises(ValueError):
        backups.realizar_backup(colecciones=['backup_archives.files'])


def test_restore_cannot_overwrite_its_own_archive_storage(backup_area):
    backups, db, folder = backup_area
    path = folder / 'backup_invalid.json'
    path.write_text(json.dumps({'metadata': {'type': 'completa'}, 'data': {'backup_configuration': []}}), encoding='utf-8')
    before = list(db.backup_configuration.find())
    with pytest.raises(ValueError):
        backups.restaurar_backup(path.name)
    assert list(db.backup_configuration.find()) == before


def test_legacy_local_archives_are_migrated_then_remain_available(backup_area):
    backups, _, folder = backup_area
    path = folder / 'backup_legacy.json'
    path.write_text(json.dumps({'metadata': {'type': 'completa', 'created_at': '2026-01-01T00:00:00'}, 'collections': {'qa_fixture': []}}), encoding='utf-8')
    (folder / 'notes.txt').write_text('unrelated', encoding='utf-8')
    first = backups.list_backups()
    path.unlink()
    second = backups.list_backups()
    assert first == second and second[0]['filename'] == path.name


def test_delete_and_retention_remove_archives_and_working_files(backup_area):
    backups, _, _ = backup_area
    first = Path(backups.realizar_backup(colecciones=['qa_fixture']))
    first.unlink()
    backups.eliminar_backup(first.name)
    assert backups.list_backups() == []
    with pytest.raises(FileNotFoundError):
        backups.eliminar_backup('backup_not_found.json')
    for _ in range(3):
        backups.realizar_backup(colecciones=['qa_fixture'])
    backups.limpiar_backups(1)
    assert len(backups.list_backups()) == 1


def test_incomplete_archive_download_does_not_leave_partial_files(backup_area, monkeypatch):
    from utils import backup_store
    backups, _, folder = backup_area
    path = Path(backups.realizar_backup(colecciones=['qa_fixture']))
    path.unlink()
    def interrupted(*_args):
        raise OSError('synthetic interrupted transfer')
    monkeypatch.setattr(backup_store.shutil, 'copyfileobj', interrupted)
    with pytest.raises(OSError):
        backups.archived_backup_path(path.name)
    assert not path.exists() and not list(folder.glob('.backup-*.tmp'))


def test_replacing_a_stored_archive_keeps_only_the_latest_content(backup_area):
    from utils import backup_store
    _, db, folder = backup_area
    path = folder / 'backup_replacement.json'
    path.write_bytes(b'old')
    backup_store.save_archive(path, {})
    path.write_bytes(b'new')
    backup_store.save_archive(path, {})
    path.unlink()
    assert backup_store.materialize_archive(path)
    assert path.read_bytes() == b'new' and db['backup_archives.files'].count_documents({}) == 1
    assert backup_store.archive_entries()[0]['size'] == 3


def test_restore_recreates_a_deleted_collection(backup_area):
    backups, db, _ = backup_area
    path = Path(backups.realizar_backup(colecciones=['qa_fixture']))
    expected = list(db.qa_fixture.find())
    db.qa_fixture.drop()
    assert backups.restaurar_backup(path.name) == ['qa_fixture']
    assert list(db.qa_fixture.find()) == expected
