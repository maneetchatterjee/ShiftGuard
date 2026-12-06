"""Clarify shadow-score semantics on the existing real pose replay."""
from pathlib import Path
import subprocess,json,hashlib
import imageio_ffmpeg
ROOT=Path(__file__).resolve().parents[1]
source=ROOT/'outputs/ShiftGuard_Diagnostic.mp4'
target=ROOT/'outputs/ShiftGuard_Diagnostic_annotated.mp4'
caption='Nominal and geometry scores are shadow instrumentation; only ShiftGuard executes the risk gate.'
vf="drawtext=fontfile='C\\:/Windows/Fonts/arial.ttf':text='"+caption+"':x=24:y=43:fontsize=15:fontcolor=0xBED2C3"
subprocess.run([imageio_ffmpeg.get_ffmpeg_exe(),'-y','-i',str(source),'-vf',vf,'-c:v','libx264','-crf','18','-preset','fast','-an',str(target)],check=True,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
target.replace(source)
p=source.with_suffix('.manifest.json');manifest=json.loads(p.read_text())
manifest['video_sha256']=hashlib.sha256(source.read_bytes()).hexdigest()
manifest['annotation']='Fixed caption clarifies nominal/geometric probabilities and thresholds are shadow instrumentation. No pose, action, decision or outcome changed.'
p.write_text(json.dumps(manifest,indent=2)+'\n')
print(source)
