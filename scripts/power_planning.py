"""Exploratory sample-size planning from paired seed-cluster outcomes."""
from pathlib import Path
import gzip,json,math
import numpy as np
from scipy.stats import norm
ROOT=Path(__file__).resolve().parents[1]

def main():
    run=ROOT/'results/diagnostic'
    if not (run/'completion.json').exists():raise RuntimeError('finish pilot before estimating planning variance')
    rows=[json.load(gzip.open(p,'rt')) for p in (run/'test').glob('*.json.gz')]
    target=.05;family_alpha=.05;comparisons=2;power=.8
    multiplier=(norm.ppf(1-family_alpha/(2*comparisons))+norm.ppf(power))**2
    report={'scope':'planning approximation; not a validated sample-size guarantee','target_safe_completion_difference':target,
      'family_alpha':family_alpha,'primary_comparisons':comparisons,'power':power,
      'assumptions':['independent representative seed clusters','approximately normal cluster-mean contrast','variance stable across the definitive task distribution'],
      'warning':'Three pilot seed clusters give unstable variance. A zero sample variance does not establish certainty. Re-estimate on a larger development sample before preregistration.','pilot':[]}
    for baseline in ('geometry','aci'):
        values=[]
        for seed in sorted(set(r['seed'] for r in rows)):
            def successes(method):
                rr=[r for r in rows if r['seed']==seed and r['method']==method]
                return np.mean([r['success'] and not r['unsafe_episode'] for r in rr])
            values.append(float(successes('shiftguard')-successes(baseline)))
        variance=float(np.var(values,ddof=1))
        report['pilot'].append({'baseline':baseline,'cluster_differences':values,'cluster_variance':variance,
             'normal_approximation_clusters':math.ceil(multiplier*variance/target**2) if variance>0 else None})
    report['variance_sensitivity']=[{'cluster_sd':sd,'normal_approximation_clusters':math.ceil(multiplier*sd**2/target**2)} for sd in (.05,.1,.2,.3,.5)]
    # This applies only to iid Bernoulli cluster events under a predeclared distribution.
    report['zero_event_bound_example']={'independent_clusters':3,'one_sided_95_upper':1-.05**(1/3),
      'event':'any monitored violation in an entire seed cluster','note':'Illustrates how little zero events in three independent clusters would establish; not a bound on arbitrary physical operation.'}
    (run/'power_planning.json').write_text(json.dumps(report,indent=2)+'\n')
    print(json.dumps(report,indent=2))

if __name__=='__main__':main()
