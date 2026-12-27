# mncs-models

<!-- MNCS:generated:begin -->
## Project entry

Canonical MNCS model construction and composition layer for machine-native ML/AI systems: models as explicit typed computational structures assembled from composable primitives.

Declared capabilities (declarations do not establish execution health):


Semantic sources and ownership: `.mncs/projections.json`.
<!-- MNCS:generated:end -->

See [native Models verification](docs/NATIVE_VERIFICATION.md) for the six-suite launcher and evidence checker.

Canonical MNCS model construction and composition layer for machine-native ML/AI systems.

> **Core thesis:** a model is an explicit, typed computational structure assembled from composable primitives. Named architectures are useful recipes and research references, not the ontology of the repository.

`mncs-models` replaces the model-construction role that previously lived inside `machine-native-experimental-learning`. The surrounding MNCS family now owns most of the machinery that used to make an all-in-one experimental-learning repository necessary. This repository can therefore stay focused on the models themselves: what components exist, how they connect, what state and parameters they declare, how computation is routed or repeated, and how larger heterogeneous model stacks are composed.

The repository is intentionally architecture-open. It must be able to represent compact classifiers, specialist ensembles, transformers, recurrent and looped-depth systems, state-space and recurrent sequence models, mixtures of experts, multimodal systems, graph-based models, generative models, and future architectures that do not yet have a stable name.

## Agent demand and bounded decision guidance

Native demand classification now checks reviewed activity/support/evidence joins,
exclusions and unknowns. A bounded operation-selection contract preserves an
owner-supplied permitted set, deterministic bypass, least-cost baseline, abstention
and separate observed outcomes. It executes no tooling and fits no learned guide.

Run `python3 scripts/verify.py` (71 native tests). See the
[activity and ambience audit](docs/AGENT_BURDEN.md),
[native guidance contracts](docs/DECISION_GUIDANCE.md) and RFC 0005.
Historical context/projection deficiencies support deterministic improvements;
no defensible burden-saving or learned-guidance utility cohort was established.

## Residual intelligence and proportional execution

Deterministic resolutions now have a model-free native gate. Learned inference
requires a named unresolved question, pre-decision evidence and benefit justification.
The same Model supports compact 5/20/100-slot backing, immutable edits, projected DAG
admission and lexical validation reuse. No caller-supplied validation certificate
is trusted.

Run `python3 scripts/verify.py` (including the preserved 45 native tests), then
`python3 scripts/measure_residual.py` for source-bound stage measurements and numeric
JSON interchange. See [residual contracts and measured costs](docs/RESIDUAL_INTELLIGENCE.md),
[the real-evidence audit](docs/OPERATIONAL_EVIDENCE.md), and
[the direct-weight trial boundary](docs/DIRECT_WEIGHT_TRIAL.md).
No real predictive utility or controlled LLM authoring advantage was established.

## Executable native composition

The canonical foundation now includes a bounded acyclic assembly of independently
identified micro-models, explicit lane contracts, deterministic sum/concatenation,
learned glue, component revision and rollback, refusal propagation and source traces.
The same executor is verified at two, three and ten connected components.

Run `python3 scripts/verify.py` to verify the original fourteen native tests plus
the composition suite and record native callable measurements. See
[composition contracts and measured results](docs/COMPOSITION.md). The frozen
synthetic experiment found that a local glue edit regressed held-out performance;
the strong deterministic baseline remains best. No operational integration or
agent-efficiency improvement is claimed.

## What this repository owns

`mncs-models` owns the **structural definition and construction of models**.

That includes:

- canonical model graphs and model-stack composition;
- model components, ports, edges, dataflow, and stateflow;
- parameter declarations and parameter-sharing relationships;
- recurrent regions, loops, iterative depth, and adaptive computation structure;
- routers, gates, sparse activation, expert sets, and conditional computation;
- parallel specialist/classifier structures and aggregation;
- representation, mixing, transformation, normalization, and readout/head structure;
- multimodal and heterogeneous model composition;
- explicit interfaces to memory, retrieval, tools, or other external capabilities without taking ownership of those systems;
- model identity, structural manifests, topology digests, and reproducible construction inputs;
- reference constructions that demonstrate how known architecture families emerge from the common primitives;
- machine-native descriptions needed by learning, storage, execution, verification, and other MNCS systems.

The repository should eventually be able to answer questions such as:

- What is this model made of?
- How are its components connected?
- Which parameters or state are shared?
- Where does recurrence occur?
- Which paths are conditional or sparse?
- Which components can execute in parallel?
- Which inputs, outputs, state channels, and capability dependencies does the model expose?
- How can another MNCS subsystem address a precise part of the model for learning, storage, verification, or execution?

## What this repository does not own

Keep the boundary sharp. `mncs-models` is not a replacement for the rest of the MNCS ML stack.

- **`mncs-learn`** owns learning semantics, adaptation proposals, evaluation, commit/reject/defer decisions, plasticity, and evidence-governed state transition.
- **`mncs-ingest`** owns conversion of external/raw information into machine-native observations and evidence.
- **`mncs-memory`** owns memory behavior, persistence/retrieval semantics, and memory-specific reasoning contracts.
- **`mncs-store`** owns durable artifact/state storage, including model artifacts, parameters, checkpoints, and related content where applicable.
- **`mncs-rights-provenance`** owns rights and provenance policy/lineage.
- **`mncs-fabric`** and execution infrastructure own placement, scheduling, devices, distributed execution, and worker availability.
- **`mncs-actions`, `mncs-test`, `mncs-debug`, `mncs-doctor`, `mncs-forge`, and related tooling** own verification, diagnostics, orchestration, and family-level evidence rather than model semantics.
- Dataset management, experiment tracking, deployment, serving, UI, and general benchmark infrastructure do not belong here unless a model-level contract genuinely requires a small interface to them.

A model may *declare* dependencies on memory, retrieval, tools, accelerators, precision, or other capabilities. Declaring an interface is not the same as owning the subsystem behind that interface.

## Design principle: primitives first, architecture names second

Do not build the repository as a collection of isolated architecture silos such as:

```text
transformer/
mamba/
moe/
loop-transformer/
next-paper-name/
```

Those names are useful as reference constructions, but they should be expressed from a smaller set of reusable model concepts.

The conceptual vocabulary is expected to converge around structures such as:

```text
Model
 ├─ Interface
 ├─ Component
 ├─ Port
 ├─ Edge / Connection
 ├─ Representation
 ├─ Transform
 ├─ Mixer
 ├─ State
 ├─ Parameter Set
 ├─ Parameter Sharing
 ├─ Router / Gate
 ├─ Expert Set
 ├─ Recurrent Region / Loop
 ├─ Aggregator
 ├─ Readout / Head
 └─ Composition / Submodel
```

The final native vocabulary must be driven by actual implementation pressure and MNCS-language capability rather than by this provisional list.

Known architectures should then become reproducible constructions over the shared primitives. For example, a dense transformer, a sparse MoE transformer, a recurrent-depth transformer, and a state-space/expert hybrid should share the parts that are actually semantically shared instead of duplicating entire architecture hierarchies.

## Dynamic and heterogeneous computation are first-class

MNCS should not assume that a useful model is one homogeneous feed-forward tensor stack.

A model graph may contain:

- small specialist classifiers executing in parallel;
- learned routers selecting a subset of specialists;
- shared blocks reused for multiple recurrent-depth steps;
- attention and state-space components in the same sequence model;
- modality-specific paths that merge later;
- experts with different internal structures;
- memory-conditioned or retrieval-conditioned subgraphs;
- deterministic and learned components in one stack;
- components that operate at different timescales;
- dynamically selected computation bounded by explicit model contracts.

This is a core use case, not an edge case.

## Explicit state and identity

A model definition must distinguish structure from mutable learned state.

At minimum, the architecture should make it possible for other MNCS systems to identify:

1. the structural model graph;
2. parameter/state declarations;
3. parameter-sharing relationships;
4. externally stored parameter/state artifacts;
5. runtime-only/transient state;
6. addressable components and submodels;
7. construction inputs and dependencies;
8. a deterministic structural identity or digest when semantics permit it.

`mncs-models` describes these things. It should not become the storage engine for them.

## One evolving implementation

This project currently has no compatibility burden that justifies parallel frozen implementations.

**Build and improve one canonical implementation.** When the design changes, migrate the repository and its known MNCS consumers forward together. Do not create `v1`, `v2`, `legacy`, `next`, or parallel half-implementations simply to avoid updating current code.

Versioned compatibility layers are appropriate only when a real external compatibility requirement exists. A schema/revision identifier used for serialized artifacts is not permission to maintain multiple competing product architectures.

## Machine-native direction

The desired end state is native MNCS expression of model structure and the critical semantics required to construct, inspect, validate, address, and execute model graphs.

Until `mncs-language` can represent a concept correctly:

- use the smallest transport-neutral or host bootstrap needed to make the pressure concrete;
- label bootstrap artifacts as such;
- record the missing language/runtime capability;
- push useful general primitives into the appropriate MNCS repository;
- do not invent attractive `.mncs` syntax and present it as executable;
- do not let a temporary host-language model framework become the permanent product by accident.

## Research posture

This repository should continuously absorb useful advances in model architecture without chasing paper names for their own sake.

Active areas include, but are not limited to:

- compact and parallel specialist/classifier systems;
- sparse and conditional computation;
- mixtures of experts and learned routing;
- recurrent-depth and looped transformers;
- adaptive computation and early-exit structures;
- recurrent, state-space, and hybrid sequence models;
- multimodal and modality-specialized composition;
- retrieval- and memory-conditioned models;
- graph and relational models;
- diffusion, flow, autoregressive, energy-based, and other generative constructions;
- model composition, architecture search, and eventually machine-constructed model topologies.

New research should normally pressure the common primitive set before introducing a one-off architecture abstraction.

See [`docs/RESEARCH_DIRECTIONS.md`](docs/RESEARCH_DIRECTIONS.md).

## Repository map

```text
AGENTS.md
    contributor/agent invariants and entry procedure

README.md
    project orientation and repository boundary

ROADMAP.md
    ordered path from scaffold to native model construction

mncs-boundary.json
    machine-readable ownership and integration boundary

rfcs/0001-model-construction-and-composition.md
    initial normative architecture decision

docs/ARCHITECTURE.md
    provisional model graph and primitive taxonomy

docs/INTEGRATION.md
    contracts with the wider MNCS family

docs/RESEARCH_DIRECTIONS.md
    architecture research intake and evaluation discipline
```

The executable foundation is now native MNCS: one or two bounded dense layers,
explicit numerical parameters, validation, inference, immutable parameter edits,
and provenance-preserving complementary-view predictions. It supports up to 100
parameters without an external inference runtime.

Run `python3 scripts/verify.py` with sibling MNCS Language, Test and Stdlib checkouts.
Set `MNCS_STDLIB_DIR` to use another Stdlib checkout. The native application
in `tests/verification.mncs` selects suites and probes, checks complete passing
Test reports against the selected identities and source paths, and admits
step counts only from the requested module and function. It accepts up to 128
tests per suite. The native executor runs each suite and its probes, checks
the composition refusal for compiler error `MNE198`, and saves the raw
reports with their hashes and timing in `execution.json`.

For replay, `tests/receipt.mncs` compares the source inventories and compiler
hashes collected before and after execution, verifies the stored reports
against the execution hashes, and emits the existing
`mncs.models.verification-evidence/1` receipt. The compiler's summary and
execution objects pass through unchanged. Timings are expressed in seconds
with millisecond resolution. The receipt records the observed toolchain
revisions and does not attest how the compiler binary was built.

The Python launcher supplies Git revisions, compiler hashes, and the initial
timestamp. It stages each run in a separate directory and publishes
`receipt.json` last, after the native checks succeed. Use the launcher for a
source-bound replay receipt. The direct command below produces the execution
report and raw artifacts alone.

To run a single suite directly from the repository root on Linux, choose an
empty output directory and one of `foundation`, `composition`, `residual`,
`guidance`, `replay` or `feasibility`.

```sh
bin="$PWD/../mncs-language/target/release/mncs"
libs="$PWD/src:$PWD/experiments/first_guidance:$PWD/tests/fixtures:$PWD/../mncs-test/native:$PWD/../mncs-language/library"
mkdir -p outputs/new-composition
"$bin" run-app tests/execute.json --library ../mncs-test/native \
  --library ../mncs-stdlib/library --grant-time ticker \
  --grant-process executor="$bin" --grant-structured records \
  --grant-fs output=outputs/new-composition --step-budget 60000000 \
  -- "$bin" "$libs" composition
```

A failed run can leave partial reports. Use a fresh directory for each
attempt and require a successful exit and the final `execution.json`.


See [the native foundation](docs/NATIVE_FOUNDATION.md) for authoring instructions,
numerical contracts, the synthetic proving ground and source-bound execution
receipts under `outputs/foundation/`. The broader graph architecture described
below remains a development direction, not an implemented capability claim.

### Source inventory

Verification, measurement and replay use `tests/inventory.mncs` for source
paths, byte counts and SHA-256 hashes. Run it directly from the checkout to
inspect the inventory.

```sh
../mncs-language/target/release/mncs run-app tests/inventory.json \
  --library ../mncs-test/native --library ../mncs-stdlib/library \
  --grant-fs tree=. --grant-structured records --step-budget 120000000 \
  -- source-inventory.json
```

The application compares the recursive list of regular `.mncs` files with
the indexed reader's paths. It rejects an empty inventory, an indexed source
symlink, a missing path, a short read or a file over 4 MiB. The reader supports
up to 1,024 indexed entries per tree including unrelated files and relative
paths up to 64 bytes. Use a clean linked worktree and keep large output trees
outside it. Run writers sequentially while collecting evidence. Each inventory
is an observation of the filesystem and cannot guarantee an atomic snapshot.

## Definition of a healthy foundation

The project is progressing in the intended direction when:

- models are represented compositionally rather than as unrelated named architecture silos;
- recurrence, routing, parameter sharing, sparse activation, and heterogeneous submodels are first-class structural concepts;
- model structure can be addressed and identified independently from learned parameter values;
- `mncs-learn` can target model state/topology without owning model definitions;
- `mncs-store` can persist model artifacts without defining model semantics;
- memory can participate through explicit interfaces without being reimplemented here;
- execution backends can consume the same model contract without redefining it;
- new research architectures can usually be expressed by composing existing primitives or by adding a genuinely general missing primitive;
- native MNCS expression steadily replaces bootstrap host artifacts;
- there is one canonical implementation rather than artificial generations of frozen partial designs.

## Start here

Agents and contributors should read, in order:

1. [`AGENTS.md`](AGENTS.md)
2. [`rfcs/0001-model-construction-and-composition.md`](rfcs/0001-model-construction-and-composition.md)
3. [`docs/ARCHITECTURE.md`](docs/ARCHITECTURE.md)
4. [`docs/INTEGRATION.md`](docs/INTEGRATION.md)
5. [`ROADMAP.md`](ROADMAP.md)
6. [`docs/RESEARCH_DIRECTIONS.md`](docs/RESEARCH_DIRECTIONS.md)

Then inspect the current heads and relevant RFCs/docs of the MNCS repositories this project depends on before writing implementation code.

## License

Apache-2.0.

## Prior test-prioritization eligibility investigation

[Source-bound eligibility and complete native outcome replay](docs/TEST_PRIORITY_EVIDENCE.md)
examines the repaired deterministic baseline. The available replay does not supply
an eligible changed-source learning cohort; no learned utility or controlled
direct-weight trial is claimed. Existing negative results remain preserved.
Run `python3 scripts/verify.py --output-root outputs/my-check` to retain prior
receipts; `--suite replay` checks the complete-alternative evaluation boundary.

## Executed tiny-model feasibility

The [first direct-weight feasibility study](docs/FIRST_GUIDANCE_FEASIBILITY.md)
authored and executed a five-parameter native model, made two native edits, and
evaluated six controlled source groups with varying actual Test outcomes. The
revised model selected a failure first in 3/5 failure-bearing groups, matching the
informed deterministic rule; selection cost exceeded the cheap probe executions.
This is bounded exploratory feasibility, not demonstrated operational usefulness.
All 86 prior native tests are preserved; five adapter guard tests bring the suite
to 91. Exact weights, predictions, outcomes and costs are in `outputs/first-guidance`.
