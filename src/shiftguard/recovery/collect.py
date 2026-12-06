"""Resumable matched simulator branches, with complete-state fidelity checks."""
from __future__ import annotations

from concurrent.futures import ProcessPoolExecutor, as_completed
from pathlib import Path
import copy
import gzip
import json
import time

import numpy as np

from .common import ROOT, load_config, validate_manifest, write_json
from .features import encode, feature_names
from .task import TaskVerifier
from ..experiments import vendor_paths, V4Adapter, v4_policy
from ..runtime import AssuranceLayer
from ..recovery_snapshots import capture_v4, restore_v4, physical_signature


def read_group(path):
    with gzip.open(path, 'rt', encoding='utf-8') as handle:
        return json.load(handle)


def collect_group(config_path, split, seed, condition):
    cfg, _ = load_config(config_path)
    out = ROOT / cfg['result_dir'] / split
    out.mkdir(parents=True, exist_ok=True)
    stem = f'{seed}_{condition}'
    report_path, array_path = out / (stem+'.json.gz'), out / (stem+'.npz')
    if report_path.exists() and array_path.exists():
        old = read_group(report_path)
        return dict(seed=seed, condition=condition, contexts=len(old['contexts']), cached=True,
                    seconds=old['wall_seconds'])
    vendor_paths(ROOT)
    import torch
    torch.set_num_threads(1)
    from safevla.policy import EnsemblePolicy
    policy = EnsemblePolicy.load(ROOT / cfg['policy_checkpoint'])
    adapter = V4Adapter()
    adapter.max_steps = cfg['max_steps']
    env = adapter.twin
    # Pose output is collected explicitly below; avoid duplicating it in snapshots.
    adapter.step = lambda command: env.step(*command, record=False)
    started = time.perf_counter()
    initial = adapter.reset(seed, condition, split)
    arrays = {}
    report = dict(seed=seed, condition=condition, split=split, initial=initial,
                  contexts=[], terminal_anchors=[], startup_failure=None,
                  feature_names=feature_names(), geometry_trunk=[])
    if initial['grounding_failed']:
        report['startup_failure'] = 'perception_grounding'
        arrays['trunk_x'] = np.empty((0,48), np.float32)
        arrays['trunk_steps'] = np.empty(0, np.int32)
        report['wall_seconds'] = time.perf_counter()-started
        _save(report_path, array_path, report, arrays)
        _close(adapter)
        return dict(seed=seed, condition=condition, contexts=0, cached=False, seconds=report['wall_seconds'])
    tracker = TaskVerifier.start(env)
    layer = AssuranceLayer(adapter, 'geometry')
    wanted = {a+d for a in cfg['anchors'] for d in cfg['delays'][split]}
    snapshots, prepared, tracker_states = {}, {}, {}
    trunk_x, trunk_steps, trunk_poses = [], [], []

    def prepare(current):
        estimate = adapter.perceive()
        proposal = v4_policy(adapter, policy)
        return estimate, proposal, encode(adapter, current, proposal, estimate)

    def execute(current, progress, pending=None):
        estimate, proposal, x = pending if pending is not None else prepare(current)
        decision = current.step(proposal, estimate, adapter.progress_goal(), adapter.held())
        command = adapter.exec_filtered(decision) if decision['changed'] else adapter.exec_nominal(proposal)
        observation = adapter.step(command)
        measured = progress.observe(env, observation['events'])
        row = dict(step=env.steps, decision=decision['decision'], reason=decision['reason'],
                   events=observation['events'], **measured)
        pose = np.r_[env.data.time, env.data.qpos, env.data.mocap_pos[0]].astype(np.float32)
        return row, x, pose, decision, command

    aborted = False
    for _ in range(cfg['max_steps']):
        pending = prepare(layer)
        step = env.steps
        trunk_steps.append(step)
        trunk_x.append(pending[2])
        if step in wanted:
            snapshots[step] = capture_v4(adapter, layer)
            prepared[step] = copy.deepcopy(pending)
            tracker_states[step] = copy.deepcopy(tracker)
        row, _, pose, decision, _ = execute(layer, tracker, pending)
        report['geometry_trunk'].append(row)
        trunk_poses.append(pose)
        aborted = decision['decision'] == 'ABORT'
        if tracker.success or aborted:
            break
    trunk_outcome = tracker.outcome(env, aborted)
    arrays['trunk_x'] = np.asarray(trunk_x, np.float32)
    arrays['trunk_steps'] = np.asarray(trunk_steps, np.int32)
    arrays['trunk_poses'] = np.asarray(trunk_poses, np.float32)
    feature_at = dict(zip(trunk_steps, trunk_x))
    if snapshots:
        at = min(snapshots)
        checks = []
        for _ in range(2):
            current = restore_v4(adapter, snapshots[at])
            progress = copy.deepcopy(tracker_states[at])
            observed = []
            for i in range(3):
                _, x, _, _, command = execute(current, progress, prepared[at] if i==0 else None)
                observed.append(np.r_[physical_signature(adapter), x, command[0]])
            checks.append(np.asarray(observed))
        report['fidelity_exact'] = bool(np.array_equal(checks[0], checks[1]))
        report['fidelity_max_error'] = float(np.max(np.abs(checks[0]-checks[1])))
        if not report['fidelity_exact']:
            raise RuntimeError(f'Full-state restoration failed at {stem}')
    else:
        report['fidelity_exact'] = None
    for anchor in cfg['anchors']:
        for delay in cfg['delays'][split]:
            at = anchor+delay
            if anchor not in feature_at or at not in snapshots:
                report['terminal_anchors'].append(dict(anchor=anchor, delay=delay,
                                                       reason='geometry_trunk_terminated_before_anchor'))
                continue
            context_id = f'{seed}:{condition}:{anchor}:{delay}'
            index = len(report['contexts'])
            arrays[f'query_{index}'] = feature_at[anchor]
            arrays[f'current_{index}'] = feature_at[at]
            context = dict(context_id=context_id, anchor=anchor, delay_steps=delay,
                           apply_step=at, query_array=f'query_{index}', current_array=f'current_{index}', options=[])
            for option_index, duration in enumerate(cfg['options']):
                if duration == -1:
                    rows = report['geometry_trunk'][at:]
                    poses = arrays['trunk_poses'][at:]
                    outcome = copy.deepcopy(trunk_outcome)
                    source = 'shared_executed_geometry_trunk'
                else:
                    restored = restore_v4(adapter, snapshots[at])
                    current = restored if duration else AssuranceLayer(adapter, 'nominal')
                    progress = copy.deepcopy(tracker_states[at])
                    rows, poses = [], []
                    abort = False
                    for i in range(cfg['max_steps']-at):
                        if duration and i == duration:
                            current = AssuranceLayer(adapter, 'nominal')
                        row, _, pose, decision, _ = execute(current, progress, prepared[at] if i==0 else None)
                        rows.append(row)
                        poses.append(pose)
                        abort = decision['decision'] == 'ABORT'
                        if progress.success or abort:
                            break
                    outcome = progress.outcome(env, abort)
                    source = 'executed_restored_branch'
                key = f'poses_{index}_{option_index}'
                arrays[key] = np.asarray(poses, np.float32)
                context['options'].append(dict(option_index=option_index, duration=duration,
                                               pose_array=key, source=source, outcome=outcome, trace=rows))
            report['contexts'].append(context)
    report['geometry_outcome'] = trunk_outcome
    report['wall_seconds'] = time.perf_counter()-started
    _save(report_path, array_path, report, arrays)
    _close(adapter)
    return dict(seed=seed, condition=condition, contexts=len(report['contexts']), cached=False,
                seconds=round(report['wall_seconds'],1))


def _save(report_path, array_path, report, arrays):
    temporary = array_path.with_suffix('.tmp.npz')
    np.savez_compressed(temporary, **arrays)
    temporary.replace(array_path)
    temporary = report_path.with_suffix('.tmp')
    with gzip.open(temporary, 'wt', encoding='utf-8') as handle:
        json.dump(report, handle, allow_nan=False, separators=(',',':'))
    temporary.replace(report_path)


def _close(adapter):
    renderer = adapter.perception.renderer
    renderer.context.make_current()
    renderer.con.free()
    renderer.context.free()


def collect(config_path=None, splits=None, workers=3, limit=None):
    cfg, config_path = load_config(config_path)
    validate_manifest(cfg, config_path)
    base = ROOT / cfg['result_dir']
    splits = splits or ['train','validation','calibration']
    if 'test' in splits and not (base / 'frozen_model.json').exists():
        raise RuntimeError('Freeze training and validation-only method selection before collecting test branches.')
    jobs = []
    for split in splits:
        spec = cfg['splits'][split]
        jobs.extend((str(config_path),split,seed,condition)
                    for seed in range(spec['start'],spec['start']+spec['count'])
                    for condition in cfg['conditions'])
    if limit is not None:
        jobs = jobs[:limit]
    started = time.perf_counter()
    completed = []
    if workers == 1:
        for job in jobs:
            result = collect_group(*job)
            completed.append(result)
            print(json.dumps(dict(done=len(completed),total=len(jobs),**result)), flush=True)
    else:
        with ProcessPoolExecutor(max_workers=workers) as pool:
            futures = {pool.submit(collect_group,*job): job for job in jobs}
            for future in as_completed(futures):
                result = future.result()
                completed.append(result)
                print(json.dumps(dict(done=len(completed),total=len(jobs),**result)), flush=True)
    for split in splits:
        spec = cfg['splits'][split]
        expected = [base/split/f'{seed}_{condition}.json.gz'
                    for seed in range(spec['start'],spec['start']+spec['count']) for condition in cfg['conditions']]
        complete = all(p.exists() and p.with_suffix('').with_suffix('.npz').exists() for p in expected)
        if complete:
            write_json(base/split/'completed.json',dict(completed=True,groups=len(expected),
                                                       manifest=validate_manifest(cfg,config_path)))
    print(json.dumps(dict(collection_seconds=time.perf_counter()-started,finished_groups=len(completed))),flush=True)
