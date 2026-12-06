# Direct robot task verification

6 December 2026. The simulated Panda and the learned base policy can perform the pick-and-place task. The current ShiftGuard gate prevents task execution. The geometric controller completes the checked obstacle case; the unfiltered policy collides with the wall and times out.

Six fresh executions used seed 810000, the unchanged BC/risk checkpoints, two scene conditions, and three controllers. These are diagnostic checks on one seed, not estimates of general performance. They are separate from the earlier 84-execution diagnostic. No physical robot was tested, and this custom BC policy is not OpenVLA.

| Controller | Clear scene | Wall obstacle | Monitored unsafe events |
|---|---|---|---|
| Base policy | Completes in 5.60 simulated seconds | Times out at 24.00 seconds | Wall collision/force events in obstacle case |
| Geometric filtering and replanning | Completes in 5.56 seconds | Completes in 14.56 seconds | None in either checked case |
| ShiftGuard | Stops, then aborts at 8.00 seconds | Stops, then aborts at 8.00 seconds | None while stopped; neither task completed |

The clear-scene base-policy run lifted the correct red cube 16.34 cm and released it 2.41 mm from the blue pad center. With geometry in the obstacle case, maximum lift was 34.83 cm and final placement error was 12.80 mm. The latter trace records 226 detour decisions, 12 filtering decisions and 126 execution decisions. The unfiltered obstacle trace records wall contact in 528 control intervals; these are repeated contact intervals, not 528 independent collision episodes.

For both ShiftGuard checks, the original sparse calibration bank produces a zero threshold. The trace contains 199 SAFE_STOP decisions followed by one ABORT, without a grasp or lift. This confirms a controller/calibration failure rather than a robot model incapable of manipulation. The gate and thresholds were preserved for this check.

## What was checked

The independent task criterion requires contact between a finger and the correct target while it is at least 5 cm above its initial height for three consecutive control samples. The same object must then be released within 3.5 cm of the requested pad center, at table height, below 3 cm/s, without finger contact, for ten consecutive samples. Measurements use simulator ground truth only after action execution, never as controller input.

The simulator's existing success flag alone does not require a prior grasp/lift, so this check verifies those explicitly. The policy continues unchanged until the independent settling window completes, an original abort occurs, or 600 steps elapse. That changes observation/termination, not action selection. The recorded raw episode `success` field in this verification directory follows the independent criterion; the native simulator flag is recorded separately in measurement/summary files.

Two initial clear-scene checks ended at the native success flag after only nine speed-qualified settled samples. Their videos and raw data remain in [fresh_810000](../results/task_verification/fresh_810000). One report was recovered after a relative-path reporting error; no physics was reconstructed. The completed six-case checks in [fresh_810000_settled](../results/task_verification/fresh_810000_settled) add the originally intended settling observation. These development checks are not untouched confirmatory experiments.

Every new video frame is rendered from live MuJoCo physics immediately after the executed control step, at 25 frames per simulated second. These videos are not the earlier recorded-pose replay. All 1,643 frames across the six completed checks decoded successfully. The independent task criterion was recomputed from saved measurements, and the video hashes and frame counts match their reports. Initial, grasp/lift, transport and final frame samples were visually inspected. Simulator actuation integrates joint/gripper commands; target objects are initialized at reset and then move through physics, without attachment or placement injection in this execution path.

## Inspect the evidence

- [Successful obstacle task, geometric controller: MP4](../results/task_verification/fresh_810000_settled/obstacle_geometry_810000.mp4)
- [Successful clear-scene base policy: MP4](../results/task_verification/fresh_810000_settled/nominal_nominal_810000.mp4)
- [Failed clear-scene ShiftGuard: MP4](../results/task_verification/fresh_810000_settled/nominal_shiftguard_810000.mp4)
- [Six-case measurements, outcomes and hashes](../results/task_verification/fresh_810000_settled/summary.json)
- [Obstacle task frame sequence](../results/task_verification/fresh_810000_settled/geometry_obstacle_sequence.png)
- [Local video viewer](../results/task_verification/fresh_810000_settled/index.html)

The current GitHub branch includes these additional checks; the earlier v0.1.0-pilot release ZIP predates them. To inspect the viewer locally from the project root, run:

```powershell
.\.venv312\Scripts\python.exe -m http.server 8766 --bind 127.0.0.1 --directory results/task_verification/fresh_810000_settled
```

Open http://127.0.0.1:8766. This serves the saved evidence and does not control a robot. To repeat the live geometry check in a new output directory, using the existing local checkpoints:

```powershell
.\.venv312\Scripts\python.exe scripts/verify_robot_task.py --method geometry --condition obstacle --seed 810000 --output results/task_verification/repeat_810000
```

The videos run at simulation time; wall-clock execution includes perception, counterfactual instrumentation and recording. This is not a measured real-time or hardware capability.
