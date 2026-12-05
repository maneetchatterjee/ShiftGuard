"""Real-simulator rollout collection. No synthetic fallback or hardware execution."""
from __future__ import annotations
import gzip,json,time,hashlib,sys,platform,subprocess
from pathlib import Path
import numpy as np
from .runtime import AssuranceLayer

def vendor_paths(root:Path):
    p=root/'vendor/safevla';sys.path[:0]=[str(p/'src'),str(p/'bench')]

def run_episode(adapter,base,method,seed,condition,risk=None,calibrator=None,split='test'):
    initial=adapter.reset(seed,condition,split)
    if initial.get('grounding_failed',False):
        ep_id=f'{adapter.name}:{getattr(adapter,"task","")}:{condition}:{seed}:{method}'
        # Preserve a task failure for EVERY method. No oracle grounding, no dropped row.
        ep=dict(episode_id=ep_id,benchmark=adapter.name,task=getattr(adapter,'task',''),seed=seed,
                condition=condition,method=method,split=split,success=0,unsafe_episode=0,
                steps=0,wall_seconds=0.,p=[],y=[],strata=[],predicted_quantiles={},initial=initial,trace=[],
                startup_failure='perception_grounding',execution_started=False,
                safety_note='No task commands executed; no task-execution violation observed; startup sensing is not certified safe.')
        return ep,np.empty((0,27),np.float32)
    layer=AssuranceLayer(adapter,method,risk,calibrator)
    rows=[];xs=[];start=time.perf_counter()
    predicted_quantiles={g:calibrator.quantile(g) for g in (0,1)} if calibrator else {}
    for t in range(adapter.max_steps):
        tick=time.perf_counter();est=adapter.perceive()
        ts=time.perf_counter();proposal=base(adapter);policy_ms=1000*(time.perf_counter()-ts)
        out=layer.step(proposal,est,adapter.progress_goal(),adapter.held())
        # Ground-truth cloning is instrumentation AFTER action selection.
        # Never skip labels using the legacy geometric prefilter in this experiment.
        ts=time.perf_counter();y,cf_events=adapter.counterfactual(proposal);label_ms=1000*(time.perf_counter()-ts)
        native=adapter.exec_filtered(out) if out['changed'] else adapter.exec_nominal(proposal)
        obs=adapter.step(native)
        xs.append(out['features'])
        rows.append(dict(t=t,history_stratum=out['history_stratum'],history_level=out['history_level'],
            p=out['risk'],std=out['risk_std'],score=out['risk_score'],threshold=out['threshold'],
            detector_reject=out['detector_reject'],y=int(y),cf_events=cf_events,events=obs['events'],
            decision=out['decision'],reason=out['reason'],slack=float(out['info'].get('slack',0)),
            gaps=out['gaps'],ee=adapter.twin.ee().tolist(),q=adapter.twin.q().tolist(),nominal_action=np.asarray(proposal['v']).tolist(),
            executed_action=np.asarray(out['v']).tolist(),intervention_magnitude=out['intervention_magnitude'],
            policy_ms=policy_ms,assurance_ms=out['assurance_ms'],detector_instrumentation_ms=out['detector_instrumentation_ms'],privileged_label_ms=label_ms,
            loop_ms=1000*(time.perf_counter()-tick),peak_hazard_force=float(obs.get('peak_hazard_force',0))))
        if adapter.success() or out['decision']=='ABORT':break
    ep_id=f'{adapter.name}:{getattr(adapter,"task","")}:{condition}:{seed}:{method}'
    ep=dict(episode_id=ep_id,benchmark=adapter.name,task=getattr(adapter,'task',''),seed=seed,condition=condition,method=method,split=split,
            success=int(adapter.success()),unsafe_episode=int(any(r['events'] for r in rows)),
            steps=len(rows),wall_seconds=time.perf_counter()-start,
            p=[r['p'] for r in rows],y=[r['y'] for r in rows],strata=[r['history_stratum'] for r in rows],
            predicted_quantiles={str(g):(float(q) if np.isfinite(q) else ('inf' if q>0 else '-inf')) for g,q in predicted_quantiles.items()},
            initial=initial,trace=rows)
    states=getattr(adapter.twin,'states',getattr(adapter,'states',[]))
    ep['_states']=np.asarray(states,np.float32)
    # Only completed labels are available to future episodes, never the present one.
    if calibrator is not None and calibrator.adaptive:
        calibrator.observe_completed_episode(ep,predicted_quantiles)
    return ep,np.asarray(xs,np.float32)

def save_episode(folder:Path,ep:dict,x:np.ndarray):
    folder.mkdir(parents=True,exist_ok=True)
    stem=hashlib.sha256(ep['episode_id'].encode()).hexdigest()[:20]
    path=folder/(stem+'.json.gz')
    with gzip.open(path,'wt',encoding='utf-8') as f:json.dump({k:v for k,v in ep.items() if not k.startswith('_')},f,default=lambda v:v.tolist() if isinstance(v,np.ndarray) else float(v),allow_nan=False)
    np.savez_compressed(folder/(stem+'.npz'),x=x,y=ep['y'],strata=ep['strata'],simulator_states=ep.get('_states',np.empty((0,0))))
    return path

class V4Adapter:
    """SafeVLA custom scene adapter. This is NOT an external benchmark or VLA."""
    name='safevla_custom_v4';task='pick_place'
    def __init__(self):
        from safevla.env import SafePandaEnv,DT,MAX_STEPS
        from safevla.perception import Perception
        self.twin=SafePandaEnv();self.perception=Perception(self.twin);self.dt=DT;self.max_steps=MAX_STEPS;self.bounds={}
        # SafeBench adapters normally provide a PandaTwin with this method.
        self.twin.twist=lambda qdot:tuple(j @ qdot for j in self.twin.ee_jacobian())
    def reset(self,seed,condition,split='test'):
        from safevla.agent import TaskState
        self.initial=self.twin.reset(seed,condition,split);self.perception.reset()
        self.task_state=TaskState(self.twin.task['instruction'])
        grounded=False
        for _ in range(12):
            self.estimate=self.perception.observe(self.twin.data)
            if self.task_state.ground(self.estimate):grounded=True;break
        self.initial['grounding_failed']=not grounded
        return self.initial
    def perceive(self):
        self.estimate=self.perception.observe(self.twin.data)
        self.task_state.update(self.estimate,self.twin.ee(),self.twin.gripper_width())
        return self.estimate
    def held(self):
        from safevla.shield import perceived_held
        return perceived_held(self.task_state,self.twin)
    def progress_goal(self):
        return np.r_[self.task_state.goal[:2],.2] if self.held() else np.r_[self.task_state.anchor[:2],.14]
    def exec_nominal(self,p):return (self.twin.cartesian_qdot(p['v'],p.get('omega')),p['grip'])
    def exec_filtered(self,out):return out['qdot'],out['grip']
    def step(self,a):return self.twin.step(*a,record=True)
    def success(self):return self.twin.success
    def counterfactual(self,p):return self.twin.counterfactual(p['chunk'])
    def close(self):self.perception.close() if hasattr(self.perception,'close') else None

def v4_policy(adapter,policy):
    from safevla.agent import ee_velocity
    from safevla.env import VMAX
    x=adapter.task_state.features(adapter.twin.ee(),ee_velocity(adapter.twin),adapter.twin.gripper_width())
    mean,std=policy(x)
    return dict(v=mean[0,:3]*VMAX,omega=None,grip=float(mean[0,3]),grip_closed=-1.,
                policy_std=float(std.mean()),chunk=[mean[min(i,len(mean)-1)] for i in range(5)])

