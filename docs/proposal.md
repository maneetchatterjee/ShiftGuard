# Research proposal and staged execution

## Decision after initial novelty audit

Generic claims of first calibrated VLA safety, first intervention-aware conformal control, or first CBF postprocessing for foundation policies are untenable. Conformal Decision Theory, Conformal Policy Control, ConformalDAgger, uncertainty-aware latent safety filters, VLSA/AEGIS, SAFE and FIPER occupy substantial portions of this space. A history-stratified calibrator is an established construction, not independently publication-level novelty.

Revised question: **When do risk-gated supervisors lose detector reliability because they alter the distribution they monitor, and does pre-action intervention history explain any reliability loss after controlling for scene, state proximity, policy, sensor corruption, and action-noise mismatch?** A strong negative result plus reproducible causal controls is preferable to a relabeled combination of existing methods.

VLSA/AEGIS §5.3 already reports safety-induced out-of-distribution states and resulting task failures. The [closer prior assessment](close_prior_review.md) rejects novelty for that observation and states a conditional-independence check: history cannot add population information beyond a sufficient Markov state and nominal action under the specified disturbance assumptions. Any practical gain must be tested against incomplete state representation, hidden persistence and finite-model error.

H1: With environmental factors and behavior noise matched, changing only the supervisor measurably changes blockwise detector error or selective risk. H2: History provides incremental out-of-episode predictive/calibration utility beyond current state features and global ACI at comparable intervention budgets. H3: Any reliability improvement improves safe task completion over geometric filtering. Each can fail independently.

Falsify H1 if paired supervisor randomization and confidence intervals exclude a practically meaningful increase. Falsify H2 if global adaptive calibration, a state-only partition, or a history-shuffled control matches/exceeds it. Falsify H3 if geometry-only dominates. Lack of statistical power is inconclusive, not falsification. Default practical thresholds are a 5 percentage point safe-completion improvement, no more than a 2 point unsafe-rate increase, and no more than a 10 point increase in aborts; tune these only on validation before preregistering the definitive evaluation.

## First 48-72 hours

1. Audit and independently recompute archived tables, source assumptions, labels, splits, and paired statistics. Preserve raw/corrected v4 analyses. Obtain checkpoint and raw-trace provenance before saying reproduced.
2. Run unit/integration checks on inherited geometry, perception, state restoration and new statistical code. Reproduce one OpenVLA checkpoint on clean official LIBERO before injecting hazards. Treat a tiny pilot as a pilot.
3. Characterize a small matched-factor simulator experiment with nominal, geometric, fixed-risk, static-block, global ACI, original combined, and history-conditioned methods. Train risk only on training seeds; fit temperature on a separate validation split; calibrate blocks on untouched calibration seeds. Candidate generation, validation and confirmatory test must be separate.
4. Prepare an evidence-bounded report, runnable repository, website, interview material and research manuscript. Mark absent experiments explicitly. No publication submission claim.

## Longer term

Expand task/seed count based on pilot variance and power analysis, evaluate LIBERO-Safety and ManiSkill on identical protocols, add OpenVLA-OFT only after the first checkpoint reproduces, compare CPC/CDT where assumptions and action-label access align, evaluate state-only and history-shuffled controls, delayed/missing feedback, cross-policy/environment transfer, realistic segmentation, and bounded state-estimation errors. Hardware is optional and requires a separate supervised protocol.

## Current limitation

This plan cannot make a publication-grade result true by producing polished artifacts. The project is complete only when the predeclared benchmark comparisons, independent checkpoint reproduction, ablations, scientific analysis and artifact QA have actually passed. A completion ledger records the distinction.
