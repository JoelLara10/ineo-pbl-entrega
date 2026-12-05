"""Run isolated real-Mongo backup/restore and API recovery checks for S12."""
from __future__ import annotations

import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import time
from urllib.error import HTTPError, URLError
from urllib.request import urlopen
from datetime import datetime, timezone
from http.client import HTTPException

ROOT = Path(__file__).resolve().parents[3]
COMPOSE = ROOT / "compose.test.yml"
OVERLAY = Path(__file__).with_name("compose.oat-s12.yml")


class OatError(RuntimeError):
    pass


class OatBlocked(OatError):
    pass


class Campaign:
    def __init__(self) -> None:
        self.project = "ineo-oat-s12-" + datetime.now(timezone.utc).strftime("%Y%m%d%H%M%S")
        self.base = ["docker", "compose", "-p", self.project, "-f", str(COMPOSE), "-f", str(OVERLAY)]
        self.evidence = ROOT / "evidence" / "sprint-12" / "oat" / self.project
        self.evidence.mkdir(parents=True, exist_ok=False)
        self.log: list[str] = []
        self.resources_started = False

    def run(
        self,
        name: str,
        args: list[str],
        *,
        input_bytes: bytes | None = None,
        binary_stdout: bool = False,
    ) -> bytes:
        result = subprocess.run(
            args,
            input=input_bytes,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            check=False,
        )
        if binary_stdout:
            diagnostic = result.stderr.decode("utf-8", errors="replace")
            self.log.append(f"$ {name}\nexit={result.returncode}\nstderr={diagnostic}")
        else:
            output = result.stdout + result.stderr
            self.log.append(f"$ {name}\nexit={result.returncode}\n{output.decode('utf-8', errors='replace')}")
        if result.returncode:
            raise OatError(f"{name} terminó con código {result.returncode}")
        return result.stdout

    def compose(
        self,
        name: str,
        args: list[str],
        *,
        input_bytes: bytes | None = None,
        binary_stdout: bool = False,
    ) -> bytes:
        return self.run(
            name,
            [*self.base, *args],
            input_bytes=input_bytes,
            binary_stdout=binary_stdout,
        )

    def http(self, path: str, expected: int = 200) -> None:
        try:
            with urlopen("http://127.0.0.1:5022" + path, timeout=5) as response:
                code, body = response.status, response.read()
        except HTTPError as exc:
            code, body = exc.code, exc.read()
        except (URLError, HTTPException, OSError) as exc:
            self.log.append(f"HTTP {path}: conexión fallida: {exc}")
            raise OatError(f"API no disponible en {path}: {exc}") from exc
        self.log.append(f"HTTP {path}: {code}; bytes={len(body)}")
        if code != expected:
            raise OatError(f"HTTP {path}: se esperaba {expected} y llegó {code}")

    def mongo_json(self, database: str) -> dict:
        script = (
            f"const d=db.getSiblingDB('{database}');"
            "const o={}; d.getCollectionNames().sort().forEach(n=>o[n]=d.getCollection(n).find({}).sort({_id:1}).toArray());"
            "print(JSON.stringify(o));"
        )
        output = self.compose("snapshot-" + database, ["exec", "-T", "mongo-test", "mongosh", "--quiet", "--eval", script])
        return json.loads(output.decode("utf-8").strip().splitlines()[-1])

    @staticmethod
    def digest(value: object) -> str:
        data = json.dumps(value, sort_keys=True, ensure_ascii=False, default=str, separators=(",", ":")).encode("utf-8")
        return hashlib.sha256(data).hexdigest()

    def execute(self) -> None:
        preflight = subprocess.run(["docker", "info", "--format", "{{.ServerVersion}}"], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, check=False)
        self.log.append(f"$ docker info --format '{{{{.ServerVersion}}}}'\nexit={preflight.returncode}\n{preflight.stdout}")
        if preflight.returncode:
            raise OatBlocked("Docker Engine no está disponible; no se crearon recursos")
        self.resources_started = True
        self.compose("compose-config", ["config", "--quiet"])
        self.compose("compose-up", ["up", "-d", "--build"])
        self.compose("compose-ps", ["ps", "-a"])

        deadline = time.monotonic() + 90
        while time.monotonic() < deadline:
            try:
                self.http("/health")
                self.http("/ready")
                break
            except OatError:
                time.sleep(2)
        else:
            try:
                self.compose("api-startup-logs", ["logs", "--no-color", "api-test"])
                self.compose("startup-container-state", ["ps", "-a"])
            except OatError as diagnostic_error:
                self.log.append(f"Diagnóstico de arranque no disponible: {diagnostic_error}")
            raise OatError("La API no quedó lista en el tiempo esperado")

        self.compose("mongo-ping", ["exec", "-T", "mongo-test", "mongosh", "--quiet", "--eval", "if(db.adminCommand({ping:1}).ok!==1)quit(1)"])
        source = self.mongo_json("ineo_test_s12")
        if not source.get("pacientes"):
            raise OatError("La fixture sintética de pacientes está vacía")
        before = self.digest(source)
        self.log.append(f"CP-S12-OAT-01 source_sha256={before}; collections={len(source)}; patients={len(source['pacientes'])}")

        with tempfile.TemporaryDirectory(prefix="restore-", dir=self.evidence) as temp_dir:
            archive = Path(temp_dir) / "synthetic.archive.gz"
            dump = self.compose("mongodump", ["exec", "-T", "mongo-test", "mongodump", "--uri=mongodb://127.0.0.1:27017/", "--db=ineo_test_s12", "--archive", "--gzip"], binary_stdout=True)
            archive.write_bytes(dump)
            backup_hash = hashlib.sha256(archive.read_bytes()).hexdigest()
            restored = self.compose("mongorestore", ["exec", "-i", "-T", "mongo-test", "mongorestore", "--uri=mongodb://127.0.0.1:27017/", "--archive", "--gzip", "--nsFrom=ineo_test_s12.*", "--nsTo=ineo_test_s12_restore.*", "--drop"], input_bytes=dump)
            self.log.append(f"CP-S12-OAT-01 backup_sha256={backup_hash}; bytes={archive.stat().st_size}")
            self.log.append("mongorestore " + restored.decode("utf-8", errors="replace"))

        recovered = self.mongo_json("ineo_test_s12_restore")
        recovered_hash = self.digest(recovered)
        if before != recovered_hash:
            raise OatError("La huella de Mongo restaurado no coincide con la fuente")
        self.log.append(f"CP-S12-OAT-01 restore_sha256={recovered_hash}; integrity=PASS")

        # Local rehearsal only; no Render/Vercel deployment is changed.
        self.compose("api-restart", ["restart", "api-test"])
        deadline = time.monotonic() + 45
        while time.monotonic() < deadline:
            try:
                self.http("/health")
                self.http("/ready")
                break
            except OatError:
                time.sleep(1)
        else:
            raise OatError("La API no se recuperó tras el reinicio controlado")
        self.log.append("CP-S12-OAT-03 rollback rehearsal=SIMULACIÓN local; estable SHA no provisto; QA externo no modificado")
        self.log.append("CP-S12-OAT-04 decisión operativa=PENDIENTE de responsable humano; no autoaprobada")

    def close(self) -> None:
        if self.resources_started:
            # Project name and volume are unique to this run; preserve only the logs outside Docker.
            result = subprocess.run([*self.base, "down", "--volumes", "--remove-orphans"], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, check=False)
            self.log.append(f"$ compose down --volumes\nexit={result.returncode}\n{result.stdout.decode('utf-8', errors='replace')}")
            if result.returncode:
                self.log.append("LIMPIEZA=Fallida; inspeccionar únicamente el proyecto " + self.project)

    def write_report(self, error: Exception | None) -> None:
        self.log.insert(0, f"RUN={self.project}\nUTC={datetime.now(timezone.utc).isoformat()}\nGIT_SHA={subprocess.run(['git','rev-parse','HEAD'], cwd=ROOT, capture_output=True, text=True).stdout.strip()}")
        if isinstance(error, OatBlocked):
            self.log.append(f"ESTADO=Bloqueado\nMOTIVO={error}")
        elif error:
            self.log.append(f"ESTADO=Fallido\nERROR={error}")
        else:
            self.log.append("ESTADO=Comprobaciones técnicas locales aprobadas; OAT-03 externo y OAT-04 humano pendientes")
        (self.evidence / "oat-sprint12.log").write_text("\n\n".join(self.log) + "\n", encoding="utf-8")


def main() -> int:
    campaign = Campaign()
    error = None
    try:
        campaign.execute()
    except Exception as exc:  # retain a diagnosable record for failed setup/tests
        error = exc
    finally:
        campaign.close()
        campaign.write_report(error)
    print(campaign.evidence / "oat-sprint12.log")
    if isinstance(error, OatBlocked):
        print(f"OAT bloqueado: {error}", file=sys.stderr)
        return 2
    if error:
        print(f"OAT falló: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

