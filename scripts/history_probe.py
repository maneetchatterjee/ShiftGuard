"""Exploratory episode-disjoint test of incremental history information."""
from pathlib import Path
import gzip,json,hashlib,time
import numpy as np
from scipy.optimize import minimize_scalar
from scipy.special import expit
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import LogisticRegression
from shiftguard.statistics import discrimination

ROOT=Path(__file__).resolve().parents[1]

def load(split):
    rows=[]
    for path in sorted((ROOT/'results/diagnostic'/split).glob('*.json.gz')):
        with gzip.open(path,'rt') as f:ep=json.load(f)
        with np.load(path.with_suffix('').with_suffix('.npz')) as d:x=d['x']
        if not len(x):continue
        magnitude=np.array([t['intervention_magnitude'] for t in ep['trace']])
        h=np.column_stack(([t['history_level'] for t in ep['trace']],np.r_[0.,magnitude[:-1]]))
        assert len(h)==len(x)==len(ep['y'])
        rows.append((ep,x,h,np.asarray(ep['y'],int)))
    return rows

def run():
    base=ROOT/'results/diagnostic'
    if not (base/'completion.json').exists():raise RuntimeError('held-out evaluation must finish before probe analysis')
    cfg=json.loads((ROOT/'configs/history_probe.json').read_text())
    train,val,test=(load(s) for s in ('train','validation','test'))
    result={'scope':cfg['scope'],'configuration':cfg,'models':{},'warning':'Only three test-seed clusters. Incremental predictive association does not establish causality or runtime utility.'}
    weights={}
    for history in (False,True):
        def features(row):return np.column_stack((row[1],row[2])) if history else row[1]
        x=np.concatenate([features(r) for r in train]);y=np.concatenate([r[3] for r in train])
        model=make_pipeline(StandardScaler(),LogisticRegression(C=cfg['C'],max_iter=cfg['max_iter'],random_state=cfg['seed']))
        model.fit(x,y)
        z=model.decision_function(np.concatenate([features(r) for r in val]));vy=np.concatenate([r[3] for r in val])
        def nll(logtemp):return float(np.mean(np.logaddexp(0,z/np.exp(logtemp))-vy*z/np.exp(logtemp)))
        opt=minimize_scalar(nll,bounds=(-4,4),method='bounded')
        if not opt.success:raise RuntimeError('temperature fit failed')
        temperature=float(np.exp(opt.x));entry={'temperature':temperature,'fit_episodes':len(train),'validation_episodes':len(val),'methods':{},'per_seed':[]}
        for method in sorted(set(r[0]['method'] for r in test)):
            rr=[r for r in test if r[0]['method']==method]
            p=expit(model.decision_function(np.concatenate([features(r) for r in rr]))/temperature)
            yy=np.concatenate([r[3] for r in rr])
            entry['methods'][method]=discrimination(p,yy)
            for seed in sorted(set(r[0]['seed'] for r in rr)):
                ss=[r for r in rr if r[0]['seed']==seed]
                pp=expit(model.decision_function(np.concatenate([features(r) for r in ss]))/temperature)
                entry['per_seed'].append({'method':method,'seed':seed,**discrimination(pp,np.concatenate([r[3] for r in ss]))})
        # Persist coefficients and normalization, enabling numerical reconstruction.
        scaler,linear=model.steps[0][1],model.steps[1][1]
        name='state_plus_history' if history else 'state_only'
        weights[name]={'mean':scaler.mean_.tolist(),'scale':scaler.scale_.tolist(),'coefficients':linear.coef_.tolist(),'intercept':linear.intercept_.tolist(),'temperature':temperature}
        result['models'][name]=entry
    weight_path=ROOT/'checkpoints/diagnostic/history_probe.json'
    weight_path.write_text(json.dumps(weights,indent=2)+'\n')
    result['weights_sha256']=hashlib.sha256(weight_path.read_bytes()).hexdigest()
    result['source_sha256']=hashlib.sha256(Path(__file__).read_bytes()).hexdigest()
    (base/'history_probe.json').write_text(json.dumps(result,indent=2,allow_nan=False)+'\n')
    print(json.dumps({k:v['methods'] for k,v in result['models'].items()},indent=2))

if __name__=='__main__':run()
