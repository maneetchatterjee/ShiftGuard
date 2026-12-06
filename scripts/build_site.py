from pathlib import Path
import shutil,json,re
ROOT=Path(__file__).resolve().parents[1]
site=ROOT/'site/dist';site.mkdir(parents=True,exist_ok=True)
public=ROOT/'website';public.mkdir(exist_ok=True)
index=public/'index.html'
html=index.read_text(encoding='utf-8')
native='<section class="section" id="fresh"><div class="section-number">FRESH RUNS</div><div><h2>Inspect the new evidence.</h2><h3>Native OpenVLA setup check</h3><p>Two preselected LIBERO-Spatial development cases completed in 76 and 86 policy steps. These verify the cached pretrained-policy setup. Native task success is not a collision-safety endpoint or a ShiftGuard improvement.</p><div class="pilot-videos"><figure><video controls preload="metadata" poster="task0_init48_last.png"><source src="task0_init48.mp4" type="video/mp4"></video><figcaption>SIMULATION · task 0, initialization 48 · 76 steps</figcaption></figure><figure><video controls preload="metadata" poster="task5_init48_last.png"><source src="task5_init48.mp4" type="video/mp4"></video><figcaption>SIMULATION · task 5, initialization 48 · 86 steps</figcaption></figure></div>'
summary=ROOT/'results/diagnostic/summary.json'
if summary.exists() and (ROOT/'results/diagnostic/completion.json').exists():
    data=json.loads(summary.read_text())
    native+='<h3>Custom BC diagnostic</h3><p>This uses a newly trained small policy in the custom simulator. It is separate from OpenVLA. Three test-seed clusters support exploratory descriptions, not a general safety claim.</p><div class="table-scroll"><table><caption>Held-out custom-scene executions</caption><thead><tr><th>Method</th><th>Success</th><th>Unsafe</th><th>Safe completion</th></tr></thead><tbody>'
    for method,s in data['methods'].items():
        n=s['n'];counts=[round(s[k]*n) for k in ('success','unsafe','safe_success')]
        native+=f'<tr><th scope="row">{method}</th>'+''.join(f'<td>{v} / {n}</td>' for v in counts)+'</tr>'
    native+='</tbody></table></div><p>The current history gate completed no tasks and aborted all twelve cases, compared with seven safe completions for geometry. Its two history groups had only eight and two eligible unsafe calibration episodes, below the predefined minimum of ten. Rejecting every command is not useful assurance.</p><p class="note">Calibration used nominal/geometric behavior, with repeated seeds. No deployed-law conformal guarantee is asserted. Three seed clusters do not support a strong general claim.</p>'
    html=html.replace('Candidate method under evaluation.','Pilot complete: the current candidate fails the task-completion gate.')
else:native+='<p class="note">The seven-method custom diagnostic is running. Its outcomes will be shown only after the full run completes.</p>'
if (ROOT/'outputs/ShiftGuard_Diagnostic.manifest.json').exists():
    native+='<figure><video class="diagnostic-video" controls preload="metadata"><source src="ShiftGuard_Diagnostic.mp4" type="video/mp4"></video><figcaption>SIMULATION · fixed seed and conditions chosen before held-out results · logged pose replay with failures retained</figcaption></figure>'
native+='</div></section>'
block='<!-- FRESH_EVIDENCE_START -->'+native+'<!-- FRESH_EVIDENCE_END -->'
if '<!-- FRESH_EVIDENCE_START -->' in html:html=re.sub(r'<!-- FRESH_EVIDENCE_START -->.*?<!-- FRESH_EVIDENCE_END -->',lambda _:block,html,flags=re.S)
else:html=html.replace('<section class="section" id="method">',block+'\n<section class="section" id="method">')
html=html.replace('<div class="resource-list">','<div class="resource-list"><a href="manuscript.pdf">Research manuscript draft <span>PDF</span></a><a href="supplement.pdf">Technical supplement <span>PDF</span></a><a href="ShiftGuard_Research_Interview.pptx">Ten-slide research presentation <span>PPTX</span></a><a href="https://github.com/maneetchatterjee/ShiftGuard" target="_blank" rel="noreferrer">ShiftGuard code and raw results <span>GitHub</span></a><a href="close_prior_review.md">Closest-prior assessment <span>MD</span></a>',1) if 'href="manuscript.pdf"' not in html else html
if 'href="research_decision.md"' not in html:
    html=html.replace('<div class="resource-list">','<div class="resource-list"><a href="research_decision.md">Research decision after the pilot <span>MD</span></a><a href="diagnostic_results.md">Complete diagnostic results <span>MD</span></a><a href="remote_reproduction_status.md">External reproduction status <span>MD</span></a>',1)
index.write_text(html,encoding='utf-8')
for name in ['index.html','style.css']:
    shutil.copy2(public/name,site/name)
for name in ['audit.md','formulation.md','experimental_protocol.md','literature_matrix.csv','literature_review.md','limitations.md','close_prior_review.md','diagnostic_results.md','research_decision.md','failure_analysis.md','remote_reproduction_status.md']:
    shutil.copy2(ROOT/'docs'/name,site/name)
    shutil.copy2(ROOT/'docs'/name,public/name)
shutil.copy2(ROOT/'results/figures/archived_tradeoff.svg',site/'archived_tradeoff.svg')
shutil.copy2(ROOT/'results/figures/archived_tradeoff.svg',public/'archived_tradeoff.svg')
for folder,names in [('outputs',['manuscript.pdf','supplement.pdf','ShiftGuard_Research_Interview.pptx']),
    ('results/libero_reproduction',['task0_init48.mp4','task5_init48.mp4','task0_init48_last.png','task5_init48_last.png'])]:
    for name in names:
        for target in (site,public):shutil.copy2(ROOT/folder/name,target/name)
if (ROOT/'outputs/ShiftGuard_Diagnostic.manifest.json').exists():
    for target in (site,public):shutil.copy2(ROOT/'outputs/ShiftGuard_Diagnostic.mp4',target/'ShiftGuard_Diagnostic.mp4')
print(site)
