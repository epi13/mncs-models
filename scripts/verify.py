#!/usr/bin/env python3
"""Launch native verification and publish only completed MNCS receipts."""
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

def inventory_bytes(root):
    """Run the same native inventory against a single explicitly granted tree."""
    with tempfile.TemporaryDirectory() as work:
        command = [str(BIN), "run-app", str(ROOT / "tests/inventory.json"),
                   "--library", str((TEST / "native").resolve()), "--library", str(STDLIB / "library"),
                   "--grant-fs", f"tree={root.resolve()}", "--grant-structured", "records",
                   "--step-budget", "120000000", "--", "inventory.json"]
        subprocess.run(command, cwd=work, stdout=subprocess.PIPE, check=True, timeout=600)
        return (Path(work) / "inventory.json").read_bytes()


def inventory(root):
    return json.loads(inventory_bytes(root))["files"]


def sources():
    return {item["path"]: item["sha256"] for item in inventory(ROOT)}


def revision(path):
    return subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=path, text=True).strip()

def verification(suite):
    command = [str(BIN), "run-app", "tests/verification.json",
               "--library", str(STDLIB / "library"), "--grant-structured", "records",
               "--step-budget", "3000000", "--", suite]
    return subprocess.check_output(command, cwd=ROOT, text=True, timeout=180).split()


def execute(suite, out, before, binary_hash, started):
    with tempfile.TemporaryDirectory(dir=out) as work:
        command = [str(BIN), "run-app", "tests/execute.json", "--library", str(TEST / "native"),
                   "--library", str(STDLIB / "library"), "--grant-time", "ticker",
                   "--grant-process", f"executor={BIN}", "--grant-structured", "records",
                   "--grant-fs", f"output={work}", "--step-budget", "60000000",
                   "--", str(BIN), LIBRARIES, suite]
        subprocess.run(command, cwd=ROOT, stdout=subprocess.PIPE, check=True, timeout=1500)
        stage = Path(work)
        (stage / "before.json").write_bytes(before)
        (stage / "after.json").write_bytes(inventory_bytes(ROOT))
        command = [str(BIN), "run-app", str(ROOT / "tests/receipt.json"),
                   "--library", str((TEST / "native").resolve()), "--library", str(STDLIB / "library"),
                   "--grant-structured", "records", "--grant-fs", f"tree={stage}",
                   "--step-budget", "60000000", "--", suite, str(started), binary_hash,
                   digest(BIN), revision(LANG), revision(TEST)]
        receipt = subprocess.check_output(command, cwd=stage, timeout=600)
        total = json.loads(receipt)["summary"]["total"]
        (stage / "receipt.json").write_bytes(receipt)
        for artifact in stage.iterdir():
            if artifact.name not in {"before.json", "after.json", "receipt.json"}:
                artifact.replace(out / artifact.name)
        (stage / "receipt.json").replace(out / "receipt.json")
        return total


# Match the native Test tool's shared, toolchain-scoped cache convention.
cache_scope = hashlib.sha256(str(BIN.resolve()).encode()).hexdigest()[:16]
os.environ.setdefault("MNCS_NATIVE_APPLICATION_CACHE_DIR", str(COMMON / "mncs-native-application-cache" / cache_scope))


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--output-root", default="outputs", help="Separate evidence directory; preserve previous receipts")
    parser.add_argument("--suite", default="all")
    args = parser.parse_args()
    before = inventory_bytes(ROOT)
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
        total = execute(suite, out, before, binary_hash, verification_started_at_unix_ms)
        print(f"Verified {total} native {suite} tests; receipt: {receipt_path}")


if __name__ == "__main__":
    main()
