# Fresh native OpenVLA/LIBERO pilot

Completed and retrieved on 6 December 2026. These are development cases, excluded from a future confirmatory benchmark. They independently exercise the pretrained policy in the native external benchmark; no ShiftGuard safety-layer improvement is claimed.

| LIBERO-Spatial task | Init-state index | Native task success | Steps | Mean policy latency |
|---|---:|---|---:|---:|
| 0: black bowl between plate and ramekin → plate | 48 | Yes | 76 | 319.6 ms |
| 5: black bowl on ramekin → plate | 48 | Yes | 86 | 274.1 ms |

Checkpoint: openvla/openvla-7b-finetuned-libero-spatial, snapshot 962318cec55ac10993ff0f5f43eda9a270b4c873. Precision: float16. Device: Tesla V100-PCIE-32GB. Official 220-step horizon and 10 no-op settling steps; preserved SafeVLA-vendored OpenVLA image processing and action convention. Native LIBERO success is not an independent collision-safety monitor, so safety_outcome is null in the raw manifest.

Artifacts: results/libero_reproduction/pilot.json, completed.json, compressed full-precision action traces, two MP4 recordings, final-frame PNGs and video decoding verification. The benchmark source revision and isolated environment record are in results/remote_logs. Both videos decode and match the recorded 76/86 policy steps.

The sample size is two preselected task/initialization cases. Do not report a generalized 100% benchmark success rate, safe-completion rate, or rare-event safety bound. This completes a minimal pretrained-policy reproduction gate; a full task/seed distribution and safety-supervised comparison remain required.
