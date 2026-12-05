"""Sprint 12 evidence, deterministic fixture and human-approval gates."""
from __future__ import annotations

import argparse
import hashlib
import json
from datetime import datetime
from pathlib import Path
import sys


def fixture_digest(path: Path) -> str:
    value = json.loads(path.read_text(encoding="utf-8"))
    canonical = json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":"))
    return hashlib.sha256(canonical.encode("utf-8")).hexdigest()


def require_approvals(path: Path, required: set[str]) -> dict:
    data = json.loads(path.read_text(encoding="utf-8"))
    cases = data.get("cases", {}) if isinstance(data, dict) else {}
    missing = []
    for case_id in sorted(required):
        item = cases.get(case_id, {})
        if item.get("status") != "approved":
            missing.append(f"{case_id}: estado distinto de approved")
            continue
        if not item.get("approved_by", "").strip():
            missing.append(f"{case_id}: falta aprobador")
        if not item.get("evidence", "").strip():
            missing.append(f"{case_id}: falta evidencia")
        stamp = item.get("approved_at", "")
        try:
            if not stamp.endswith("Z"):
                datetime.fromisoformat(stamp)
            else:
                datetime.fromisoformat(stamp[:-1] + "+00:00")
        except (TypeError, ValueError):
            missing.append(f"{case_id}: approved_at debe ser fecha ISO")
    if missing:
        raise ValueError("Promoción bloqueada; faltan aceptaciones verificables: " + "; ".join(missing))
    return data


def verify_rollback_manifest(manifest_path: Path, artifact_root: Path) -> int:
    data = json.loads(manifest_path.read_text(encoding="utf-8"))
    files = data.get("files")
    if not isinstance(files, list) or not files:
        raise ValueError("Manifiesto anterior vacío o inválido")
    root = artifact_root.resolve()
    for entry in files:
        rel = Path(entry["path"])
        candidate = (root / rel).resolve()
        if root not in candidate.parents and candidate != root:
            raise ValueError("Ruta fuera del artefacto: " + str(rel))
        if not candidate.is_file():
            raise ValueError("Falta archivo de release anterior: " + str(rel))
        digest = hashlib.sha256(candidate.read_bytes()).hexdigest()
        if digest != entry.get("sha256"):
            raise ValueError("Hash distinto en release anterior: " + str(rel))
    return len(files)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    fixture = sub.add_parser("fixture-hash")
    fixture.add_argument("path", type=Path)
    approvals = sub.add_parser("approval-gate")
    approvals.add_argument("path", type=Path)
    approvals.add_argument("--require", action="append", default=[])
    rollback = sub.add_parser("verify-rollback")
    rollback.add_argument("manifest", type=Path)
    rollback.add_argument("artifact", type=Path)
    args = parser.parse_args()
    try:
        if args.command == "fixture-hash":
            print(f"fixture_sha256={fixture_digest(args.path)}")
        elif args.command == "approval-gate":
            require_approvals(args.path, set(args.require))
            print("Aceptaciones requeridas presentes; no se realiza despliegue.")
        else:
            count = verify_rollback_manifest(args.manifest, args.artifact)
            print(f"Release anterior íntegro: {count} archivos; sin cambio de entorno activo.")
    except (OSError, ValueError, KeyError, json.JSONDecodeError) as exc:
        print(str(exc), file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())


