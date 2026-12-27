# Native Models verification

Run from a clean Models checkout with the trusted Gen-10 executable on
PATH. Set FAMILY to the directory containing mncs-test, mncs-stdlib and
mncs-language. The checkout itself may be a linked worktree elsewhere.

```sh
export MNCS_TEST_ROOT="$FAMILY/mncs-test"
export MNCS_STDLIB_ROOT="$FAMILY/mncs-stdlib"
export MNCS_LIBRARY_PATH="$MNCS_STDLIB_ROOT/library"
compiler=$(realpath "$(command -v mncs-gen10)")
models=$PWD
libraries="$models/src:$models/experiments/first_guidance:$models/tests/fixtures:$MNCS_TEST_ROOT/native:$FAMILY/mncs-language/library"
evidence=$(mktemp -d)
bin/mncs-models run --grant-process "executor=$compiler" --grant-fs "output=$evidence" -- "$compiler" "$libraries" all &&
  (cd "$evidence" && "$models/bin/mncs-models" check)
```

The launcher selects an MNCS application. Only the run route needs the
clock, process and output grants. Use a new empty directory per run.
The run route prints the number of completed suites. Require a successful
exit from both commands before accepting a batch. The check route reopens
the six reports, validates complete selection and passing verdicts, and
checks the stored hashes of reports, callable probes and the composition
refusal. The refusal has a single owner and retains its original name.
A failure may leave partial output. Preserve it separately for diagnosis.

To collect one suite, replace `all` with `foundation`, `composition`,
`residual`, `guidance`, `replay` or `feasibility`. Single-suite files
retain their original names for the source-bound receipt application.
The batch checker requires the complete set of suite-prefixed files.

The batch provides mechanical test evidence. Its local hashes detect
changes relative to the execution records. They do not authenticate the
producer or bind a compiler and source snapshot. Use the following
procedures for additional provenance. Keep all evidence outside the source
tree. The GitHub job builds the compiler from the last pinned Language
workspace before archival. All Models entry points execute MNCS.

## Measurement

From the Models root with the variables above, run the frozen-input study.

```sh
stages=$(mktemp -d)
bin/mncs-models measure --grant-process "executor=$compiler" --grant-fs "output=$stages" -- "$compiler" "$libraries"
```

This records 23 individual stage calls and two weight trials. Each raw
result is hashed. The two weight calls must share a scorer artifact.
The manifest records VM steps and process duration in milliseconds.
Each input comes from the published `outputs/residual/*.args.json`
fixtures at the tested revision. These preserve the original numerical
inputs when a producer changes. For current upstream values, run the same
command with a different empty output directory and append `live` after
`"$libraries"`. The dependent calls construct their inputs in MNCS, including
the revised model for revalidation. Their VM steps include producer work.
Use the frozen mode to isolate consumer costs. The two weight trials use
the same published numerical inputs in either mode.

## Replay

Use a clean checkout and a trusted compiler. Start with the completed
batch above. From its evidence directory, bind the source inventories
and prepare the decision before executing any later batch.

```sh
cd "$evidence"
"$models/bin/mncs-models" inventory --grant-fs "tree=$models" -- sources.json
"$models/bin/mncs-models" inventory --grant-fs "tree=$MNCS_TEST_ROOT/native" -- test.json
"$models/bin/mncs-models" inventory --grant-fs "tree=$FAMILY/mncs-language/library" -- language.json
"$models/bin/mncs-models" replay prepare "$(sha256sum "$compiler" | cut -d' ' -f1)"
```

Return to the Models root. Run and check a second batch in a fresh empty
directory. Recreate the three inventories there with the commands above.
Copy only the original plan into the new directory. Run from that directory.

```sh
cp "$evidence/plan.json" .
"$models/bin/mncs-models" replay evaluate "$(sha256sum "$compiler" | cut -d' ' -f1)"
```

Here `evidence` still refers to the first directory. The evaluator compares
snapshot identities and the recomputed baseline, requires later execution
times, and checks abstention and all four choices. A deliberately incomplete
alternative set must be refused. Preserve both directories together.
The study uses local timestamps and compiler digests supplied by the caller.
It does not attest custody, measure productivity, or train a model.

## Single-suite receipts

For the original verification-evidence/1 schema, collect an inventory
outside the execution directory before running a single suite. Record
the compiler digest and start time before execution. The following
example uses a new directory and publishes the receipt only on success.

```sh
set -eu
cd "$models"
before=$(mktemp -d)
single=$(mktemp -d)
(cd "$before" && "$models/bin/mncs-models" inventory --grant-fs "tree=$models" -- before.json)
digest=$(sha256sum "$compiler" | cut -d' ' -f1)
started=$(date +%s%3N)
bin/mncs-models run --grant-process "executor=$compiler" --grant-fs "output=$single" -- "$compiler" "$libraries" composition
cd "$single"
cp "$before/before.json" .
"$models/bin/mncs-models" inventory --grant-fs "tree=$models" -- after.json
"$models/bin/mncs-models" receipt composition "$started" "$digest" "$(sha256sum "$compiler" | cut -d' ' -f1)" "$(git -C "$FAMILY/mncs-language" rev-parse HEAD)" "$(git -C "$MNCS_TEST_ROOT" rev-parse HEAD)" > receipt.tmp
mv receipt.tmp receipt.json
```
