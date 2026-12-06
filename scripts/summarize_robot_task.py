"""Validate all fresh task-check recordings and assemble an inspectable result page."""
from pathlib import Path
import hashlib
import json
import cv2
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'results/task_verification/fresh_810000_settled'


def main():
    cases = []
    contact_sheet = np.full((3 * 256, 2 * 640, 3), 22, np.uint8)
    for column, condition in enumerate(['nominal', 'obstacle']):
        for row, method in enumerate(['nominal', 'geometry', 'shiftguard']):
            stem = f'{condition}_{method}_810000'
            report = json.loads((OUT / f'{stem}.json').read_text())
            video = OUT / f'{stem}.mp4'
            capture = cv2.VideoCapture(str(video))
            fps = capture.get(cv2.CAP_PROP_FPS)
            frames = 0
            last = None
            while True:
                ok, frame = capture.read()
                if not ok:
                    break
                frames += 1
                last = frame
            capture.release()
            if frames != report['steps'] or fps != 25 or last is None:
                raise RuntimeError(f'Video does not match fresh trajectory: {stem}: {frames} frames, {fps} fps')
            digest = hashlib.sha256(video.read_bytes()).hexdigest()
            if digest != report['video_sha256']:
                raise RuntimeError(f'Video hash mismatch: {stem}')
            records = json.loads((OUT / f'{stem}_measurements.json').read_text())
            if len(records) != report['steps']:
                raise RuntimeError(f'Incomplete measurement file: {stem}')
            # Independently recompute the ordered grasp/lift/release criterion.
            lift_run = settle_run = 0
            lifted = strict = False
            for measurement in records:
                lift_run = lift_run + 1 if measurement['target_lift_m'] >= .05 and measurement['finger_contact_count'] else 0
                lifted |= lift_run >= 3
                p = measurement['target_position']
                settled = (measurement['target_goal_error_m'] < .035 and .01 < p[2] < .03
                           and measurement['finger_contact_count'] == 0 and measurement['target_speed_m_s'] < .03)
                settle_run = settle_run + 1 if lifted and settled else 0
                strict |= settle_run >= 10
            if strict != report['strict_pick_place_success']:
                raise RuntimeError(f'Task criterion mismatch: {stem}')
            report.update(decoded_frames=frames, fps=fps, simulated_seconds=frames / fps,
                          video_filename=video.name, independent_recomputation_passed=True)
            cases.append(report)
            image = cv2.resize(last, (640, 228))
            y = row * 256
            contact_sheet[y:y + 228, column * 640:(column + 1) * 640] = image
            status = 'PASS' if strict else 'FAIL'
            text = f'{condition} | {method}: {status}; unsafe={report["unsafe_episode"]}'
            cv2.putText(contact_sheet, text, (column * 640 + 8, y + 249), cv2.FONT_HERSHEY_SIMPLEX,
                        .52, (220, 240, 220) if strict else (180, 180, 255), 1, cv2.LINE_AA)
    cv2.imwrite(str(OUT / 'final_frames.png'), contact_sheet)
    manifest = dict(scope='One fresh seed, two scene conditions, three methods: diagnostic only; simulation, not hardware.',
                    completed=True, cases=cases, all_video_frames_decoded=True,
                    independent_task_criteria_recomputed=True)
    (OUT / 'summary.json').write_text(json.dumps(manifest, indent=2) + '\n')
    rows = ''.join(f'<tr><td>{r["condition"]}</td><td>{r["method"]}</td>'
                   f'<td>{"PASS" if r["strict_pick_place_success"] else "FAIL"}</td>'
                   f'<td>{r["simulated_seconds"]:.2f} s</td>'
                   f'<td>{100*r["max_target_lift_m"]:.1f} cm</td>'
                   f'<td>{1000*r["final_target_goal_error_m"]:.1f} mm</td>'
                   f'<td>{r["unsafe_episode"]}</td></tr>' for r in cases)
    videos = ''.join(f'<section><h2>{r["condition"]} / {r["method"]}</h2>'
                     f'<video controls preload="metadata" poster="{r["condition"]}_{r["method"]}_810000_final.png">'
                     f'<source src="{r["video_filename"]}" type="video/mp4"></video>'
                     f'<p><a href="{r["video_filename"]}" download>Download MP4</a> · '
                     f'<a href="{r["condition"]}_{r["method"]}_810000.json">Measurements and outcome</a></p></section>' for r in cases)
    html = ('<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">'
            '<title>Fresh robot task verification</title><style>'
            'body{font:16px system-ui;max-width:1280px;margin:32px auto;padding:16px;background:#151719;color:#eee}'
            'table{border-collapse:collapse;width:100%}td,th{border:1px solid #555;padding:10px;text-align:left}'
            'video{width:100%;max-width:1280px}a{color:#a6d8ff}section{margin-top:36px}</style>'
            '<h1>Does the robot actually perform the task?</h1>'
            '<p>Fresh live simulation recordings. One seed, two conditions, three methods. '
            'The policy and controllers were unchanged. These are diagnostic checks, not a general success-rate benchmark.</p>'
            '<p>PASS requires measured grasp and lift of the correct cube, followed by release on the correct pad '
            'and ten consecutive settled observations. Every video frame was decoded and checked against the trace length.</p>'
            '<table><tr><th>Condition</th><th>Controller</th><th>Task</th><th>Simulated duration</th>'
            '<th>Max lift</th><th>Final goal error</th><th>Unsafe event</th></tr>' + rows + '</table>' + videos + '</html>')
    (OUT / 'index.html').write_text(html, encoding='utf-8')
    print(json.dumps([{k: r[k] for k in ['condition', 'method', 'strict_pick_place_success',
                                        'simulated_seconds', 'unsafe_episode', 'max_target_lift_m',
                                        'final_target_goal_error_m']} for r in cases], indent=2))


if __name__ == '__main__':
    main()
