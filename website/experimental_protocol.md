# Experimental protocol

## Provenance and release gates

Every run stores immutable configuration, source commit, Python/package versions, checkpoint SHA256, simulator/benchmark revision, task/init-state identity, horizon, device, precision, and start/end status. An interrupted run is not complete. Save full-precision probabilities, feature arrays, robot joints and EE state, nominal/executed commands, geometric gaps, QP slack/status, risk thresholds, pre-action intervention history, independent unsafe labels, task progress/outcome, and separate policy/filter/instrumentation timings. The privileged clone-label cost is not controller overhead.

Gate 1: archived CSV audit. Gate 2: inherited/new tests. Gate 3: independent native pretrained-policy pilot. Gate 4: real custom-scene diagnostic. Gate 5: adequately powered external-benchmark seven-method comparison. Gate 6: ablations and cross-policy/environment tests. Only verified gates may support CV or manuscript claims. Gate 4 cannot replace Gate 5.

## Methods and fair comparisons

1. Nominal pretrained policy: exact native command and official action normalization.
2. Geometry: checked projection with existing SSM and detour planner.
3. Fixed learned risk: fixed 0.5 mean-risk gate plus identical geometry.
4. Static block conformal: pooled episode-block calibration plus identical geometry.
5. ACI: pooled block calibration with delayed per-episode ACI updates.
6. Original SafeVLA: archived combined logic, original mean-plus-member-std score, legacy pointwise threshold and solver. Report this legacy solver distinction explicitly.
7. ShiftGuard candidate: fixed intervention-history group calibration, delayed group ACI, identical checked geometry and hold/abort action rule.

Methods 3-5 and 7 stop on risk rejection; SafeVLA's archived combined rule adapts margins and stops on risk plus certificate slack. This arbitration difference is a confound: add matched-arbitration controls before attributing an effect to calibration. The seven-method diagnostic is an engineering comparison, not a clean causal method claim. A faithful original baseline must use the exact recovered checkpoint to reproduce old results; newly trained risk weights do not do that.

Counterfactual labels are computed only after action selection, on a cloned simulator with exact state restoration; compare clone results against exhaustive checks. No nominal-policy risk label from a rejected action is available in ordinary hardware. Adaptation experiments must declare simulator privileged-feedback access and use the same label budget/delay for ACI and ShiftGuard. Offline/frozen results are reported separately from prequential online results.

## Dataset splits

Training: policy/risk network fitting only. Validation: temperature, history partition, hyperparameters and practical thresholds. Calibration: untouched complete episodes with fixed predictor/temperature. Test: held-out task/init-state groups and seeds, never threshold selection. Use task/init-state split for LIBERO, with separate scene generators for OOD evaluation. For repeated scenes using the same seed, cluster uncertainty by seed. Freeze source/config before confirmatory tests.

The included diagnostic uses 240 archived successful custom-scene demonstrations for a new 3-member small BC ensemble (2,000 updates/member), 3 training seeds, 2 validation seeds, 3 calibration seeds, and 3 test seeds, each across four conditions. Training/validation/calibration behavior is nominal and geometry. Test compares seven methods on identical initializations. This is a deliberately small diagnostic with 84 test executions and 3 independent seed clusters; no strong generalization/significance claim is warranted. Its calibration law differs from gated deployment, so closed-loop conformal validity is not asserted.

## External benchmark selection

Start with original LIBERO-Spatial/OpenVLA spatial checkpoint. Match rotated agentview, 224-pixel preprocessing, center crop, no-op settle steps, gripper convention, and official 220-step horizon. Native clean pilot uses task IDs 0 and 5, init state 48; these are diagnostic development cases, excluded from later confirmatory evaluation. Save videos and policy latency/memory. A native success flag alone supplies no independent physical-safety metric.

Then evaluate the existing SafeVLA LIBERO hazard adapter, keeping original horizons and exact pairing, and independently audit LIBERO-Safety. Official LIBERO source/asset license and OpenVLA code/checkpoint license must be recorded independently; source licenses do not license every linked asset or model. LIBERO-Safety's repository and paper were verified available; compatibility, asset license audit and runtime installation remain separate gates. Do not compare custom injected hazards with a published benchmark leaderboard as if protocols were identical.

## Factorial shift characterization

Separate environment E and supervisor S. Hold policy checkpoint, sensor corruption, randomization, risk model and behavior noise fixed. Randomly assign supervisor independently within task/seed pairs. Include E0/S0, E0/S1, E1/S0, E1/S1. Use pre-action features only. Intervention history is an endogenous mediator, not a randomized cause; stratifying on it does not establish causality. Compare state-only, state-plus-history and shuffled-history detectors on independent episode splits. Use randomized intervention budgets/injection only as a separate simulator experiment with a fixed protocol.

Perturbations: unseen layouts/objects, partial observation and lighting, friction/mass/control gains, workspace limits, action correction strength, and combinations. Use the same seeded perturbation for every method and retain all failures. Do not optimize perturbations against the final test methods.

## Metrics and uncertainty

Primary: safe task completion = success AND no independent monitored violation. Also report task success and unsafe episode rate separately, severity by peak contact force/violation duration and geometric penetration where measurable, false-safe counts/unsafe-proposal denominator, false-unsafe counts/safe-proposal denominator, accepted-risk/accepted denominator, correction rate/magnitude, hold/abort rates, and time-to-success with timeouts accounted for.

Recovery success means task completion after a previous intervention and is descriptive, not a causal recovery estimate. Unnecessary abstention is evaluated using counterfactual-safe proposals; a currently safe proposal may still lead to future failure. Report AUROC with ties handled correctly, AUPRC including prevalence, Brier/ECE on the probability p (not p+std), empirical unsafe-block miss rate, and transition versus block coverage separately. A zero-unsafe dataset makes AUROC undefined rather than perfect.

Use paired differences and seed/task-cluster bootstrap intervals; report descriptive Wilson and exact McNemar only with independence caveats. Predeclare primary comparisons (ShiftGuard vs geometry, ShiftGuard vs ACI), adjust multiple comparisons for confirmatory endpoints (e.g. Holm), and avoid p-values for the 3-seed diagnostic. Report all seeds and test outcomes. Size a definitive experiment from pilot cluster variance; do not treat individual time steps as independent samples. Zero events in n episodes still yields a nonzero upper confidence limit.

Latency: policy median/p95; perception; QP/filter; entire controller loop excluding privileged labels; separate label instrumentation; GPU peak allocated/reserved memory; CPU load/RSS when available. Synchronize CUDA around inference timings. Keep model precision/device and inference budget identical across learned methods.

## Ablations and publication gate

No history (global ACI), no adaptation (static history bank), no learned risk (geometry), no geometry (risk-only; simulator only), calibration bank sizes, intervention frequency, mean-risk vs mean-plus-std score, weak/strong policy, cross-environment and cross-policy tests. Add matched arbitration, state-only and shuffled-history controls. At least the external benchmark and decisive controls must be complete before claiming an algorithmic contribution. Negative/ambiguous findings belong in the paper.
