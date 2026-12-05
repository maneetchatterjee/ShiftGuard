# Optional supervised hardware protocol

Status: proposed only. No hardware experiment or command transport has been executed.

Use the typed Robot/Policy contracts, but implement transport only within an approved laboratory. Start with an empty reachable workspace, soft objects, low manufacturer-approved joint/cartesian speeds, validated payload, reduced workspace, independently monitored emergency stop, a qualified operator, and a calibrated perception/kinematic chain. Validate clock synchronization, command units/frames, latency limits, watchdog behavior, stop distance, and recovery under supervision before autonomous tasks. Manufacturer limits and laboratory risk assessment override illustrative simulation thresholds.

Do not treat the simulation human capsule or contact thresholds as validated human-safety limits. Initial tests use static foam obstacles and no person in the active workspace. Separation monitoring, braking and emergency stop must be independently verified. Test on Franka Panda/FR3, xArm, or SO-101 only after checking that platform's supported interface and operating envelope. Robot access is not assumed.

Realized no-collision after intervention cannot label the rejected nominal command. Freeze the calibrator for hardware or use independently justified sparse-feedback/realized-risk methods; do not run unsafe counterfactual actions to obtain labels. Document what observations make safety observable. Compare geometry-only and risk-assisted operation in low-risk tasks with matched starts and safe stopping procedures. Clearly label physical recordings versus simulator replays.
