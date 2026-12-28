# Learn Candidate Handoff Contract (`mncs.models.learn-handoff/1`)

This document specifies the bounded typed handoff from `mncs-learn` (`mncs.learn-artifact/1`) into `mncs-models` structure and composition (`src/models/handoff.mncs` and `bin/mncs-models handoff`).

## Ownership boundary

- `mncs-learn` owns training, rights/evidence admission (`mncs.learn.evidence-bundle/1` + `mncs.learn.evidence-source/1`), dataset digest verification, and artifact emission.
- `mncs-models` owns model topology, bounded affine lowering, exact centroid evaluation, DAG composition, revision rebinding, rollback, and replayable structural verification.
- Topology remains independent from learned state. `mncs-models` does not train models, activate models, or claim that structural admission establishes training rights.

## Exact numerical equivalence

For a nearest-centroid artifact with `ndim` in `1..3`, `nclasses` in `1..4`, positive integer counts $n_k > 0$, and integer sums $S_{k,d}$:

- Each class centroid coordinate uses truncating integer division toward zero: $c_{k,d} = \text{trunc}(S_{k,d} / n_k)$, matching `mncs.learn.centroid.v1`.
- Squared Euclidean distance is $\text{dist2}_k(x) = \sum_{d=0}^{\text{ndim}-1} (x_d - c_{k,d})^2 = \|x\|^2 - (2 c_k \cdot x - \|c_k\|^2)$.
- Lowering to `mncs.models.micro.Model` sets `Topology { inputs: ndim, hidden: 0, outputs: nclasses, relu: false }`, weights $w_{k,d} = 2 c_{k,d}$, and bias $b_k = -\|c_k\|^2$.
- Ties resolve to the lowest class slot index (`strict <` on `dist2`, equivalently `strict >` on affine score).
- **Range constraint (no silent clipping)**: `mncs.models.micro` restricts parameters to `[-100, 100]` and inputs to `[-1000, 1000]`. When any $w_{k,d}$ or $b_k$ falls outside `[-100, 100]` (for example, `examples/two-class.json` where $c_1 = (11, 0) \implies b_1 = -121$), `lower_to_micro` explicitly refuses (`status = 2`, `micro_representable = false`) without rounding or clipping. `eval_centroid` provides exact checked `i64` nearest-centroid evaluation for all valid shapes and classifies overflow as `status = 3` without trapping.

## Composition, revision, and rollback

- Representable 2-class lowered models compose directly into `mncs.models.compose.Assembly` via `compose_two_class` with a compatible downstream decision-margin node (`s_1 - s_0`).
- Candidate replacement uses `compose.rebind`, rejecting stale parents (`revision <= a.revision`), incompatible topologies, and unversioned parameter mutations.
- Rollback rebinds the preserved prior `Model` at a new monotonic assembly revision, restoring exact predictions and trace lineage while leaving the original assembly immutable.
- Deterministic bypass via `residual.decide_residual` with `resolved = true` performs zero learned work (`invoked = false`, `multiplies = 0`, `parameter_checks = 0`).

## Verification

- Native unit & composition suite: `mncs-gen10 test tests/native/handoff.mncs --library src --library "$MNCS_TEST_ROOT/native" --library "$MNCS_STDLIB_ROOT/library" --step-budget 3000000 --format text`
- Live consumer CLI: `bin/mncs-models handoff <learn-artifact.json> <x0,x1,...>`
