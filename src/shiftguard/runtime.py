"""Shared SafeVLA supervisor instrumentation; calibration labels never enter step()."""
from __future__ import annotations
import time
import numpy as np
from .calibration import InterventionHistory,BlockCalibrator

METHODS=['nominal','geometry','fixed_risk','static','aci','safevla','shiftguard']

class AssuranceLayer:
    def __init__(self,adapter,method,risk=None,calibrator:BlockCalibrator|None=None):
        from safebench.layer import SafetyLayer
        if method not in METHODS: raise ValueError(method)
        if method not in ('nominal','geometry') and risk is None: raise ValueError('learned baseline requires a real risk checkpoint')
        if method in ('static','aci','shiftguard') and calibrator is None:raise ValueError('calibration bank required')
        self.method,self.risk,self.calibrator=method,risk,calibrator
        legacy={'nominal':'none','safevla':'combined'}.get(method,'hard')
        self.inner=SafetyLayer(adapter.twin,legacy,risk if method=='safevla' else None,adapter.bounds,adapter.dt)
        self.history=InterventionHistory();self.holds=0
    def step(self,proposal,estimate,goal,held):
        start=time.perf_counter();g=self.history.stratum()
        import safevla.shield as shield_module
        from .safety import project_action
        legacy_solver=shield_module.solve_qp
        def checked_solver(nominal,A,b,low,high,weight=None):
            result=project_action(nominal,A,b,low,high)
            # A finite large slack triggers the legacy arbiter's containment path.
            return result.action,0.0 if result.feasible else 1e6
        # Preserve the original SafeVLA baseline. New methods share checked geometry.
        if self.method!='safevla':shield_module.solve_qp=checked_solver
        try:out=self.inner.step(proposal,estimate,goal,held)
        finally:shield_module.solve_qp=legacy_solver
        p,std,score=0.,0.,0.
        detector_instrumentation_ms=0.
        if self.method=='safevla':
            p,std,score=out['risk'],out['risk_std'],out['score']
        elif self.risk is not None:
            detector_start=time.perf_counter()
            pp,ss,sc=self.risk.predict(out['features']);p,std,score=float(pp[0]),float(ss[0]),float(sc[0])
            if self.method in ('nominal','geometry'):
                detector_instrumentation_ms=1000*(time.perf_counter()-detector_start)
        threshold=(self.calibrator.threshold(g) if self.calibrator is not None else .5)
        if self.method=='safevla':threshold=self.risk.threshold
        reject=bool(p>=threshold) if self.method!='safevla' else bool(score>=threshold)
        if self.method in ('fixed_risk','static','aci','shiftguard') and reject:
            out.update(qdot=np.zeros(7),v=np.zeros(3),omega=np.zeros(3),decision='SAFE_STOP',reason='risk_gate',changed=True)
        self.holds=self.holds+1 if out['decision']=='SAFE_STOP' else 0
        if self.holds>=200:out.update(decision='ABORT',reason='prolonged_hold',qdot=np.zeros(7),v=np.zeros(3),omega=np.zeros(3),changed=True)
        # Native-space correction, after all decisions; next call sees this history.
        nominal=self.inner.twin.cartesian_qdot(np.asarray(proposal['v']),proposal.get('omega'))
        if self.method not in ('nominal','safevla') and np.linalg.norm(nominal-out['qdot'])>1e-8:
            out['changed']=True
            if out['decision']=='EXECUTE':
                out.update(decision='REPLAN_FILTER',reason='checked_projection')
        out.update(history_stratum=g,history_level=self.history.level,threshold=float(threshold),
                   detector_reject=reject,risk=p,risk_std=std,risk_score=score,
                   intervention_magnitude=float(np.linalg.norm(nominal-out['qdot'])),
                   detector_instrumentation_ms=detector_instrumentation_ms,
                   assurance_ms=1000*(time.perf_counter()-start)-detector_instrumentation_ms)
        self.history.update(nominal,out['qdot'])
        return out

