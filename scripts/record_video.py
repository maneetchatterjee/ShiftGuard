"""Assemble actual supplied frames and retain a hash/selection manifest."""
import argparse,json,hashlib
from pathlib import Path
import imageio.v2 as imageio

def main():
    p=argparse.ArgumentParser();p.add_argument('--frames',type=Path,required=True);p.add_argument('--output',type=Path,required=True);p.add_argument('--fps',type=int,default=25);p.add_argument('--episode-id',required=True)
    a=p.parse_args();frames=sorted(a.frames.glob('*.png'))
    if not frames:raise SystemExit('No real frames supplied; no fabricated video is generated.')
    a.output.parent.mkdir(parents=True,exist_ok=True)
    with imageio.get_writer(a.output,fps=a.fps,macro_block_size=1) as w:
        for f in frames:w.append_data(imageio.imread(f))
    a.output.with_suffix('.manifest.json').write_text(json.dumps({'scope':'simulation frames only','episode_id':a.episode_id,'fps':a.fps,'selection_rule':'explicit supplied ordered frame sequence','frames':[{'name':f.name,'sha256':hashlib.sha256(f.read_bytes()).hexdigest()} for f in frames],'video_sha256':hashlib.sha256(a.output.read_bytes()).hexdigest()},indent=2))
if __name__=='__main__':main()
