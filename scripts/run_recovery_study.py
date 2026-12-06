"""Resumable local study: collect, train/freeze, test, live execution, report."""
import argparse
from datetime import datetime, timezone
import os
import time
from shiftguard.recovery.common import ROOT, load_config, sha, write_json
from shiftguard.recovery.report import build_report


def run(args):
    cfg,path = load_config(args.config)
    base = ROOT/cfg['result_dir']

    def status(stage,state='running',**extra):
        write_json(base/'pipeline_status.json',dict(stage=stage,state=state,pid=os.getpid(),
                   updated_at=datetime.now(timezone.utc).isoformat(),**extra))

    try:
        if args.wait_development:
            status('waiting_for_development_collection')
            deadline = time.monotonic()+6*3600
            while not all((base/s/'completed.json').exists() for s in ['train','validation','calibration']):
                if time.monotonic()>deadline:
                    raise RuntimeError('Development collection did not finish within six hours; inspect its log.')
                print('Waiting for current development collection to finish.',flush=True)
                build_report(path)
                time.sleep(30)
        # Keep the waiting supervisor small on machines with limited memory.
        from shiftguard.recovery.collect import collect
        from shiftguard.recovery.train import train, evaluate_test, load_frozen
        from shiftguard.recovery.live import run_live
        if not (base/'frozen_model.json').exists():
            status('development_collection')
            collect(path,['train','validation','calibration'],args.workers)
            status('training_and_freeze')
            train(path)
        build_report(path)
        load_frozen(path)
        status('test_collection')
        collect(path,['test'],args.workers)
        status('test_evaluation')
        evaluate_test(path)
        build_report(path)
        if not args.skip_live:
            status('fresh_live_execution')
            # Preselected cases; retain and display failures too.
            for condition in ['nominal','obstacle','human','sensor_corruption']:
                for method in ['predictive','geometry_to_end']:
                    output = base/'live'/f'910000_{condition}_{method}_delay8.json'
                    if not output.exists():
                        run_live(path,910000,condition,40,8,method,True)
                        build_report(path)
            status('video_decode_verification')
            from shiftguard.recovery.verify import verify_videos
            write_json(base/'video_verification.json',verify_videos(base))
        status('local_study_completed','completed',test_evaluation_sha256=sha(base/'test_evaluation.json'),
               note='Custom-BC study complete; external-policy/hardware programme remains separate.')
        build_report(path)
        print('Local custom-BC study pipeline completed.',flush=True)
    except BaseException as error:
        status('pipeline_stopped','failed',error_type=type(error).__name__,error=str(error))
        build_report(path)
        raise


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--config')
    parser.add_argument('--workers',type=int,default=1)
    parser.add_argument('--wait-development',action='store_true',help='Wait for an already-running development collector before taking ownership.')
    parser.add_argument('--skip-live',action='store_true')
    run(parser.parse_args())
