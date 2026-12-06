"""Independent rerun of the rollout spanning the long host stall; preserve both."""
from pathlib import Path
import gzip,json
import numpy as np
from shiftguard.experiments import vendor_paths,V4Adapter,v4_policy,run_episode,save_episode
ROOT=Path(__file__).resolve().parents[1]

def main():
    vendor_paths(ROOT)
    import torch
    from safevla.policy import EnsemblePolicy
    from safevla.risk import RiskModel
    torch.set_num_threads(4)
    base=ROOT/'results/diagnostic';old=None
    for p in (base/'test').glob('*.json.gz'):
        with gzip.open(p,'rt') as f:ep=json.load(f)
        if ep['method']=='safevla' and ep['seed']==710000 and ep['condition']=='obstacle':old=ep;break
    if old is None:raise RuntimeError('missing original stalled episode')
    policy=EnsemblePolicy.load(ROOT/'checkpoints/diagnostic/policy.pt')
    risk=RiskModel.load(ROOT/'checkpoints/diagnostic/risk.pt')
    risk.threshold=json.loads((base/'completion.json').read_text())['legacy_threshold']
    adapter=V4Adapter()
    ep,x=run_episode(adapter,lambda a:v4_policy(a,policy),'safevla',710000,'obstacle',risk,split='test')
    out=base/'recheck';save_episode(out,ep,x)
    report={'scope':'independent recheck, not a replacement or additional test-set replicate',
            'original_steps':old['steps'],'new_steps':ep['steps'],
            'original_success':old['success'],'new_success':ep['success'],
            'original_unsafe':old['unsafe_episode'],'new_unsafe':ep['unsafe_episode'],
            'original_wall_seconds':old['wall_seconds'],'new_wall_seconds':ep['wall_seconds']}
    if old['steps']==ep['steps']:
        report['max_joint_pose_difference']=float(np.max(np.abs(np.array([t['q'] for t in old['trace']])-np.array([t['q'] for t in ep['trace']]))))
        report['decisions_identical']=all(a['decision']==b['decision'] for a,b in zip(old['trace'],ep['trace']))
    (out/'comparison.json').write_text(json.dumps(report,indent=2)+'\n')
    print(json.dumps(report,indent=2))

if __name__=='__main__':main()
