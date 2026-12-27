#!/usr/bin/env python3
"""Prepare a pre-decision snapshot, then transport complete native Test outcomes.

No fitting, model arithmetic, outcome invention, or host selection/evaluation.
Run --prepare before verify.py; --evaluate afterward. This is an exploratory
eligibility replay, not a sealed author/reviewer trial or a telemetry collector.
"""
import argparse
import hashlib
import json
import os
from pathlib import Path
import subprocess
import time
import tempfile

ROOT = Path(__file__).resolve().parents[1]
COMMON = Path(subprocess.check_output(["git", "rev-parse", "--path-format=absolute", "--git-common-dir"], cwd=ROOT, text=True).strip())
FAMILY = COMMON.parent.parent
LANG = Path(os.environ.get("MNCS_LANGUAGE_DIR", FAMILY / "mncs-language"))
TEST = Path(os.environ.get("MNCS_TEST_DIR", FAMILY / "mncs-test"))
BIN = Path(os.environ.get("MNCS_BIN", LANG / "target/debug/mncs"))
OUT = ROOT / "outputs/decision-trial"
STDLIB = Path(os.environ.get("MNCS_STDLIB_DIR", FAMILY / "mncs-stdlib")).resolve()
os.environ.setdefault("MNCS_NATIVE_APPLICATION_CACHE_DIR", str(COMMON / "mncs-native-application-cache" / hashlib.sha256(str(BIN.resolve()).encode()).hexdigest()[:16]))


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def sources():
    return {str(p.relative_to(ROOT)): digest(p) for p in sorted(ROOT.rglob("*.mncs")) if p.is_file()}


def dependencies():
    return {str(p.relative_to(FAMILY)): digest(p) for base in [TEST / "native", LANG / "library"] for p in sorted(base.rglob("*.mncs")) if p.is_file()}


def write(name, value):
    path = OUT / name
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, indent=2, sort_keys=True) + "\n")
    return path


def number(x):
    return {"integer": {"value": x}}


def sequence(values):
    return {"sequence": {"values": values}}


def encode(value):
    """Transport the native replay projection to the callable ABI."""
    if isinstance(value, dict):
        return {"record": {"fields": {k: encode(v) for k, v in value.items()}}}
    if isinstance(value, list):
        return sequence([encode(v) for v in value])
    if isinstance(value, bool):
        return {"boolean": {"value": value}}
    if isinstance(value, str):
        return {"finite": {"variant": value}}
    return number(value)


def native(directory, *arguments):
    command = [str(BIN), "run-app", str(ROOT / "tests/replay_evidence.json"),
               "--library", str(STDLIB / "library"), "--grant-structured", "records",
               "--step-budget", "10000000", "--", *arguments]
    completed = subprocess.run(command, cwd=directory, capture_output=True, text=True, timeout=180)
    if completed.returncode:
        raise SystemExit(completed.stderr or "Native replay evidence rejected")
    return completed.stdout.split()


def payload(prepare, decision_at, facts):
    with tempfile.TemporaryDirectory() as work:
        request = {"schema_version": "mncs.models.replay-input/1", "prepare": prepare,
                   "decision_at": decision_at, "facts": facts}
        (Path(work) / "input.json").write_text(json.dumps(request))
        native(work, "input.json")
        return json.loads((Path(work) / "payload.json").read_bytes())


def call(module, function, arguments, label):
    args_path = write(f"replay/{label}.args.json", arguments)
    result_path = OUT / f"replay/{label}.json"
    result_path.unlink(missing_ok=True)
    command = [str(BIN), "call", f"src/models/{module}.mncs", "--module", f"mncs.models.{module}", "--function", function, "--args", str(args_path), "--library", "src", "--library", str(LANG / "library"), "--step-budget", "3000000", "--result", str(result_path)]
    start = time.monotonic()
    run = subprocess.run(command, cwd=ROOT, capture_output=True, text=True, timeout=180)
    wall = time.monotonic() - start
    if run.returncode or not result_path.is_file():
        raise SystemExit(run.stderr + run.stdout)
    response = json.loads(result_path.read_text())
    if response.get("status") != "returned" or response.get("call", {}).get("status") != "returned":
        raise SystemExit(f"Native call failed: {label}")
    return {"arguments_sha256": digest(args_path), "result_sha256": digest(result_path), "vm_steps": response["call"]["steps"], "cli_wall_seconds": wall, "scope": "CLI admission/cache, typed transport and native evaluation; not inference-only latency"}


def native_suite(base, suite):
    receipt_path = base / suite / "receipt.json"
    result_path = base / suite / "native-result.json"
    receipt = json.loads(receipt_path.read_text())
    snapshot = result_path.read_bytes()
    result_hash = hashlib.sha256(snapshot).hexdigest()
    if receipt["result_sha256"] != result_hash or receipt["suite"] != suite:
        raise SystemExit(f"Receipt mismatch: {suite}")
    with tempfile.TemporaryDirectory() as work:
        (Path(work) / result_path.name).write_bytes(snapshot)
        verdict, count = native(work, suite, result_path.name)
    result = json.loads(snapshot)
    steps = int(count)
    fact = {"cost": steps, "verdict": verdict,
            "observed_at": receipt.get("suite_finished_at_unix_ms", time.time_ns() // 1000000)}
    return receipt, fact, {"receipt_sha256": digest(receipt_path), "result_sha256": result_hash, "native_run_id": result["run_id"], "execution": result["execution"], "selection": result["selection"], "summary": result["summary"], "vm_steps": steps, "suite_wall_seconds": receipt["suite_wall_seconds"]}


parser = argparse.ArgumentParser()
parser.add_argument("--prepare", action="store_true")
parser.add_argument("--evaluate", action="store_true")
parser.add_argument("--output-root", default="outputs/decision-trial", help="Study directory containing baseline/ and verification/; existing plans are immutable")
args = parser.parse_args()
OUT = ROOT / args.output_root
if args.prepare == args.evaluate:
    raise SystemExit("Choose exactly one of --prepare or --evaluate")

SUITES = native(ROOT)
if args.prepare:
    if (OUT / "plan.json").exists():
        raise SystemExit("Plan already exists; preserve it and use a new output campaign for another trial")
    start = time.monotonic()
    source_hashes, dependency_hashes, binary_hash = sources(), dependencies(), digest(BIN)
    prior, facts = {}, []
    # These baseline executions exist before this decision; no final outcomes
    # enter the problem or its baseline call.
    for op, suite in enumerate(SUITES, 1):
        receipt, fact, observation = native_suite(OUT / "baseline", suite)
        prior[suite] = observation
        facts.append(fact)
    available_at = time.time_ns() // 1000000
    acquisition = time.monotonic() - start
    problem = encode(payload(True, available_at, facts)["problem"])
    plan = {"schema": "mncs.models.test-priority-plan/1", "status": "exploratory-eligibility-replay-no-model-or-heldout", "decision_at_unix_ms": available_at, "chronology": "Host observations, not independent clock/custody attestation", "feature_acquisition_wall_seconds": acquisition, "feature_acquisition_scope": "Read/hash native sources, dependencies, compiler and four prior receipts/results; excludes Environment entry/Store and native baseline call", "source_sha256": source_hashes, "dependency_sha256": dependency_hashes, "compiler_binary_sha256": binary_hash, "operations": {str(i): s for i, s in enumerate(SUITES, 1)}, "references": {"1000": "this exact source/dependency/compiler snapshot", "602": "source inventory and eligibility analysis; not an established best operation", "603": "exact four-suite permitted snapshot in problem", "604": "canonical native Test suite execution", "605": "existing guide_operations unique least prior VM cost", "606": "sum of owner-reported per-test VM steps; excludes compilation/admission", "301": "native Test assertion authority; handles require external source binding"}, "prior": prior, "problem": problem, "source_state_count": 1, "heldout_sealed": False, "model_invocations": 0}
    write("plan.json", plan)
    measurement = call("guidance", "guide_operations", [problem], "predecision-baseline")
    write("baseline-call.json", measurement)
    if sources() != source_hashes or dependencies() != dependency_hashes or digest(BIN) != binary_hash:
        raise SystemExit("Inputs changed during preparation; plan is invalid")
    print("Prepared source-bound plan and native deterministic baseline; no final outcomes read")
else:
    if (OUT / "replay-receipt.json").exists():
        raise SystemExit("Replay already recorded; preserve its results and use a new output campaign")
    plan = json.loads((OUT / "plan.json").read_text())
    if sources() != plan["source_sha256"] or dependencies() != plan["dependency_sha256"] or digest(BIN) != plan["compiler_binary_sha256"]:
        raise SystemExit("Frozen source, dependencies or compiler changed")
    facts, observations = [], {}
    for op, suite in enumerate(SUITES, 1):
        receipt, fact, observation = native_suite(OUT / "verification", suite)
        if receipt["source_sha256"] != plan["source_sha256"] or receipt["compiler_binary_sha256"] != plan["compiler_binary_sha256"] or receipt["suite_started_at_unix_ms"] <= plan["decision_at_unix_ms"]:
            raise SystemExit(f"Source/chronology mismatch: {suite}")
        observations[suite] = observation
        fact["observed_at"] = receipt["suite_finished_at_unix_ms"]
        facts.append(fact)
    rows = [encode(row) for row in payload(False, plan["decision_at_unix_ms"], facts)["rows"]]
    calls = {}
    for op in range(5):
        calls[str(op)] = call("trial", "evaluate_initial_test", [plan["problem"], number(1000), sequence(rows), number(op)], f"first-{op}")
    calls["missing-alternatives"] = call("trial", "evaluate_initial_test", [plan["problem"], number(1000), sequence(rows[:1]), number(1)], "missing-alternatives")
    if sources() != plan["source_sha256"] or dependencies() != plan["dependency_sha256"] or digest(BIN) != plan["compiler_binary_sha256"]:
        raise SystemExit("Frozen inputs changed during evaluation")
    write("replay-receipt.json", {"schema": "mncs.models.test-priority-replay/1", "plan_sha256": digest(OUT / "plan.json"), "calls": calls, "outcomes": observations, "row_references": {str(900 + op): {"operation": op, "native_result": f"verification/{suite}/native-result.json", "result_sha256": observations[suite]["result_sha256"]} for op, suite in enumerate(SUITES, 1)}, "model_invocations": 0, "controlled_weight_trial": "not-conducted-no-eligible-cohort", "utility_scope": "first native assertion failure only; no causal productivity or saved required executions"})
    print("Native complete-outcome replay recorded; abstention and missing alternatives retained")
