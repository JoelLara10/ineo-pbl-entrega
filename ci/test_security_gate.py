"""Gate policy checks: a reviewed fixture cannot exempt a different secret/file."""
import importlib.util
from pathlib import Path
import pytest

spec = importlib.util.spec_from_file_location('security_review', Path(__file__).with_name('security_review.py'))
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)
DIGEST_A = 'a' * 40
DIGEST_B = 'b' * 40


def test_unreviewed_secret_blocks_gate():
    scan = {'results': {'source.py': [{'type': 'Secret Keyword', 'hashed_secret': DIGEST_A, 'line_number': 8}]}}
    assert module.finding_locations(scan, []) == [{'file': 'source.py', 'type': 'Secret Keyword', 'line': 8, 'fingerprint': DIGEST_A}]


def test_exception_is_scoped_to_file_type_and_value_on_both_platforms():
    reviewed = [{'file': 'tests/fixture.py', 'type': 'Secret Keyword', 'hashed_secret': DIGEST_A}]
    scan = {'results': {
        'tests\\fixture.py': [{'type': 'Secret Keyword', 'hashed_secret': DIGEST_A, 'line_number': 2},
                              {'type': 'Secret Keyword', 'hashed_secret': DIGEST_B, 'line_number': 3}],
        'production.py': [{'type': 'Secret Keyword', 'hashed_secret': DIGEST_A, 'line_number': 4}],
    }}
    assert [x['line'] for x in module.finding_locations(scan, reviewed)] == [3, 4]


def test_exception_catalog_rejects_plaintext_or_additional_fields():
    with pytest.raises(ValueError):
        module.validate_reviewed([{'file': 'tests/demo.py', 'type': 'Secret Keyword',
                                  'hashed_secret': '0' * 39, 'reason': 'fixture'}])
    with pytest.raises(ValueError):
        module.validate_reviewed([{'file': 'tests/demo.py', 'type': 'Secret Keyword',
                                  'hashed_secret': '0' * 40, 'reason': 'fixture', 'secret': 'not allowed'}])



def test_jenkins_manifest_hashes_are_scoped_to_exact_path_and_detector():
    name = 'evidence/sprint-12/jenkins/build-12/web-manifest.json'
    scan = {'results': {
        name: [
            {'type': 'Hex High Entropy String', 'hashed_secret': DIGEST_A, 'line_number': 1},
            {'type': 'Secret Keyword', 'hashed_secret': DIGEST_A, 'line_number': 2},
        ],
        'source.py': [
            {'type': 'Hex High Entropy String', 'hashed_secret': DIGEST_A, 'line_number': 3},
        ],
        'evidence/sprint-12/jenkins/build-12/fixture-hash.txt': [
            {'type': 'Hex High Entropy String', 'hashed_secret': DIGEST_B, 'line_number': 4},
        ],
    }}
    locations = module.finding_locations(scan, [])
    assert [(item['file'], item['type'], item['line']) for item in locations] == [
        (name, 'Secret Keyword', 2),
        ('source.py', 'Hex High Entropy String', 3),
    ]


def test_reviewed_docker_metadata_does_not_exempt_a_new_value_or_detector():
    name = 'evidence/sprint-11/zahid/logs/inspect-a.txt'
    reviewed = [{'file': name, 'type': 'Base64 High Entropy String',
                 'hashed_secret': DIGEST_A,
                 'reason': 'Dato sintetico de test o demo local; nunca usar en produccion'}]
    module.validate_reviewed(reviewed)
    scan = {'results': {name: [
        {'type': 'Base64 High Entropy String', 'hashed_secret': DIGEST_A, 'line_number': 1},
        {'type': 'Base64 High Entropy String', 'hashed_secret': DIGEST_B, 'line_number': 2},
        {'type': 'Secret Keyword', 'hashed_secret': DIGEST_A, 'line_number': 3},
    ]}}
    assert [x['line'] for x in module.finding_locations(scan, reviewed)] == [2, 3]


@pytest.mark.parametrize('report,code', [({}, 0), ({'metadata': None}, 0), ({'metadata': {'vulnerabilities': None}}, 0), ({'metadata': {}}, 0),
    ({'metadata': {'vulnerabilities': {'high': 0}}}, 0),
    ({'metadata': {'vulnerabilities': {'high': False, 'critical': 0}}}, 0),
    ({'metadata': {'vulnerabilities': {'high': -1, 'critical': 0}}}, 0),
    ({'metadata': {'vulnerabilities': {'high': 0, 'critical': 0}}}, 2)])
def test_audit_rejects_incomplete_or_unavailable_scan(report, code):
    with pytest.raises(ValueError):
        module.audit_status(report, code)


@pytest.mark.parametrize('high,critical,expected', [(0, 0, 0), (1, 0, 1), (0, 1, 1)])
def test_audit_enforces_severity_policy(high, critical, expected):
    assert module.audit_status({'metadata': {'vulnerabilities': {
        'high': high, 'critical': critical}}}, 1)[0] == expected

