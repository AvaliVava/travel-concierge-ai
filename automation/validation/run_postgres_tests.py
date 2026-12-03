"""Explicit 2E sequential suite on fresh recorded databases; no database deletion.

Use the installed backend interpreter. Only an absent directory beneath ignored
tmp/milestone-2e is allowed. The accepted local allocator performs every allocation.
"""
import argparse
import json
import os
from pathlib import Path
import re
import runpy
import subprocess
import sys
import uuid

ROOT = Path(__file__).resolve().parents[2]


def execute(directory: Path, order: str) -> dict:
    from sqlalchemy import create_engine
    from sqlalchemy.pool import NullPool
    from travel_concierge_database.migration import Allocation, MigrationSettings, verify_allocation

    directory = directory.resolve()
    if not directory.is_relative_to(ROOT / "tmp/milestone-2e") or directory.exists():
        raise ValueError("A previously absent checkpoint-specific directory is required.")
    local = runpy.run_path(str(ROOT / "automation/scripts/local_postgres.py"))
    local["ignored"](directory / "suite.json")
    config = local["load_config"]()
    live = local["verify"](config)
    before = json.loads((ROOT / "tmp/milestone-2e/database-before.json").read_text())
    assert live == before["live"]
    directory.mkdir(parents=True)
    local["secure_acl"](directory, directory=True)
    manifest = {"run_id": uuid.uuid4().hex, "system_identifier": live["system_identifier"],
                "container_id": live["container_id"], "targets": {}}
    for purpose in ("application", "migration", "regression"):
        target = directory / purpose
        result = subprocess.run([sys.executable, "-B", str(ROOT / "automation/scripts/allocate_test_database.py"),
                                 "--directory", str(target)], cwd=ROOT, capture_output=True, text=True, timeout=45)
        assert result.returncode == 0, "Allocation failed; investigate retained intent without retry or cleanup."
        identity = json.loads(result.stdout)
        assert identity["system_identifier"] == live["system_identifier"]
        manifest["targets"][purpose] = {"record": (target / "allocation.json").as_posix(),
                                          "environment": (target / ".env.allocated-postgres").as_posix()}
    manifest_path = directory / "suite.json"
    manifest_path.write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    local["secure_acl"](manifest_path)
    evidence_path = directory / "test-results.jsonl"
    options = ["--checkpoint-2e-manifest", str(manifest_path), "--checkpoint-2e-evidence", str(evidence_path),
               "--checkpoint-2d-allocation", manifest["targets"]["regression"]["record"],
               "--checkpoint-2d-env-file", manifest["targets"]["regression"]["environment"]]
    environment = os.environ.copy()
    for name in ("APP_ENV", "DATABASE_URL", "MIGRATION_DATABASE_URL", "TEST_DATABASE_URL", "TEST_DATABASE_ADMIN_URL"):
        environment.pop(name, None)
    collected = subprocess.run([sys.executable, "-B", "-m", "pytest", "tests/integration", "--collect-only", "-q", *options],
                               cwd=ROOT, env=environment, text=True, capture_output=True, timeout=30)
    assert collected.returncode == 0, "Live collection failed."
    nodes = [line.strip() for line in collected.stdout.splitlines() if ".py::test_" in line and line.startswith("tests/")]
    assert nodes and len(nodes) == len(set(nodes))
    if order == "reverse":
        nodes.reverse()
    (directory / "test-order.json").write_text(json.dumps(nodes, indent=2), encoding="utf-8")
    completed = subprocess.run([sys.executable, "-B", "-m", "pytest", *nodes, "-q", "--tb=no", "--show-capture=no", *options],
                               cwd=ROOT, env=environment, text=True, capture_output=True, timeout=180)
    output = completed.stdout + completed.stderr
    for value in config.passwords.values():
        output = output.replace(value, "[REDACTED]")
    output = re.sub(r"(?i)postgres(?:ql)?(?:\+[a-z0-9]+)?://\S+", "[REDACTED_DATABASE_URL]", output)
    (directory / "pytest-output.txt").write_text(output, encoding="utf-8")
    events = [json.loads(line) for line in evidence_path.read_text().splitlines()] if evidence_path.exists() else []
    passed = sum(e["phase"] == "call" and e["outcome"] == "passed" for e in events)
    failures = [e for e in events if e["outcome"] == "failed"]
    allocations = []
    for purpose, item in manifest["targets"].items():
        allocation = Allocation.read(Path(item["record"]))
        entry = {"purpose": purpose, "database": allocation.database, "oid": allocation.database_oid,
                 "allocation_id": allocation.allocation_id, "owner": allocation.owner,
                 "system_identifier": allocation.system_identifier}
        if completed.returncode == 0:
            settings = MigrationSettings(_env_file=Path(item["environment"]))
            engine = create_engine(settings.migration_database_url.get_secret_value(), poolclass=NullPool,
                                   hide_parameters=True, echo=False)
            try:
                with engine.begin() as connection:
                    verify_allocation(connection, allocation)
                    assert connection.exec_driver_sql("SELECT version_num FROM public.alembic_version").scalar_one() == "20261201_0001"
                    assert connection.exec_driver_sql("SELECT count(*) FROM public.trip_drafts").scalar_one() == 0
                    entry["final_rows"] = 0
            finally:
                engine.dispose()
        allocations.append(entry)
    bootstrap = config.targets["api"].set(username="tc_local_admin", password=config.passwords["bootstrap"], database="postgres")
    with local["connect"](bootstrap) as connection:
        active = connection.execute("SELECT count(*) FROM pg_stat_activity WHERE datname=ANY(%s)",
                                    ([a["database"] for a in allocations],)).fetchone()[0]
    assert active == 0, "Suite left database connections open."
    summary = {"run_id": manifest["run_id"], "order": order, "test_count": len(nodes), "passed": passed,
               "failed_phases": failures, "pytest_exit_code": completed.returncode,
               "final_connections": active, "allocations": allocations, "test_order": nodes}
    (directory / "summary.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    print(output.strip())
    print(json.dumps(summary, indent=2))
    return summary


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--directory", type=Path, required=True)
    parser.add_argument("--order", choices=["normal", "reverse"], default="normal")
    args = parser.parse_args()
    try:
        return 0 if execute(args.directory, args.order)["pytest_exit_code"] == 0 else 1
    except Exception:
        print("PostgreSQL suite failed. Inspect sanitized evidence and retained allocation intent; targets are redacted.")
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
