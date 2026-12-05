"""CP-S12-CI-02/03/04: independent checks for promotion and reproducibility gates."""
import json
from pathlib import Path

import pytest

from sprint12_gate import fixture_digest, require_approvals, verify_rollback_manifest


def test_cp_s12_ci_02_missing_human_acceptance_blocks_promotion(tmp_path):
    approvals = tmp_path / "approvals.json"
    approvals.write_text(json.dumps({"cases": {}}), encoding="utf-8")
    with pytest.raises(ValueError, match="Promoción bloqueada"):
        require_approvals(approvals, {"CP-S12-OAT-04", "CP-S12-UAT-01"})


def test_cp_s12_ci_02_acceptance_requires_reviewer_time_and_evidence(tmp_path):
    approvals = tmp_path / "approvals.json"
    approvals.write_text(json.dumps({"cases": {
        "CP-S12-OAT-04": {"status": "approved", "approved_by": "Ops QA",
                           "approved_at": "2026-11-29T12:00:00Z", "evidence": "acta-oat.pdf"}
    }}), encoding="utf-8")
    assert require_approvals(approvals, {"CP-S12-OAT-04"})["cases"]["CP-S12-OAT-04"]["status"] == "approved"


def test_cp_s12_ci_03_synthetic_fixture_hash_is_reproducible(tmp_path):
    fixture = tmp_path / "fixture.json"
    fixture.write_text('{"patients":[{"id":2},{"id":1}]}', encoding="utf-8")
    first = fixture_digest(fixture)
    second = fixture_digest(fixture)
    assert first == second

    fixture.write_text('{"patients":[{"id":2},{"id":3}]}', encoding="utf-8")
    assert fixture_digest(fixture) != first


def test_cp_s12_ci_04_tampered_previous_release_is_rejected(tmp_path):
    artifact = tmp_path / "release"
    artifact.mkdir()
    target = artifact / "index.html"
    target.write_text("stable", encoding="utf-8")
    manifest = tmp_path / "manifest.json"
    import hashlib
    manifest.write_text(json.dumps({"files": [{"path": "index.html", "sha256": hashlib.sha256(b"stable").hexdigest()}]}), encoding="utf-8")
    assert verify_rollback_manifest(manifest, artifact) == 1
    target.write_text("tampered", encoding="utf-8")
    with pytest.raises(ValueError, match="Hash distinto"):
        verify_rollback_manifest(manifest, artifact)


