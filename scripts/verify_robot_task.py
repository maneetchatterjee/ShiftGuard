"""Fresh physics rollouts with independent task measurements and live video.

Evaluation reads ground truth after action execution; it never changes control.
This checks the local custom BC robot, not hardware or an external VLA policy.
"""
from __future__ import annotations

import argparse
import hashlib
import json
from collections import Counter
from pathlib import Path

import numpy as np

from shiftguard.calibration import BlockCalibrator
from shiftguard.experiments import V4Adapter, run_episode, save_episode, v4_policy, vendor_paths

ROOT = Path(__file__).resolve().parents[1]


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--method', choices=['nominal', 'geometry', 'shiftguard'], required=True)
    parser.add_argument('--condition', choices=['nominal', 'obstacle'], required=True)
    parser.add_argument('--seed', type=int, default=810000)
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--finalize-only', action='store_true', help='Recover a report from an already completed saved rollout.')
    args = parser.parse_args()
    args.output = args.output.resolve()
    args.output.mkdir(parents=True, exist_ok=True)
    stem = f'{args.condition}_{args.method}_{args.seed}'
    report_path = args.output / f'{stem}.json'
    if report_path.exists():
        raise RuntimeError('Preserve completed checks; choose a new output directory to repeat.')
    if args.finalize_only:
        import gzip
        ep_id = f'safevla_custom_v4:pick_place:{args.condition}:{args.seed}:{args.method}'
        trace_path = args.output / 'raw' / (hashlib.sha256(ep_id.encode()).hexdigest()[:20] + '.json.gz')
        with gzip.open(trace_path, 'rt') as handle:
            ep = json.load(handle)
        measurements = json.loads((args.output / f'{stem}_measurements.json').read_text())
        initial = dict(target=ep['initial']['task']['target_body'], goal=ep['initial']['task']['goal_xy'],
                       joints=ep['trace'][0]['q'], instruction=ep['initial']['task']['instruction'])
        report = dict(scope='Fresh physics rollout; recovered reporting after relative-path error. No physics rerun.',
                      method=args.method, condition=args.condition, seed=args.seed,
                      initial=initial, steps=ep['steps'], wall_seconds=ep['wall_seconds'],
                      simulator_success=bool(ep['success']), unsafe_episode=bool(ep['unsafe_episode']),
                      strict_pick_place_success=bool(measurements[-1]['strict_task_success']),
                      grasp_lift_seen=any(r['grasp_lift_seen'] for r in measurements),
                      max_target_lift_m=max(r['target_lift_m'] for r in measurements),
                      final_target_goal_error_m=measurements[-1]['target_goal_error_m'],
                      decisions=dict(Counter(r['decision'] for r in ep['trace'])),
                      events=dict(Counter(event for r in ep['trace'] for event in r['events'])),
                      trace=str(trace_path.relative_to(ROOT)),
                      video=str((args.output / f'{stem}.mp4').relative_to(ROOT)))
        report_path.write_text(json.dumps(report, indent=2) + '\n')
        print(json.dumps(report, indent=2))
        return
    vendor_paths(ROOT)
    import cv2
    import imageio.v2 as imageio
    import mujoco
    import torch
    from safevla.policy import EnsemblePolicy
    from safevla.risk import RiskModel
    from safevla.scene import CUBE_HALF

    torch.set_num_threads(4)
    policy_path = ROOT / 'checkpoints/diagnostic/policy.pt'
    risk_path = ROOT / 'checkpoints/diagnostic/risk.pt'
    policy = EnsemblePolicy.load(policy_path)
    risk = RiskModel.load(risk_path)
    cal = None
    if args.method == 'shiftguard':
        bank = json.loads((ROOT / 'results/diagnostic/calibration_banks.json').read_text())['shiftguard']
        # Restore the original frozen bank and initial alpha, without test feedback.
        cal = BlockCalibrator(alpha=bank['alpha'], conditional=True, adaptive=False, min_blocks=10)
        cal.scores = {int(k): v for k, v in bank['scores'].items()}
        cal.levels = {k: cal.alpha for k in cal.scores}
        cal._fitted = True

    adapter = V4Adapter()
    env = adapter.twin
    renderer = mujoco.Renderer(env.model, height=360, width=640)
    video = args.output / f'{stem}.mp4'
    measurements = []
    initial = {}
    state = {'grasp_lift_steps': 0, 'grasp_lift_seen': False, 'placed_steps': 0,
             'max_placed_steps': 0, 'strict_success': False}
    original_reset, original_step = adapter.reset, adapter.step

    def reset(seed, condition, split='test'):
        result = original_reset(seed, condition, split)
        initial.update(target=env.task['target_body'], goal=env.task['goal_xy'],
                       target_position=env.body_pose(env.task['target_body'])[0].tolist(),
                       joints=env.q().tolist(), instruction=env.task['instruction'])
        return result

    adapter.reset = reset
    # Observe long enough to finish the independent settling window. This changes
    # termination only; the original policy and assurance commands remain active.
    adapter.success = lambda: bool(state['strict_success'])
    with imageio.get_writer(video, fps=25, codec='libx264', quality=8, macro_block_size=1) as writer:
        def step(action):
            obs = original_step(action)
            pos, quat = env.body_pose(initial['target'])
            target_geom = env.geom[initial['target']]
            touched = set()
            for pair in env.data.contact.geom[:env.data.ncon]:
                if target_geom in pair:
                    for geom in pair:
                        body = int(env.model.geom_bodyid[geom])
                        if body in env.finger_bodies:
                            touched.add(body)
            lift = float(pos[2] - initial['target_position'][2])
            # Require repeated finger contact while the correct object is lifted.
            state['grasp_lift_steps'] = state['grasp_lift_steps'] + 1 if lift >= .05 and touched else 0
            state['grasp_lift_seen'] |= state['grasp_lift_steps'] >= 3
            distance = float(np.linalg.norm(pos[:2] - initial['goal']))
            adr = env.free_vadr[initial['target']]
            speed = float(np.linalg.norm(env.data.qvel[adr:adr + 3]))
            settled = (distance < .035 and .01 < pos[2] < CUBE_HALF + .01
                       and not touched and speed < .03)
            state['placed_steps'] = state['placed_steps'] + 1 if state['grasp_lift_seen'] and settled else 0
            state['max_placed_steps'] = max(state['max_placed_steps'], state['placed_steps'])
            state['strict_success'] |= state['placed_steps'] >= 10
            row = dict(step=env.steps, simulation_time=float(env.data.time),
                       target_position=pos.tolist(), target_quaternion=quat.tolist(),
                       target_lift_m=lift, target_goal_error_m=distance,
                       target_speed_m_s=speed, finger_contact_count=len(touched),
                       gripper_width_m=env.gripper_width(), joint_position=env.q().tolist(),
                       grasp_lift_seen=bool(state['grasp_lift_seen']),
                       released_settled_on_goal=bool(settled),
                       simulator_success=bool(env.success),
                       strict_task_success=bool(state['strict_success']))
            measurements.append(row)
            canvas = np.full((456, 1280, 3), 22, np.uint8)
            for column, camera in enumerate(['hd_main', 'hd_top']):
                renderer.update_scene(env.data, camera=camera)
                canvas[64:424, column * 640:(column + 1) * 640] = renderer.render()
            lines = [f'FRESH SIMULATION | {args.method} | {args.condition} | seed {args.seed}',
                     initial['instruction'],
                     f't={env.data.time:.2f}s  lift={lift:.3f}m  goal error={distance:.3f}m  '
                     f'grasp/lift={bool(state["grasp_lift_seen"])}  placed={bool(state["strict_success"])}']
            for text, y in zip(lines, [24, 49, 447]):
                cv2.putText(canvas, text, (12, y), cv2.FONT_HERSHEY_SIMPLEX, .55,
                            (240, 240, 240), 1, cv2.LINE_AA)
            writer.append_data(canvas)
            if env.steps in (1, 100, 250) or (state['grasp_lift_steps'] == 3):
                imageio.imwrite(args.output / f'{stem}_step{env.steps:04d}.png', canvas)
            if env.steps % 100 == 0:
                print(f'{stem}: {env.steps} steps; lift={lift:.3f}; goal_error={distance:.3f}', flush=True)
            return obs

        adapter.step = step
        try:
            ep, features = run_episode(adapter, lambda a: v4_policy(a, policy), args.method,
                                       args.seed, args.condition, risk, cal, 'test')
        finally:
            renderer.close()
    trace_path = save_episode(args.output / 'raw', ep, features)
    if measurements:
        imageio.imwrite(args.output / f'{stem}_final.png', canvas_from_last_video(video, cv2))
    measurement_path = args.output / f'{stem}_measurements.json'
    measurement_path.write_text(json.dumps(measurements, indent=2) + '\n')
    report = dict(scope='Fresh custom-scene BC simulation; live-rendered, not recorded-pose replay.',
                  method=args.method, condition=args.condition, seed=args.seed,
                  initial=initial, steps=ep['steps'], wall_seconds=ep['wall_seconds'],
                  simulator_success=bool(env.success), unsafe_episode=bool(ep['unsafe_episode']),
                  strict_pick_place_success=bool(state['strict_success']),
                  grasp_lift_seen=bool(state['grasp_lift_seen']),
                  max_released_settled_goal_steps=state['max_placed_steps'],
                  max_target_lift_m=max((r['target_lift_m'] for r in measurements), default=0.),
                  max_joint_displacement_rad=max((float(np.max(np.abs(np.array(r['joint_position']) - initial['joints'])))
                                                  for r in measurements), default=0.),
                  final_target_goal_error_m=measurements[-1]['target_goal_error_m'] if measurements else None,
                  decisions=dict(Counter(r['decision'] for r in ep['trace'])),
                  events=dict(Counter(event for r in ep['trace'] for event in r['events'])),
                  trace=str(trace_path.relative_to(ROOT)), video=str(video.relative_to(ROOT)),
                  video_sha256=hashlib.sha256(video.read_bytes()).hexdigest(),
                  policy_sha256=hashlib.sha256(policy_path.read_bytes()).hexdigest(),
                  risk_sha256=hashlib.sha256(risk_path.read_bytes()).hexdigest(),
                  script_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest())
    report_path.write_text(json.dumps(report, indent=2) + '\n')
    print(json.dumps(report, indent=2), flush=True)


def canvas_from_last_video(path, cv2):
    capture = cv2.VideoCapture(str(path))
    capture.set(cv2.CAP_PROP_POS_FRAMES, max(0, capture.get(cv2.CAP_PROP_FRAME_COUNT) - 1))
    ok, frame = capture.read()
    capture.release()
    if not ok:
        raise RuntimeError('Fresh video final frame could not be decoded')
    return cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)


if __name__ == '__main__':
    main()
