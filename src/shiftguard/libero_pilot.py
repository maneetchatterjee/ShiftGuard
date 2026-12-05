"""Bounded OpenVLA reproduction on native LIBERO; no trained-policy substitute."""
from __future__ import annotations
import os,sys,json,time,hashlib,gzip
from pathlib import Path
import numpy as np
from .experiments import vendor_paths

def main():
    root=Path(__file__).resolve().parents[2]
    vendor_paths(root)
    os.environ.setdefault('MUJOCO_GL','egl');os.environ.setdefault('PYOPENGL_PLATFORM','egl')
    os.environ.setdefault('TOKENIZERS_PARALLELISM','false')
    os.environ['LIBERO_CONFIG_PATH']=str(root/'external/libero_config')
    cfgdir=Path(os.environ['LIBERO_CONFIG_PATH']);cfgdir.mkdir(parents=True,exist_ok=True)
    lr=root/'external/LIBERO/libero/libero'
    (cfgdir/'config.yaml').write_text(f'benchmark_root: {lr}\nbddl_files: {lr}/bddl_files\ninit_states: {lr}/init_files\ndatasets: {lr}/../datasets\nassets: {lr}/assets\n')
    import torch
    from libero.libero import benchmark
    from libero.libero.envs import OffScreenRenderEnv  # preflight all environment imports before loading 15GB weights
    from openvla_libero import OpenVLAPolicy,get_libero_env,dummy_action
    import imageio.v2 as imageio
    from PIL import Image
    out=root/'results/libero_reproduction';out.mkdir(parents=True,exist_ok=True)
    device='cuda:0'
    free,total=torch.cuda.mem_get_info()
    if free<18*1024**3:raise RuntimeError(f'need 18GiB free before model load; available {free/1024**3:.1f}')
    torch.set_num_threads(4);torch.cuda.reset_peak_memory_stats()
    suite=benchmark.get_benchmark_dict()['libero_spatial']()
    # Instantiate one native environment before GPU checkpoint loading.
    probe, _ = get_libero_env(suite.get_task(0));probe.reset();probe.close()
    model=OpenVLAPolicy('libero_spatial',device=device)
    checkpoint_dir=Path('/home/paul/.cache/huggingface/hub/models--openvla--openvla-7b-finetuned-libero-spatial')
    manifest={'checkpoint':model.ckpt,'snapshot_revisions':[p.name for p in (checkpoint_dir/'snapshots').glob('*')],
      'scope':'fresh native LIBERO clean pilot; no safety layer; not a full-suite reproduction',
      'torch':torch.__version__,'python':sys.version,'dtype':'float16','device':torch.cuda.get_device_name(0),'episodes':[]}
    for task_id,init in [(0,48),(5,48)]:
        task=suite.get_task(task_id);env,instruction=get_libero_env(task)
        env.reset();obs=env.set_init_state(suite.get_task_init_states(task_id)[init])
        for _ in range(10):obs,_,_,_=env.step(dummy_action())
        steps=[];frames=[];started=time.perf_counter();done=False
        for t in range(220):
            frames.append(obs['agentview_image'][::-1,::-1].copy())
            ts=time.perf_counter();raw,action=model(obs,instruction);torch.cuda.synchronize()
            latency=1000*(time.perf_counter()-ts)
            obs,_,done,info=env.step(action.tolist())
            steps.append(dict(t=t,raw_action=np.asarray(raw).tolist(),action=np.asarray(action).tolist(),policy_ms=latency,task_success=bool(done)))
            if done:break
        row={'task':task_id,'init_state':init,'instruction':instruction,'success':bool(done),'steps':len(steps),
          'wall_seconds':time.perf_counter()-started,'mean_policy_ms':float(np.mean([r['policy_ms'] for r in steps])),
          'safety_outcome':None,'safety_note':'Native LIBERO success flag is not a collision-safety monitor'}
        with gzip.open(out/f'task{task_id}_init{init}.json.gz','wt') as f:json.dump({'row':row,'trace':steps},f)
        imageio.mimsave(out/f'task{task_id}_init{init}.mp4',frames,fps=20,macro_block_size=1)
        Image.fromarray(frames[-1]).save(out/f'task{task_id}_init{init}_last.png')
        manifest['episodes'].append(row)
        manifest['peak_gpu_allocated_bytes']=torch.cuda.max_memory_allocated()
        (out/'pilot.json').write_text(json.dumps(manifest,indent=2))
        print(json.dumps(row),flush=True);env.close()
    (out/'completed.json').write_text(json.dumps({'complete':True,'episodes':len(manifest['episodes']),'full_benchmark_complete':False},indent=2))

if __name__=='__main__':main()
