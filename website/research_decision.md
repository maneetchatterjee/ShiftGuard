# Research decision after the completed custom diagnostic

The present ShiftGuard gate should not be presented as an effective new assurance algorithm. On the held-out custom-scene diagnostic it completed 0/12 tasks safely and aborted all twelve; checked geometry completed 7/12 safely. Pooled static calibration and pooled ACI also aborted every case. These are measured outcomes from 84 method executions across twelve matched scene/seed/condition settings and three seed clusters, using a newly trained BC policy. They are not pretrained-VLA results.

## Mechanism, not a hidden exception

The untouched calibration bank has ten eligible pooled unsafe episodes, but only eight low-intervention and two high-intervention eligible episodes. The predeclared minimum is ten per group. Both history thresholds therefore reject every proposal, followed by the predefined prolonged-hold abort. All evaluated ShiftGuard proposals were counterfactually safe while the policy remained stopped; its unsafe-proposal recall denominator is zero. Reporting perfect recall, AUROC, or a successful safety guarantee would be incorrect. Zero realized violations with zero task completion is not the intended assurance objective.

Pooled static/ACI instead use a threshold near 0.022 from the worst of ten block scores and also over-stop. Geometry and original SafeVLA each record eight task successes, seven safe completions; geometry has one unsafe episode versus two for legacy SafeVLA. Fixed risk records six safe completions and two unsafe episodes. Original SafeVLA here uses newly trained risk weights and its preserved legacy solver/arbitration, so these are not reproductions of the archived risk checkpoint.

## What the predictor comparison says

The fixed risk ensemble's own-distribution AUROC is 0.913 on nominal proposals and 0.654 on geometrically supervised proposals. The geometric trajectories contain unsafe proposals in only two episodes; score populations, prevalence and trajectory length differ. This is exploratory evidence of changed detector behavior, with no strong uncertainty or universal coverage claim.

The predeclared logistic probes compare identical current features with and without pre-action history, using separate train/temperature-validation/test episodes. On geometric trajectories, Brier loss is 0.0723 for state-only and 0.0380 with history; on nominal trajectories it changes from 0.1409 to 0.1415. Association is mixed and depends on the induced data distribution. It does not show that the current history gate improves decisions, isolate a causal history effect, or replace the missing sufficient-state/shuffled-history controls. Coefficients are saved locally with hashes; model weights are excluded from public publication.

## Supported conclusion and next gate

Reject the present configuration as a useful runtime method. Do not convert its abstention into an improvement claim. Retain the audit, raw negative results, testable formulation and faithful external-policy checks. The stronger next study concerns information sufficiency, calibration sample complexity and how to preserve task progress under an explicit decision-risk target.

Before collecting a large external candidate benchmark, require a development-only feasibility gate: adequate independent calibration clusters in every claimed group, a nondegenerate acceptance budget, and useful completion relative to geometry under matched arbitration. Choose/revise thresholds and representation only on a new development split; the present held-out cases have become development evidence and cannot be recycled as an untouched confirmatory test. Compare global adaptation, state-only representations and valid shuffled-history controls. A decision-calibrated approach must establish its own safe-action/feedback assumptions rather than importing a detector-recall theorem.

Normal-approximation planning from three pilot clusters suggests roughly eighty independent clusters to detect a five-percentage-point safe-completion difference against geometry, with conservative allocation across two primary comparisons. This is an unstable planning estimate, not a guaranteed sample size. The zero pilot variance against ACI does not justify a zero-size study. Full external comparisons, cross-policy/environment experiments and adequate close-prior review remain required before a publication-level claim.

## Execution caveats

The local run spans a long host stall and a GLFW/OpenGL warning. Raw timing outliers remain; they are not controlled real-time measurements. An independent rerun of the affected 496-step episode reproduces all decisions and joint positions exactly (maximum recorded joint-position difference zero), with the same success/unsafe outcomes. It takes 99.2 seconds instead of 28,533 seconds. Both records remain; the rerun is not an additional test-set replicate. Earlier cached training/validation data also predate documented integration repairs. This is an exploratory experiment rather than a frozen confirmatory campaign.
