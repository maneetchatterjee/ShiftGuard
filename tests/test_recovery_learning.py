"""Decision failures that would silently invalidate a recovery study."""
import numpy as np
import pytest

torch = pytest.importorskip('torch')
from shiftguard.recovery.models import (bootstrap_indices, RecoverySelector, calibrated,
                                       fit_ensemble, Ensemble, fit_probability_calibration)


def test_bootstrap_keeps_siblings_and_repeated_seed_multiplicity():
    class RepeatedDraw:
        def choice(self, unique, count, replace):
            return np.array([11,11,33])
    seeds = np.array([11,11,22,22,22,33])
    indices = bootstrap_indices(seeds, RepeatedDraw())
    np.testing.assert_array_equal(indices, [0,1,0,1,5])


def test_empty_risk_set_keeps_geometry_instead_of_aborting():
    mean = np.array([[[.05,.95,.2],[.1,.8,.3],[.2,.7,.4],[.3,.6,.5]]])
    selected = RecoverySelector.choose(mean, np.zeros_like(mean),
                                      dict(risk_limit=.05,time_weight=.1,uncertainty_weight=.5))
    assert selected.tolist() == [3]


def test_risk_filter_can_reject_fast_hazardous_handback():
    mean = np.array([[[.9,.4,.1],[.8,.01,.3],[.7,.01,.4],[.8,.01,.5]]])
    selected = RecoverySelector.choose(mean,np.zeros_like(mean),
                                      dict(risk_limit=.05,time_weight=.1,uncertainty_weight=0))
    assert selected.tolist() == [1]


def test_probability_fit_stays_finite_for_single_class_and_consistent():
    settings = [fit_probability_calibration([.1,.4,.8],[0,0,0]), [1.,0.]]
    prediction = calibrated(np.array([[[.99,.8,.5],[.4,.1,.7]]]),settings)
    assert np.isfinite(prediction).all()
    assert np.all(prediction[...,0] <= 1-prediction[...,1])


def test_learned_option_values_separate_safe_and_hazardous_handback():
    rng = np.random.default_rng(10)
    x = rng.uniform(-1,1,(240,2)).astype(np.float32)
    y = np.zeros((240,4,3),np.float32)
    safe = x[:,0] > 0
    y[:,0,0], y[:,0,1], y[:,0,2] = safe, ~safe, .1
    y[:,1:,0], y[:,1:,2] = 1., .7
    payload,_ = fit_ensemble(x,y,np.repeat(np.arange(12),20),x,y,'option',members=1,updates=300,seed=100)
    predicted = Ensemble(payload).predict(np.array([[-.8,0],[.8,0]],np.float32)).mean(axis=0)
    assert predicted[0,0,1] > .8
    assert predicted[1,0,0] > .8
    choices = RecoverySelector.choose(predicted,np.zeros_like(predicted),
                                     dict(risk_limit=.2,time_weight=.2,uncertainty_weight=0))
    assert choices[0] != 0
    assert choices[1] == 0


def test_forecast_uses_horizon_and_does_not_accept_unknown_delays():
    class ZeroForecast:
        def predict(self, inputs):
            result = np.zeros((1,len(inputs),2),np.float32)
            result[:,:,0] = inputs[:,-1]
            return result
    class StateValue:
        def predict(self, inputs):
            result = np.zeros((1,len(inputs),4,3),np.float32)
            result[:,:,:,0] = inputs[:,0,None]
            return result
    selector = RecoverySelector.__new__(RecoverySelector)
    selector.forecast,selector.option = ZeroForecast(),StateValue()
    selector.calibration,selector.horizon = [[1.,0.],[1.,0.]],16
    query = np.array([.1,0],np.float32)
    original = query.copy()
    stale,_ = selector.predict(query,8,False)
    future,_ = selector.predict(query,8,True)
    assert future[0,0,0] > stale[0,0,0]+.4
    np.testing.assert_array_equal(query,original)
    with pytest.raises(ValueError,match='horizon'):
        selector.predict(query,17,True)
