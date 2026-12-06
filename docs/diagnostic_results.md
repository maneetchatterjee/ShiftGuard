# Fresh custom-scene diagnostic

custom-scene BC diagnostic; not a pretrained VLA result.
Recorded test episodes: 84. Complete: True.

| Method | n | Success | Unsafe | Safe completion | Abort | Controller p95 ms |
|---|---:|---:|---:|---:|---:|---:|
|aci|12|0.000|0.000|0.000|1.000|11.7|
|fixed_risk|12|0.500|0.167|0.500|0.167|13.7|
|geometry|12|0.667|0.083|0.583|0.000|9.1|
|nominal|12|0.583|0.667|0.333|0.000|5.3|
|safevla|12|0.667|0.167|0.583|0.000|14.5|
|shiftguard|12|0.000|0.000|0.000|1.000|13.0|
|static|12|0.000|0.000|0.000|1.000|12.0|

Three test-seed clusters are a diagnostic, not confirmatory statistical evidence. Calibration used nominal/geometry behavior; no deployed-law guarantee follows. Original SafeVLA uses legacy arbitration/solver and a newly trained risk model, so this is not reproduction of its old checkpoint.

Raw timings retained. Execution spanned a long host stall and an OpenGL warning. These are observed software timings, not a controlled latency or hardware real-time benchmark. No outliers were removed.
