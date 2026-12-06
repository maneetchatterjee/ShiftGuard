# External reproduction status and retrieval blocker

6 December 2026. The two native OpenVLA/LIBERO development cases are complete, retrieved and video-verified locally; see native_openvla_results.md. Their safety outcome is unmeasured.

A separate replication targets twenty original-controller executions: two tasks, five conditions, one initialization per task and nominal/geometric methods. The last successful remote inspection observed eighteen saved trajectory files. The twenty-case completion marker and final results have **not** been retrieved or verified. Do not label this replication complete or substitute the archived CSV for its missing fresh results.

The first worker saved sixteen episodes, then stopped producing results for over nine hours. Its exact PID, command and resolved project directory were checked before terminating only that isolated project process. Original code/logs were preserved. A retry with four Torch CPU threads and a thirty-minute process watchdog progressed beyond the stalled case; its stack dump sampled the generation path, but does not establish the original stall's root cause. Cached OpenVLA already limits generation to seven action tokens.

Subsequent SSH attempts fail during the handshake. Both configured gateway ports, 22 and 10158 at 130.158.13.17, were unreachable in bounded Windows TCP checks as well as WSL SSH checks. The supplied public hostname has no resolvable public DNS record in this environment; the established SSH alias uses the private target 192.168.100.23 through that gateway. No keys, routing configuration or other users' jobs were changed.

The remote run is under /work/paul/shiftguard_20261206_001. The bounded retry terminates after thirty minutes even if access remains unavailable. After gateway access returns, scripts/fetch_baseline_export.sh checks the completion marker and retrieves the raw results, gains and preserved logs. A saved trajectory count alone cannot establish task/safety outcomes for all cases. Comprehensive external seven-method evaluation remains unperformed.
