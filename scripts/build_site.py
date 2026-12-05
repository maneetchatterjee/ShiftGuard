from pathlib import Path
import shutil
ROOT=Path(__file__).resolve().parents[1]
site=ROOT/'site/dist';site.mkdir(parents=True,exist_ok=True)
public=ROOT/'website';public.mkdir(exist_ok=True)
for name in ['index.html','style.css']:
    shutil.copy2(public/name,site/name)
for name in ['audit.md','formulation.md','experimental_protocol.md','literature_matrix.csv','literature_review.md','limitations.md']:
    shutil.copy2(ROOT/'docs'/name,site/name)
    shutil.copy2(ROOT/'docs'/name,public/name)
shutil.copy2(ROOT/'results/figures/archived_tradeoff.svg',site/'archived_tradeoff.svg')
shutil.copy2(ROOT/'results/figures/archived_tradeoff.svg',public/'archived_tradeoff.svg')
print(site)
