"""Write artifact-tool authoring module into the required external scratch folder."""
from pathlib import Path
import os,json
root=Path(__file__).resolve().parents[1]
tmp=Path(os.environ['TEMP'])/'codex-presentations/shiftguard/tmp'
slides=[
{'title':'ShiftGuard\nRuntime assurance','subtitle':'A research investigation\nManeet Chatterjee\n6 December 2026','left':'Robot learning','right':'Work in progress'},
{'title':'Safety changes the data','a':'The feedback loop\nA policy proposes an action.\nA supervisor corrects it.\nThe next state changes.\nThe detector now sees a different trajectory distribution.','b':'The research question\nDoes past intervention improve risk calibration beyond current state and standard adaptive methods?\n\nA useful answer can be negative.'},
{'title':'The audit changes the claim','a':'Archived evidence\n2,790 method executions.\n630 matched settings.\n11 collision spheres in code; documentation says 13.\n\nCSV recomputation is not a simulator rerun.','b':'A metric distinction\nStored AUROC: 0.999 to 0.826.\nStored test FNR: 7.2%.\nTarget FNR: 10%.\n\nA ranking drop alone does not establish failed coverage.'},
{'title':'Strong prior work comes first','a':'Statistical foundations\nAdaptive conformal inference.\nConformal Risk Control.\nConformal Policy Control.\nConformal Decision Theory.\n\nHistory grouping is not a new statistical principle.','b':'Robot foundations\nConformalDAgger.\nUncertainty-aware latent filters.\nVLSA / AEGIS.\nSAFE and FIPER.\n\nA VLA plus a safety filter is not sufficient novelty.'},
{'title':'Name the event being predicted','a':'Counterfactual risk\nWould the nominal action chunk violate a monitored constraint from this state?\n\nSimulator clones can label rejected commands after the decision.','b':'Realized safety\nDid the corrected trajectory violate a constraint?\n\nThese are different outcomes. A safe correction cannot label the rejected command as safe.'},
{'title':'An episode is the statistical unit','a':'Candidate construction\nUse fixed groups from past interventions.\nTake the worst unsafe-proposal score in each episode.\nCalibrate on untouched blocks.\nSparse groups reject.','b':'Guarantee boundary\nRank coverage needs an independently fixed rollout law.\n\nA calibrated supervisor changes that law. Grouping does not repair this circularity.'},
{'title':'Compare seven methods fairly','a':'Shared foundations\nNominal policy.\nChecked geometric filter.\nFixed-risk gate.\nStatic block calibration.\nGlobal adaptive calibration.','b':'Research comparisons\nOriginal SafeVLA.\nHistory-conditioned candidate.\n\nSame starts, checkpoint and label budget. Report arbitration differences and add matched controls.'},
{'title':'A completed pilot rejects the gate','a':'Safe task completion\nGeometry: 7/12.\nLegacy SafeVLA: 7/12.\nFixed risk: 6/12.\nStatic / ACI / history: 0/12.\n\nCustom BC simulation; three seed clusters.','b':'Why the candidate failed\nEight low-history unsafe episodes.\nTwo high-history unsafe episodes.\nMinimum per group: ten.\n\nSparse banks reject every proposal; all twelve candidate cases aborted.'},
{'title':'History predicts; decisions still fail','a':'Predeclared offline probe\nOn geometric trajectories:\nState-only Brier: 0.0723.\nState plus history: 0.0380.\n\nNominal Brier slightly worsens.\nAssociation is not causality.','b':'Evidence boundaries\nDifferent induced populations.\nDependent transitions.\nThree independent seed clusters.\nPrivileged simulator labels.\nNo hardware validation.'},
{'title':'Rebuild the scientific claim','a':'Next development gate\nAdequate independent calibration.\nA nondegenerate acceptance budget.\nMatched arbitration and state controls.\nNew untouched confirmatory cases.','b':'Completed research artifacts\n30 passing tests.\n84 held-out BC executions.\nTwo clean OpenVLA setup cases.\nSource audit, raw failures and proof limits.\n\nNo new algorithmic guarantee.'}
]
notes='Sources: docs/audit.md; docs/formulation.md; docs/experimental_protocol.md; docs/literature_review.md. Archived SafeVLA source commit 5bf916b4eec84d13de8efd278060dd3c4ca1ca86. Primary papers: https://arxiv.org/abs/2106.00170 ; https://arxiv.org/abs/2208.02814 ; https://arxiv.org/abs/2603.02196 ; https://conformal-decision.github.io/ ; https://cmu-intentlab.github.io/conformalized-interactive-il/ ; https://proceedings.mlr.press/v305/seo25a.html ; https://arxiv.org/abs/2512.11891 ; https://arxiv.org/abs/2506.09937 ; https://arxiv.org/abs/2510.09459 . No new efficacy or publication acceptance is claimed.'
js='''import fs from 'node:fs/promises';
import {FileBlob,PresentationFile} from '@oai/artifact-tool';
const tmp=TMP, output=OUTPUT, copy=COPY;
const deck=await PresentationFile.importPptx(await FileBlob.load(tmp+'/template-starter.pptx'));
const content=CONTENT;
await fs.mkdir(tmp+'/final-preview',{recursive:true});
const ledger=[];
for(let i=0;i<deck.slides.items.length;i++){
 const slide=deck.slides.items[i], shapes=slide.shapes.items, c=content[i];
 const assignments=i===0?[c.title,c.subtitle,c.left,c.right]:[c.a,String(i+1),c.b,c.title];
 if(shapes.length!==4)throw new Error('Unexpected inherited shape count on slide '+(i+1)+': '+shapes.length);
 shapes.forEach((s,j)=>{s.text=assignments[j];});
 slide.speakerNotes.textFrame.setText(NOTES);
 const layout=await slide.export({format:'layout'});await fs.writeFile(tmp+'/final-preview/slide-'+(i+1)+'.json',await layout.text());
 const png=await deck.export({slide,format:'png',scale:1});await fs.writeFile(tmp+'/final-preview/slide-'+(i+1)+'.png',new Uint8Array(await png.arrayBuffer()));
 ledger.push({slide:i+1,shapeIds:shapes.map(s=>s.id),sourceSlide:i===0?1:8});
}
const file=await PresentationFile.exportPptx(deck);await file.save(output);await fs.copyFile(output,copy);
await fs.writeFile(tmp+'/qa/final-deck.json',JSON.stringify(ledger,null,2));
console.log(output);
'''
for a,b in {'TMP':str(tmp).replace('\\','/'),'OUTPUT':str(root/'outputs/ShiftGuard_Research_Interview.pptx').replace('\\','/'),'COPY':str(tmp/'final-deck.pptx').replace('\\','/'),'NOTES':notes}.items():js=js.replace(a,json.dumps(b))
js=js.replace('CONTENT',json.dumps(slides))
(tmp/'build_deck.mjs').write_text(js,encoding='utf-8')
print(tmp/'build_deck.mjs')

