"""Resumable custom-scene experiment; the scope is permanently stored in outputs."""
from __future__ import annotations
import json,sys,time,gzip,hashlib
from pathlib import Path
import numpy as np
from .experiments import vendor_paths,V4Adapter,v4_policy,run_episode,save_episode
from .calibration import BlockCalibrator

def run(root:Path,config:Path|None=None):
    cfg=json.loads((config or root/'configs/diagnostic.json').read_text())
    vendor_paths(root)
    import torch
    from safevla.policy import EnsemblePolicy,train_ensemble,CHUNK
    from safevla.risk import RiskModel,train_risk,fit_temperature,conformal_threshold
    torch.set_num_threads(4)
    out=root/'results/diagnostic';out.mkdir(parents=True,exist_ok=True)
    ck=root/'checkpoints/diagnostic';ck.mkdir(parents=True,exist_ok=True)
    if (out/'config.json').exists() and json.loads((out/'config.json').read_text())!=cfg:
        raise ValueError('configuration changed; use a new run directory')
    (out/'config.json').write_text(json.dumps(cfg,indent=2))
    snapshots=out/'invocations';snapshots.mkdir(exist_ok=True)
    source_hashes={str(p.relative_to(root)).replace('\\','/'):hashlib.sha256(p.read_bytes()).hexdigest()
                   for p in sorted((root/'src/shiftguard').glob('*.py'))}
    invocation={'time_unix':time.time(),'source_hashes':source_hashes,
                'cached_episodes_before_resume':len(list(out.glob('*/*.json.gz'))),
                'scope':'exploratory diagnostic; earlier cached data may predate documented integration repairs'}
    (snapshots/f'invocation_{time.time_ns()}.json').write_text(json.dumps(invocation,indent=2))
    sets=[set(cfg[k]) for k in ['train_seeds','validation_seeds','calibration_seeds','test_seeds']]
    if any(a&b for i,a in enumerate(sets) for b in sets[i+1:]):raise ValueError('split overlap')
    def log(s):
        line=time.strftime('%H:%M:%S')+' '+s;print(line,flush=True)
        with (out/'progress.log').open('a') as f:f.write(line+'\n')
    if not (ck/'policy.pt').exists():
        fs=[];ys=[];gs=[]
        for i,p in enumerate(sorted((root/'vendor/safevla/data/v4/demos').glob('demo_*.npz'))):
            with np.load(p) as d:
                if not bool(d['success']):continue
                a=d['labels'];n=len(a);idx=np.minimum(np.arange(n)[:,None]+np.arange(CHUNK)[None],n-1)
                fs.append(d['features']);ys.append(a[idx]);gs.append(np.full(n,i))
        if not fs:raise RuntimeError('missing demonstrations; no synthetic fallback')
        log(f'training BC on {len(fs)} archived successful demonstration episodes')
        train_ensemble(np.concatenate(fs),np.concatenate(ys),np.concatenate(gs),ck/'policy.pt',members=cfg['policy_members'],updates=cfg['policy_updates'],seed=cfg['seed'],log=log)
    policy=EnsemblePolicy.load(ck/'policy.pt');adapter=V4Adapter()
    def base(a):return v4_policy(a,policy)
    def collect(split,methods,risk=None,calibrators=None):
        items=[]
        for seed in cfg[split+'_seeds']:
            for condition in cfg['conditions']:
                # Fixed paired initializations and predeclared method order.
                for method in methods:
                    eid=f'{adapter.name}:{adapter.task}:{condition}:{seed}:{method}'
                    stem=hashlib.sha256(eid.encode()).hexdigest()[:20];path=out/split/(stem+'.json.gz')
                    if path.exists():
                        with gzip.open(path,'rt') as f:ep=json.load(f)
                        with np.load(path.with_suffix('').with_suffix('.npz')) as d:x=d['x']
                        # ACI state must replay completed feedback in identical order after resume.
                        cal=(calibrators or {}).get(method)
                        if cal is not None and cal.adaptive:
                            q={int(g):float(v) for g,v in ep['predicted_quantiles'].items()}
                            cal.observe_completed_episode(ep,q)
                    else:
                        ep,x=run_episode(adapter,base,method,seed,condition,risk,(calibrators or {}).get(method),split)
                        save_episode(out/split,ep,x)
                        log(f'{split} {method} {condition} seed={seed} success={ep["success"]} unsafe={ep["unsafe_episode"]} steps={ep["steps"]} seconds={ep["wall_seconds"]:.1f}')
                    items.append((ep,x))
        return items
    train=collect('train',cfg['calibration_behavior'])
    val=collect('validation',cfg['calibration_behavior'])
    if not (ck/'risk.pt').exists():
        xx=np.concatenate([x for _,x in train]); yy=np.concatenate([ep['y'] for ep,_ in train]); gg=np.concatenate([np.full(len(x),i) for i,(_,x) in enumerate(train)])
        if len(np.unique(yy))<2:raise RuntimeError('training labels lack both classes; stop rather than fabricate risk learning')
        # Correct multiplicity bootstrap in the NEW risk model, keeping vendor intact.
        from .risk import train_risk_ensemble
        risk=train_risk_ensemble(xx,yy,gg,members=cfg['risk_members'],epochs=cfg['risk_epochs'],seed=cfg['seed'],log=log)
        fit_temperature(risk,np.concatenate([x for _,x in val]),np.concatenate([ep['y'] for ep,_ in val]))
        risk.save(ck/'risk.pt',feature_names=[f'f{i}' for i in range(xx.shape[1])])
    risk=RiskModel.load(ck/'risk.pt')
    cal_data=collect('calibration',cfg['calibration_behavior'],risk)
    # Scores collected during fitting have real p predictions from the frozen model.
    episodes=[ep for ep,_ in cal_data]
    allp=np.concatenate([risk.predict(x)[2] for _,x in cal_data]);ally=np.concatenate([ep['y'] for ep,_ in cal_data])
    risk.threshold=conformal_threshold(allp,ally,cfg['alpha']) # original baseline faithfully retained
    calibrators={m:BlockCalibrator(alpha=cfg['alpha'],conditional=(m=='shiftguard'),adaptive=(m in ('aci','shiftguard')),
                     gamma=cfg['aci_gamma'],min_blocks=cfg['min_blocks']).fit(episodes) for m in ['static','aci','shiftguard']}
    (out/'calibration_banks.json').write_text(json.dumps({m:{'scores':c.scores,'alpha':c.alpha,'conditional':c.conditional} for m,c in calibrators.items()},indent=2))
    collect('test',cfg['methods'],risk,calibrators)
    (out/'adaptive_updates.json').write_text(json.dumps({m:c.updates for m,c in calibrators.items()},indent=2))
    metadata={'scope':cfg['scope'],'completed':True,'policy_sha256':hashlib.sha256((ck/'policy.pt').read_bytes()).hexdigest(),
              'risk_sha256':hashlib.sha256((ck/'risk.pt').read_bytes()).hexdigest(),'config_sha256':hashlib.sha256((out/'config.json').read_bytes()).hexdigest(),
              'python':sys.version,'torch':torch.__version__,'legacy_threshold':risk.threshold,
              'source_hashes':source_hashes,
              'warning':'pilot; 3 test-seed clusters; calibration behavior differs from deployed gate; no conformal closed-loop guarantee'}
    (out/'completion.json').write_text(json.dumps(metadata,indent=2))
    log('diagnostic complete')

