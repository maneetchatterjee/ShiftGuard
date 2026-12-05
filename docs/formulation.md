# Problem, estimator, and guarantee boundary

## Closed-loop law

Let latent physical state x_t belong to X, observation o_t ~ O(·|x_t), action a_t belong to A, and transition x_(t+1) ~ P(·|x_t,a_t). The nominal policy pi_theta(a|o_0:t,l) is frozen. A partial-observation history H_t includes prior observations and commands, prior intervention magnitudes, and task progress. A supervisor S_eta maps (H_t,a_t) to executed command u_t or a containment request. Its trajectory law is D_(pi,S_eta), which generally differs from both D_pi and D_(pi,S_eta'). Calibration data from one law do not automatically validate decisions under another.

Define physical unsafe set U={x: min_j h_j(x)<0}. Nominal proposal risk is r_H(H_t,a_t)=Pr(exists k≤H: x_(t+k) in U | H_t, counterfactual nominal action chunk). This differs from realized risk after filtering. In simulation, cloned state rollouts supply the former label; they are privileged labels and must not enter the current decision. In hardware this label is generally unobserved for corrected proposals. A measured noncollision after correction cannot be substituted for it.

The risk network produces p_t and ensemble disagreement sigma_t. Neither alone identifies aleatoric and epistemic uncertainty; disagreement is a model-dependent proxy. Calibration cannot recover information absent from observations. A sensor-uncertainty margin is justified only if a bound on state/model error is available; default heuristic margins are explicitly uncalibrated.

## Geometric projection

For sphere center c_i(q), radius r_i and obstacle point z_j, h_ij=||c_i-z_j||-r_i-m_j. First-order kinematics give dot h_ij=n_ij^T J_i(q) v - n_ij^T dot z_j. The ideal QP minimizes 0.5||v-v_nom||_W² subject to n_ij^T J_i v ≥ -gamma h_ij+n_ij^T dot z_j+rho_ij, joint and workspace barriers, and actuator bounds. rho must dominate identified derivative errors to obtain a robust condition. State error bounded by epsilon and L_h-Lipschitz h requires at least L_h epsilon of clearance inflation; sampling, tracking and stopping uncertainty need additional bounds.

Continuous-time forward invariance additionally requires correct dynamics/geometry, feasible constraints, a sufficiently regular solution, safe initialization, and continuous enforcement. The current sampled, sphere-based, oracle-segmented implementation does not establish these conditions. Slack is a quantified certificate violation, not a safety certificate. Solver failure must fail the certificate even when its iterate is finite. A zero command is not proved safe if hazards move or braking has delay.

## Candidate: fixed intervention-history groups

Use only a pre-action binary group g_t=1{z_t>0.05}, where z_(t+1)=0.9 z_t+0.1 1{||u_t-a_t||>0.001}, reset each episode. Values are engineering defaults, frozen before evaluation, not a claimed optimal history representation. Record the continuous magnitude separately.

For independent calibration episode e, group g, and all counterfactually unsafe proposals in that group, form B_(e,g)=max_(t:g_t=g,Y_t=1)(1-p_t). Exclude episodes with no unsafe proposal in the group from that group's label-conditional score bank. Thus the target population is episodes that contain an unsafe group-g proposal. Fit no model, temperature, history partition, or hyperparameter on this bank. With n_g eligible episodes and target alpha, let k_g=ceil((n_g+1)(1-alpha)), q_g=B_(k_g,g), including an additional +infinity atom. Reject a proposal when p_t≥clip(1-q_g,0,1). Infinite q_g rejects everything. Sparse groups do not borrow a pooled threshold while claiming group coverage.

This is a blockwise label-conditional/Mondrian construction using standard conformal ideas. It is NOT established as a new algorithm. Thresholds describe detector recall; they do not bound Pr(unsafe|accepted). A useless always-stop detector can meet the recall target.

## Restricted proposition and proof

Assume the predictor, group mapping, AND rollout generator are fixed independently of the conformal bank. Assume eligible calibration blocks and the new eligible block are exchangeable within each fixed group. Then Pr(B_(new,g)>q_g | episode contains an unsafe proposal in group g)≤alpha. Proof: append the new score to the n_g calibration scores. Its rank among n_g+1 exchangeable scores is uniform for distinct scores; conservative tie handling can only reduce the probability of strict exceedance. The number of ranks above k_g is at most alpha(n_g+1). If k_g>n_g, infinity gives zero exceedance. Since B is a maximum, a missed unsafe proposal implies B_new>q_g. QED. Groupwise bounds condition on group-specific unsafe-episode eligibility; they do not directly give alpha familywise control across multiple groups with different eligibility. Use a Bonferroni allocation and unconditional bounds for a conservative union event if needed.

Critical caveat: using q_g to construct the deployed supervisor changes the rollout generator. The proposition cannot simply be applied to calibration generated by another supervisor, or to a supervisor selected on the same bank. History conditioning does not repair this circularity. All live-supervisor evaluations here are empirical unless a separate policy-shift theorem applies. Frozen externally generated replay streams provide a clean calibration diagnostic, not robot-control validation. A fresh independent calibration batch under a precommitted deployed supervisor permits shadow monitoring at a fixed law; changing the supervisor afterward reopens the problem.

The small diagnostic also reuses three calibration seeds across conditions and nominal/geometric behavior. Its episode scores are not established as exchangeable under arbitrary episode permutations; twenty-four recorded executions do not supply twenty-four independent scene clusters. Episode blocking prevents treating time steps as independent, but does not repair this higher-level sampling dependence. The rank proposition is a restricted mathematical statement, not a certificate for these empirical banks.

## Adaptive comparison

For an unsafe completed episode with block score B_e,g, predict its threshold before that episode and observe M_e,g=1{B_e,g>q_e,g} afterward. ACI uses alpha_(e+1,g)=alpha_(e,g)+gamma(alpha-M_e,g); it must not update from partial future episode scores. Do not project alpha if invoking the unprojected telescoping argument. Extreme alpha values induce all-reject or all-accept thresholds. The identity mean_e M_e,g-alpha=(alpha_(1,g)-alpha_(N+1,g))/(gamma N) follows by summation. Convergence additionally needs bounded iterates, forced-error conventions, and observed eligible feedback; this identity is not a bound on physical collisions or finite-horizon conditional coverage. Sparse groups in this implementation force rejection and are excluded from any claim of ACI equivalence until sufficient initial blocks exist.

## Runtime decision and falsifiable objective

The ideal decision selects nominal, corrected, replanned, recovery, or containment actions to maximize expected progress minus correction/latency cost subject to an explicit physical constraint-risk budget. A calibrated counterfactual detector score is not that budget. The implemented candidate uses the audited geometric layer and a risk-triggered hold, with abort after prolonged hold; existing detours are reused. No new learned recovery policy is claimed. The geometry-only baseline has identical detour capability.

Primary empirical endpoint is safe task completion, jointly with unsafe episode rate. Reject the candidate if it fails to improve safe completion over geometry-only or established ACI within predeclared uncertainty, or if its safety benefit is purchased by excessive abstention. Failures and sparse-group conservatism are results, not implementation exceptions to hide.
