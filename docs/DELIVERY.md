# ShiftGuard research package

6 December 2026. The software/audit package and initial diagnostic are delivered. The entire publication-grade research programme is not complete, and the current gate failed its utility objective.

The subsequent custom-BC recovery study is also complete. Its learned selectors match geometry at 144/192 safe completions with no execution-time benefit. [Current results](recovery_results.md), [all eight fresh execution videos and raw records](../results/recovery_tetra_v1/), and the [research assessment](research_assessment.md) supersede the earlier progress claims. The manuscript, deck, archived release ZIP and website listed below predate this study; use the current documents for claims.

## Verified outcome

- Thirty-eight Windows tests and thirty-six Linux runtime tests pass, including real MuJoCo checks. The Linux bundle excludes the two archived-count tests; these pass in the full Windows repository.
- The archived audit recomputes 2,790 method executions over 630 matched settings.
- The new custom run completes 24 training, 16 temperature-validation, 24 calibration and 84 held-out executions. On the twelve held-out settings, geometry records seven safe completions; ShiftGuard records zero and aborts every task. Static block calibration and pooled ACI also abort all twelve.
- Predeclared state/history probes show mixed predictive association, without establishing a control improvement or a causal history effect. Read research_decision.md before using project claims.
- Two native OpenVLA/LIBERO setup cases complete, with retrieved raw actions and verified videos. A separate twenty-case original-controller replication last showed eighteen remote traces; final status/retrieval is blocked by gateway connectivity and is not credited as complete.

## Main artifacts

|Artifact|Location|
|---|---|
|Source, tests, configurations and raw records|https://github.com/maneetchatterjee/ShiftGuard|
|Research manuscript, six pages|outputs/manuscript.pdf; editable paper/manuscript.tex|
|Technical supplement|outputs/supplement.pdf; paper/supplement.tex|
|Ten-slide interview deck|outputs/ShiftGuard_Research_Interview.pptx|
|Sixty-second recorded-state comparison|outputs/ShiftGuard_Diagnostic.mp4 and its hash/selection manifest|
|Audit and fresh results|docs/audit.md; docs/diagnostic_results.md; docs/failure_analysis.md|
|Research decision and close priors|docs/research_decision.md; docs/close_prior_review.md|
|Interview/CV material|docs/interview_questions.md; docs/cv_entries.md|
|Owner-private research website|https://shiftguard-research-maneet.mphys2022.chatgpt.site|
|Portable static site|website/|
|Checked release archive|outputs/ShiftGuard_Research_Package.zip; outputs/release_manifest.json|

The website's native deployment and twenty local HTTP resources are verified. Browser visual QA was unavailable. Every manuscript page and slide was rendered and inspected; all 1,500 comparison-video frames decode, with visual samples inspected. Pose replay is not a new physics rollout or physical footage.

Model weights, credentials, virtual environments and private Sites metadata are excluded from the public repository and release ZIP. Locally trained BC/risk/probe weights remain in checkpoints/diagnostic, with hashes in the result manifests. Reproduction instructions explain environment differences, cached checkpoint provenance, replay limits and untested Docker/Slurm templates.

## Remaining scientific work

Do not claim novel algorithmic safety or general VLA gains. The next development gate requires adequate independent calibration groups, a useful acceptance budget, matched arbitration, sufficient-state/history controls and fresh confirmatory cases. Full external seven-method comparisons, broader ablations, cross-policy/environment tests and adequate cluster-level inference remain unperformed. Hardware was optional and is unperformed. The close-prior review rejects generic wrapper/trajectory-calibration novelty; a stronger contribution still has to be demonstrated.
