# Logged diagnostic failures

All held-out episodes are retained. Event counts refer to affected control steps, not independent contacts or failures. Force values are simulator measurements. Task failure alone does not identify its cause.

|Method|Episodes|Task failures|Unsafe episodes|Startup failures|Prolonged-hold aborts|
|---|---:|---:|---:|---:|---:|
|aci|12|12|0|0|12|
|fixed_risk|12|6|2|0|2|
|geometry|12|4|1|0|0|
|nominal|12|5|8|0|0|
|safevla|12|4|2|0|0|
|shiftguard|12|12|0|0|12|
|static|12|12|0|0|12|

Per-episode traces, first violation time, abort reason, force and event types are in results/diagnostic/failure_analysis.csv. Reasons are logged controller states; causal attribution requires further matched controls.
