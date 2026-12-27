#!/usr/bin/env python3
"""Verification transport and receipt packaging; all model/evaluation semantics are MNCS."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import subprocess
import time
import tempfile

ROOT = Path(__file__).resolve().parents[1]
COMMON = Path(subprocess.check_output(
    ["git", "rev-parse", "--path-format=absolute", "--git-common-dir"], cwd=ROOT, text=True).strip())
FAMILY = COMMON.parent.parent
LANG = Path(os.environ.get("MNCS_LANGUAGE_DIR", FAMILY / "mncs-language"))
TEST = Path(os.environ.get("MNCS_TEST_DIR", FAMILY / "mncs-test"))
BIN = Path(os.environ.get("MNCS_BIN", LANG / "target/debug/mncs")).resolve()
STDLIB = Path(os.environ.get("MNCS_STDLIB_DIR", FAMILY / "mncs-stdlib")).resolve()
LIBRARIES = os.pathsep.join(str(p.resolve()) for p in (
    ROOT / "src", ROOT / "experiments/first_guidance", ROOT / "tests/fixtures",
    TEST / "native", LANG / "library"))

def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def inventory(root):
    """Run the same native inventory against a single explicitly granted tree."""
    with tempfile.TemporaryDirectory() as work:
        command = [str(BIN), "run-app", str(ROOT / "tests/inventory.json"),
                   "--library", str((TEST / "native").resolve()), "--library", str(STDLIB / "library"),
                   "--grant-fs", f"tree={root.resolve()}", "--grant-structured", "records",
                   "--step-budget", "120000000", "--", "inventory.json"]
        subprocess.run(command, cwd=work, stdout=subprocess.PIPE, check=True, timeout=600)
        return json.loads((Path(work) / "inventory.json").read_bytes())["files"]


def sources():
    return {str(Path(item["path"])): item["sha256"] for item in inventory(ROOT)}


def revision(path):
    return subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=path, text=True).strip()

def verification(suite):
    command = [str(BIN), "run-app", "tests/verification.json",
               "--library", str(STDLIB / "library"), "--grant-structured", "records",
               "--step-budget", "3000000", "--", suite]
    return subprocess.check_output(command, cwd=ROOT, text=True, timeout=180).split()


def execute(suite, out):
    with tempfile.TemporaryDirectory(dir=out) as work:
        command = [str(BIN), "run-app", "tests/execute.json", "--library", str(TEST / "native"),
                   "--library", str(STDLIB / "library"), "--grant-time", "ticker",
                   "--grant-process", f"executor={BIN}", "--grant-structured", "records",
                   "--grant-fs", f"output={work}", "--step-budget", "60000000",
                   "--", str(BIN), LIBRARIES, suite]
        subprocess.run(command, cwd=ROOT, stdout=subprocess.PIPE, check=True, timeout=1500)
        execution = json.loads((Path(work) / "execution.json").read_bytes())
        for artifact in Path(work).iterdir():
            artifact.replace(out / artifact.name)
        return execution


# Match the native Test tool's shared, toolchain-scoped cache convention.
cache_scope = hashlib.sha256(str(BIN.resolve()).encode()).hexdigest()[:16]
os.environ.setdefault("MNCS_NATIVE_APPLICATION_CACHE_DIR", str(COMMON / "mncs-native-application-cache" / cache_scope))


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--output-root", default="outputs", help="Separate evidence directory; preserve previous receipts")
    parser.add_argument("--suite", default="all")
    args = parser.parse_args()
    files = inventory(ROOT)
    source_hashes = {str(Path(item["path"])): item["sha256"] for item in files}
    sizes = {str(Path(item["path"])): item["size"] for item in files if item["path"].startswith("src/")}
    binary_hash = digest(BIN)
    verification_started_at_unix_ms = time.time_ns() // 1000000
    for suite in verification(args.suite):
        out = ROOT / args.output_root / suite
        out.mkdir(parents=True, exist_ok=True)
        result = out / "native-result.json"
        receipt_path = out / "receipt.json"
        # Invalidate stale successful evidence before beginning a new attempt.
        receipt_path.unlink(missing_ok=True)
        result.unlink(missing_ok=True)
        (out / "execution.json").unlink(missing_ok=True)
        execution = execute(suite, out)
        data = json.loads(result.read_bytes())
        measurements = {}
        for probe in execution["probes"]:
            measurements[probe["name"]] = {
                "sha256": probe["sha256"], "steps": probe["steps"],
                "wall_seconds": probe["duration_ms"] / 1000,
                "scope": "complete native invocation including fixture construction; wall includes CLI compilation/cache/transport",
            }
        if execution["refusal_sha256"]:
            measurements["compact_view_update"] = {"sha256": execution["refusal_sha256"],
                                                   "status": "expected_refusal", "diagnostic": "MNE198"}
        if sources() != source_hashes or digest(BIN) != binary_hash:
            raise SystemExit("Source or compiler changed during verification")
        receipt = {
            "schema": "mncs.models.verification-evidence/1", "suite": suite,
            "boundary": "native bounded models, DAGs, residual and operation-guidance contracts; mechanical verification only; activity audit is observational, not predictive utility; no operational integration or family conformance claim",
            "result_sha256": execution["result_sha256"], "native_run_id": data["run_id"],
            "summary": data["summary"], "execution": data["execution"],
            "suite_wall_seconds": execution["duration_ms"] / 1000, "wall_scope": "compilation and suite, not inference-only latency",
            "verification_started_at_unix_ms": verification_started_at_unix_ms,
            "suite_started_at_unix_ms": execution["started_ms"],
            "suite_finished_at_unix_ms": execution["finished_ms"],
            "chronology_scope": "Host clock observations, not authenticated custody or an independent clock attestation",
            "source_sha256": source_hashes, "compiler_binary_sha256": binary_hash,
            "observed_language_checkout": revision(LANG), "observed_test_checkout": revision(TEST),
            "checkout_revision_note": "Observed heads are not binary build attestations; the binary hash binds execution.",
            "measurements": measurements,
            "source_artifact_bytes": sizes,
        }
        receipt_path.write_text(json.dumps(receipt, indent=2) + "\n")
        print(f"Verified {data['summary']['total']} native {suite} tests; receipt: {receipt_path}")


if __name__ == "__main__":
    main()
