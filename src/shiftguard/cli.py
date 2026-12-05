from __future__ import annotations
import argparse,json
from pathlib import Path

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('command',choices=['audit','diagnostic','analyze'])
    parser.add_argument('--root',type=Path,default=Path(__file__).resolve().parents[2])
    parser.add_argument('--config',type=Path)
    args=parser.parse_args()
    if args.command=='audit':
        from .audit import run_audit
        r=run_audit(args.root)
        print(json.dumps({'scope':r['scope'],'spheres':r['actual_sphere_count'],
                         'executions':sum(v['execution_rows'] for v in r['benchmarks'].values())},indent=2))
    elif args.command=='diagnostic':
        from .diagnostic import run
        run(args.root,args.config)
    else:
        from .evaluation import analyze_run
        print(json.dumps(analyze_run(args.root),indent=2))

if __name__=='__main__':main()
