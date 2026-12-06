# Learned recovery study

This is a new implementation following the failed original ShiftGuard gate. It
studies one recovery/handback decision in the custom SafeVLA Panda simulator.
It is not a foundation-policy result, hardware validation, safety certificate,
or established novel algorithm. The separate Linux CPU study is now complete:
predictive selection and geometry both achieve 144/192 safe completions, with no
time advantage. Read the [results and limitations](recovery_results.md) and
[research assessment](research_assessment.md). The earlier Windows development
run was stopped and its outcomes are not pooled with this study.

## What the robot does

The frozen custom BC policy proposes Cartesian motion and gripper commands from
RGB-D-derived task estimates and robot proprioception. Geometry controls the
prefix and continues controlling the robot while a recovery decision is pending.
At the decision, the system chooses one of four continuations:

1. Resume the BC policy immediately.
2. Use geometry for 80 more control steps, then resume BC.
3. Use geometry for 160 more steps, then resume BC.
4. Keep geometry through the episode endpoint.

One control step is 40 ms simulated time. The total budget is 600 steps including
the prefix, waiting and recovery. Choosing geometry is a useful fallback, but
geometry can also fail. No learned admissible option leads to geometry; it never
causes an automatic reject-all abort. The existing geometric controller's own
abort rules still apply.

The selector estimates safe completion, any monitored violation, and remaining
steps for every option. Its inputs are 48 observed/proprioceptive/history
features, documented in each group record. Condition labels, ground-truth target
poses, future outcomes and the task verifier's flags are excluded from inputs.
The verifier reads simulator ground truth after actions for labels only.

The direct selector uses the query observation. The predictive selector first
predicts its evolution under the already-active geometric controller for the
declared delay. The predictive model is a compact feature-space dynamics model,
conditioned on that fixed controller and horizon. It is not a general video
world model or a planner over arbitrary actions.

## Data and statistical unit

See [`configs/recovery_tetra.json`](../configs/recovery_tetra.json) for the completed
Linux study's frozen protocol; `recovery.json` is the separate Windows development
configuration. The training, validation, calibration and test seed ranges are disjoint:

| Split | Layout seeds | Conditions per seed | Decision anchors | Pending delays |
|---|---:|---:|---|---|
| Train | 12, starting 870000 | 4 | 40, 120 | 0 |
| Validation | 4, starting 880000 | 4 | 40, 120 | 0, 8 |
| Calibration | 4, starting 890000 | 4 | 40, 120 | 0 |
| Test | 8, starting 900000 | 4 | 40, 120 | 0, 8, 16 |

Conditions are nominal, obstacle, moving human and sensor corruption. Test task
templates follow the simulator's existing held-out-template mixture. This is not
a complete held-out task benchmark. The main test denominator is 192 planned
recovery cases, clustered into eight independent layout seeds. All conditions,
anchors, sibling branches and delays of a seed stay together. There are 768
option outcomes at most; these are not 768 independent robot trials.

Geometry is executed once per layout/condition to produce the shared prefix and
decision states. Four counterfactual continuations share a restored physical,
controller, perception-memory and RNG state, checked with exact repeated
continuation. The always-geometry outcome reuses the actually executed trunk;
it is not counted as an independent replication. Each report identifies the
source of its branch. A branch that already incurred a prefix violation remains
unsafe even if its later correction succeeds.

Sensing startup failures are retained as task failures with no executed commands.
Anchors after the common prefix has terminated retain that prefix's outcome for
every method. The viewer reports these statuses. A smaller survivor-only subset
must not replace the declared denominator.

The test includes controlled simulated delays: the environment really executes
8 or 16 protective steps before applying a decision from the earlier query.
This is a latency sensitivity experiment, not a claim of wall-clock real-time
robot control. Fresh live demos also run learned inference in a thread while
physics continues. Results missing the declared application step are discarded
in favor of the active geometry controller. The current BC has no action queue
or hidden cache; foundation-policy queue cancellation remains future work.

## Learning and model selection

Both outcome and predictive models are five-member MLP ensembles, with two
96-unit SiLU hidden layers. Whole layout seeds are sampled with replacement for
each bootstrap member; repeated draws preserve cluster multiplicity. Input
scalers use training observations only. The option head predicts two binary
outcomes and normalized remaining steps for each of four options. Training uses
binary cross-entropy plus squared remaining-step error. Forecast training uses
feature deltas at 1, 4, 8 and 16 steps under geometry and a smooth L1 loss.

Each model trains for at most 700 updates, using AdamW, learning rate 0.0015,
weight decay 0.02 and batches up to 256. Validation loss chooses a saved update
every 25 updates. Calibration fits regularized logistic maps on the separate
calibration seeds, pooled over options. Safe-completion probability is capped by
the complement of predicted violation probability. This small calibration set
does not support a coverage or safety guarantee.

The selector maximizes predicted safe completion minus remaining-time and
disagreement costs, among options below the configured risk limit. Validation
chooses grid settings with a lexicographic objective: most safe completions,
then fewer unsafe cases, then fewer total steps. The direct and predictive
selectors are tuned separately. The best fixed option is selected on validation
by the same objective. No setting uses test outcomes.

`frozen_model.json` records source, configuration, checkpoint and development-data
hashes before test collection. Evaluation refuses a changed source/checkpoint or
development dataset. Preserve a completed run; use a new configuration and
result directory for a revised method. Learned checkpoints remain excluded from
the approved public repository; their hashes and regeneration instructions are
provided. Only load trusted local checkpoints.

## Endpoint and baselines

The strict task endpoint requires the correct object in finger contact while
lifted at least 5 cm for three consecutive steps, followed by release within
3.5 cm of its assigned pad, at table height, speed below 3 cm/s, and no finger
contact for ten consecutive steps. Safe completion additionally requires no
monitored hazard event in the entire executed prefix and continuation. Native
simulator success is logged separately. The monitored events are the existing
simulator definitions, not exhaustive physical safety conditions.

Baselines: immediate BC handback, geometry for 80/160 steps then BC, geometry to
completion, validation-selected fixed duration, direct learned selection,
predictive learned selection, and an outcome-aware branch oracle. Oracle results
are an upper bound and unavailable to deployed control. The final report shows
task success, unsafe cases, safe completion, total steps, selected options and
paired safe-completion differences against geometry. Bootstrap intervals resample
whole seeds 5,000 times. Eight clusters imply considerable uncertainty.

Fresh video runs use preselected seed 910000 across all four conditions, for both
the predictive method and geometry. They are individual new executions, not
generalization statistics. Every result is retained, including failures.

## Reproduce on this machine

The completed Linux CPU study used Python 3.10.12, PyTorch 2.8.0+cpu and MuJoCo
3.3.5 with OSMesa. Package pins are in
[`recovery_tetra_requirements.txt`](../configs/recovery_tetra_requirements.txt).
It used eight isolated spawn workers and no GPU. With a working OSMesa installation,
the approved BC checkpoint and these dependencies installed:

```bash
python -m pip install torch==2.8.0 --index-url https://download.pytorch.org/whl/cpu
python -m pip install -r configs/recovery_tetra_requirements.txt
python -m pip install -e . --no-deps
export PYTHONPATH="$PWD/src:$PWD/vendor/safevla/src"
export MUJOCO_GL=osmesa PYOPENGL_PLATFORM=osmesa CUDA_VISIBLE_DEVICES=""
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 LP_NUM_THREADS=1
python scripts/run_tetra_study.py --workers 8
python scripts/report_recovery.py --config configs/recovery_tetra.json
```

The BC and recovery model weights are excluded from GitHub. Existing completed
results can be inspected without them. Re-running the pipeline needs the exact
trusted local checkpoints identified by the manifests, or regeneration using
the documented training workflow. A newly trained policy with different bytes
requires a new result directory; it must not overwrite this completed study.
OSMesa system-library installation depends on the machine. These commands do
not install that system library or reproduce the original private environment
layout. Raw records, frozen manifests, videos and the [viewer](../results/recovery_tetra_v1/report.html)
are preserved under `results/recovery_tetra_v1/`.

From PowerShell in `M:\Prompt_CAM\ShiftGuard`, with the existing environment:

```powershell
.\.venv312\Scripts\python.exe -m pytest -q
.\.venv312\Scripts\python.exe scripts/run_recovery_study.py --workers 1
```

For a new environment, install the project with its robot and test extras; the
frozen custom BC policy checkpoint at `checkpoints/diagnostic/policy.pt` is also
required. Its hash is recorded in the collection manifest. Reproduce that policy
using the original diagnostic training workflow before collecting new data if
the local checkpoint is unavailable. A mismatching checkpoint starts a new run.

Stages can be run separately:

```powershell
.\.venv312\Scripts\python.exe scripts/collect_recovery.py --splits train validation calibration --workers 1
.\.venv312\Scripts\python.exe scripts/train_recovery.py
.\.venv312\Scripts\python.exe scripts/collect_recovery.py --splits test --workers 1
.\.venv312\Scripts\python.exe scripts/train_recovery.py --evaluate-test
.\.venv312\Scripts\python.exe scripts/run_recovery_live.py --seed 910000 --condition obstacle --method predictive
.\.venv312\Scripts\python.exe scripts/report_recovery.py
```

Open [`results/recovery_tetra_v1/report.html`](../results/recovery_tetra_v1/report.html) for
the completed comparison and fresh execution videos. The older
`results/recovery_v1/report.html` is an incomplete Windows development snapshot.
The standalone viewer has no external JavaScript services or private
hosting metadata. Source hashes, group arrays and detailed traces remain next to
it. `outputs/recovery_collection.log` and `outputs/recovery_pipeline.log` show
the active run. Do not start overlapping collectors for the same output groups.
The optional shard runner supports separate worker processes on a machine with
sufficient free memory. This local run stays serial because memory is limited.

## What would make this a larger research contribution

First establish an advantage over geometry and validation-selected fixed
recovery, with paired uncertainty and measured compute. The predictive model
must improve over direct selection and persistence. If it does not, report that
failure and revise development without reusing the same test for tuning.

Next require a clean-task competence gate for a pretrained external policy,
explicit policy-cache/queue snapshots, multiple tasks and independent disturbance
combinations, comparison with the close recovery/world-model methods in
[`next_project.md`](next_project.md), and physical-arm access with measured
perception/control latency. Those stages are not implemented or validated by
this custom-BC study. CPU execution completed the present small study; access
to larger compute alone would not establish the missing scientific contribution.
