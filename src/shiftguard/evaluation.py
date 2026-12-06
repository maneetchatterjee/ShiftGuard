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
            'completed':(run/'completion.json').exists(),'episodes':len(episodes),'methods':{},'paired':[],
            'metric_note':'Detector metrics for nominal/geometry are shadow scores; their controllers do not execute the risk gate. Transition metrics are descriptive and dependent.',
            'conditions':[]}
    all_steps=[t for e in episodes for t in e['trace']]
    report['timing_quality']={'step_count':len(all_steps),
        'steps_with_loop_over_10_seconds':sum(t['loop_ms']>10000 for t in all_steps),
        'maximum_loop_ms':max((t['loop_ms'] for t in all_steps),default=None),
        'note':'Raw timings retained. Execution spanned a long host stall and an OpenGL warning. These are observed software timings, not a controlled latency or hardware real-time benchmark. No outliers were removed.'}
    for m in sorted(set(e['method'] for e in episodes)):
        eps=[e for e in episodes if e['method']==m];tr=[t for e in eps for t in e['trace']]
        p=np.array([t['p'] for t in tr]);y=np.array([t['y'] for t in tr],int);r=np.array([t['detector_reject'] for t in tr],bool);n=len(eps)
        tp=int(np.sum(r & (y==1)));fn=int(np.sum(~r & (y==1)))
        fp=int(np.sum(r & (y==0)));tn=int(np.sum(~r & (y==0)))
        s={'n':n,'seed_clusters':len(set(e['seed'] for e in eps)),
           'success':sum(e['success'] for e in eps)/n,'unsafe':sum(e['unsafe_episode'] for e in eps)/n,
           'safe_success':sum(e['success'] and not e['unsafe_episode'] for e in eps)/n,
           'abort_rate':np.mean([bool(e.get('startup_failure')) or any(t['decision']=='ABORT' for t in e['trace']) for e in eps]).item(),
           'startup_failure_rate':sum(bool(e.get('startup_failure')) for e in eps)/n,
           'intervention_rate':float(np.mean([t['decision']!='EXECUTE' for t in tr])) if tr else None,
           'mean_intervention_magnitude':float(np.mean([t['intervention_magnitude'] for t in tr])) if tr else None,
           'peak_hazard_force':float(max(t['peak_hazard_force'] for t in tr)) if tr else None,
           'false_safe_rate_unsafe_denominator':float(np.mean(~r[y==1])) if y.sum() else None,
           'false_unsafe_rate_safe_denominator':float(np.mean(r[y==0])) if (y==0).sum() else None,
           'accepted_proposal_fraction':float(np.mean(~r)) if tr else None,
           'unsafe_among_detector_accepted':float(np.mean(y[~r])) if (~r).sum() else None,
           'risk_metrics':discrimination(p,y),
           'detector_confusion':{'tn':tn,'fp':fp,'fn':fn,'tp':tp,
                 'unsafe_denominator':tp+fn,'safe_denominator':tn+fp,
                 'balanced_accuracy':.5*(tp/(tp+fn)+tn/(tn+fp)) if tp+fn and tn+fp else None,
                 'f1_unsafe':2*tp/(2*tp+fp+fn) if tp+fn else None},
           'policy_latency_ms':np.percentile([t['policy_ms'] for t in tr],[50,95]).tolist() if tr else None,
           'assurance_latency_ms':np.percentile([t['assurance_ms'] for t in tr],[50,95]).tolist() if tr else None,
           'maximum_assurance_latency_ms':max((t['assurance_ms'] for t in tr),default=None),
           'privileged_label_latency_ms':np.percentile([t['privileged_label_ms'] for t in tr],[50,95]).tolist() if tr else None,
           'recovery_success_descriptive':None,'unnecessary_hold_fraction':float(np.mean([t['decision']=='SAFE_STOP' and t['y']==0 for t in tr])) if tr else None,
           'metrics_not_measured':['hardware stopping distance','physical sensor accuracy','cross-policy performance']}
        inter=[e for e in eps if any(t['decision']!='EXECUTE' for t in e['trace'])]
        s['recovery_success_descriptive']=sum(e['success'] for e in inter)/len(inter) if inter else None
        eligible=[e for e in eps if any(e['y'])]
        misses=sum(any(t['y'] and not t['detector_reject'] for t in e['trace']) for e in eligible)
        s['unsafe_episode_detector_misses']={'misses':misses,'eligible_episodes':len(eligible),
                'fraction':misses/len(eligible) if eligible else None}
        groups={}
        for g in (0,1):
            gg=[e for e in eps if any(t['y'] and t['history_stratum']==g for t in e['trace'])]
            mm=sum(any(t['y'] and t['history_stratum']==g and not t['detector_reject'] for t in e['trace']) for e in gg)
            groups[str(g)]={'eligible_episodes':len(gg),'misses':mm,'fraction':mm/len(gg) if gg else None}
        s['history_group_detector_misses']=groups
        report['methods'][m]=s
        for condition in sorted(set(e['condition'] for e in eps)):
            cc=[e for e in eps if e['condition']==condition]
            tt=[t for e in cc for t in e['trace']]
            report['conditions'].append({'method':m,'condition':condition,'n':len(cc),
                'successes':sum(e['success'] for e in cc),'unsafe_episodes':sum(e['unsafe_episode'] for e in cc),
                'safe_successes':sum(e['success'] and not e['unsafe_episode'] for e in cc),
                'risk_metrics':discrimination([t['p'] for t in tt],[t['y'] for t in tt])})
    for e in episodes:e['safe_success']=int(e['success'] and not e['unsafe_episode'])
    # Frozen-model descriptions of the nominal/geometric calibration behavior.
    # These transitions are dependent; do not attach an iid transition interval.
    report['calibration_behavior']=[]
    calibration=[]
    for path in sorted((run/'calibration').glob('*.json.gz')):
        with gzip.open(path,'rt') as f:calibration.append(json.load(f))
    for method in sorted(set(e['method'] for e in calibration)):
        for condition in sorted(set(e['condition'] for e in calibration)):
            ee=[e for e in calibration if e['method']==method and e['condition']==condition]
            tt=[t for e in ee for t in e['trace']]
            report['calibration_behavior'].append({'method':method,'condition':condition,
                'episodes':len(ee),'seed_clusters':len(set(e['seed'] for e in ee)),
                'risk_metrics':discrimination([t['p'] for t in tt],[t['y'] for t in tt])})
    for a,b in [('shiftguard','geometry'),('shiftguard','aci')]:
        for metric in ['safe_success','success','unsafe_episode']:
            try:
                paired=paired_comparison(episodes,a,b,metric)
                paired.pop('mcnemar_p_descriptive',None)
                paired['descriptive_bootstrap_percentiles_2_5_97_5']=paired.pop('cluster_bootstrap_ci95')
                paired['inference_note']='Only three seed clusters: bootstrap percentiles are descriptive, without a calibrated confidence-coverage claim. No p-value is reported.'
                report['paired'].append(paired)
            except ValueError:pass # Partial run: do not invent pairing.
    (run/'summary.json').write_text(json.dumps(report,indent=2,allow_nan=False)+'\n')
    lines=['# Fresh custom-scene diagnostic','',report['scope']+'.',f"Recorded test episodes: {len(episodes)}. Complete: {report['completed']}.",'',
       '| Method | n | Success | Unsafe | Safe completion | Abort | Controller p95 ms |','|---|---:|---:|---:|---:|---:|---:|']
    for m,s in report['methods'].items():
        latency=f"{s['assurance_latency_ms'][1]:.1f}" if s['assurance_latency_ms'] else 'unobserved'
        lines.append(f"|{m}|{s['n']}|{s['success']:.3f}|{s['unsafe']:.3f}|{s['safe_success']:.3f}|{s['abort_rate']:.3f}|{latency}|")
    lines+=['','Three test-seed clusters are a diagnostic, not confirmatory statistical evidence. Calibration used nominal/geometry behavior; no deployed-law guarantee follows. Original SafeVLA uses legacy arbitration/solver and a newly trained risk model, so this is not reproduction of its old checkpoint.',
        '',report['timing_quality']['note'],'']
    (root/'docs/diagnostic_results.md').write_text('\n'.join(lines))
    plot(root,episodes,report)
    return report

def plot(root,episodes,report):
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    out=root/'results/figures';out.mkdir(exist_ok=True)
    fig,axs=plt.subplots(1,2,figsize=(11,4.6),layout='constrained')
    methods=[m for m in ('nominal','geometry','fixed_risk','static','aci','safevla','shiftguard') if m in report['methods']]
    safe=np.array([report['methods'][m]['safe_success'] for m in methods])*100
    unsafe=np.array([report['methods'][m]['unsafe'] for m in methods])*100
    other=100-safe-unsafe
    axs[0].barh(methods,safe,color='#267a65',label='Safe completion')
    axs[0].barh(methods,unsafe,left=safe,color='#c46454',label='Unsafe episode')
    axs[0].barh(methods,other,left=safe+unsafe,color='#d5dcd8',label='Safe but incomplete')
    axs[0].invert_yaxis();axs[0].legend(fontsize=7,loc='lower center',bbox_to_anchor=(.5,-.27),ncol=2)
    for m in methods:
        ee=[e for e in episodes if e['method']==m];p=np.concatenate([e['p'] for e in ee]);y=np.concatenate([e['y'] for e in ee])
        if len(y):
            # A deployable threshold accepts all ties together.
            thresholds=np.unique(np.quantile(p,np.linspace(0,1,30)))
            accepted=[p<=threshold for threshold in thresholds]
            coverage=[mask.mean() for mask in accepted]
            risk=[y[mask].mean() for mask in accepted]
            axs[1].plot(coverage,risk,label=m)
    axs[0].set(xlabel='Recorded episodes (%)',xlim=(0,100),title='Custom BC diagnostic | no VLA claim')
    axs[1].set(xlabel='Accepted proposal fraction',ylabel='Counterfactual unsafe fraction',title='Offline risk-coverage | own proposal distributions')
    if axs[1].lines:axs[1].legend(fontsize=7)
    for ax in axs:ax.spines[['top','right']].set_visible(False)
    for ext in ['png','pdf','svg']:fig.savefig(out/f'diagnostic_results.{ext}',dpi=180)
    plt.close(fig)
