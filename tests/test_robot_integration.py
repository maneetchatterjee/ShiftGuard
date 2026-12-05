"""Short real MuJoCo integration; no fabricated benchmark measurements."""
from pathlib import Path
import numpy as np
import pytest
pytest.importorskip('mujoco')
pytest.importorskip('torch')
from shiftguard.experiments import vendor_paths,V4Adapter,run_episode
from shiftguard.calibration import BlockCalibrator

def test_real_adapter_and_delayed_gate_do_not_expose_current_labels():
    vendor_paths(Path(__file__).resolve().parents[1])
    class ConstantRisk:
        threshold=.5
        def predict(self,x):return np.array([.99]),np.array([0.]),np.array([.99])
    adapter=V4Adapter();adapter.max_steps=3
    def base(a):return dict(v=np.array([0.,.02,0.]),omega=None,grip=1.,policy_std=0.,chunk=[np.array([0.,.02,0.,1.])]*5)
    cal=BlockCalibrator(adaptive=True,min_blocks=1).fit([dict(episode_id=i,p=np.array([.5]),y=np.array([1]),strata=np.array([0])) for i in range(20)])
    before=cal.levels.copy()
    ep,x=run_episode(adapter,base,'static',990001,'nominal',ConstantRisk(),cal,'validation')
    assert x.shape==(3,27)
    assert len(ep['trace'])==3
    assert all(t['decision']=='SAFE_STOP' for t in ep['trace'])
    assert all(t['threshold']==pytest.approx(.5) for t in ep['trace'])
    # The stationary safe scene produces no unsafe eligible episode block.
    assert cal.levels==before
    assert all(len(t['q'])==7 for t in ep['trace'])
