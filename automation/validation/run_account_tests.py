"""Sequential account-foundation verification on new purpose-bound targets only.

Never deletes databases, advances old allocations, recreates resources or installs
dependencies. Retain sanitized summaries outside disposable working directories.
"""
import argparse
from dataclasses import asdict
import json
import os
from pathlib import Path
import re
import runpy
import subprocess
import sys
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[2]
EXPECTED_CONTAINER = "a4dcc88542a01f3a7daba799c279a9f110a5d0d8d264eb6a96bafbb932ad2d4b"
EXPECTED_SYSTEM = "7714354641624707115"


def execute(directory: Path, evidence: Path) -> int:
    from sqlalchemy import create_engine, inspect
    from sqlalchemy.pool import NullPool
    from travel_concierge_database.migration import Allocation, MigrationSettings, validate_migration_target, verify_allocation
    directory, evidence = directory.resolve(), evidence.resolve()
    if not directory.is_relative_to(ROOT / "tmp/milestone-3e-accounts") or directory.exists():
        raise ValueError("Require a new account-specific disposable directory.")
    primary = ROOT / "docs/engineering-log/evidence/milestone-3e-account-foundation-20261221"
    if not evidence.is_relative_to(primary) or evidence.exists():
        raise ValueError("Require a new retained account-specific evidence directory.")
    local = runpy.run_path(str(ROOT / "automation/scripts/local_postgres.py"))
    config = local["load_config"]()
    live = local["verify_existing"](config)
    if live["container_id"] != EXPECTED_CONTAINER or live["system_identifier"] != EXPECTED_SYSTEM:
        raise ValueError("Protected cluster identity mismatch; no allocation permitted.")
    directory.mkdir(parents=True)
    local["secure_acl"](directory, directory=True)
    evidence.mkdir(parents=True)
    with (evidence / "cluster-preflight.json").open("x", encoding="utf-8") as f:
        json.dump(live, f, indent=2)
    manifest = {"source_head": subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=ROOT, text=True).strip(),
                "system_identifier": EXPECTED_SYSTEM, "container_id": EXPECTED_CONTAINER,
                "retained_evidence": str(evidence), "targets": {}}
    identities = []
    for name in ("application", "legacy", "constraints"):
        target = directory / name
        allocated = subprocess.run([sys.executable, "-B", str(ROOT / "automation/scripts/allocate_test_database.py"),
            "--directory", str(target), "--purpose", "milestone-3e-accounts"], cwd=ROOT,
            text=True, capture_output=True, timeout=60)
        if allocated.returncode != 0:
            raise RuntimeError("Fresh allocation failed; retain intent and investigate, do not retry or clean.")
        identity = json.loads(allocated.stdout)
        if identity["system_identifier"] != EXPECTED_SYSTEM:
            raise ValueError("Allocation cluster identity mismatch.")
        identities.append({"test_role": name, **identity})
        manifest["targets"][name] = {"record": str(target / "allocation.json"),
                                     "environment": str(target / ".env.allocated-postgres")}
    manifest_path = directory / "account-suite.json"
    with manifest_path.open("x", encoding="utf-8") as f:
        json.dump(manifest, f, indent=2)
    local["secure_acl"](manifest_path)
    with (evidence / "allocations.json").open("x", encoding="utf-8") as f:
        json.dump(identities, f, indent=2)
    environment = os.environ.copy()
    for name in ("APP_ENV", "DATABASE_URL", "MIGRATION_DATABASE_URL", "TEST_DATABASE_URL", "TEST_DATABASE_ADMIN_URL"):
        environment.pop(name, None)
    environment["PYTHONDONTWRITEBYTECODE"] = "1"
    command = [sys.executable, "-I", "-B", "-m", "pytest", "tests/integration/test_account_foundation.py",
               "--account-foundation-manifest", str(manifest_path), "-q", "--tb=no", "--show-capture=no",
               "-p", "no:cacheprovider", "--basetemp", str(directory / "pytest"),
               "--junitxml", str(directory / "results.xml")]
    result = subprocess.run(command, cwd=ROOT, env=environment, capture_output=True, text=True, timeout=240)
    output = result.stdout + result.stderr
    for password in config.passwords.values():
        output = output.replace(password, "[REDACTED]")
    output = re.sub(r"(?i)postgres(?:ql)?(?:\+[a-z0-9]+)?://\S+", "[REDACTED_DATABASE_URL]", output)
    xml = ET.parse(directory / "results.xml")
    cases = [{"test": c.attrib.get("classname", "") + "::" + c.attrib["name"],
              "outcome": "failed" if c.find("failure") is not None or c.find("error") is not None
              else "skipped" if c.find("skipped") is not None else "passed"}
             for c in xml.iter("testcase")]
    final = []
    for name, target in manifest["targets"].items():
        allocation = Allocation.read(Path(target["record"]))
        settings = MigrationSettings(_env_file=Path(target["environment"]))
        validate_migration_target(settings.migration_database_url.get_secret_value(), allocation)
        engine = create_engine(settings.migration_database_url.get_secret_value(), poolclass=NullPool,
                               hide_parameters=True, echo=False, connect_args={"connect_timeout": 2})
        try:
            with engine.begin() as c:
                verify_allocation(c, allocation)
                tables = inspect(c).get_table_names(schema="public")
                entry = {"test_role": name, **asdict(allocation), "tables": tables}
                if "accounts" in tables:
                    entry["account_rows"] = c.exec_driver_sql("SELECT count(*) FROM public.accounts").scalar_one()
                if "trip_drafts" in tables:
                    entry["trip_rows"] = c.exec_driver_sql("SELECT count(*) FROM public.trip_drafts").scalar_one()
                if "alembic_version" in tables:
                    entry["revision"] = c.exec_driver_sql("SELECT version_num FROM public.alembic_version").scalar_one()
                final.append(entry)
        finally:
            engine.dispose()
    admin = config.targets["api"].set(username="tc_local_admin", password=config.passwords["bootstrap"], database="postgres")
    with local["connect"](admin) as c:
        names = [record["database"] for record in final]
        connections = c.execute("SELECT count(*) FROM pg_stat_activity WHERE datname=ANY(%s)", (names,)).fetchone()[0]
    summary = {"command": command, "exit_code": result.returncode, "tests": len(cases),
               "passed": sum(c["outcome"] == "passed" for c in cases), "cases": cases,
               "retained_allocations": final, "final_connections": connections,
               "limitations": ["Synthetic identities; no real provider/browser interoperability.",
                               "Independent backup of this evidence collection is pending."]}
    with (evidence / "pytest-output.txt").open("x", encoding="utf-8") as f:
        f.write(output)
    with (evidence / "results.json").open("x", encoding="utf-8") as f:
        json.dump(summary, f, indent=2)
    print(output)
    print(json.dumps({k: summary[k] for k in ("exit_code", "tests", "passed", "final_connections")}))
    return result.returncode if connections == 0 else 1


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--directory", type=Path, required=True)
    parser.add_argument("--evidence-directory", type=Path, required=True)
    args = parser.parse_args()
    try:
        return execute(args.directory, args.evidence_directory)
    except Exception:
        print("Account verification failed; retain allocations and inspect sanitized records. No cleanup or retry performed.")
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
