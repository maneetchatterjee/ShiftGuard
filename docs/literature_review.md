# Literature map and novelty assessment

Search date: 6 December 2026. Sources are primary arXiv papers, official project/repository pages, and PMLR. The matrix records review depth: most entries are abstract-level screening; selected closest methods were checked in full HTML sections. This is a broad initial map, not an exhaustive full-paper systematic review. Publisher access and experiment reproduction are not implied by a verified URL. Full-text review of remaining closest methods is an open deliverable.

## Novelty verdict

A VLA + CBF + ensemble + conformal gate is not a defensible new algorithm. Endogenous policy shift is also not a new conceptual discovery: DAgger addresses induced state distributions; CPC explicitly addresses policy-authored shift; CDT calibrates decisions; ConformalDAgger handles expert shift and intermittent labels. VLSA and latent safety filters already provide robot safety wrappers.

The candidate uses fixed pre-action history strata with episode-block calibration and optional ACI. These are standard statistical components. A defensible contribution would require a reproducible, controlled characterization of supervisor-induced miscalibration, a principled distinction between counterfactual and realized risk, and demonstrated incremental utility beyond strong existing methods. Current evidence does not establish that contribution.

## What each research area rules out

- Foundation-model work fixes policy/checkpoint/preprocessing requirements; it does not support safety guarantees.
- CBF and neural-barrier work makes model, feasibility and input-limit assumptions unavoidable. A finite solver iterate is insufficient.
- ACI/CDT offer direct feedback alternatives; they must be strong baselines before adding history groups.
- Weighted conformal inference requires an appropriate shift model and support. A feature-distance heuristic is not a trajectory density ratio.
- CRC depends on monotone bounded loss; robot trajectory safety and success can be nonmonotone in intervention strength. CPC and newer nonmonotone-risk work require deeper assumption matching.
- Selective prediction requires reporting accepted fraction and risk among accepted proposals, not only recall.
- Recovery work motivates alternatives to deadlocking holds. Existing detours must be shared with the geometric baseline.
- Geometric red-teaming supplies principled stressors; optimizing hazards against the test methods would contaminate a fair comparison.

## Lab context

Intent: uncertainty-aware latent safety, ConformalDAgger, Progress Probes and partially observed safety are direct priors. Intelligent Control Lab: input-feasible neural barriers and SPARK are relevant to the geometric audit. LeCAR: structured dynamics adaptation motivates matched physical-parameter shifts, without implying a VLA-calibration result. R-PAD: geometric red-teaming motivates structured perturbations. Momentum/Jeffrey Ichnowski: FAR is a verified current recovery prior, with its primary-paper abstract and official lab listing checked. No lab affiliation or endorsement is implied.

## Comparison matrix

See literature_matrix.csv/json for title, authors, verified URL, formulation, assumptions, platforms, limitations, relationship and open question. Bibliography metadata is intentionally labeled preprint where venue was not independently checked.

### OpenVLA: An Open-Source Vision-Language-Action Model
Moo Jin Kim et al.. 2024 preprint. [Primary source](https://arxiv.org/abs/2406.09246).
7B VLA and task adaptation; pi(a|RGB,language); discretized action tokens. Assumptions: action normalization and visual preprocessing must match. Strength: open checkpoint. Limitation: task success does not certify safety. ShiftGuard: first policy interface. Open: Can a shield preserve utility after action correction? Review: abstract + official evaluation source.

### Fine-Tuning Vision-Language-Action Models: Optimizing Speed and Success
Moo Jin Kim; Chelsea Finn; Percy Liang. 2025 preprint. [Primary source](https://arxiv.org/abs/2502.19645).
optimized fine-tuning; parallel chunk decoding; continuous actions; L1 loss. Assumptions: compatible checkpoint/action interface. Strength: stronger policy baseline. Limitation: chunking changes intervention timing. ShiftGuard: later cross-policy comparison. Open: Does history utility survive a stronger nominal policy? Review: abstract.

### pi_0: A Vision-Language-Action Flow Model for General Robot Control
Kevin Black et al.. RSS 2025. [Primary source](https://arxiv.org/abs/2410.24164).
pretrained multimodal flow policy; conditional flow matching for action chunks. Assumptions: embodiment and normalization compatibility. Strength: diverse tasks. Limitation: not a runtime risk guarantee. ShiftGuard: future policy family. Open: How does chunk length affect post-intervention recovery? Review: abstract.

### Octo: An Open-Source Generalist Robot Policy
Octo Model Team et al.. 2024 preprint. [Primary source](https://arxiv.org/abs/2405.12213).
multi-dataset pretraining and fine-tuning; language/goal-conditioned transformer. Assumptions: adaptation to observation/action spaces. Strength: open adaptable model. Limitation: safety calibration not central. ShiftGuard: alternative policy family. Open: Does intervention history transfer across embodiments? Review: abstract.

### Control Barrier Function Based Quadratic Programs for Safety Critical Systems
Aaron D. Ames; Xiangru Xu; Jessy W. Grizzle; Paulo Tabuada. IEEE TAC 2017; preprint 2016. [Primary source](https://arxiv.org/abs/1609.06408).
CBF/CLF quadratic program; Lf h + Lg h u >= -alpha(h). Assumptions: model validity; feasible constraints; regularity. Strength: conditional invariance theory. Limitation: sampled uncertain geometry needs more analysis. ShiftGuard: geometric baseline. Open: Which model and sampling bounds justify a robot certificate? Review: primary paper search + source equation comparison.

### Safe Control Under Input Limits with Neural Control Barrier Functions
Simin Liu; Changliu Liu; John Dolan. 2022 preprint. [Primary source](https://arxiv.org/abs/2211.11056).
learning safe controllers; neural barrier synthesis with input constraints. Assumptions: correct feasibility/verification conditions. Strength: addresses actuator saturation. Limitation: not a calibration-under-supervisor theorem. ShiftGuard: input-feasibility audit. Open: Do corrected commands remain realizable? Review: abstract.

### Uncertainty-aware Latent Safety Filters for Avoiding Out-of-Distribution Failures
Junwon Seo; Kensuke Nakamura; Andrea Bajcsy. CoRL 2025; PMLR 305. [Primary source](https://arxiv.org/html/2505.00779v2).
conformal uncertainty threshold; HJ reachability on latent state plus uncertainty. Assumptions: world-model and uncertainty reliability. Strength: safe in-distribution alternatives. Limitation: does not establish our deployment-law exchangeability. ShiftGuard: major novelty overlap. Open: Is intervention history useful beyond latent uncertainty? Review: Section 5.2, Appendix C and limitations reviewed.

### Adaptive Conformal Inference Under Distribution Shift
Isaac Gibbs; Emmanuel Candes. NeurIPS 2021. [Primary source](https://arxiv.org/abs/2106.00170).
online miscoverage feedback; alpha_(t+1)=alpha_t+gamma(alpha-error_t). Assumptions: observed labels; appropriate extreme-level conventions. Strength: long-run feedback control. Limitation: not pointwise safety or short-window conditional coverage. ShiftGuard: mandatory adaptive baseline. Open: Does fixed history grouping add utility over ACI? Review: Section 4.1 bounded-iterate proof reviewed.

### Conformal Risk Control
Anastasios N. Angelopoulos; Stephen Bates; Adam Fisch; Lihua Lei; Tal Schuster. ICLR 2024; preprint 2022. [Primary source](https://arxiv.org/abs/2208.02814).
monotone risk threshold selection; (n Rhat(lambda)+B)/(n+1) <= alpha. Assumptions: exchangeability and loss monotonicity. Strength: generalizes coverage. Limitation: closed-loop trajectory loss can be nonmonotone. ShiftGuard: limits of threshold guarantees. Open: Does stopping worsen future safety or utility? Review: formulation reviewed.

### Conformal Policy Control
Drew Prinster; Clara Fannjiang; Ji Won Park; Kyunghyun Cho; Anqi Liu; Suchi Saria; Samuel Stanton. ICML 2026 (official code). [Primary source](https://arxiv.org/html/2603.02196v1).
reference/optimized policy construction; risk-controlled policy selection via generalized CRC and likelihood ratios. Assumptions: safe reference; exact weights; Lipschitz/stability correction. Strength: direct policy-shift treatment. Limitation: approximate weights and robot context/state shift prevent automatic theorem transfer. ShiftGuard: closest conceptual prior. Open: Can its assumptions be met for closed-loop manipulation? Review: Theorems 4.2/4.5; Appendices B.3/C.1 reviewed.

### Conformal Decision Theory: Safe Autonomous Decisions from Imperfect Predictions
Jordan Lekeufack; Anastasios N. Angelopoulos; Andrea Bajcsy; Michael I. Jordan; Jitendra Malik. official project, 2024-era work; venue not audited. [Primary source](https://arxiv.org/html/2310.05921v3).
online decision calibration; lambda_(t+1)=lambda_t+eta(epsilon-loss_t). Assumptions: feedback and controller responsiveness. Strength: direct risk feedback. Limitation: risk definition and bounds must match application. ShiftGuard: major novelty overlap. Open: Why calibrate detector scores instead of decisions? Review: Definition 1/Theorem 1 and proof reviewed.

### Conformalized Interactive Imitation Learning: Handling Expert Shift and Intermittent Feedback
Michelle Zhao; Henny Admoni; Reid Simmons; Aaditya Ramdas; Andrea Bajcsy. ICLR 2025 (official profile). [Primary source](https://arxiv.org/html/2410.08852v2).
ConformalDAgger; intermittent quantile tracking. Assumptions: probabilistic feedback model. Strength: handles intermittent expert feedback. Limitation: different target from counterfactual collision labels. ShiftGuard: no first online intervention-calibration claim. Open: Can rejected-action labels be observed or modeled? Review: methods and Appendices C/D reviewed.

### Conformal Prediction Under Covariate Shift
Ryan J. Tibshirani; Rina Foygel Barber; Emmanuel Candes; Aaditya Ramdas. 2019 preprint. [Primary source](https://arxiv.org/abs/1904.06019).
likelihood-ratio conformal weighting; weighted quantile including test mass. Assumptions: stable Y|X and known/adequate ratios. Strength: clear shift assumptions. Limitation: interventions may change Y|X and support. ShiftGuard: not selected as default. Open: Are trajectory density ratios estimable with positivity? Review: abstract.

### Conformal prediction beyond exchangeability
Rina Foygel Barber; Emmanuel Candes; Aaditya Ramdas; Ryan J. Tibshirani. 2022 preprint. [Primary source](https://arxiv.org/abs/2202.13415).
recency weighting and randomization; weighted quantiles and drift-sensitive coverage bounds. Assumptions: bounded distribution discrepancy for useful bounds. Strength: explicit drift cost. Limitation: not arbitrary conditional coverage. ShiftGuard: dependence/shift context. Open: What measurable discrepancy yields a nonvacuous robot bound? Review: abstract.

### SAFE: Multitask Failure Detection for Vision-Language-Action Models
Qiao Gu; Yuanliang Ju; Shengxiang Sun; Igor Gilitschenski; Haruki Nishimura; Masha Itkina; Florian Shkurti. NeurIPS 2025. [Primary source](https://arxiv.org/html/2506.09937v2).
supervised multitask detector with conformal stopping; scalar failure score from internal policy features. Assumptions: labeled successful/failed rollouts. Strength: architecture breadth. Limitation: failure prediction is not physical constraint enforcement. ShiftGuard: strong learned detector baseline. Open: How does action correction alter internal-feature reliability? Review: Section 4.3; Appendices C.2/F.2 reviewed.

### Failure Prediction at Runtime for Generative Robot Policies
Ralf Roemer; Adrian Kobras; Luca Worbis; Angela P. Schoellig. NeurIPS 2025. [Primary source](https://arxiv.org/html/2510.09459v2).
conformal calibration on successes; RND feature OOD and action-chunk entropy. Assumptions: successful reference rollouts. Strength: complementary score sources. Limitation: cannot infer proposed method superiority. ShiftGuard: mandatory related failure monitor. Open: Does action correction break success-only calibration? Review: methods; Appendices A.3/C.4/D reviewed.

### VLSA: Vision-Language-Action Models with Plug-and-Play Safety Constraint Layer
Songqiao Hu; Zeyi Liu; Shuang Liu; Jun Cen; Zihan Meng; Xiao He. 2025 preprint. [Primary source](https://arxiv.org/html/2512.11891v1).
AEGIS semantic assessment and action filter; ellipsoidal collision CBF-QP. Assumptions: geometric/model and feasibility assumptions. Strength: direct VLA safety-layer prior. Limitation: reports safety-induced shift; end-effector/perception/translation limitations. ShiftGuard: eliminates wrapper and safety-induced-state-shift novelty. Open: Do uncertainty and recovery improve over CBF alone? Review: methods, evaluation and limitations sections reviewed.

### How Well Do Latent World Models Understand Partially Observable Safety Constraints?
Matthew Kim; Kensuke Nakamura; Andrea Bajcsy. CoRL 2026 (official project). [Primary source](https://cmu-intentlab.github.io/multisafe/).
multimodal supervision and conformal intervention calibration; estimation versus prediction gaps. Assumptions: safety information observable in added modalities. Strength: diagnoses observability failures. Limitation: our geometric simulator does not test those hazards. ShiftGuard: separate calibration from information absence. Open: Can history compensate only for memory rather than shift? Review: methods and Appendices C/D reviewed and limitations.

### A Reduction of Imitation Learning and Structured Prediction to No-Regret Online Learning
Stephane Ross; Geoffrey J. Gordon; J. Andrew Bagnell. AISTATS 2011. [Primary source](https://arxiv.org/abs/1011.0686).
DAgger; aggregate on-policy states with expert labels. Assumptions: expert and no-regret reduction assumptions. Strength: foundational closed-loop shift result. Limitation: not runtime physical risk calibration. ShiftGuard: problem is longstanding. Open: Why not recollect deployed-supervisor training data? Review: abstract.

### Recovery RL: Safe Reinforcement Learning with Learned Recovery Zones
Brijen Thananjeyan et al.. 2020 preprint. [Primary source](https://arxiv.org/abs/2010.15920).
offline unsafe-data-informed recovery; separate task and recovery policies with constraint-risk zones. Assumptions: offline data and learned constraint critic. Strength: learned alternative actions. Limitation: different learning and feedback regime. ShiftGuard: recovery baseline context. Open: Does holding merely trap the policy? Review: abstract.

### SelectiveNet: A Deep Neural Network with an Integrated Reject Option
Yonatan Geifman; Ran El-Yaniv. 2019 preprint. [Primary source](https://arxiv.org/abs/1901.09192).
coverage-constrained reject option; joint prediction/rejection optimization. Assumptions: representative training distribution. Strength: explicit risk-coverage trade-off. Limitation: acceptance selection changes denominator. ShiftGuard: report selective risk and accepted fraction. Open: Does a low FNR hide unsafe accepted proposals? Review: abstract.

### Risk-Averse Model Uncertainty for Distributionally Robust Safe Reinforcement Learning
James Queeney; Mouhacine Benosman. 2023 preprint. [Primary source](https://arxiv.org/abs/2301.12593).
distributionally robust safe RL; coherent distortion risk measures over models. Assumptions: model distribution/ambiguity assumptions. Strength: explicit robustness formulation. Limitation: unjustified ambiguity sets can be vacuous. ShiftGuard: do not relabel heuristics as DRO. Open: Which transition ambiguity set reflects corrections? Review: abstract.

### Geometric Red-Teaming for Robotic Manipulation
Divyam Goel; Yufei Wang; Tiancheng Wu; Guixiu Qiao; Pavel Piliptchak; David Held; Zackory Erickson. 2025 preprint. [Primary source](https://arxiv.org/abs/2509.12379).
CrashShapes and targeted blue-teaming; constrained Jacobian-field mesh deformation plus simulator optimization. Assumptions: structural validity constraints. Strength: structured adversarial evaluation. Limitation: optimized shapes must not leak into test selection. ShiftGuard: geometric stress-test design. Open: Does a shield work beyond hand-selected hazards? Review: abstract.

### SPARK: A Modular Benchmark for Humanoid Robot Safety
Yifan Sun et al.; Changliu Liu. 2025 preprint. [Primary source](https://arxiv.org/abs/2502.03132).
benchmark/toolbox; modular safe-control criteria and algorithms. Assumptions: robot/constraint interface compatibility. Strength: modular comparisons. Limitation: different embodiment from Panda manipulation. ShiftGuard: benchmark engineering reference. Open: Are claimed safety metrics comparable across robots? Review: abstract.

### Neural-Fly Enables Rapid Learning for Agile Flight in Strong Winds
Michael OConnell; Guanya Shi; Xichen Shi; Kamyar Azizzadenesheli; Anima Anandkumar; Yisong Yue; Soon-Jo Chung. 2022 primary preprint. [Primary source](https://arxiv.org/abs/2205.06908).
structured model adaptation; learned representation plus online adaptive control. Assumptions: dynamics/adaptation assumptions. Strength: links learning with control structure. Limitation: not VLA manipulation calibration. ShiftGuard: LeCAR methodological context. Open: When should uncertainty trigger model adaptation? Review: abstract.

### LIBERO: Benchmarking Knowledge Transfer for Lifelong Robot Learning
Bo Liu; Yifeng Zhu; Chongkai Gao; Yihao Feng; Qiang Liu; Yuke Zhu; Peter Stone. 2023 preprint. [Primary source](https://arxiv.org/abs/2306.03310).
procedural tasks and demonstrations; task suites separating transfer factors. Assumptions: official task/init/horizon protocol. Strength: external benchmark. Limitation: original suites are not dedicated safety benchmarks. ShiftGuard: first external policy reproduction. Open: How should safety additions preserve base task protocol? Review: abstract + evaluator source.

### LIBERO-Safety: A Comprehensive Benchmark for Physical and Semantic Safety in Vision-Language-Action Models
Rongxu Cui et al.. 2026 preprint; repository states ECCV 2026. [Primary source](https://arxiv.org/abs/2606.23686).
five suites with multiple difficulty levels; parameterized suites and randomized task generation. Assumptions: official assets/checkpoint and license compatibility. Strength: independent safety benchmark. Limitation: version/license/protocol audit before running. ShiftGuard: preferred expansion benchmark. Open: Does the candidate generalize beyond injected SafeVLA hazards? Review: primary abstract + official repository.

### Progress Probes P2: Lightweight Runtime Monitoring for Vision-Language-Action Models
Atiksh Bhardwaj; Edward W. Duan; Junwon Seo; Prithwish Dan; Wei-Chiu Ma; Andrea Bajcsy; Preston Culbertson. 2026 preprint. [Primary source](https://arxiv.org/abs/2610.31613).
flag deviation from demonstration progress; linear progress probes on internal policy activations. Assumptions: representative demonstration progress. Strength: simple strong monitor. Limitation: task progress differs from physical constraint risk. ShiftGuard: current simple learned baseline. Open: Does progress explain the utility loss after intervention? Review: primary abstract; lab cross-check.

### FAR: Failure-Aware Retry for Test-Time Recovery and Continual Policy Improvement
Haoran Hao; Shahram Najam Syed; Jeffrey Ichnowski; Jeff Schneider. CoRL 2026 (primary paper). [Primary source](https://arxiv.org/abs/2607.01111).
failure-aware retry and continual improvement; failure-contrastive preference adaptation and action perturbation. Assumptions: failure feedback and retry budget. Strength: uses failure experience to change retries. Limitation: adaptation changes policy/checkpoint identity. ShiftGuard: Momentum recovery prior. Open: Can recovery restore task progress after shielding? Review: primary abstract.

### Rethinking Safety for Generalist Robots
Rohan Sinha; Anushri Dixit; Ran Tian; Anirudha Majumdar; Andrea Bajcsy. 2026 preprint. [Primary source](https://arxiv.org/abs/2609.06326).
context and intent-aware safety framing; taxonomy and full-stack research agenda. Assumptions: no universal scalar safety definition. Strength: clarifies hazard breadth. Limitation: not an intervention calibration algorithm. ShiftGuard: limits geometric collision claims. Open: Which safety-relevant information is absent from the benchmark? Review: primary abstract.
