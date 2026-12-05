# Demonstration storyboard and recording protocol

60-90 seconds; label every simulator scene **SIMULATION**. Open with the research question, then the same initial state under nominal, geometry and candidate methods. Show nominal/executed commands, intervention history, detector probability/threshold, constraint margin and task outcome. Include a case where geometry succeeds and the candidate over-stops. End with an evidence card listing completed runs and open limitations.

Sequence: 0-10s question and loop; 10-30s paired nominal/geometry replay; 30-50s history-conditioned gate with time series; 50-65s honest failure/abstention; 65-80s task/safety comparison and scope. Use the lowest qualifying seed per category, or a fixed random seed chosen before viewing, and save selection_manifest.json. Do not cherry-pick successes or hide failed tasks. Native OpenVLA pilot video is distinct from ShiftGuard-method validation.

Record from saved simulator states; do not rerun a different random trajectory and call it a replay. Preserve timing metadata, camera, horizon, seed, policy/checkpoint hash and simulator version. If raw states are absent, do not claim a faithful re-render. Existing SafeVLA clips remain archived prior work. `scripts/record_video.py` assembles frame sequences and manifests; it does not fabricate missing scenes. No physical robot footage has been recorded.
