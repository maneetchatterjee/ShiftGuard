"""Independent local worker without multiprocessing IPC or privileged pipes.

Run exactly one process per shard. Finish with collect_recovery.py --workers 1
to verify all files and create split completion markers. Shards never share a
layout/condition output, and never change the study configuration.
"""
import argparse
import json
from shiftguard.recovery.common import load_config, validate_manifest
from shiftguard.recovery.collect import collect_group

if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--config')
    parser.add_argument('--splits',nargs='+',default=['train','validation','calibration'])
    parser.add_argument('--shards',type=int,required=True)
    parser.add_argument('--shard',type=int,required=True)
    args = parser.parse_args()
    if not 0 <= args.shard < args.shards:
        parser.error('Shard must be within [0, shards)')
    cfg,path = load_config(args.config)
    validate_manifest(cfg,path)
    if 'test' in args.splits:
        from shiftguard.recovery.train import load_frozen
        load_frozen(path)
    jobs = []
    for split in args.splits:
        spec = cfg['splits'][split]
        jobs.extend((split,seed,condition) for seed in range(spec['start'],spec['start']+spec['count'])
                    for condition in cfg['conditions'])
    selected = jobs[args.shard::args.shards]
    for index,(split,seed,condition) in enumerate(selected):
        result = collect_group(path,split,seed,condition)
        print(json.dumps(dict(shard=args.shard,done=index+1,total=len(selected),**result)),flush=True)
