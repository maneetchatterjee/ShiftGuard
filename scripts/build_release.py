"""Package the clean published tree; exclude weights and private deployment data."""
from pathlib import Path
import subprocess,json,hashlib,zipfile
ROOT=Path(__file__).resolve().parents[1]

def main():
    def git(*args):return subprocess.check_output(['git',*args],cwd=ROOT)
    if git('status','--porcelain').strip():raise RuntimeError('commit all intended artifacts before packaging')
    commit=git('rev-parse','HEAD').decode().strip()
    files=[p.decode('utf-8') for p in git('ls-files','-z').split(b'\0') if p]
    prohibited=[p for p in files if p.startswith(('site/','checkpoints/','vendor/safevla/checkpoints/')) or '/.openai/' in p or p.endswith(('.pt','.pth','.safetensors'))]
    if prohibited:raise RuntimeError(f'prohibited release content: {prohibited}')
    manifest={'source_commit':commit,'scope':'research implementation and evidence; current candidate fails utility gate; no hardware or novel safety guarantee',
      'weights':'excluded; locally trained weights remain in checkpoints/diagnostic','files':{}}
    out=ROOT/'outputs/ShiftGuard_Research_Package.zip'
    with zipfile.ZipFile(out,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=6) as archive:
        for name in files:
            data=(ROOT/name).read_bytes()
            manifest['files'][name]={'bytes':len(data),'sha256':hashlib.sha256(data).hexdigest()}
            archive.writestr('ShiftGuard/'+name,data)
        archive.writestr('ShiftGuard/RELEASE_MANIFEST.json',json.dumps(manifest,indent=2)+'\n')
    with zipfile.ZipFile(out) as archive:
        for name,item in manifest['files'].items():
            assert hashlib.sha256(archive.read('ShiftGuard/'+name)).hexdigest()==item['sha256']
    result={'source_commit':commit,'files':len(files),'zip_bytes':out.stat().st_size,'zip_sha256':hashlib.sha256(out.read_bytes()).hexdigest(),'verified':True}
    (ROOT/'outputs/release_manifest.json').write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps(result,indent=2))

if __name__=='__main__':main()
