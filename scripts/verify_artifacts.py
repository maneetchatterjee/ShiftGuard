"""Check package integrity, actual run markers, websites and model-free artifacts."""
import json,gzip,hashlib,zipfile
import xml.etree.ElementTree as ET
from pathlib import Path
from html.parser import HTMLParser
ROOT=Path(__file__).resolve().parents[1]

def main():
    report={}
    v=ROOT/'vendor/safevla';hashes=json.loads((ROOT/'results/audit/vendor_hashes.json').read_text())
    report['vendor_hash_mismatches']=[name for name,h in hashes.items() if hashlib.sha256((v/name).read_bytes()).hexdigest()!=h]
    assert not report['vendor_hash_mismatches']
    deck=ROOT/'outputs/ShiftGuard_Research_Interview.pptx'
    with zipfile.ZipFile(deck) as z:
        slides=[n for n in z.namelist() if n.startswith('ppt/slides/slide') and n.endswith('.xml')]
        assert len(slides)==10
        assert all(b'Lorem ipsum' not in z.read(n) for n in slides)
    report['presentation_slides']=10
    class Links(HTMLParser):
        def handle_starttag(self,t,attrs):
            for k,val in attrs:
                if k in ('href','src') and val and not val.startswith(('#','http:','https:')):
                    assert (ROOT/'website'/val).is_file(),val
    Links().feed((ROOT/'website/index.html').read_text(encoding='utf-8'))
    report['local_website_resources']='pass'
    for run in ['diagnostic','libero_reproduction']:
        base=ROOT/'results'/run
        marker=base/('completion.json' if run=='diagnostic' else 'completed.json')
        report[run]={'completion_marker_present':marker.exists(),'recorded_gzip_traces':len(list(base.rglob('*.json.gz')))}
    base=ROOT/'results/diagnostic'
    if (base/'completion.json').exists():
        meta=json.loads((base/'completion.json').read_text())
        counts={s:len(list((base/s).glob('*.json.gz'))) for s in ('train','validation','calibration','test')}
        assert counts=={'train':24,'validation':16,'calibration':24,'test':84},counts
        cells={}
        for p in (base/'test').glob('*.json.gz'):
            with gzip.open(p,'rt') as f:ep=json.load(f)
            cells.setdefault((ep['seed'],ep['condition']),[]).append(ep['method'])
        assert len(cells)==12 and all(len(v)==len(set(v))==7 for v in cells.values())
        assert hashlib.sha256((base/'config.json').read_bytes()).hexdigest()==meta['config_sha256']
        core=['runtime.py','calibration.py','safety.py','experiments.py','risk.py','diagnostic.py']
        for name in core:
            path=ROOT/'src/shiftguard'/name
            assert hashlib.sha256(path.read_bytes()).hexdigest()==meta['source_hashes']['src/shiftguard/'+name],name
        report['diagnostic'].update(split_counts=counts,paired_settings=12,methods_per_setting=7,executed_core_source_hashes='match')
    video=ROOT/'outputs/ShiftGuard_Diagnostic.mp4'
    if video.exists():
        vm=json.loads(video.with_suffix('.manifest.json').read_text())
        assert hashlib.sha256(video.read_bytes()).hexdigest()==vm['video_sha256']
        decoded=json.loads((ROOT/'outputs/video_verification.json').read_text())
        assert decoded['decoded_frames']==1500 and decoded['fps']==25
        assert decoded['video_sha256']==vm['video_sha256']
        report['diagnostic_video']={'frames':1500,'fps':25,'seconds':60,'sha256':'verified'}
    junit=ET.parse(ROOT/'outputs/tests.xml').getroot()
    suites=[junit] if junit.tag=='testsuite' else list(junit.iter('testsuite'))
    report['tests']={'tests':sum(int(s.attrib['tests']) for s in suites),'failures':sum(int(s.attrib.get('failures',0)) for s in suites),'errors':sum(int(s.attrib.get('errors',0)) for s in suites)}
    assert report['tests']=={'tests':30,'failures':0,'errors':0}
    (ROOT/'outputs/artifact_verification.json').write_text(json.dumps(report,indent=2)+'\n')
    print(json.dumps(report,indent=2))
if __name__=='__main__':main()
