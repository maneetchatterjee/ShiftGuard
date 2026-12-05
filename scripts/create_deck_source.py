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
{'title':'Evidence before improvement claims','a':'Completed checks\n30 tests passed, including 13 inherited MuJoCo checks.\n\nArchived counts independently recomputed.\n\nTwo native OpenVLA cases completed; no safety-layer claim.','b':'Primary outcome\nTask success AND no monitored violation.\n\nAlso report failures, abstention, severity and runtime.\n\nGeometry is the baseline to beat.'},
{'title':'What could invalidate the idea?','a':'Scientific failure\nGlobal adaptation is enough.\nState-only controls explain the effect.\nHistory grouping over-stops.\nGeometry completes more tasks safely.','b':'Evidence limitations\nPrivileged simulator labels.\nApproximate geometry.\nSmall pilot samples.\nNo hardware validation.\nNo established new guarantee.'},
{'title':'The contribution must be earned','a':'Next decisive experiment\nSeparate environment shift from supervisor shift.\nMatch noise and initial states.\nUse state-only and shuffled-history controls.\nEvaluate a frozen pretrained policy.','b':'Research standard\nKeep negative results.\nRespect label availability.\nProve only valid statements.\n\nNovelty and reliable closed-loop gains remain open.'}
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

