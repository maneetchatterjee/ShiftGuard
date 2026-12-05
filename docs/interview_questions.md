# Technical interview questions and answers

**1. What is the strongest conclusion from the archived results?** The geometric layer improved task success and reduced recorded violations on those specific simulated conditions. The combined layer reduced success relative to geometry-only. CSV recomputation supports those counts; it does not reproduce missing model/trajectory evidence or prove the mechanism of a distribution shift.

**2. Why does intervention change calibration?** The transition kernel under supervisor S is P_S(x'|H)=integral P(x'|x,S(H,a)) pi(da|H). Replacing S changes the occupancy law d_(pi,S), including future observations and group membership. A calibration rank argument under a different occupancy law is not automatically valid.

**3. Why is an AUROC drop not a coverage failure?** AUROC=Pr(p(X+) > p(X-)) + 0.5 Pr(tie). It averages rankings across thresholds. Calibration concerns probability agreement; detector coverage concerns a selected threshold/event. The archived ManiSkill AUROC worsened while FNR remained below 10%.

**4. What is the calibration unit?** An independent trajectory block, summarized by its worst unsafe-proposal nonconformity in a fixed history group. Pooling its correlated frames and using a transition count creates an unjustified exchangeability argument.

**5. Derive the finite-sample quantile.** With n independent exchangeable calibration blocks plus one test block, choose k=ceil((n+1)(1-alpha)). The test rank exceeds k with probability at most alpha. If k>n, the quantile is infinity; discarding that atom produces an anti-conservative edge case.

**6. What does group conditioning guarantee?** Under fixed predictor/group/rollout law and within-group exchangeability, it bounds a missed-unsafe-block event for new episodes eligible for that group. It is not arbitrary conditioning on every state or task, nor safety of accepted actions. Selecting groups on calibration labels invalidates the simple argument.

**7. Does this theorem apply to the deployed ShiftGuard supervisor?** Not without additional assumptions. Quantile-dependent action correction changes the rollout law. The theorem is restricted to a fixed independent generator; the closed-loop candidate is evaluated empirically.

**8. What does ACI prove here?** Summing alpha_(e+1)=alpha_e+gamma(alpha-M_e) yields average M-alpha=(alpha_1-alpha_(N+1))/(gamma N). A bounded-iterate condition turns this into long-run frequency control. It does not yield an instantaneous collision bound, and clipping adds a correction term. Delayed or missing labels require a separate analysis.

**9. Why can't a corrected safe outcome label the original action?** It observes Y(u), while the detector estimates Y(a_nom). Since u=S(H,a_nom), these potential outcomes differ. Substitution rewards intervention with false negative labels and produces selective-feedback bias.

**10. What is a CBF guarantee?** For continuous correct dynamics, a sufficiently regular feasible feedback satisfying dot h>=-alpha(h) on an initially safe set can establish forward invariance. Discrete sampling, approximate geometry, unbounded state error, solver failure, and actuator mismatch can violate those premises.

**11. Is zero velocity a safe backup?** Not generally: a moving obstacle can enter the stationary robot, and physical braking has delay. A certified backup requires a viability/stop-distance argument and independent monitoring. Here zero is a containment request with no unconditional certificate.

**12. How would you account for state-estimation error?** If |h(x)-h(xhat)|<=L_h epsilon, inflate clearance by L_h epsilon. Derivative uncertainty also requires a robust RHS margin. Without justified epsilon/L_h and tracking bounds, a numeric margin is a heuristic.

**13. Why not density-ratio weighting?** Closed-loop trajectory ratios multiply policy-action likelihood ratios and can be unstable or undefined after deterministic projection. Covariate-shift assumptions also require unchanged conditional labels. A standardized feature discrepancy is not an importance weight.

**14. How do you distinguish history from ordinary state information?** Compare state-only and state-plus-history estimators on independent episode splits with matched policies/noise/scenes. Add shuffled-history and randomized-supervisor controls. History is endogenous; a predictive association does not establish a causal intervention effect.

**15. What is the strongest baseline?** Geometry-only with the same planner and perception. Global ACI, matched static calibration and original SafeVLA are also essential. A learned detector is useful only if it improves the joint safety/task outcome at reasonable cost.

**16. Why report safe completion?** Success can coexist with violations and always-stop policies can avoid violations while never completing tasks. The intersection success AND no violation exposes both failure modes; the two component rates remain necessary.

**17. How are confidence intervals constructed?** Pair methods at identical task/scene/init seeds, aggregate seed clusters, and bootstrap paired cluster differences. Episode Wilson/McNemar intervals are descriptive if seeds repeat across conditions. Three seed clusters are insufficient for a strong confirmatory claim.

**18. What would falsify the method?** No incremental history value relative to global ACI/state controls, or geometry-only matching/exceeding safe completion at comparable violation rate. Sparse calibration causing excessive stops is also a substantive negative result.

**19. What is novel today?** No new algorithmic contribution is established. Completed audits and implementation can support research-engineering claims. A publishable contribution would require stronger controlled evidence or a valid new theory beyond existing CPC/CDT/ConformalDAgger and robot safety filters.

**20. What can be claimed on a CV?** Only completed source-audited work: implemented/tested components and recomputed archived simulation statistics, with exact denominators. Add pretrained-policy or performance claims only after matching raw completed run artifacts; never claim hardware validation or acceptance.
