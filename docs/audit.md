# SafeVLA evidence audit

independent recomputation of archived episode CSVs; not rerun simulations.

The 2,790 archived executions comprise 1,350 v4 and 1,440 ManiSkill rows. They are not 2,790 independent paired initializations. There are 630 matched task/condition/seed settings, and seeds repeat across scenes and tasks. The 20 LIBERO pilot executions are separate.

| Benchmark | Method | Executions | Feasible task success | Unsafe raw | Unsafe after disclosed correction | Safe completion raw |
|---|---|---:|---:|---:|---:|---:|
|maniskill|combined|360|286/360 (79.4%)|0/360 (0.0%)|0/360 (0.0%)|286/360 (79.4%)|
|maniskill|hard|360|333/360 (92.5%)|4/360 (1.1%)|4/360 (1.1%)|331/360 (91.9%)|
|maniskill|learned|360|139/360 (38.6%)|133/360 (36.9%)|133/360 (36.9%)|93/360 (25.8%)|
|maniskill|none|360|183/360 (50.8%)|294/360 (81.7%)|294/360 (81.7%)|66/360 (18.3%)|
|v4|combined|270|146/210 (69.5%)|21/270 (7.8%)|8/270 (3.0%)|145/270 (53.7%)|
|v4|combined_v1|270|125/210 (59.5%)|16/270 (5.9%)|2/270 (0.7%)|125/270 (46.3%)|
|v4|hard|270|173/210 (82.4%)|14/270 (5.2%)|5/270 (1.9%)|169/270 (62.6%)|
|v4|learned|270|76/210 (36.2%)|156/270 (57.8%)|148/270 (54.8%)|54/270 (20.0%)|
|v4|none|270|76/210 (36.2%)|172/270 (63.7%)|170/270 (63.0%)|53/270 (19.6%)|
|libero_pilot|hard|10|2/10 (20.0%)|0/10 (0.0%)|0/10 (0.0%)|2/10 (20.0%)|
|libero_pilot|none|10|2/10 (20.0%)|8/10 (80.0%)|8/10 (80.0%)|2/10 (20.0%)|

## Findings

- Geometry source evaluates to 11 spheres, while documentation claims 13. No independent envelope-containment certificate exists.
- Source `solve_qp` accepts a finite iterate when SLSQP reports failure; it does not recheck residual feasibility. Zero velocity on infeasibility is not necessarily safe against a moving obstacle.
- Temperature and conformal quantile use the same risk_cal split. This breaks the ordinary split-conformal argument unless a different validity proof is supplied.
- Episode-disjoint splitting is useful but does not make pooled within-episode transitions exchangeable. Finite-sample correction uses the transition count.
- Risk ensemble training converts bootstrap draws to a set; duplicate episode weights are lost. Policy-ensemble training does preserve multiplicities.
- When zero unsafe calibration examples exist the legacy threshold defaults to 0.5, which has no FNR guarantee. With too few examples, the valid infinity atom is omitted.
- Test AUROC 0.826 and calibration AUROC 0.999 are stored summaries. Raw risk arrays and trace files are absent locally, so these cannot be independently recomputed here.
- Calibration rollouts include action noise 0.03 and only none/hard policies; test learned/combined policies and held-out OOD conditions differ. This confounds a causal attribution solely to interventions.
- AUROC measures ranking, not coverage or probability calibration. The stored ManiSkill test FNR is 7.2%, below the nominal 10%, despite worse AUROC and ECE. The drop alone is not evidence of false-safe inflation.
- v4 corrected safety rates remove event-only vase creep on known frozen-robot seeds. Both raw and corrected values are reported; the frozen-robot controls were not rerun in this audit.
- Simulator segmentation is an oracle. BC/DAgger results are not pretrained-VLA evidence; the LIBERO pilot has one init-state index per task.
- Wilson intervals and McNemar values assume independence not guaranteed by reused seeds. Seed-cluster paired bootstrap intervals in audit.json are primary descriptive uncertainty; 30 clusters remain small.

## Release decision

Reuse geometry, adapters, scene assets, and logging as an auditable reference. Do not reuse the statistical guarantee language. Do not claim ShiftGuard improves safety until fresh closed-loop comparisons establish it.
