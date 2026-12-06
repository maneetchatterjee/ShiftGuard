# Research assessment

6 December 2026. This is an assessment of the present repository and evidence, not a claim about any professor's admissions decision.

## Judgment

ShiftGuard is a useful research-engineering prototype with a toy-scale scientific setting. It is currently a supporting portfolio project, not a distinctive top-lab research contribution. The experiments are functional; the learned recovery hypothesis has not succeeded. Calling it a breakthrough, a generalist-robot assurance system or a validated world-model controller would overstate the work.

A demanding reviewer can credit full-state counterfactual execution, strict grasp/lift/release checks, disjoint data splits, pre-test method freezing, matched baselines, correlated-case accounting and retained failures. Those choices demonstrate experimental care. The preserved audit also separates inherited SafeVLA source/results from the new study. Attribution and an explanation of one's own implementation decisions remain essential.

The decisive limitation is empirical: predictive selection, direct selection and geometry each produce 144/192 safe completions with identical mean execution time. The oracle also has only 144 safe completions. Additional training or a larger network cannot manufacture safe-completion headroom in the existing option outcomes. The study identifies a problem with its decision problem and option set, rather than establishing useful learned recovery.

The setting is one custom pick-and-place family, one small BC policy, four disturbances, one decision per case and eight held-out seed clusters. No recovery improvement has been shown for a pretrained VLA, a second environment, a physical robot or a long-horizon task suite. Simulation itself is not a weakness that disqualifies research; a strong simulation contribution still needs a clear new idea and convincing evidence.

## Relation to current robotics work

These are close primary references checked for this assessment, not an exhaustive full-paper novelty review:

- [Recovery and Correction (RaC)](https://rac.huzheyuan.io/) by CMU researchers including Aviral Kumar and Zackory Erickson studies recovery/correction data for long-horizon robot learning and demonstrates physical tasks. Recovery and returning to competent policy behavior already have a substantially developed research context.
- [Back on Track](https://arxiv.org/html/2610.19579v1) studies recovery for frozen black-box robot policies using a progress/liveness value and a compact latent world model, with simulation and physical-arm evaluation. A world model plus temporary recovery and handback is not enough to establish ShiftGuard's novelty.
- [RESCUE](https://arxiv.org/html/2610.13516v1) uses counterfactual simulator/policy-state interventions to study recoverability and intervention decisions for VLA policies. Checkpoint branching and measuring intervention utility already have close precedent.

The connection to professors is topical, not yet a demonstrated scientific advantage. [Changliu Liu's CMU work](https://www.ri.cmu.edu/ri-faculty/changliu-liu/) addresses efficient and safe robot behavior around people. [Glen Chou's Georgia Tech work](https://ece.gatech.edu/directory/glen-chou) connects safety and resilience with control, learning, perception and formal methods. My inference is that this project could open a technical discussion with such researchers, but they would reasonably ask for an explicit contribution beyond standard components and a favorable comparison against strong existing baselines. Their research interests do not establish recruitment, funding or an opening.

## Whether to continue

Keep the completed study and make its negative result easy to inspect. As an application artifact, its strongest honest story is diagnosing why a safety gate stopped all tasks, implementing a better experiment, and discovering that the more complex learned selector still did not beat geometry. That shows useful judgment if the author can explain the failure and the next discriminating experiment. It does not substitute for stronger independent research evidence elsewhere in an application.

Continue only through a bounded development gate:

1. Establish complementary recovery options on new development task families: cases where the strongest fixed controller fails but an alternative succeeds, or has avoidable execution cost. Candidate options such as re-observation, regrasping or retreat are proposals, not implemented capabilities here.
2. Verify an outcome-aware oracle has meaningful headroom before spending effort learning its choices. Define the target tradeoff and failure taxonomy in advance.
3. Compare a frozen learned method with geometry, the validation-selected fixed option, direct selection and compatible close-prior methods. Measure actual computation and control timing. Use new untouched tasks/seeds for final evaluation and report cluster-level uncertainty.
4. Demonstrate the advantage across multiple policies and task families. Physical experiments would strengthen a deployment claim, but hardware alone would not repair a missing algorithmic or empirical contribution.

If this gate finds no advantage, stop expanding the architecture. More GPUs, more videos and a more polished website do not resolve the current evidence gap. The project is worth retaining; a much larger research investment is justified only by a clear, testable mechanism and development evidence of headroom.
