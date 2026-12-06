# Completed recovery study: no learned advantage

6 December 2026. Source: [`test_evaluation.json`](../results/recovery_tetra_v1/test_evaluation.json), [`training.json`](../results/recovery_tetra_v1/training.json), and the frozen protocol in [`recovery_tetra.json`](../configs/recovery_tetra.json). This is a new Linux CPU experiment, separate from the incomplete Windows development run. It uses the custom BC policy, MuJoCo and software rendering. No GPU, physical robot or foundation-policy recovery result is claimed.

## Main result

| Method | Task success | Unsafe cases | Safe completion | Mean total steps |
|---|---:|---:|---:|---:|
| Immediate BC handback | 116/192 | 105/192 | 81/192 | 344.29 |
| Geometry 80 steps, then BC | 137/192 | 55/192 | 123/192 | 314.42 |
| Geometry 160 steps, then BC | 139/192 | 30/192 | 138/192 | 324.40 |
| Geometry to endpoint | 144/192 | 6/192 | 144/192 | 329.91 |
| Validation-selected fixed option | 144/192 | 6/192 | 144/192 | 329.91 |
| Direct learned selector | 144/192 | 6/192 | 144/192 | 329.91 |
| Predictive learned selector | 144/192 | 6/192 | 144/192 | 329.91 |
| Outcome-aware branch oracle | 147/192 | 6/192 | 144/192 | 302.41 |

The learned selectors add no measured safe-completion, hazard-count or execution-time benefit over geometry. Predictive selection keeps geometry in 175/189 nonterminal cases and chooses the 80-step option in 14. Direct selection chooses these options 174 and 15 times. The remaining three planned cases are already terminal at the decision and retain the executed prefix outcome.

The branch oracle cannot improve safe completion either. This exposes a limitation of the tested option set and decision states: there is no measured safe-completion headroom here for a better selector. There is a mean execution-time opportunity of 27.5 control steps (1.10 simulated seconds) relative to geometry, which neither learned selector captures. This oracle is unavailable at deployment and is only an upper bound over these four options, not all possible controllers.

The paired safe-completion difference against geometry is zero for both learned selectors. The 5,000-replicate seed-cluster bootstrap interval is [0, 0] because observed paired differences are zero. This finite-sample equality is not a population-equivalence or safety guarantee; only eight independent seed clusters were tested.

## What was executed and counted

The protocol has four conditions (nominal, obstacle, moving human, sensor corruption), two decision anchors (40 and 120), and three test delays (0, 8 and 16 control steps). Eight test seeds give 192 planned cases. Collection produced 189 nonterminal contexts and 756 executed option outcomes, plus three terminal cases. Methods select among outcomes generated from the same restored simulator/controller/perception/RNG state and remaining budget. They are not independently rerun for every table row. Thirty-two test-group continuation checks had zero fidelity failures.

Training, validation and calibration use 48, 16 and 16 layout/condition groups. Training yielded 94 contexts and 376 option outcomes, with one startup grounding failure retained. Validation yielded 64 contexts/256 outcomes; calibration 32/128. Their 47, 16 and 16 continuation checks had zero failures. Seeds are disjoint between splits. Model, source, configuration and development-data hashes were frozen before test collection; [`frozen_model.json`](../results/recovery_tetra_v1/frozen_model.json) preserves those hashes. No method was retuned after reading this test result.

The task endpoint independently checks correct-object finger contact and a 5 cm lift for three ticks, followed by release within 3.5 cm of the pad, table height, speed below 3 cm/s and no finger contact for ten ticks. Safe completion additionally requires no monitored event in the entire prefix and continuation. These monitor definitions are not exhaustive physical safety conditions.

The compact predictor forecasts 48 observation/proprioception/history features under a fixed geometric controller. Its validation normalized MSE is 0.25766 versus 0.46240 for persistence. That is a development prediction result, not evidence of useful control: the held-out task comparison shows no learned benefit. This model is not a general action-conditioned video world model.

## Fresh execution videos

All eight preselected executions use demonstration seed 910000, anchor 40 and delay 8. They execute fresh physics and record every outcome; they are separate from the branch-comparison denominator.

| Condition | Predictive | Geometry | Outcome for both |
|---|---|---|---|
| Nominal | [Video](../results/recovery_tetra_v1/live/910000_nominal_predictive_delay8.mp4) | [Video](../results/recovery_tetra_v1/live/910000_nominal_geometry_to_end_delay8.mp4) | Safe completion, 148 steps |
| Obstacle | [Video](../results/recovery_tetra_v1/live/910000_obstacle_predictive_delay8.mp4) | [Video](../results/recovery_tetra_v1/live/910000_obstacle_geometry_to_end_delay8.mp4) | Safe completion, 372 steps |
| Moving human | [Video](../results/recovery_tetra_v1/live/910000_human_predictive_delay8.mp4) | [Video](../results/recovery_tetra_v1/live/910000_human_geometry_to_end_delay8.mp4) | Task failure at 600 steps; no monitored event |
| Sensor corruption | [Video](../results/recovery_tetra_v1/live/910000_sensor_corruption_predictive_delay8.mp4) | [Video](../results/recovery_tetra_v1/live/910000_sensor_corruption_geometry_to_end_delay8.mp4) | Safe completion, 370 steps |

The predictive selector chooses geometry throughout in every demonstration. These videos show that grasping, lifting and placing work in three checked conditions, and that a safely unfinished task remains a failure. They do not demonstrate a learned recovery improvement. All frames in all eight videos were decoded and checked against trace lengths; hashes are in [`video_verification.json`](../results/recovery_tetra_v1/video_verification.json). Decode verification is not full visual validation.

The executor continues physics while inference is pending. On this software-rendered setup, eight simulation steps take roughly five wall-clock seconds, while model calls take about 12–17 ms in these demonstrations. The 320 ms delay is simulated time, not a measured real-time robot deadline. No real-time deployment claim follows.

## Research decision

Keep this study as reproducible negative evidence and engineering infrastructure. Do not present it as a new safety algorithm, successful generalist-policy recovery method or publication-ready result. Before another learned selector study, use separate development tasks to establish that available recovery options offer a meaningful completion or cost advantage over the strongest fixed baseline. A revised method needs new untouched confirmatory data, broader policy/task coverage and comparisons with close prior methods. See the [research assessment](research_assessment.md).
