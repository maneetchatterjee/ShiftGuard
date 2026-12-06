"""Execute a frozen recovery decision while protective control keeps running."""
from __future__ import annotations
from concurrent.futures import ThreadPoolExecutor
from collections import Counter
from pathlib import Path
import time
import numpy as np

from .common import ROOT, sha, write_json
from .train import load_frozen
from .features import encode
from .task import TaskVerifier
from .collect import _close
from ..experiments import vendor_paths, V4Adapter, v4_policy
from ..runtime import AssuranceLayer


def run_live(config_path=None, seed=910000, condition='obstacle', anchor=40, delay=8,
             method='predictive', video=True):
    cfg, selector, frozen = load_frozen(config_path)
    # Fresh demo seeds must not duplicate training, model selection or test.
    if any(s['start'] <= seed < s['start']+s['count'] for s in cfg['splits'].values()):
        raise ValueError('Use a fresh demo seed outside every study split')
    if condition not in cfg['conditions'] or method not in ['predictive','direct','geometry_to_end','resume_policy']:
        raise ValueError('Unknown condition or method')
    if not 1 <= delay <= selector.horizon:
        raise ValueError('Live asynchronous demo requires a delay from 1 to the trained horizon')
    base = ROOT/cfg['result_dir']/'live'
    stem = f'{seed}_{condition}_{method}_delay{delay}'
    output = base/(stem+'.json')
    if output.exists():
        raise RuntimeError('Preserve completed live runs; choose another fresh seed/method')
    base.mkdir(parents=True,exist_ok=True)
    vendor_paths(ROOT)
    import torch
    import mujoco
    import cv2
    import imageio.v2 as imageio
    from safevla.policy import EnsemblePolicy
    torch.set_num_threads(2)
    policy = EnsemblePolicy.load(ROOT/cfg['policy_checkpoint'])
    adapter = V4Adapter()
    adapter.max_steps = cfg['max_steps']
    env = adapter.twin
    started = time.perf_counter()
    initial = adapter.reset(seed,condition,'test')
    report = dict(seed=seed,condition=condition,method=method,anchor=anchor,delay_steps=delay,
                  initial=initial,trace=[],decision=None,
                  frozen_manifest_sha256=sha(ROOT/cfg['result_dir']/'frozen_model.json'),
                  scope='Fresh physics execution with asynchronous learned inference and live render. Custom BC; no hardware.')
    if initial['grounding_failed']:
        report.update(startup_failure='perception_grounding',outcome=dict(task_success=False,unsafe=False,safe_completion=False,steps=0,abort=False))
        write_json(output,report)
        _close(adapter)
        return report
    progress = TaskVerifier.start(env)
    layer = AssuranceLayer(adapter,'geometry')
    renderer = mujoco.Renderer(env.model,height=360,width=640) if video else None
    writer = imageio.get_writer(base/(stem+'.mp4'),fps=25,codec='libx264',quality=8,macro_block_size=1) if video else None
    pool = ThreadPoolExecutor(max_workers=1)
    future, requested_at, switched_at, duration = None,None,None,-1
    phase = 'protective prefix'

    def decide(query):
        call_start = time.perf_counter()
        choice,mean,std = selector.select(query,delay,predictive=(method=='predictive'))
        return int(choice[0]),mean[0].tolist(),std[0].tolist(),1000*(time.perf_counter()-call_start)

    try:
        for _ in range(cfg['max_steps']):
            estimate = adapter.perceive()
            proposal = v4_policy(adapter,policy)
            if env.steps == anchor:
                if method in ['direct','predictive']:
                    query = encode(adapter,layer,proposal,estimate).copy()
                    requested_at = time.perf_counter()
                    future = pool.submit(decide,query)
                    phase = 'geometry while inference pending'
                else:
                    duration = 0 if method=='resume_policy' else -1
                    switched_at = anchor
                    if duration == 0:
                        layer = AssuranceLayer(adapter,'nominal')
                    report['decision'] = dict(option_index=0 if duration==0 else 3,apply_step=anchor,baseline=True)
                    phase = method
            if future is not None and switched_at is None and env.steps >= anchor+delay:
                switched_at = env.steps
                elapsed = 1000*(time.perf_counter()-requested_at)
                late = env.steps != anchor+delay or not future.done()
                result = future.result() if future.done() else None
                # Late results describe a different predicted physical state.
                # Discard them; continue the already-active geometric controller.
                choice = 3 if late else result[0]
                duration = cfg['options'][choice]
                report['decision'] = dict(option_index=choice,apply_step=env.steps,
                                          pending_physics_steps=env.steps-anchor,late_fallback=late,
                                          elapsed_wall_ms=elapsed,model_call_ms=result[3] if result else None,
                                          predicted_outcomes=result[1] if result else None,
                                          model_disagreement=result[2] if result else None)
                if duration == 0:
                    layer = AssuranceLayer(adapter,'nominal')
                phase = cfg['option_names'][choice]
            if switched_at is not None and duration > 0 and env.steps-switched_at >= duration:
                layer = AssuranceLayer(adapter,'nominal')
                phase = 'policy after geometric recovery'
                duration = 0
            decision = layer.step(proposal,estimate,adapter.progress_goal(),adapter.held())
            command = adapter.exec_filtered(decision) if decision['changed'] else adapter.exec_nominal(proposal)
            observation = env.step(*command,record=False)
            measured = progress.observe(env,observation['events'])
            report['trace'].append(dict(step=env.steps,phase=phase,decision=decision['decision'],
                                        events=observation['events'],**measured))
            if writer:
                canvas = np.full((456,1280,3),22,np.uint8)
                for column,camera in enumerate(['hd_main','hd_top']):
                    renderer.update_scene(env.data,camera=camera)
                    canvas[64:424,column*640:(column+1)*640] = renderer.render()
                lines = [f'LIVE SIMULATION | {method} | {condition} | seed {seed}',
                         initial['task']['instruction'],
                         f'{phase} | t={env.steps*adapter.dt:.2f}s | lift={measured["lift_m"]:.3f}m | '
                         f'goal error={measured["goal_error_m"]:.3f}m | task={progress.success} | unsafe={bool(progress.events)}']
                for text,y in zip(lines,[24,49,447]):
                    cv2.putText(canvas,text,(12,y),cv2.FONT_HERSHEY_SIMPLEX,.5,(240,240,240),1,cv2.LINE_AA)
                writer.append_data(canvas)
                if env.steps in [anchor,anchor+delay,anchor+delay+80] or progress.success:
                    imageio.imwrite(base/(stem+f'_step{env.steps:04d}.png'),canvas)
            if progress.success or decision['decision']=='ABORT':
                break
        report['outcome'] = progress.outcome(env,decision['decision']=='ABORT')
        report['wall_seconds'] = time.perf_counter()-started
        report['phase_counts'] = dict(Counter(row['phase'] for row in report['trace']))
        if video:
            report['video'] = str((base/(stem+'.mp4')).relative_to(ROOT))
        write_json(output,report)
    finally:
        pool.shutdown(wait=True,cancel_futures=True)
        if writer:
            writer.close()
        if renderer:
            renderer.close()
        _close(adapter)
    print(str(output),flush=True)
    return report
