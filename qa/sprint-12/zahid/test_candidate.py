"""Exercise the candidate over HTTP, using the real QA API, MongoDB and JVM."""
import json
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from threading import Barrier
from time import monotonic, sleep

from jsonschema import Draft202012Validator
from pymongo import MongoClient
import pytest
import requests

API = 'http://127.0.0.1:5110/api/v1'
ROOT = Path(__file__).resolve().parents[3]
SCHEMA = json.loads((ROOT / 'contracts/v1/api.schema.json').read_text())


def login(role):
    response = requests.post(f'{API}/auth/login', json={
        'username': f'{role}.test', 'password': 'Prueba-Sprint7!',
    }, timeout=10)
    response.raise_for_status()
    return {'Authorization': 'Bearer ' + response.json()['token']}


def wait_result(kind, headers, job_id):
    started = monotonic()
    while monotonic() - started < 180:
        response = requests.get(f'{API}/spark/status/{kind}', headers=headers, timeout=10)
        response.raise_for_status()
        state = response.json()
        if not state['running']:
            break
        sleep(0.5)
    assert state['state'] == 'completed', state
    assert state['job_id'] == job_id
    result = requests.get(f'{API}/spark/{kind}', headers=headers, timeout=10)
    result.raise_for_status()
    Draft202012Validator({**SCHEMA, '$ref': '#/$defs/spark_result'}).validate(result.json())
    elapsed = monotonic() - started
    print(f'{kind}: estado=completed, resultado disponible, tiempo del job={elapsed:.2f} s')
    return result.json()


@pytest.mark.parametrize(('kind', 'expected'), [
    ('analytics', 8), ('met', 8), ('clinical', 8), ('unsupervised', 8),
])
def test_spark_real(kind, expected):
    headers = login('admin')
    response = requests.post(f'{API}/spark/run/{kind}', headers=headers, timeout=10)
    assert response.status_code == 202, response.text
    result = wait_result(kind, headers, response.json()['status']['job_id'])
    assert result['available']
    assert result['summary']['total'] == expected
    if kind == 'unsupervised':
        assert sum(group['count'] for group in result['clusters']) == expected
        assert all(group['means'].keys() >= {'fc', 'fr', 'temp', 'spo2'} for group in result['clusters'])
        assert result['metadata']['period'] == {'start': '2026-01-01', 'end': '2026-01-08'}
    elif kind == 'clinical':
        assert result['metrics'][0]['mean'] == pytest.approx(82.5)
    elif kind == 'met':
        assert len(result['metrics']) == 8
    else:
        assert sum(row['count'] for row in result['metrics']) == expected


def test_pbl10_contract_permissions():
    url = f'{API}/spark/unsupervised'
    assert requests.get(url, timeout=10).status_code == 401
    assert requests.get(url, headers=login('enfermeria'), timeout=10).status_code == 403
    result = requests.get(url, headers=login('admin'), timeout=10).json()
    assert result['available']
    assert result['dashboard']['charts']
    print('PBL-10: administrador obtiene gráficas; acceso anónimo 401 y enfermería 403.')


def test_spark_duplicate():
    headers = login('admin')
    start = Barrier(2)

    def submit():
        start.wait(timeout=5)
        return requests.post(f'{API}/spark/run/unsupervised', headers=headers, timeout=10)

    with ThreadPoolExecutor(max_workers=2) as pool:
        responses = list(pool.map(lambda _: submit(), range(2)))
    assert sorted(r.status_code for r in responses) == [200, 202]
    jobs = {response.json()['status']['job_id'] for response in responses}
    assert len(jobs) == 1
    wait_result('unsupervised', headers, jobs.pop())
    print('Dos solicitudes simultáneas: HTTP 200 y 202, un solo identificador de trabajo.')


def test_qa_smoke():
    response = requests.get('http://127.0.0.1:5110/health', timeout=10)
    assert response.status_code == 200
    assert requests.get(f'{API}/patients', headers=login('admin'), timeout=10).status_code == 200
    with MongoClient('mongodb://127.0.0.1:27122/', serverSelectionTimeoutMS=5000) as client:
        assert client['ineo_test_s12'].pacientes.count_documents({}) == 8
    print('API /health 200, listado autorizado 200 y 8 pacientes sintéticos en el ambiente recreado.')
