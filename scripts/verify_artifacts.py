"""Check package integrity, actual run markers, websites and model-free artifacts."""
import json,gzip,hashlib,zipfile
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
    (ROOT/'outputs/artifact_verification.json').write_text(json.dumps(report,indent=2)+'\n')
    print(json.dumps(report,indent=2))
if __name__=='__main__':main()
