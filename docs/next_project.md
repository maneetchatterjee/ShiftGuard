# ShiftGuard: safe recovery and return to autonomy

Research redesign, 6 December 2026. The first custom-BC implementation and Linux CPU study are now complete. The learned selector did not improve on geometry: both achieved 144/192 safe completions with identical mean execution time. Even the option-aware oracle had no safe-completion gain. See [completed results](recovery_results.md) and [research assessment](research_assessment.md). The wider programme below remains a proposal, with no established novelty or external-policy/hardware validation. Preserve both negative studies as evidence.

## The research objective

Build a robot system that can notice trouble, take a short corrective action, and return to autonomous task execution. Its decisions must account for hazards, retained task progress, and the time needed to compute a correction. A robot that avoids contact by never completing work fails the objective.

Example: during a multi-step kitchen task, the arm encounters an obstructed path while holding a cup. It should preserve its grasp, choose a feasible route or temporary placement, and resume the original task. If a person moves while a world model is planning, that elapsed time must affect the decision. A correction is useful only if the resulting execution completes the task without the specified violations.

The proposed main question is: **Can a learned intervention selector improve safe task completion under a computation deadline by estimating the benefit of continuing, recovering, or requesting help from the current observation and execution history?**

The candidate scientific target is the interaction between intervention selection, safety, and computation delay. Failure detection, simulator branching, recovery, handback, world models, and asynchronous action chunking each already have close prior work. Their combination alone does not establish a contribution.

## Current evidence and the change in direction

The original ShiftGuard gate aborted all twelve diagnostic cases because both calibration groups were too small. Fresh function checks show that the robot and BC policy can grasp and place, and geometric replanning completes the checked obstacle task. These findings support replacing the reject-or-stop design with a study of useful recovery decisions. They do not establish a general VLA result.

The first new implementation is a full-state branching tool for the custom simulator. It restores MjData, actuator targets, task/environment state, perception memory, and controller state together. It checks that deterministic continuation reproduces physical states, observation-derived features, and executed joint commands exactly before interpreting alternative branches. The current BC policy has no hidden state or action queue. External VLA adapters will need explicit cache, action-queue, normalization, policy RNG, and asynchronous-job restoration. Saved poses alone are insufficient.

This infrastructure is a prerequisite, not a new algorithm. The development pilot compares continuing, using geometry for 100 steps before handback, and geometry for the remainder of the episode, from a shared checkpoint and remaining budget. See [pilot records](../results/recovery_feasibility/seed820000) and [configuration](../configs/recovery_feasibility.json). It uses one deterministic seed and the native task endpoint; the stricter grasp/release verifier remains a separate check.

That pilot completed: the thirty-step deterministic fidelity check reproduced all compared quantities exactly. Continuing timed out at 600 total steps with wall collision/force events. A 100-step geometric correction followed by seventy nominal-policy steps completed at total step 210, without monitored unsafe events. Geometry through completion finished at step 232, also without monitored unsafe events. Both successful branches lifted the target more than 39 cm. The 22-step difference on this one development state does not establish that handback is generally better, or that any learned selector works.

## What the proposed system would learn

Use observation history, proprioception, the actual executed action prefix, safety-controller corrections, observation age, and remaining task/compute budget as inputs. Learn an option value for several available decisions: continue the current policy, execute a short feasible correction, allocate additional recovery-planning compute, or request assistance. The learning target is successful completion within the deadline without the declared hazard events, together with separate estimates of violation and intervention cost.

Offline, restored simulator branches can provide paired outcomes for these choices from the same physical and controller state. Include failed corrections and unnecessary interventions in the training data. At deployment, the selector must use observed information and its learned predictions; a simulator oracle must be reported separately as an upper-bound diagnostic.

A compact action-conditioned world model is a candidate mechanism for evaluating recovery options. It must beat a simpler direct option-value predictor and a fixed geometric controller under a matched compute budget. More model rollouts are useful only when their benefit exceeds planning delay and prediction error. There is no requirement to train a large video foundation model from scratch.

Immediate constraints would continue to use a geometric control layer. This layer does not establish whole-system physical safety, and a learned value is not a reachability certificate. Any formal result must state model/error, observation, feedback, switching, and feasibility assumptions explicitly.

## The closest work and its implications

This is a targeted screening of primary project pages, abstracts and selected method sections, not an exhaustive full-paper novelty audit.

| Work | What it already covers | Consequence for this project |
|---|---|---|
| [RaC, CMU, 2026](https://rac.huzheyuan.io/) | Recovery and correction data for policy improvement. | Recovery data collection and fine-tuning alone are not a new contribution. |
| [Back on Track, 2026](https://arxiv.org/html/2610.19579v1) | Policy-conditioned progress monitoring, latent world-model planning and handback to a frozen policy. | A progress critic plus a recovery planner is already a close baseline. |
| [RESCUE, 2026](https://arxiv.org/html/2610.13516v1) | Restored robot-policy states, alternative interventions, recoverability and task-completion cost. | Exact branching and intervention-value evaluation are existing methods. |
| [RoboIntervene, submitted 3 December 2026](https://arxiv.org/html/2612.05133v1) | Intervention judgments linked to executed corrections, including cross-policy evaluation. | A dataset of alarms and successful repairs is insufficient differentiation. Release availability must be checked before relying on its data. |
| [FailBank, 2026](https://arxiv.org/html/2609.39820v1) | Runtime shield feedback used for persistent VLA adaptation. | Learning from safety interventions is already addressed. |
| [Kintsugi-VLA, 2026](https://arxiv.org/html/2609.31048v1) | Restored failures, expert-relative recoverability and targeted recovery-data collection. | Recovery frontier estimation and targeted data selection are not new on their own. |
| [CoRe, 2026](https://arxiv.org/html/2608.14822v1) | Counterfactual continuation, physical realignment and handback with a frozen VLA. | Returning to a familiar policy state already has a strong comparator. |
| [CheckVLA, 2026](https://arxiv.org/abs/2607.26789) | Action-conditioned execution verification and recovery for long-horizon manipulation. | World-model verification and latency-aware repair require a direct method-level comparison. |
| [RTC](https://www.pi.website/research/real_time_chunking) and [VLASH](https://arxiv.org/abs/2512.01031) | Inference/execution overlap and prediction–execution alignment. | Asynchrony and stale-observation compensation are not new contributions. |
| [VLTSafe, CMU thesis work](https://www.ri.cmu.edu/event/learning-generalizable-robot-skills-for-dynamic-and-interactive-tasks-2/) | Language-conditioned constraints and reach-avoid policy learning. | Combining a safety objective with task completion is established. |

Before claiming novelty, compare the proposed state representation, decision target, compute scheduling, constraints, and evaluation directly against these methods. If the distinction reduces to retuning their thresholds, revise the contribution. If prior work already solves the same joint problem, reproduce it and target a documented limitation rather than renaming it.

## Experimental programme

1. **Functionality and intervention oracle.** Verify snapshot fidelity and task competence. Measure whether any allowed correction improves safe completion from the same states. Include geometry alone. Reject the candidate if a useful recovery repertoire cannot be demonstrated.
2. **Learn the simplest selector.** Start with compact observation/proprioception features and a small temporal model. Compare state-only, history-aware, and delay-aware versions. Keep all branches from an episode in one split. Separate training, validation, calibration, and final evaluation layouts/tasks.
3. **External policy evaluation.** Start with a practical pretrained model such as [SmolVLA's LIBERO checkpoint](https://huggingface.co/lerobot/smolvla_libero) and a second policy family such as [OpenVLA-OFT](https://github.com/moojink/openvla-oft). [OpenPI](https://github.com/Physical-Intelligence/openpi/blob/main/examples/libero/README.md) provides another documented LIBERO path. Availability is verified at the documentation level; no new checkpoint has been run in this redesign. Record repository/checkpoint revisions and require a clean-task competence gate first.
4. **Computation in the physical loop.** Advance the environment while inference/planning is pending. Specify action-queue commitment and cancellation. Compare matched compute budgets, measured latency traces, and controlled delay sweeps. The old native OpenVLA pilot measured roughly 274–320 ms per action call; it did not validate continuous wall-clock safety. Use its timings only as a motivation for profiling the selected new models.
5. **Scale the task and shift coverage.** Progress from the custom debugging scene to multiple LIBERO tasks, then long-horizon tasks and a second environment where policy/task compatibility is established. Evaluate disturbances such as grasp slips, moved objects, occlusions and moving obstacles. Hold out disturbance combinations. Count individual task success, safe completion, preserved subtask progress, recovery time, repeat interventions, assistance requests, and computation separately.
6. **Confirm and transfer.** Freeze the method before final evaluation; choose the number of independent task/layout clusters from development effect/variance estimates. Use paired comparisons and cluster uncertainty. A physical-arm study is a later stage requiring actual equipment access and calibration; no physical capability is assumed here.

Required baselines are the nominal policy, geometric filtering/replanning, a fixed recovery routine, a progress-triggered recovery method, a simpler direct value selector, and the proposed method with matched compute. An offline branch oracle estimates available headroom. Reproduce RTC/CheckVLA-style timing and repair baselines where compatible. Separate method changes from better policy weights, more demonstrations, privileged observations, and extra compute.

The primary result should be a safe-completion versus violation/cost curve. A candidate that merely increases stops, makes recovery more expensive than a fixed routine, or loses to geometry is rejected. Detector AUROC and attractive videos are secondary evidence.

## Faculty alignment

These are research connections inferred from current official profiles and projects, not indications of recruiting, funding or personal interest.

| Faculty | Connection and the work needed to make it substantive |
|---|---|
| [Aviral Kumar, CMU](https://www.csd.cs.cmu.edu/people/faculty/aviral-kumar) | Offline/RL and foundation models; RaC is a direct recovery-data reference. Demonstrate learning gains beyond a fixed recovery routine and matched additional-data baselines. |
| [Changliu Liu, CMU](https://www.ri.cmu.edu/ri-faculty/changliu-liu/) | Efficient, safe behavior in human-involved environments. Provide explicit hazard definitions, feasible fallback assumptions and safety–completion comparisons. |
| [Glen Chou, Georgia Tech](https://ece.gatech.edu/directory/glen-chou) | Trustworthy learning, planning, control and uncertainty. Establish how learned predictions, model error and timing affect the decision, with scoped mathematical claims. |
| [Ye Zhao, Georgia Tech](https://www.me.gatech.edu/news/gigabyte-grant-supports-robotics-and-ai-ecosystem-tech) | Current foundation/world-model work for dexterous and mobile manipulation. Demonstrate integrated task execution and recovery. Fixed-arm simulations alone do not establish mobile-manipulation capability. |

[David Held](https://www.ri.cmu.edu/ri-faculty/david-held/) is a relevant additional connection if the project develops substantive perception/physical-reasoning and manipulation generalization. [Guanya Shi](https://www.ri.cmu.edu/ri-faculty/guanya-shi/) is more relevant if a strong control/real-time component emerges; a fixed-arm safety wrapper alone would be a weaker connection to his agile-robotics programme.

## Execution status and resources

The custom recovery implementation now includes learned option-value training, a compact feature predictor under geometric control, asynchronous live scheduling, exact branching, model freeze and paired evaluation. See [the implemented study](recovery_study.md). Development collection is running; actual final training, held-out evaluation and fresh learned-controller videos remain pending. External multi-policy evaluation and physical validation are not implemented. No improved ShiftGuard result is claimed.

The existing Landau gateway was rechecked through both approved routes on 6 December and still timed out. Therefore GPU access is not currently verified. A V100 32 GB ran the prior native OpenVLA pilot, but present availability and new-model compatibility must be checked after access returns. The local CPU simulator remains usable for infrastructure/development checks. Do not substitute a launch, model card, or cached checkpoint for a completed robot evaluation.

This is a staged research effort. Its first deliverable is a working, measured recovery system that beats the strongest simple baseline. Broader benchmarks and a manuscript follow evidence of that improvement.
