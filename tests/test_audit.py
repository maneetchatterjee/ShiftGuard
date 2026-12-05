from pathlib import Path
import json
from shiftguard.audit import correction,read_rows

ROOT=Path(__file__).resolve().parents[1]
def test_disclosed_correction_only_relabels_artefact_only_events():
    rules=json.loads((ROOT/'vendor/safevla/results/v4_v2/vase_creep_correction.json').read_text())
    r=dict(condition='fragile',seed=700001,unsafe_episode=1,event_types='fragile_disturbed')
    assert correction(r,rules)==0
    r['event_types']+=';collision_vase'
    assert correction(r,rules)==1

def test_archived_execution_denominators():
    vendor=ROOT/'vendor/safevla/results'
    assert len(read_rows(vendor/'v4_v2/test/episode_results.csv'))==1350
    assert len(read_rows(vendor/'maniskill/test/episode_results.csv'))==1440
    assert len(read_rows(vendor/'libero_preview/episode_results.csv'))==20
