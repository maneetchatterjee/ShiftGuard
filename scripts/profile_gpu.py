"""Capture actual GPU availability; report attachment errors explicitly."""
import argparse,json,subprocess,time
from pathlib import Path

def main():
    p=argparse.ArgumentParser();p.add_argument('--output',type=Path,default=Path('results/gpu_profile.json'));a=p.parse_args()
    r=subprocess.run(['nvidia-smi','--query-gpu=index,name,memory.total,memory.used,utilization.gpu','--format=csv,noheader,nounits'],capture_output=True,text=True)
    report={'time_unix':time.time(),'returncode':r.returncode,'gpu_attached':r.returncode==0 and bool(r.stdout.strip()),'devices_csv':r.stdout,'stderr':r.stderr}
    a.output.parent.mkdir(parents=True,exist_ok=True);a.output.write_text(json.dumps(report,indent=2));print(json.dumps(report,indent=2))
    if not report['gpu_attached']:raise SystemExit('No attached GPU verified')
if __name__=='__main__':main()
