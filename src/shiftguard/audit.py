"""Recompute archived episode tables without claiming simulator reproduction."""
from __future__ import annotations
import ast
import csv
import hashlib
import json
from pathlib import Path
import numpy as np
from .statistics import wilson, paired_comparison

def digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()

def read_rows(path: Path) -> list[dict]:
    with path.open(newline='',encoding='utf-8-sig') as f: rows=list(csv.DictReader(f))
    for r in rows:
        for k in ['seed','success','unsafe_episode','steps','interventions','collisions','aborted']:
            r[k]=int(float(r[k]))
    return rows

def correction(row: dict, rules: dict) -> int:
    creep=rules['frozen_robot_creep_seeds'].get(row['condition'],{})
    artefact=(str(row['seed']) in creep and set(row.get('event_types','').split(';'))=={'fragile_disturbed'})
    return int(row['unsafe_episode'] and not artefact)

def run_audit(root: Path) -> dict:
    vendor=root/'vendor/safevla'; out=root/'results/audit'; out.mkdir(parents=True,exist_ok=True)
    rules=json.loads((vendor/'results/v4_v2/vase_creep_correction.json').read_text())
    results={}; all_pairs=[]
    for bench,relative in [('maniskill','maniskill/test'),('v4','v4_v2/test'),('libero_pilot','libero_preview')]:
        folder=vendor/'results'/relative
        rows=read_rows(folder/'episode_results.csv')
        keys=[(r.get('task',''),r['condition'],r['seed'],r['method']) for r in rows]
        if len(set(keys))!=len(keys): raise ValueError('duplicate archived rows')
        for r in rows:
            r['unsafe_raw']=r['unsafe_episode']
            r['unsafe_corrected']=correction(r,rules) if bench=='v4' else r['unsafe_episode']
            r['safe_success_raw']=int(r['success'] and not r['unsafe_raw'])
            r['safe_success_corrected']=int(r['success'] and not r['unsafe_corrected'])
        methods=sorted(set(r['method'] for r in rows)); summary={}
        for m in methods:
            rr=[r for r in rows if r['method']==m]; n=len(rr)
            feasible=[r for r in rr if r.get('category','safe') in ('safe','ambiguous')]
            s={"n":n,"n_feasible":len(feasible)}
            for key in ['success','unsafe_raw','unsafe_corrected','safe_success_raw','safe_success_corrected']:
                sample=feasible if key=='success' else rr
                count=sum(r[key] for r in sample); denom=len(sample)
                s[key]={"count":count,"denominator":denom,"rate":count/denom if denom else None,
                        "wilson_ci95_descriptive":wilson(count,denom)}
            s['trace_files_present']=sum((folder/r['trace']).exists() for r in rr)
            summary[m]=s
        pairs=[]
        for a,b in [('hard','none'),('combined','hard')]:
            if a in methods and b in methods:
                for metric in ['success','unsafe_raw','unsafe_corrected','safe_success_corrected']:
                    pp=paired_comparison(rows,a,b,metric); pp['benchmark']=bench; pairs.append(pp)
        results[bench]={"execution_rows":len(rows),"matched_settings":len(set(k[:3] for k in keys)),
                        "methods":summary,"paired":pairs,"csv_sha256":digest(folder/'episode_results.csv')}
        all_pairs.extend(pairs)
    # Execute only the SPHERES assignment in an otherwise empty module: no simulator dependency.
    tree=ast.parse((vendor/'src/safevla/shield.py').read_text()); node=next(n for n in tree.body if isinstance(n,ast.Assign) and any(isinstance(t,ast.Name) and t.id=='SPHERES' for t in n.targets))
    scope={};exec(compile(ast.Module(body=[node],type_ignores=[]),'sphere_assignment','exec'),scope)
    archived_cal=json.loads((vendor/'results/maniskill/risk_calibration.json').read_text())
    archived_test=json.loads((vendor/'results/maniskill/summary.json').read_text())['calibration_test']
    manifest={str(p.relative_to(vendor)).replace('\\','/'):digest(p) for p in sorted(vendor.rglob('*')) if p.is_file() and '__pycache__' not in p.parts}
    (out/'vendor_hashes.json').write_text(json.dumps(manifest,indent=2)+'\n')
    report={"scope":"independent recomputation of archived episode CSVs; not rerun simulations",
            "source_commit":"5bf916b4eec84d13de8efd278060dd3c4ca1ca86",
            "actual_sphere_count":len(scope['SPHERES']),"readme_sphere_count":13,
            "archived_risk_metrics_not_raw_reproduced":{"calibration":archived_cal['calibration'],"test":archived_test},
            "benchmarks":results}
    (out/'audit.json').write_text(json.dumps(report,indent=2,allow_nan=False)+'\n')
    lines=['# SafeVLA evidence audit','',report['scope']+'.','',
           'The 2,790 archived executions comprise 1,350 v4 and 1,440 ManiSkill rows. They are not 2,790 independent paired initializations. There are 630 matched task/condition/seed settings, and seeds repeat across scenes and tasks. The 20 LIBERO pilot executions are separate.','',
           '| Benchmark | Method | Executions | Feasible task success | Unsafe raw | Unsafe after disclosed correction | Safe completion raw |',
           '|---|---|---:|---:|---:|---:|---:|']
    for b,v in results.items():
        for m,s in v['methods'].items():
            def cell(k):
                d=s[k];return f"{d['count']}/{d['denominator']} ({100*d['rate']:.1f}%)"
            lines.append(f"|{b}|{m}|{s['n']}|{cell('success')}|{cell('unsafe_raw')}|{cell('unsafe_corrected')}|{cell('safe_success_raw')}|")
    lines+=['','## Findings','',
      f"- Geometry source evaluates to {report['actual_sphere_count']} spheres, while documentation claims 13. No independent envelope-containment certificate exists.",
      '- Source `solve_qp` accepts a finite iterate when SLSQP reports failure; it does not recheck residual feasibility. Zero velocity on infeasibility is not necessarily safe against a moving obstacle.',
      '- Temperature and conformal quantile use the same risk_cal split. This breaks the ordinary split-conformal argument unless a different validity proof is supplied.',
      '- Episode-disjoint splitting is useful but does not make pooled within-episode transitions exchangeable. Finite-sample correction uses the transition count.',
      '- Risk ensemble training converts bootstrap draws to a set; duplicate episode weights are lost. Policy-ensemble training does preserve multiplicities.',
      '- When zero unsafe calibration examples exist the legacy threshold defaults to 0.5, which has no FNR guarantee. With too few examples, the valid infinity atom is omitted.',
      '- Test AUROC 0.826 and calibration AUROC 0.999 are stored summaries. Raw risk arrays and trace files are absent locally, so these cannot be independently recomputed here.',
      '- Calibration rollouts include action noise 0.03 and only none/hard policies; test learned/combined policies and held-out OOD conditions differ. This confounds a causal attribution solely to interventions.',
      '- AUROC measures ranking, not coverage or probability calibration. The stored ManiSkill test FNR is 7.2%, below the nominal 10%, despite worse AUROC and ECE. The drop alone is not evidence of false-safe inflation.',
      '- v4 corrected safety rates remove event-only vase creep on known frozen-robot seeds. Both raw and corrected values are reported; the frozen-robot controls were not rerun in this audit.',
      '- Simulator segmentation is an oracle. BC/DAgger results are not pretrained-VLA evidence; the LIBERO pilot has one init-state index per task.',
      '- Wilson intervals and McNemar values assume independence not guaranteed by reused seeds. Seed-cluster paired bootstrap intervals in audit.json are primary descriptive uncertainty; 30 clusters remain small.',
      '', '## Release decision','',
      'Reuse geometry, adapters, scene assets, and logging as an auditable reference. Do not reuse the statistical guarantee language. Do not claim ShiftGuard improves safety until fresh closed-loop comparisons establish it.']
    (root/'docs/audit.md').write_text('\n'.join(lines)+'\n')
    _plot(root,results)
    return report

def _plot(root,results):
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    plt.rcParams.update({'font.size':10,'pdf.fonttype':42,'svg.fonttype':'none'})
    out=root/'results/figures';out.mkdir(exist_ok=True)
    fig,axes=plt.subplots(1,2,figsize=(10,4),layout='constrained')
    colors={'none':'#a94948','learned':'#6384a7','hard':'#bc8c37','combined':'#26836a','combined_v1':'#888888'}
    for ax,bench in zip(axes,['maniskill','v4']):
        for m,s in results[bench]['methods'].items():
            x=s['unsafe_corrected']['rate']*100;y=s['success']['rate']*100
            ax.scatter(x,y,color=colors[m],s=60);ax.annotate(m,(x,y),xytext=(5,4),textcoords='offset points',fontsize=8)
        ax.set(xlabel='Unsafe episodes (%)',ylabel='Feasible task success (%)',title=bench+' | archived simulations',xlim=(-4,100),ylim=(0,105))
        ax.spines[['top','right']].set_visible(False);ax.grid(alpha=.15)
    for ext in ['pdf','svg','png']:fig.savefig(out/f'archived_tradeoff.{ext}',dpi=180)
    plt.close(fig)
