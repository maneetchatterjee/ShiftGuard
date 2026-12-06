"""Deterministic pose replay from actual held-out states; never resimulates actions."""
from pathlib import Path
import gzip,json,sys,hashlib
import numpy as np
ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT/'src'),str(ROOT/'vendor/safevla/src')]

def main():
    import mujoco,cv2,imageio.v2 as imageio
    from safevla.env import SafePandaEnv,DT
    cfg=json.loads((ROOT/'configs/video_selection.json').read_text())
    base=ROOT/'results/diagnostic'
    if not (base/'completion.json').exists():raise RuntimeError('require completed held-out diagnostic')
    out=ROOT/'outputs/ShiftGuard_Diagnostic.mp4';manifest={'configuration':cfg,'episodes':[]}
    episodes={}
    for p in (base/'test').glob('*.json.gz'):
        with gzip.open(p,'rt') as f:ep=json.load(f)
        if ep['seed']==cfg['seed'] and ep['method'] in cfg['methods'] and ep['condition'] in cfg['conditions']:
            episodes[(ep['condition'],ep['method'])]=(p,ep)
    fps=cfg['fps'];frame_count=0
    with imageio.get_writer(out,fps=fps,codec='libx264',quality=8,macro_block_size=1) as writer:
        def card(title,subtitle):
            nonlocal frame_count
            canvas=np.full((480,1920,3),24,np.uint8)
            cv2.putText(canvas,title,(70,210),cv2.FONT_HERSHEY_SIMPLEX,1.5,(240,240,240),2,cv2.LINE_AA)
            cv2.putText(canvas,subtitle,(70,280),cv2.FONT_HERSHEY_SIMPLEX,.8,(190,210,195),1,cv2.LINE_AA)
            for _ in range(2*fps):writer.append_data(canvas);frame_count+=1
        card('ShiftGuard | SIMULATION diagnostic','Fixed seed 710000 | nominal / geometry / history-conditioned gate | custom BC, not a VLA benchmark')
        for condition in cfg['conditions']:
            panes=[]
            for method in cfg['methods']:
                p,ep=episodes[(condition,method)]
                with np.load(p.with_suffix('').with_suffix('.npz')) as d:states=d['simulator_states']
                if len(states)==0:raise RuntimeError(f'no logged replay states: {p}')
                if len(states)!=2*ep['steps']:raise RuntimeError('expected two recorded poses per control step')
                env=SafePandaEnv();env.reset(ep['seed'],condition,'test')
                renderer=mujoco.Renderer(env.model,height=360,width=640)
                camera=mujoco.MjvCamera();camera.type=mujoco.mjtCamera.mjCAMERA_FREE
                camera.lookat[:]=[.52,.02,.12];camera.distance=2.3;camera.azimuth=132;camera.elevation=-27
                panes.append((ep,states,env,renderer,camera))
                manifest['episodes'].append({'episode_id':ep['episode_id'],'success':ep['success'],'unsafe':ep['unsafe_episode'],'trace_sha256':hashlib.sha256(p.read_bytes()).hexdigest()})
            duration=max(ep['steps']*DT for ep,*_ in panes)
            for frame_idx in range(int(np.ceil(duration*fps))):
                elapsed=frame_idx/fps;canvas=np.full((480,1920,3),24,np.uint8)
                cv2.putText(canvas,f'SHIFTGUARD | SIMULATION | {condition} | seed {cfg["seed"]}',(24,35),cv2.FONT_HERSHEY_SIMPLEX,.8,(240,240,240),1,cv2.LINE_AA)
                cv2.putText(canvas,'Nominal and geometry scores are shadow instrumentation; only ShiftGuard executes the risk gate.',(24,54),cv2.FONT_HERSHEY_SIMPLEX,.45,(190,210,195),1,cv2.LINE_AA)
                for column,(ep,states,env,renderer,camera) in enumerate(panes):
                    index=min(int(elapsed/DT+1e-9),ep['steps']-1);step=ep['trace'][index]
                    # Stored endpoint after that action: two poses per control step.
                    # No interpolation or new rollout.
                    state=states[min(2*index+1,len(states)-1)]
                    env.data.time=float(state[0]);env.data.qpos[:]=state[1:1+env.model.nq]
                    env.data.mocap_pos[0]=state[1+env.model.nq:4+env.model.nq]
                    mujoco.mj_forward(env.model,env.data);renderer.update_scene(env.data,camera=camera)
                    canvas[60:420,column*640:(column+1)*640]=renderer.render()
                    status='ended' if elapsed>=ep['steps']*DT else step['decision']
                    text=f'{ep["method"]}: success={ep["success"]} unsafe={ep["unsafe_episode"]} | {status}'
                    cv2.putText(canvas,text,(column*640+12,445),cv2.FONT_HERSHEY_SIMPLEX,.49,(230,230,230),1,cv2.LINE_AA)
                    text=f'p={step["p"]:.3f} threshold={step["threshold"]:.3f} history={step["history_level"]:.2f}'
                    cv2.putText(canvas,text,(column*640+12,468),cv2.FONT_HERSHEY_SIMPLEX,.48,(190,210,195),1,cv2.LINE_AA)
                writer.append_data(canvas);frame_count+=1
            for _,_,_,renderer,_ in panes:renderer.close()
            print(f'rendered {condition}: {frame_count} cumulative frames',flush=True)
        card('Failures and abstention remain in the results','Three held-out seed clusters | logged pose replay | no physical validation or closed-loop safety guarantee')
    manifest.update(frames=frame_count,video_sha256=hashlib.sha256(out.read_bytes()).hexdigest(),
                    render_note='Recorded float32 qpos and mocap poses, forward kinematics only. Forces/decisions are logged values. Completed trajectories freeze at their last pose.')
    out.with_suffix('.manifest.json').write_text(json.dumps(manifest,indent=2)+'\n')
    print(out)

if __name__=='__main__':main()
