"""Load observed inputs and executed outcomes without splitting sibling branches."""
from pathlib import Path
import gzip
import json
import numpy as np

from .common import ROOT


def groups(cfg, split, require_complete=True):
    base = ROOT / cfg['result_dir'] / split
    spec = cfg['splits'][split]
    for seed in range(spec['start'], spec['start'] + spec['count']):
        for condition in cfg['conditions']:
            path = base / f'{seed}_{condition}.json.gz'
            if not path.exists() or not path.with_suffix('').with_suffix('.npz').exists():
                if require_complete:
                    raise RuntimeError(f'Incomplete {split}: {path.name}')
                continue
            with gzip.open(path, 'rt', encoding='utf-8') as handle:
                report = json.load(handle)
            with np.load(path.with_suffix('').with_suffix('.npz')) as archive:
                arrays = {name: archive[name] for name in archive.files}
            yield report, arrays


def contexts(cfg, split):
    rows = []
    for group, arrays in groups(cfg, split):
        for context in group['contexts']:
            outcomes = [o['outcome'] for o in context['options']]
            rows.append(dict(seed=group['seed'], condition=group['condition'],
                             context_id=context['context_id'], anchor=context['anchor'],
                             delay=context['delay_steps'], apply_step=context['apply_step'],
                             query=arrays[context['query_array']], current=arrays[context['current_array']],
                             outcomes=outcomes,
                             targets=np.array([[o['safe_completion'], o['unsafe'],
                                                (o['steps']-context['apply_step'])/cfg['max_steps']]
                                               for o in outcomes], np.float32)))
    return rows


def option_dataset(rows):
    # Only the observation at the actual branch state is a supervised input.
    # Query-time forecasting is evaluated separately and never trained on test.
    x = np.stack([r['current'] for r in rows])
    y = np.stack([r['targets'] for r in rows])
    seeds = np.array([r['seed'] for r in rows])
    return x, y, seeds


def forecast_dataset(cfg, split):
    inputs, targets, seeds = [], [], []
    for group, arrays in groups(cfg, split):
        states, steps = arrays['trunk_x'], arrays['trunk_steps']
        lookup = {int(step): i for i, step in enumerate(steps)}
        for i in range(0, len(states), cfg['forecast_stride']):
            for horizon in cfg['forecast_horizons']:
                j = lookup.get(int(steps[i])+horizon)
                if j is not None:
                    inputs.append(np.r_[states[i], horizon / max(cfg['forecast_horizons'])])
                    targets.append(states[j]-states[i])
                    seeds.append(group['seed'])
    return np.asarray(inputs, np.float32), np.asarray(targets, np.float32), np.asarray(seeds)


def split_inventory(cfg, split):
    result = dict(groups=0, contexts=0, branches=0, startup_failures=0,
                  terminal_anchors=0, seeds=[], fidelity_checked=0, fidelity_failures=0)
    for group, _ in groups(cfg, split):
        result['groups'] += 1
        result['contexts'] += len(group['contexts'])
        result['branches'] += sum(len(r['options']) for r in group['contexts'])
        result['startup_failures'] += int(group['startup_failure'] is not None)
        result['terminal_anchors'] += len(group['terminal_anchors'])
        result['fidelity_checked'] += int(group['fidelity_exact'] is not None) if 'fidelity_exact' in group else 0
        result['fidelity_failures'] += int(group.get('fidelity_exact') is False)
        result['seeds'].append(group['seed'])
    result['seeds'] = sorted(set(result['seeds']))
    return result
