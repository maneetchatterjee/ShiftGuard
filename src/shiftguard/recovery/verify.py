"""Decode every fresh video frame and match it to the measured physics trace."""
import json
from .common import ROOT, sha


def verify_videos(base):
    import cv2
    records = []
    for report_path in sorted((base/'live').glob('*.json')):
        report = json.loads(report_path.read_text())
        if not report.get('video'):
            records.append(dict(report=report_path.name,startup_failure=report.get('startup_failure'),frames=0))
            continue
        path = ROOT/report['video']
        capture = cv2.VideoCapture(str(path))
        if not capture.isOpened():
            raise RuntimeError(f'Video cannot be opened: {path}')
        fps = capture.get(cv2.CAP_PROP_FPS)
        frames,shape = 0,None
        while True:
            ok,frame = capture.read()
            if not ok:
                break
            if shape is not None and frame.shape != shape:
                raise RuntimeError(f'Video dimensions change: {path}')
            shape = frame.shape
            frames += 1
        capture.release()
        if frames != len(report['trace']) or shape != (456,1280,3) or abs(fps-25) > .01:
            raise RuntimeError(f'Video/physics mismatch: {path}; frames={frames}, trace={len(report["trace"])}, shape={shape}, fps={fps}')
        records.append(dict(report=report_path.name,video=path.name,sha256=sha(path),frames=frames,
                            shape=list(shape),fps=fps,all_frames_decoded=True))
    return dict(records=records,scope='Decode and trace-length verification; not visual or scientific validation.')
