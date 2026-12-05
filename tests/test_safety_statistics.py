import numpy as np
import pytest
from shiftguard.safety import project_action
from shiftguard.statistics import discrimination,paired_comparison
from shiftguard.monitor import ShiftMonitor

def test_qp_projects_known_analytic_solution():
    r=project_action([2.,-1.],[[1.,0.]],[.5],[-1.,-1.],[1.,1.])
    assert r.feasible and r.residual<1e-6
    np.testing.assert_allclose(r.action,[1.,-1.],atol=1e-6)

def test_infeasible_qp_never_emits_certificate():
    r=project_action([.1],[[1.],[-1.]],[.8,.8],[-1.],[1.])
    assert not r.feasible
    np.testing.assert_array_equal(r.action,[0.])

def test_bounds_and_nan_guard():
    with pytest.raises(ValueError):project_action([0.],[[1.]],[np.nan],[-1.],[1.])
    with pytest.raises(ValueError):project_action([0.],[[1.]],[0.],[1.],[-1.])

def test_ties_receive_auroc_half_credit():
    r=discrimination([.5,.5,.5,.5],[0,1,0,1])
    assert r['auroc']==.5
    assert r['brier']==.25

def test_cluster_pairing_rejects_missing_pairs():
    rows=[dict(task='a',condition='nominal',seed=i,method=m,success=int(m=='a')) for i in range(30) for m in ('a','b')]
    r=paired_comparison(rows,'a','b','success')
    assert r['delta_a_minus_b']==1 and r['cluster_bootstrap_ci95']==[1.,1.]
    with pytest.raises(ValueError):paired_comparison(rows[:-1],'a','b','success')

def test_monitor_reference_fit_and_extreme_shift():
    m=ShiftMonitor().fit(np.random.default_rng(3).normal(size=(1000,3)))
    assert m.flagged(np.full((1,3),100))[0]
