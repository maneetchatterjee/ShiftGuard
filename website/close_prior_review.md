# Close-prior assessment and research decision

Primary text checked on 6 December 2026. This records selected sections and their implications; it is not a claim that all thirty papers have received exhaustive full-text review.

**VLSA/AEGIS, §4 and §5.3.** The paper connects semantic perception to an ellipsoidal CBF filter. Its limitations explicitly describe safety corrections moving the VLA into unfamiliar states and reducing completion. It also identifies perception/model undercoverage and unmodeled arm components, and restricts evaluated motion to translation. Consequently, neither a VLA safety wrapper nor safety-induced state shift is a new ShiftGuard contribution. Its obstacle-displacement collision endpoint differs from our force/separation monitor; numerical comparisons would require reimplementation under matched endpoints. [Primary paper](https://arxiv.org/html/2512.11891v1).

**Conformal Policy Control, Theorems 4.2/4.5 and Appendices B.3/C.1.** The policy-control bound includes a stability correction, alpha + B K epsilon, with exact weights. The implementation approximates history weights and a worst-case weight. Appendix C.1 additionally discusses a shared context marginal. Appendix B.3 demonstrates why bounded nonmonotone losses alone are insufficient. Thus its abstract must not be paraphrased as unconditional exact-alpha safety for arbitrary robot feedback loops. ShiftGuard currently lacks justified trajectory densities, support, constants and a safe reference law for transferring this theorem. [Primary paper](https://arxiv.org/html/2603.02196v1).

Our inference is that the stronger direction is a controlled study of **what information intervention history adds**, followed by the simplest supported monitor. The existing candidate is a diagnostic instrument. It is not a novel conformal algorithm.

**Conformal Decision Theory, Definition 1/Theorem 1.** Its realized-average-risk result requires an eventually safe decision family, a suitable initialization and observed losses. The finite-time remainder depends on the response horizon and learning rate. A hold command in a moving-hazard environment is not automatically such a family. Our full-feedback episode updates do not establish its assumptions. The current paper title is *Safe Autonomous Decisions from Imperfect Predictions*; the project page retains an older subtitle. [Primary paper](https://arxiv.org/html/2310.05921v3).

**ConformalDAgger, §3/Appendices C/D.** Intermittent feedback is modeled probabilistically, with positive observation propensity and inverse-propensity updates. Human expert-action feedback differs from the unobserved collision outcome of a rejected robot command. A simulator clone makes our feedback fully observed; it does not solve hardware missing-label bias. The published finite-horizon qualifications and proof's conditioning should be checked before transferring an intermittent-feedback guarantee. [Primary paper](https://arxiv.org/html/2410.08852v2).

**SAFE, §4.3/Appendices C.2/F.2.** Its successful-rollout conformal band targets false alarms on successful trajectories, whereas our unsafe-block construction targets missed unsafe proposals. Those denominators differ. SAFE explicitly discusses calibration/test task shift and adaptive thresholding as an extension. Its threshold must not be copied while claiming our false-negative target. [Primary paper](https://arxiv.org/html/2506.09937v2).

**FIPER, §4/Appendices A.3/C.4/D.** Both observation novelty and action uncertainty must trigger its alarm. The functional band and constant maximum-score threshold have a successful-rollout false-alarm statement under same-law assumptions; its simpler pointwise time-varying threshold does not inherit that simultaneous statement. Its temporal-alignment and history limitations are directly relevant when shielding delays task progress. This is another reason to report abstention and success jointly with detector scores. [Primary paper](https://arxiv.org/html/2510.09459v2).

**UNISafe, §5.2/Appendix C/Limitations.** It already combines class-conditioned calibration with trajectory-level scores. A within-trajectory quantile and an outer episode quantile control an in-distribution recall event under same-law trajectory sampling. The maximum is an explicit special case. The authors distinguish this component assurance from overall safety and discuss safe initial states, unknown disturbances and world-model approximation. Therefore trajectory blocking, class conditioning and the component/system distinction are established prior ideas, not new ShiftGuard contributions. Its in-distribution target again differs from our unsafe-proposal target. [Primary paper](https://arxiv.org/html/2505.00779v2).

**ACI, §4.1.** The bounded-iterate argument relies on the quantile's extreme-level conventions forcing zero or unit error outside the usual alpha range. The resulting average-error bound is retrospective; it does not bound each robot action's collision risk. Our permanently sparse groups override those extreme conventions, so we do not invoke the standard ACI convergence theorem for them. [Primary paper](https://papers.neurips.cc/paper_files/paper/2021/file/0d441de75945e5acbc865406fc9a2559-Paper.pdf).

## A conditional-independence check

Let Z_t include the complete Markov simulator state, hazard phase, policy memory and all persistent latent disturbances. Let A_t denote the nominal action chunk and H_t past interventions. Suppose the counterfactual label is Y_t = f(Z_t,A_t,W_t), and future disturbance W_t is conditionally independent of H_t given (Z_t,A_t). Then

P(Y_t=1 | Z_t,A_t,H_t) = integral 1{f(Z_t,A_t,w)=1} dP(w | Z_t,A_t),

so Y_t is conditionally independent of H_t given (Z_t,A_t). This follows from the assumed disturbance factorization; it is not an empirical fact about our 27-feature detector. History may still help a detector using an incomplete observation X_t, encode persistent hidden disturbances, or reduce finite-model approximation error. An improvement does not by itself establish a new causal correction or distinguish these explanations.

Decisive controls therefore compare current observable features, privileged sufficient-state features, history-augmented features and history shuffled within matched observable strata. Use episode-disjoint fitting and untouched evaluation. Randomize supervisor separately from scene and action noise. Report detector error, accepted-action risk and safe completion separately. If ordinary state representation explains the gain, report that result and retire the stronger history claim.

## Decision

Do not submit the current integration as a newly established algorithm. Complete the pilot, retain failures and over-stopping, and use the matched-factor study to decide whether further method development is warranted. Existing adaptive calibration and geometry remain credible explanations and strong baselines.
