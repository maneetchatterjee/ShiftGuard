# Research log — 6 December 2026

## Completed

- Inspected the user brief and original local SafeVLA source at commit 5bf916b4eec84d13de8efd278060dd3c4ca1ca86. Preserved the original repository and copied source/assets/public archived data into an isolated project.
- Recomputed all archived episode tables, disclosed v4 corrections, paired counts and seed-cluster bootstrap intervals. Recorded source hashes and raw/corrected differences.
- Identified sphere-count mismatch, finite failed-optimizer acceptance, dependent-transition calibration, temperature/split reuse, bootstrap multiplicity loss, and the AUROC/FNR interpretation problem.
- Implemented blockwise fixed-group calibration, unprojected delayed ACI, sparse-group handling, checked projection, common runtime instrumentation, risk ensemble training and deterministic split checks.
- Installed pinned Python 3.12/MuJoCo 3.3.5/PyTorch 2.8 CPU environment. Passed 30 tests including an actual adapter/gating integration and 13 inherited simulator tests.
- Broad primary-source literature map, formulation/proof boundaries, hypotheses and experimental protocol prepared. Current close priors include CPC, CDT, ConformalDAgger, latent filters, VLSA, SAFE/FIPER, Progress Probes and FAR. Comprehensive full-paper review remains open.
- Compiled manuscript/supplement and rendered/inspected the ten-slide deck. Owner-private website deployed with accurate archived counts; in-app browser was unavailable, so site visual QA is unverified.
- Independently ran native OpenVLA on LIBERO tasks 0 and 5, init state 48: both succeeded in 76 and 86 steps. Raw traces/video/manifests are retrieved separately. These two development cases do not establish full-suite performance or safety.

## Failed and repaired

- Default Python 3.14 cannot install a MuJoCo 3.3.5 binary wheel; a source build failed. Created a separate Python 3.12 environment rather than changing simulator version.
- Windows direct SSH route timed out. Existing WSL Landau route worked. Automatic approval review initially rejected remote upload; the user explicitly approved the transfer/environment/GPU execution before it proceeded.
- Unconstrained remote dependencies selected an incompatible newer Torch/CUDA stack inside the isolated environment. Removed only those isolated packages and restored access to the inherited Torch 2.4.1+cu121 with matching torchvision 0.19.1. The original environment was not modified.
- Online checkpoint resolution failed because an existing Hugging Face token had expired. Verified cached files and loaded offline; no credential was requested or exposed.
- LIBERO initially lacked the future package. Installed the missing small dependency and moved environment preflight before GPU model load.
- A custom V4Adapter initially lacked the SafeBench twin.twist method. Added its Jacobian-based implementation and an integration test.
- One sensor-corruption initialization failed first-frame task grounding. The initial run stopped and retained completed rows. Added bounded repeated sensing and an explicit startup-failure record rather than dropping failures or substituting oracle state. The diagnostic is exploratory and includes this documented repair; it is not a frozen confirmatory campaign.
- Slide helper subprocesses were blocked by the sandbox and Windows python3 alias. Used the same required artifact-tool outside the process sandbox; generated the contact sheet with the available Python interpreter. No alternate PPTX engine was used.

## Running / pending

- Fresh custom-scene dataset collection, learned-risk fitting, calibration and seven-method held-out diagnostic. Read results/diagnostic/completion.json before calling it complete.
- Full external safety comparison, decisive ablations, multiple policies/environments, adequate cluster sample size, exhaustive literature review and publication-grade novelty remain unfinished.
- Hardware protocol is proposed only. Docker and SLURM files are supplied but untested on a real container runtime/scheduler in this session.

- Public GitHub publication explicitly approved and completed. An accidentally included Sites deployment archive contained only project ID/static-hosting metadata (no credentials); removed it from current files and, with separate explicit approval, from branch history. Current root commit is 873724e. CI passed. A further regression test preserves all-startup-failure denominators and null unobserved metrics; all 30 tests passed.

## Completed diagnostic decision, 6 December 2026

- All 24 train, 16 validation, 24 calibration and 84 held-out custom-BC executions completed. The 84 test rows comprise twelve matched settings and three seed clusters. All raw rows and negative outcomes remain.
- Candidate, pooled static and pooled ACI each record zero safe completions and twelve prolonged-hold aborts. Geometry records 8/12 successes, 1/12 unsafe and 7/12 safe completions; legacy SafeVLA records 8/12, 2/12 and 7/12; fixed risk records 6/12, 2/12 and 6/12.
- History banks have eight and two eligible unsafe episodes, below the predeclared ten-block minimum. Reject the current configuration for utility; do not claim perfect recall when no unsafe proposals were observed while stopped.
- State/history logistic probes were specified and committed before any test episode was recorded. Their mixed predictive association does not establish a causal history effect or runtime improvement. Full failure accounting and descriptive planning estimates are saved.
- Execution spanned a long host stall and a GLFW warning. The affected 496-step rollout independently reproduces all decisions and joint positions exactly, with identical outcomes; the recheck remains separate from the 84 test rows. Raw timing outliers are retained and not called a controlled latency benchmark.
- All 30 unit/integration tests passed again after completing the diagnostic.
- External original-controller replication saved sixteen episodes, then its process stopped producing results for over nine hours. Verified the recorded PID/command/cwd, preserved source/logs, stopped only that project process and resumed under a 30-minute watchdog with four Torch CPU threads. The first remaining case completed; the original stall's root cause is unresolved. Do not infer an infinite-token bug: cached predict_action already limits generation to seven action tokens.
- Final external inspection observed eighteen saved traces. Subsequent retrieval failed during SSH handshake; bounded Windows TCP tests also found both configured gateway ports unreachable. Final external completion/outcomes remain unverified. No twenty-case result is credited. The six-page paper, ten-slide deck and sixty-second comparison video are finalized; the owner-private website was updated successfully.
