# ShiftGuard

**An evidence-audited investigation of distribution shift in robot runtime assurance.**

Status: the custom-BC recovery study is complete; its learned selector did not beat geometry. This repository contains a working simulation prototype, a negative recovery experiment, and an audit of archived SafeVLA results. It does **not** establish a novel algorithm, comprehensive pretrained-VLA benchmark gains, or physical robot safety.

## Latest result: learned recovery did not improve the baseline

On 192 planned recovery cases from eight held-out layout seeds, the predictive selector and geometry each achieved **144 safe completions (75%)**, six unsafe cases, and **329.91 mean total control steps**. The direct selector also matched geometry. Even the outcome-aware branch oracle achieved only 144 safe completions: these available options provide no measured safe-completion headroom on this test set. The oracle was faster; the learned selectors did not capture that benefit.

This is one pick-and-place task family with a custom behavior-cloning policy, not a generalist VLA result. The 192 cases share prefixes, anchors and delays; they are not 192 independent robot trials. Read the [completed results and denominators](docs/recovery_results.md) and [candid research assessment](docs/research_assessment.md).

[Results and all eight fresh execution videos](results/recovery_tetra_v1/) · [Obstacle execution video](results/recovery_tetra_v1/live/910000_obstacle_predictive_delay8.mp4) · [Failed human-condition video](results/recovery_tetra_v1/live/910000_human_predictive_delay8.mp4) · [Protocol](docs/recovery_study.md)

The video selector chose geometry in all four demonstration conditions. Both methods complete nominal, obstacle and sensor-corruption cases and fail the human-condition task. These demonstrations verify functioning simulation execution; they do not show a learned advantage. Download the repository and open `results/recovery_tetra_v1/report.html` for the interactive evidence viewer; GitHub displays the HTML source.

## Verified evidence

- Archived CSVs: 1,350 custom MuJoCo v4 executions + 1,440 ManiSkill executions = 2,790 method executions over 630 matched settings. A separate OpenVLA pilot contributes another 20 archived executions.
- On archived ManiSkill, geometry succeeds on 333/360 episodes versus 286/360 for combined learned supervision; unsafe counts are 4/360 and 0/360. [Audit](docs/audit.md) retains negative results and paired seed-cluster analysis.
- The source defines 11 collision spheres, not the 13 claimed in its README. Pooled transition calibration, temperature-split reuse and solver-result acceptance require correction.
- The current local suite passed 38 tests in total, including 13 inherited tests and real MuJoCo adapter/gating, full-state restoration, learning/freeze and asynchronous-execution checks. See [current test output](outputs/recovery_tests.xml); earlier test records remain in outputs/. Software checks are not a benchmark efficacy result.
- A fresh native OpenVLA/LIBERO setup completed two preselected development cases in 76/86 steps. [Recorded outcomes and scope](docs/native_openvla_results.md). This is separate from the archived pilot and from candidate safety evaluation.
- The fresh seven-method custom-BC diagnostic completed all 84 held-out executions. ShiftGuard safely completes 0/12 tasks and aborts all twelve, versus 7/12 safe completions for geometry. [Results](docs/diagnostic_results.md) and [research decision](docs/research_decision.md) explain the sparse-bank failure. The predeclared offline history probe does not establish a runtime benefit.

Fresh experiments have their own completion markers in results/. Read [STATUS.md](STATUS.md) before using any claim.

Start with the [delivery guide](docs/DELIVERY.md) for the completed artifacts, negative results, retrieval blocker and remaining scientific gates.

**Direct task check:** six fresh live-recorded simulator executions confirm that the base policy completes a clear-scene pick-and-place and geometric replanning completes the checked wall-obstacle task. ShiftGuard stops and aborts both checked cases. [Outcomes, videos and independent grasp/lift/release checks](docs/task_verification.md). These one-seed checks are separate from the earlier diagnostic and do not establish general performance.

**Recovery study completed:** the [new implementation](docs/recovery_study.md) includes an option-value ensemble, compact predictor, strict task verifier, exact simulator branching, model freeze and asynchronous live executor. The separate Linux CPU study completed development, untouched test collection and eight fresh videos. Its [negative result](docs/recovery_results.md) supersedes the incomplete Windows development run; outcomes are not pooled. The [research direction](docs/next_project.md) remains a proposal for a larger, unvalidated programme.

## Method and scope

A frozen risk predictor is calibrated using episode-level worst unsafe-proposal scores in fixed groups defined by past interventions. Static, global ACI and history-conditioned ACI share the same corrected geometric layer. Sparse groups reject; quantiles retain the finite-sample infinity atom. The restricted rank proposition needs a fixed exchangeable rollout generator and does not automatically apply after the calibrator changes the supervisor. [Formulation and proof boundary](docs/formulation.md).

This is an application of established statistical constructions. [Literature/novelty review](docs/literature_review.md), [closer prior assessment](docs/close_prior_review.md) and [comparison matrix](docs/literature_matrix.csv) document close prior work and review depth. VLSA already reports safety-induced unfamiliar states and task failure. An exhaustive full-paper review is still required.

## Run

Use Python 3.12 for the pinned custom simulator. The native LIBERO/OpenVLA reproduction uses a separate MuJoCo 3.1.6 environment.

```bash
python3.12 -m venv .venv
.venv/bin/pip install -e '.[test,robot]'
export PYTHONPATH="$PWD/src" MUJOCO_GL=egl PYOPENGL_PLATFORM=egl
.venv/bin/python -m pytest tests vendor/safevla/tests -q -p no:cacheprovider
.venv/bin/python -m shiftguard.cli audit
.venv/bin/python -m shiftguard.cli diagnostic --config configs/diagnostic.json
.venv/bin/python -m shiftguard.cli analyze
```

Windows commands, exact environment records, Docker and HPC scope are in [reproduction.md](docs/reproduction.md). The diagnostic trains a small BC policy from archived demonstrations; it is not a pretrained VLA evaluation. It records failed grounding as a task failure and never substitutes oracle grounding or synthetic results.

## Repository map

| Location | Contents |
|---|---|
| src/shiftguard | calibration, history, checked projection, risk training, simulator adapters, evaluation and audit |
| vendor/safevla | preserved original SafeVLA source, assets, demonstrations, archived CSVs and licenses |
| configs | exact diagnostic and benchmark configuration |
| tests | statistical, safety, audit and real-simulator integration tests |
| results | raw/processed results; completion markers distinguish finished runs |
| docs | audit, proposal, formulation, protocol, limitations, hardware plan, interviews and CV wording |
| paper | conference-style LaTeX manuscript, bibliography and supplement |
| outputs | compiled PDFs, ten-slide PPTX, environment and test records |
| website | portable static research website (site/ is the separate private Sites checkout) |
| scripts | reproducibility, remote execution, GPU profiling, SLURM and recording helpers |

## Research artifacts

[Manuscript draft](outputs/manuscript.pdf) · [Supplement](outputs/supplement.pdf) · [Ten-slide interview deck](outputs/ShiftGuard_Research_Interview.pptx) · [Research website](https://shiftguard-research-maneet.mphys2022.chatgpt.site) (owner-private publication)

[60-second recorded-state comparison](outputs/ShiftGuard_Diagnostic.mp4) · [Current research decision](docs/research_decision.md) · [External retrieval status](docs/remote_reproduction_status.md)

The website deployment is verified; browser rendering QA was unavailable in this session. Deck slides and manuscript pages were rendered and inspected. These manuscript, deck and website artifacts predate the completed recovery study and do not report its results. The manuscript is a research draft, not submission-ready or an accepted paper. Use the current results document for research claims.

## Integrity and attribution

Original SafeVLA source: [maneetchatterjee/SafeVLA](https://github.com/maneetchatterjee/SafeVLA), inspected commit `5bf916b4eec84d13de8efd278060dd3c4ca1ca86`. The source snapshot and third-party notices preserve their own licenses. New code is MIT licensed. Menagerie assets are Apache-2.0; checkpoint and benchmark asset licenses require separate verification. No model weights are redistributed here.

Counterfactual collision labels are privileged simulator instrumentation, not hardware observations. Human proxies and illustrative thresholds are not certified human-safety limits. The [completion ledger](docs/deliverables.md) explicitly lists unfinished work, including comprehensive external-benchmark evaluation, decisive ablations and physical validation.

