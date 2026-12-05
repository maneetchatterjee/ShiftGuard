import math
import numpy as np
import pytest
from shiftguard.calibration import upper_quantile,unsafe_block_scores,BlockCalibrator,InterventionHistory

def episode(i,p=(.9,.1),y=(1,0),s=(0,1)):
    return dict(episode_id=i,p=np.array(p),y=np.array(y),strata=np.array(s))

def test_quantile_infinity_atom_and_boundary():
    assert math.isinf(upper_quantile([], .1))
    assert math.isinf(upper_quantile([.2], .1))
    assert upper_quantile(np.arange(9), .1)==8
    assert upper_quantile([.2],1)==-math.inf
    assert upper_quantile([.2],0)==math.inf

def test_episode_block_score_uses_worst_unsafe_and_excludes_safe():
    scores=unsafe_block_scores(np.array([.9,.2,.01,.4]),np.array([1,1,0,1]),np.array([0,0,0,1]))
    assert scores=={0:.8,1:.6}

def test_sparse_groups_reject_and_duplicates_fail():
    c=BlockCalibrator(conditional=True).fit([episode(i) for i in range(20)])
    assert c.reject(.1,1)
    assert c.threshold(0)==pytest.approx(.9)
    with pytest.raises(ValueError):BlockCalibrator().fit([episode(1),episode(1)])
    with pytest.raises(RuntimeError):c.fit([])

def test_history_is_pre_action_and_resets_by_construction():
    h=InterventionHistory()
    assert h.stratum()==0
    h.update(np.ones(2),np.zeros(2))
    assert h.stratum()==1
    assert InterventionHistory().stratum()==0

def test_aci_update_delayed_and_unprojected():
    c=BlockCalibrator(adaptive=True,min_blocks=1).fit([episode(i) for i in range(20)])
    q=c.quantile(0);old=c.levels[0]
    c.observe_completed_episode(episode('next',p=(0.,.5)),{0:q})
    assert c.levels[0]==pytest.approx(old+c.gamma*(c.alpha-1))
    for j in range(200):
        c.observe_completed_episode(episode(j,p=(0.,.5)),{0:0.})
    assert c.levels[0]<0  # projection would invalidate the telescoping identity

def test_fixed_generator_marginal_rank_coverage():
    # Exchangeable independent blocks; intentionally a statistical unit test,
    # never used as robot experimental evidence.
    rng=np.random.default_rng(12);miss=0
    for _ in range(3000):
        x=rng.uniform(size=100)
        miss+=int(x[-1]>upper_quantile(x[:-1],.1))
    assert abs(miss/3000-.1)<.025

def test_invalid_probability_and_missing_feedback_fail():
    with pytest.raises(ValueError):unsafe_block_scores(np.array([np.nan]),np.array([1]),np.array([0]))
    c=BlockCalibrator(adaptive=True).fit([episode(i) for i in range(20)])
    with pytest.raises(ValueError):c.observe_completed_episode(episode(40),{})
    assert c.reject(float('nan'),0)
