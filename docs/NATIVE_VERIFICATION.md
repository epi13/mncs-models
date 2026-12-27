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
producer or bind a compiler and source snapshot. Keep the existing receipt
workflow for source-bound studies and the separate residual and replay
measurement procedures until their orchestration has been migrated.
