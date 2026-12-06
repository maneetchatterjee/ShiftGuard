"""Bounded archived-adapter replication; keeps original policy/supervisor logic."""
from __future__ import annotations
import json,os,sys,time,hashlib,faulthandler
from pathlib import Path

def main():
    faulthandler.enable();faulthandler.dump_traceback_later(180,repeat=True)
    root=Path(__file__).resolve().parents[2]
    sys.path.insert(0,str(root/'vendor/safevla/bench'))
    import run_libero as run
    import torch
    torch.set_num_threads(4)
    from safebench.libero_bench import CONDITIONS
    from safebench.pipeline import load_rows,write_rows
    folder=run.RES/'bounded_preview';folder.mkdir(parents=True,exist_ok=True)
    if not (run.CKPT/'gains.json').exists():
        raise RuntimeError('measure adapter gains before comparing controllers')
    done={(r['method'],r['condition'],int(r['seed'])) for r in load_rows(folder)}
    specs=[dict(method=m,seed=run.seed(t,49),condition=c,labels=False,save=str(folder))
           for t in (0,5) for c in CONDITIONS for m in ('none','hard')
           if (m,c,run.seed(t,49)) not in done]
    rows=load_rows(folder)
    # One worker keeps one model resident. Each result is persisted immediately.
    for spec in specs:
        print(json.dumps({'begin_episode':spec}),flush=True)
        start=time.time();result=run.run_spec(spec);rows.append(result['row'])
        write_rows(folder,rows)
        print(json.dumps({'complete_episodes':len(rows),'seconds':time.time()-start,'row':result['row']}),flush=True)
    manifest={'completed':len(rows)==20,'episodes':len(rows),'task_ids':[0,5],'init_state':49,
              'methods':['none','hard'],'conditions':CONDITIONS,'counterfactual_labels':False,
              'scope':'development replication of original injected-hazard adapter; not ShiftGuard evaluation',
              'gains':json.loads((run.CKPT/'gains.json').read_text()),
              'runner_sha256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest()}
    (folder/'completion.json').write_text(json.dumps(manifest,indent=2))
    # Explicit teardown avoids destructor ordering issues in robosuite/EGL.
    adapter=run._W.get('adapter')
    if adapter is not None:
        for env,_ in adapter.envs.values():env.close()
    faulthandler.cancel_dump_traceback_later()

if __name__=='__main__':main()
