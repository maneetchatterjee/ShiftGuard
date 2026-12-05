# Limitations and failure taxonomy

1. **No established novelty:** history grouping and ACI are known constructions. Comprehensive close-prior full-text review is unfinished.
2. **No transferred conformal guarantee:** the supervisor changes the trajectory law; exchangeability of calibration/deployment blocks is not established.
3. **Counterfactual feedback:** nominal-action risk labels are privileged simulator outputs, often unavailable on hardware. Adaptive updates under selective observation may be biased.
4. **Perception scope:** ManiSkill/LIBERO hazard sensing uses oracle segmentation. Custom v4 uses HSV segmentation and known camera calibration. Neither demonstrates general real-world hazard understanding.
5. **Geometry and physics:** sphere approximation, sampled control, obstacle motion, tracking uncertainty and infeasible QPs prevent unconditional invariance claims. A stop request is not a proved safe backup.
6. **Progress failure:** risk holds can freeze a useful policy, cause timeouts, or prevent recovery. Existing geometric detours are shared controls, not a new learned recovery algorithm.
7. **Small pilot:** a few seeds/tasks cannot establish generalization or robust rare-event safety. Reused seeds require clustered statistics.
8. **Archived evidence:** CSV recomputation is not simulation reproduction. Stored risk summaries cannot substitute for missing raw transition scores or checkpoints.
9. **Arbitration confound:** original SafeVLA uses different gating/slack logic; calibration gains require matched-arbitration controls.
10. **Generalist policy scope:** custom BC results do not establish pretrained-VLA performance. A clean OpenVLA pilot does not establish ShiftGuard's full benchmark efficacy.

Log failures as perception/grounding, joint/actuator feasibility, solver/residual, moving-obstacle containment, geometric model miss, detector false-safe, detector false-unsafe, sparse-bank abstention, deadlock, recovery failure, policy task failure, environment/installation failure, or unobserved-label failure. Preserve failed logs, including setup failures; do not drop episodes or redefine safety after observing a preferred method's performance.
