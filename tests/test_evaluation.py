"""Failed startup must remain a counted episode with unobserved step metrics."""
import gzip,json
from shiftguard.evaluation import analyze_run

def test_all_startup_failures_produce_valid_report(tmp_path):
    test=tmp_path/'results/diagnostic/test';test.mkdir(parents=True)
    (tmp_path/'docs').mkdir()
    for method in ('shiftguard','geometry','aci'):
        ep={'method':method,'seed':7,'condition':'sensor_corruption','task':'pick',
            'success':0,'unsafe_episode':0,'trace':[],'p':[],'y':[],
            'startup_failure':'perception_grounding'}
        with gzip.open(test/(method+'.json.gz'),'wt') as f:json.dump(ep,f)
    report=analyze_run(tmp_path)
    assert report['episodes']==3 and not report['completed']
    for method in report['methods'].values():
        assert method['n']==1 and method['startup_failure_rate']==1
        assert method['success']==0 and method['assurance_latency_ms'] is None
        assert method['unsafe_episode_detector_misses']['fraction'] is None
    text=(tmp_path/'results/diagnostic/summary.json').read_text()
    assert 'NaN' not in text and 'Infinity' not in text
