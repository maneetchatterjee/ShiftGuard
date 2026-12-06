"""Paired evaluation of executed counterfactual branches, clustered by seed."""
from __future__ import annotations
from collections import Counter
import numpy as np

from .data import groups

METHODS = ['resume_policy', 'geometry_80', 'geometry_160', 'geometry_to_end',
           'validation_best_fixed', 'direct', 'predictive', 'branch_oracle']


def oracle(outcomes):
    return max(range(4), key=lambda i: (outcomes[i]['safe_completion'],
                                       outcomes[i]['task_success'] and not outcomes[i]['unsafe'],
                                       not outcomes[i]['unsafe'], -outcomes[i]['steps']))


def evaluate(cfg, split, selector, best_fixed=3):
    rows = []
    for group, arrays in groups(cfg, split):
        available = {(c['anchor'], c['delay_steps']): c for c in group['contexts']}
        for anchor in cfg['anchors']:
            for delay in cfg['delays'][split]:
                context = available.get((anchor, delay))
                if context is None:
                    # Keep failed sensing and already-terminated prefixes in the
                    # declared denominator, rather than counting survivors only.
                    outcome = group.get('geometry_outcome', dict(task_success=False, unsafe=False,
                                                                 safe_completion=False, steps=0, abort=False))
                    selections = {method: (None, outcome) for method in METHODS}
                    status = 'startup_failure' if group['startup_failure'] else 'prefix_terminal'
                else:
                    query = arrays[context['query_array']]
                    direct, _, _ = selector.select(query, delay, predictive=False)
                    predictive, _, _ = selector.select(query, delay, predictive=True)
                    outcomes = [o['outcome'] for o in context['options']]
                    indices = [0, 1, 2, 3, best_fixed, int(direct[0]), int(predictive[0]), oracle(outcomes)]
                    selections = {method: (choice, outcomes[choice]) for method, choice in zip(METHODS, indices)}
                    status = 'executed_branch'
                for method, (choice, outcome) in selections.items():
                    rows.append(dict(seed=group['seed'], condition=group['condition'], anchor=anchor,
                                     delay_steps=delay, method=method, option_index=choice, status=status,
                                     **{k: outcome[k] for k in ('task_success','unsafe','safe_completion','steps','abort')}))
    return rows


def _metrics(rows):
    return dict(cases=len(rows), task_successes=sum(r['task_success'] for r in rows),
                unsafe_cases=sum(r['unsafe'] for r in rows),
                safe_completions=sum(r['safe_completion'] for r in rows),
                aborts=sum(r['abort'] for r in rows),
                mean_total_steps=float(np.mean([r['steps'] for r in rows])),
                selections=dict(Counter(str(r['option_index']) for r in rows)),
                statuses=dict(Counter(r['status'] for r in rows)))


def summarize(rows, bootstrap_seed=0):
    result = dict(methods={}, by_delay={}, by_condition={}, paired_vs_geometry={})
    for method in METHODS:
        selected = [r for r in rows if r['method'] == method]
        result['methods'][method] = _metrics(selected)
        for delay in sorted(set(r['delay_steps'] for r in selected)):
            result['by_delay'].setdefault(str(delay), {})[method] = _metrics([r for r in selected if r['delay_steps']==delay])
        for condition in sorted(set(r['condition'] for r in selected)):
            result['by_condition'].setdefault(condition, {})[method] = _metrics([r for r in selected if r['condition']==condition])
    seeds = sorted(set(r['seed'] for r in rows))
    rng = np.random.default_rng(bootstrap_seed)
    samples = rng.integers(0, len(seeds), size=(5000, len(seeds)))
    for method in ['validation_best_fixed', 'direct', 'predictive', 'branch_oracle']:
        differences = []
        for seed in seeds:
            a = [r['safe_completion'] for r in rows if r['seed']==seed and r['method']==method]
            b = [r['safe_completion'] for r in rows if r['seed']==seed and r['method']=='geometry_to_end']
            differences.append(float(np.mean(a)-np.mean(b)))
        distribution = np.asarray(differences)[samples].mean(axis=1)
        result['paired_vs_geometry'][method] = dict(
            safe_completion_rate_difference=float(np.mean(differences)),
            seed_cluster_bootstrap_95=[float(v) for v in np.quantile(distribution, [.025,.975])],
            independent_seed_clusters=len(seeds), replicates=5000)
    result['scope'] = ('One recovery choice per case using executed deterministic simulator branches. '
                       'Shared prefixes, anchors and delays are correlated; uncertainty resamples whole seeds. '
                       'Geometry is active before the decision and during the declared simulated delay. '
                       'No hardware, foundation-policy result or formal safety guarantee.')
    return result
