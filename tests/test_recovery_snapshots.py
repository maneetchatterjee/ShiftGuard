"""Exact restore with moving physics and a live geometric controller."""
from pathlib import Path

import numpy as np
import pytest

pytest.importorskip('mujoco')
pytest.importorskip('torch')

from shiftguard.experiments import V4Adapter, vendor_paths
from shiftguard.runtime import AssuranceLayer
from shiftguard.recovery_snapshots import capture_v4, restore_v4, physical_signature


def test_restore_repeats_physics_perception_and_active_controller():
    vendor_paths(Path(__file__).resolve().parents[1])
    adapter = V4Adapter()
    assert not adapter.reset(820001, 'obstacle', 'validation')['grounding_failed']
    layer = AssuranceLayer(adapter, 'geometry')
    proposal = dict(v=np.array([.03, 0., .02]), omega=None, grip=1., policy_std=0.)

    def tick(current):
        estimate = adapter.perceive()
        out = current.step(proposal, estimate, adapter.progress_goal(), adapter.held())
        command = adapter.exec_filtered(out) if out['changed'] else adapter.exec_nominal(proposal)
        adapter.step(command)
        return np.r_[physical_signature(adapter), out['features'], command[0]]

    for _ in range(12):
        tick(layer)
    assert np.linalg.norm(adapter.twin.data.qvel) > 1e-5
    assert np.linalg.norm(layer.inner.shield.previous_qdot) > 1e-5
    snapshot = capture_v4(adapter, layer)
    anchor = physical_signature(adapter).copy()
    expected = np.array([tick(layer) for _ in range(4)])
    restored = restore_v4(adapter, snapshot)
    np.testing.assert_array_equal(physical_signature(adapter), anchor)
    observed = np.array([tick(restored) for _ in range(4)])
    np.testing.assert_array_equal(expected, observed)
    # A second restore also detects mutation of the saved controller/history state.
    restored_again = restore_v4(adapter, snapshot)
    np.testing.assert_array_equal(np.array([tick(restored_again) for _ in range(4)]), expected)
