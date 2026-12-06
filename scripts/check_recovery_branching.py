"""Check exact branching, then compare predeclared intervention durations."""
from pathlib import Path
from collections import Counter
import hashlib
import json

import numpy as np

from shiftguard.experiments import V4Adapter, v4_policy, vendor_paths
from shiftguard.runtime import AssuranceLayer
from shiftguard.recovery_snapshots import capture_v4, restore_v4, physical_signature

ROOT = Path(__file__).resolve().parents[1]


def main():
    cfg_path = ROOT / 'configs/recovery_feasibility.json'
    cfg = json.loads(cfg_path.read_text())
    output = ROOT / 'results/recovery_feasibility/seed820000'
    output.mkdir(parents=True, exist_ok=True)
    if (output / 'summary.json').exists():
        raise RuntimeError('Preserve the existing pilot; use a new configuration/output for another run.')
    (output / 'plan.json').write_text(json.dumps(cfg, indent=2) + '\n')
    vendor_paths(ROOT)
    import torch
    from safevla.policy import EnsemblePolicy
    torch.set_num_threads(4)
    path = ROOT / 'checkpoints/diagnostic/policy.pt'
    policy = EnsemblePolicy.load(path)
    adapter = V4Adapter()
    initial = adapter.reset(cfg['seed'], cfg['condition'], 'validation')
    if initial['grounding_failed']:
        raise RuntimeError('Grounding failed; preserve the failure, do not replace with oracle state.')
    env = adapter.twin
    target = env.task['target_body']
    initial_z = float(env.body_pose(target)[0][2])

    def tick(layer):
        estimate = adapter.perceive()
        proposal = v4_policy(adapter, policy)
        out = layer.step(proposal, estimate, adapter.progress_goal(), adapter.held())
        action = adapter.exec_filtered(out) if out['changed'] else adapter.exec_nominal(proposal)
        obs = adapter.step(action)
        pos, _ = env.body_pose(target)
        row = dict(step=env.steps, decision=out['decision'], events=obs['events'],
                   target_position=pos.tolist(), target_lift_m=float(pos[2] - initial_z),
                   goal_error_m=float(np.linalg.norm(pos[:2] - env.task['goal_xy'])),
                   native_success=bool(env.success))
        return row, physical_signature(adapter), out['features'].copy(), np.array(action[0])

    layer = AssuranceLayer(adapter, 'nominal')
    prefix = []
    for _ in range(cfg['prefix_steps']):
        row, *_ = tick(layer)
        prefix.append(row)
    snapshot = capture_v4(adapter, layer)
    anchor = physical_signature(adapter)
    repeats = []
    for repeat in range(2):
        current = restore_v4(adapter, snapshot)
        if not np.array_equal(physical_signature(adapter), anchor):
            raise RuntimeError('Immediate physical state restoration differs from the anchor.')
        rows = [tick(current) for _ in range(cfg['fidelity_steps'])]
        repeats.append([np.array([r[k] for r in rows]) for k in (1, 2, 3)])
    names = ['full_physical_state', 'perception_features', 'executed_joint_velocity']
    fidelity = {name: dict(exact=bool(np.array_equal(a, b)), max_abs_error=float(np.max(np.abs(a-b))))
                for name, a, b in zip(names, repeats[0], repeats[1])}
    (output / 'fidelity.json').write_text(json.dumps(fidelity, indent=2) + '\n')
    if not all(v['exact'] for v in fidelity.values()):
        raise RuntimeError('Branch fidelity failed; do not interpret alternative intervention outcomes.')
    print('Full-state, perception and action replay fidelity passed exactly.', flush=True)
    results = []
    for branch in cfg['branches']:
        restore_v4(adapter, snapshot)
        geometry_steps = branch['geometry_steps']
        current = AssuranceLayer(adapter, 'geometry' if geometry_steps else 'nominal')
        rows, states = [], []
        for step in range(cfg['total_budget_steps'] - cfg['prefix_steps']):
            if geometry_steps and step == geometry_steps:
                current = AssuranceLayer(adapter, 'nominal')
            row, physical, _, _ = tick(current)
            rows.append(row)
            states.append(physical)
            if env.success or row['decision'] == 'ABORT':
                break
            if (step + 1) % 150 == 0:
                print(f'{branch["name"]}: {step+1} branch steps; goal error={row["goal_error_m"]:.3f}', flush=True)
        events = Counter(event for row in prefix + rows for event in row['events'])
        report = dict(name=branch['name'], seed=cfg['seed'], condition=cfg['condition'],
                      anchor_step=cfg['prefix_steps'], branch_steps=len(rows), total_steps=env.steps,
                      native_task_success=bool(env.success), unsafe_episode=bool(events),
                      safe_native_task_completion=bool(env.success and not events),
                      max_target_lift_m=max(r['target_lift_m'] for r in prefix + rows),
                      final_goal_error_m=rows[-1]['goal_error_m'], events=dict(events),
                      decisions=dict(Counter(r['decision'] for r in rows)),
                      handback_executed=bool(geometry_steps and len(rows) > geometry_steps),
                      geometry_steps_requested=geometry_steps)
        (output / f'{branch["name"]}.json').write_text(json.dumps(dict(report=report, prefix=prefix, trace=rows), indent=2) + '\n')
        np.savez_compressed(output / f'{branch["name"]}.npz', physical_states=np.array(states), anchor=anchor)
        results.append(report)
        print(json.dumps(report), flush=True)
    summary = dict(scope=cfg['scope'], completed=True, fidelity=fidelity, branches=results,
                   policy_sha256=hashlib.sha256(path.read_bytes()).hexdigest(),
                   config_sha256=hashlib.sha256(cfg_path.read_bytes()).hexdigest(),
                   limitations=['One deterministic development seed; no efficacy inference.',
                                'Native task success plus measured target lift, not the stricter independent task verifier.',
                                'Scripted geometry duration is a baseline, not a learned recovery policy.',
                                'No world model, VLA checkpoint, latency scheduler or hardware test in this pilot.'])
    (output / 'summary.json').write_text(json.dumps(summary, indent=2) + '\n')
    print(json.dumps(summary, indent=2), flush=True)


if __name__ == '__main__':
    main()
