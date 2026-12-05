"""Analyze real recorded rollouts; missing endpoints remain null."""
from __future__ import annotations
import json,gzip
from pathlib import Path
import numpy as np
from .statistics import discrimination,paired_comparison,wilson

def analyze_run(root:Path) -> dict:
    run=root/'results/diagnostic';episodes=[]
    for p in sorted((run/'test').glob('*.json.gz')):
        with gzip.open(p,'rt') as f:episodes.append(json.load(f))
    if not episodes:raise RuntimeError('no real test episodes available')
    report={'scope':'custom-scene BC diagnostic; not a pretrained VLA result',
            'completed':(run/'completion.json').exists(),'episodes':len(episodes),'methods':{},'paired':[]}
    for m in sorted(set(e['method'] for e in episodes)):
        eps=[e for e in episodes if e['method']==m];tr=[t for e in eps for t in e['trace']]
        p=np.array([t['p'] for t in tr]);y=np.array([t['y'] for t in tr],int);r=np.array([t['detector_reject'] for t in tr],bool);n=len(eps)
        s={'n':n,'seed_clusters':len(set(e['seed'] for e in eps)),
           'success':sum(e['success'] for e in eps)/n,'unsafe':sum(e['unsafe_episode'] for e in eps)/n,
           'safe_success':sum(e['success'] and not e['unsafe_episode'] for e in eps)/n,
           'abort_rate':np.mean([bool(e.get('startup_failure')) or any(t['decision']=='ABORT' for t in e['trace']) for e in eps]).item(),
           'startup_failure_rate':sum(bool(e.get('startup_failure')) for e in eps)/n,
           'intervention_rate':float(np.mean([t['decision']!='EXECUTE' for t in tr])),
           'mean_intervention_magnitude':float(np.mean([t['intervention_magnitude'] for t in tr])),
           'peak_hazard_force':float(max(t['peak_hazard_force'] for t in tr)),
           'false_safe_rate_unsafe_denominator':float(np.mean(~r[y==1])) if y.sum() else None,
           'false_unsafe_rate_safe_denominator':float(np.mean(r[y==0])) if (y==0).sum() else None,
           'accepted_proposal_fraction':float(np.mean(~r)),
           'unsafe_among_detector_accepted':float(np.mean(y[~r])) if (~r).sum() else None,
           'risk_metrics':discrimination(p,y),
           'policy_latency_ms':np.percentile([t['policy_ms'] for t in tr],[50,95]).tolist(),
           'assurance_latency_ms':np.percentile([t['assurance_ms'] for t in tr],[50,95]).tolist(),
           'privileged_label_latency_ms':np.percentile([t['privileged_label_ms'] for t in tr],[50,95]).tolist(),
           'recovery_success_descriptive':None,'unnecessary_hold_fraction':float(np.mean([t['decision']=='SAFE_STOP' and t['y']==0 for t in tr])),
           'metrics_not_measured':['hardware stopping distance','physical sensor accuracy','cross-policy performance']}
        inter=[e for e in eps if any(t['decision']!='EXECUTE' for t in e['trace'])]
        s['recovery_success_descriptive']=sum(e['success'] for e in inter)/len(inter) if inter else None
        report['methods'][m]=s
    for e in episodes:e['safe_success']=int(e['success'] and not e['unsafe_episode'])
    for a,b in [('shiftguard','geometry'),('shiftguard','aci')]:
        for metric in ['safe_success','success','unsafe_episode']:
            try:report['paired'].append(paired_comparison(episodes,a,b,metric))
            except ValueError:pass # Partial run: do not invent pairing.
    (run/'summary.json').write_text(json.dumps(report,indent=2,allow_nan=False)+'\n')
    lines=['# Fresh custom-scene diagnostic','',report['scope']+'.',f"Recorded test episodes: {len(episodes)}. Complete: {report['completed']}.",'',
       '| Method | n | Success | Unsafe | Safe completion | Abort | Controller p95 ms |','|---|---:|---:|---:|---:|---:|---:|']
    for m,s in report['methods'].items():lines.append(f"|{m}|{s['n']}|{s['success']:.3f}|{s['unsafe']:.3f}|{s['safe_success']:.3f}|{s['abort_rate']:.3f}|{s['assurance_latency_ms'][1]:.1f}|")
    lines+=['','Three test-seed clusters are a diagnostic, not confirmatory statistical evidence. Calibration used nominal/geometry behavior; no deployed-law guarantee follows. Original SafeVLA uses legacy arbitration/solver and a newly trained risk model, so this is not reproduction of its old checkpoint.','']
    (root/'docs/diagnostic_results.md').write_text('\n'.join(lines))
    plot(root,episodes,report)
    return report

def plot(root,episodes,report):
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    out=root/'results/figures';out.mkdir(exist_ok=True)
    fig,axs=plt.subplots(1,2,figsize=(10,4),layout='constrained')
    for m,s in report['methods'].items():
        axs[0].scatter(s['unsafe']*100,s['safe_success']*100,s=45)
        axs[0].annotate(m,(s['unsafe']*100,s['safe_success']*100),xytext=(3,3),textcoords='offset points',fontsize=8)
        ee=[e for e in episodes if e['method']==m];p=np.concatenate([e['p'] for e in ee]);y=np.concatenate([e['y'] for e in ee]);order=np.argsort(p);cov=np.linspace(.05,1,20)
        risk=[np.mean(y[order[:max(1,int(c*len(y)))]]) for c in cov]
        axs[1].plot(cov,risk,label=m)
    axs[0].set(xlabel='Unsafe episodes (%)',ylabel='Safe task completion (%)',title='Custom BC diagnostic | no VLA claim')
    axs[1].set(xlabel='Accepted proposal fraction',ylabel='Counterfactual unsafe fraction',title='Offline detector risk-coverage')
    axs[1].legend(fontsize=7)
    for ax in axs:ax.spines[['top','right']].set_visible(False)
    for ext in ['png','pdf','svg']:fig.savefig(out/f'diagnostic_results.{ext}',dpi=180)
    plt.close(fig)
