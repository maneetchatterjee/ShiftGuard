"""Local, standalone evidence viewer and exportable figures; no hosting metadata."""
from __future__ import annotations
import html
import json
from datetime import datetime, timezone
from pathlib import Path
from .common import ROOT, load_config, write_json


def build_report(config_path=None):
    cfg,_ = load_config(config_path)
    base = ROOT/cfg['result_dir']
    progress = {}
    for split,spec in cfg['splits'].items():
        complete = sum((base/split/f'{seed}_{condition}.json.gz').exists()
                       and (base/split/f'{seed}_{condition}.npz').exists()
                       for seed in range(spec['start'],spec['start']+spec['count']) for condition in cfg['conditions'])
        progress[split] = dict(completed_groups=complete,expected_groups=spec['count']*len(cfg['conditions']))
    evaluation_path = base/'test_evaluation.json'
    evaluation = json.loads(evaluation_path.read_text()) if evaluation_path.exists() else None
    validation_path = base/'validation_evaluation.json'
    validation = json.loads(validation_path.read_text()) if validation_path.exists() else None
    frozen_path = base/'frozen_model.json'
    live = []
    for path in sorted((base/'live').glob('*.json')):
        record = json.loads(path.read_text())
        record.pop('trace',None)
        record['report_link'] = 'live/'+path.name
        if record.get('video') and (ROOT/record['video']).exists():
            video = ROOT/record['video']
            record['video_link'] = 'live/'+video.name
        live.append(record)
    links = [('Viewer data','report_data.json'),('Collection hashes','collection_manifest.json'),
             ('Training and calibration','training.json'),('Frozen method','frozen_model.json'),
             ('All test cases','test_evaluation.json'),('Protocol and commands','../../docs/recovery_study.md'),
             ('Collection log','../../outputs/recovery_collection.log'),
             ('Pipeline log','../../outputs/recovery_pipeline.log')]
    artifacts = [dict(label=label,href=href,available=(base/href).exists()) for label,href in links]
    pipeline_path = base/'pipeline_status.json'
    pipeline = json.loads(pipeline_path.read_text()) if pipeline_path.exists() else None
    data = dict(generated_at=datetime.now(timezone.utc).isoformat(),artifacts=artifacts,pipeline=pipeline,
                progress=progress,evaluation=evaluation['summary'] if evaluation else None,
                validation=validation['summary'] if validation else None,
                frozen=frozen_path.exists(),live=live)
    write_json(base/'report_data.json',data)
    embedded = json.dumps(data).replace('<','\\u003c')
    template = '''<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>ShiftGuard recovery evidence</title><style>
:root{color-scheme:dark}body{margin:0;background:#10171e;color:#edf4f6;font:16px/1.6 system-ui,sans-serif}main{max-width:1100px;margin:auto;padding:32px 24px}h1{font-size:2.3rem;line-height:1.15}h2{margin-top:40px}p{max-width:900px;color:#b9c9d1}a{color:#86e0cf}.tag{display:inline-block;padding:4px 12px;border:1px solid #617681;border-radius:30px;margin:3px}.panel{background:#19252f;padding:22px;border-radius:12px;margin:18px 0}.warn{border-left:4px solid #f5bf66}table{border-collapse:collapse;width:100%;font-size:14px}td,th{padding:10px;text-align:left;border-bottom:1px solid #394b58}.scroll{overflow-x:auto}select{padding:9px;background:#243644;color:white;margin:5px;border-radius:5px}video{width:100%;max-height:540px;background:#000}.bar{height:17px;background:#50bea6;display:inline-block;vertical-align:middle}.unsafe{background:#f08c85}.muted{color:#a6bac5;font-size:14px}code{color:#9bddd1}button{padding:10px;background:#2e534f;color:white;border:0;border-radius:5px;cursor:pointer}</style>
<main><span class="tag">Custom BC policy</span><span class="tag">MuJoCo simulation</span><span class="tag">Measured task outcomes</span>
<h1>Recover, then return control.</h1><p>ShiftGuard compares short geometric corrections with returning to a frozen robot policy. A learned selector predicts safe completion, hazards and remaining time. A compact model predicts how observations change while geometry controls the robot during a delayed decision.</p>
<div class="panel warn"><b id="status"></b><p id="statusDetail"></p><p>The original reject-or-stop gate failed its diagnostic test. This recovery study is a separate implementation. No physical robot, foundation-policy improvement, novel algorithm or safety certificate is established here.</p></div>
<h2>Run progress</h2><div id="progress" class="scroll"></div>
<h2>Held-out branch evaluation</h2><p>Each case has one recovery decision. All methods use branches from the same restored state and remaining task budget. The offline oracle sees outcomes and is an upper bound. Reused prefixes, anchors and delays are correlated; uncertainty is clustered by layout seed.</p>
<div id="results" class="panel"><p>Final test results are pending. Development results are not substituted for a held-out result.</p></div>
<h2>Fresh execution videos</h2><p>These videos, when available below, are rendered as new physics steps execute. Their individual outcomes are shown, including failures. They are separate from counterfactual branch evaluation.</p><div id="videos"></div>
<h2>What counts as completing the task?</h2><p>The correct object must be held in finger contact and lifted at least 5 cm for three consecutive steps, then released within 3.5 cm of its assigned pad, at table height, below 3 cm/s, without finger contact for ten consecutive steps. Safe completion also requires no monitored hazard event anywhere in the prefix or selected continuation.</p>
<p class="muted">Observed RGB-D estimates, proprioception and execution history are model inputs. Ground-truth object motion is used only for evaluation. Geometric fallback can also fail. Four conditions in one simulator do not establish generalization to other robots or tasks.</p>
<h2>Inspect and reproduce</h2><p id="artifacts"></p><p id="generated" class="muted"></p>
<p class="muted">This file is a local evidence viewer. Refreshing the page displays the last generated report. Run <code>python scripts/report_recovery.py</code> to regenerate it from current records.</p></main>
<script>const D=__DATA__;
const esc=s=>String(s).replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
document.getElementById('status').textContent=D.evaluation?'Held-out evaluation completed':D.frozen?'Model frozen; final evaluation pending':'Build and development experiments in progress';
document.getElementById('statusDetail').textContent=D.evaluation?'Read the completion and hazard counts together. Improvement over geometry must be supported by the paired results.':'Do not interpret implemented code or a running experiment as a demonstrated performance improvement.';
if(D.pipeline){document.getElementById('statusDetail').textContent+=' Pipeline: '+D.pipeline.stage+' ('+D.pipeline.state+').';if(D.pipeline.state==='failed'){document.getElementById('status').textContent='Pipeline stopped; inspect the saved error';document.getElementById('statusDetail').textContent+=' '+D.pipeline.error;}}
document.getElementById('artifacts').innerHTML=D.artifacts.map(a=>a.available?`<a href="${esc(a.href)}">${esc(a.label)}</a>`:`<span class="muted">${esc(a.label)} (pending)</span>`).join(' · ');
document.getElementById('generated').textContent='Saved snapshot generated '+D.generated_at;
document.getElementById('progress').innerHTML='<table><tr><th>Split</th><th>Completed layout/condition groups</th></tr>'+Object.entries(D.progress).map(([s,v])=>`<tr><td>${esc(s)}</td><td>${v.completed_groups} / ${v.expected_groups}</td></tr>`).join('')+'</table>';
if(D.evaluation){const E=D.evaluation;const box=document.getElementById('results');box.innerHTML='<label>View <select id="view"><option value="all">All delays and conditions</option>'+Object.keys(E.by_delay).map(d=>`<option value="delay:${d}">Delay ${d} steps (${d*40} ms simulated)</option>`).join('')+Object.keys(E.by_condition).map(c=>`<option value="condition:${c}">${esc(c)}</option>`).join('')+'</select></label><div id="table" class="scroll"></div><div id="paired"></div>';
function render(){const [kind,key]=document.getElementById('view').value.split(':');const M=kind==='delay'?E.by_delay[key]:kind==='condition'?E.by_condition[key]:E.methods;document.getElementById('table').innerHTML='<table><tr><th>Method</th><th>Safe completion</th><th>Task success</th><th>Unsafe</th><th>Mean total steps</th></tr>'+Object.entries(M).map(([m,v])=>`<tr><td>${esc(m)}</td><td><span class="bar" style="width:${100*v.safe_completions/v.cases}px"></span> ${v.safe_completions}/${v.cases}</td><td>${v.task_successes}/${v.cases}</td><td><span class="bar unsafe" style="width:${100*v.unsafe_cases/v.cases}px"></span> ${v.unsafe_cases}/${v.cases}</td><td>${v.mean_total_steps.toFixed(1)}</td></tr>`).join('')+'</table>';}
document.getElementById('view').onchange=render;render();document.getElementById('paired').innerHTML='<p class="muted">Paired safe-completion difference versus geometry, 95% seed-cluster bootstrap interval:</p>'+Object.entries(E.paired_vs_geometry).map(([m,v])=>`<div>${esc(m)}: ${(v.safe_completion_rate_difference*100).toFixed(1)} percentage points [${v.seed_cluster_bootstrap_95.map(x=>(x*100).toFixed(1)).join(', ')}]; ${v.independent_seed_clusters} seed clusters</div>`).join('');}
document.getElementById('videos').innerHTML=D.live.length?D.live.map(v=>`<div class="panel"><b>${esc(v.method)} · ${esc(v.condition)} · seed ${v.seed}</b><p>Task: ${v.outcome.task_success}; unsafe: ${v.outcome.unsafe}; steps: ${v.outcome.steps}. ${v.decision?'Chosen option: '+esc(v.decision.option_index):'Decision not reached.'}</p>${v.video_link?`<video controls preload="metadata" src="${esc(v.video_link)}"></video>`:''}<p><a href="${esc(v.report_link)}">Full measured trace</a></p></div>`).join(''):'<p>Fresh learned-controller runs are pending.</p>';
</script></html>'''
    (base/'report.html').write_text(template.replace('__DATA__',embedded),encoding='utf-8')
    if evaluation:
        _figure(base,evaluation['summary'])
    print(str(base/'report.html'),flush=True)
    return base/'report.html'


def _figure(base,summary):
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    methods = ['resume_policy','geometry_80','geometry_160','geometry_to_end','direct','predictive','branch_oracle']
    metrics = [summary['methods'][m] for m in methods]
    import numpy as np
    x = np.arange(len(methods))
    fig,ax = plt.subplots(figsize=(10,4.7),layout='constrained')
    ax.bar(x-.18,[100*m['safe_completions']/m['cases'] for m in metrics],.36,label='Safe completion',color='#168b76')
    ax.bar(x+.18,[100*m['unsafe_cases']/m['cases'] for m in metrics],.36,label='Unsafe case',color='#c95553')
    ax.set(ylim=(0,105),ylabel='Cases (%)',title='Custom-BC recovery: executed held-out simulator branches')
    ax.set_xticks(x,[m.replace('_','\n') for m in methods],fontsize=9)
    ax.legend(frameon=False)
    fig.savefig(base/'comparison.png',dpi=200)
    fig.savefig(base/'comparison.pdf')
    plt.close(fig)
