"""Train on seed-disjoint development data, then freeze before opening test."""
from __future__ import annotations
import itertools
import json
import platform
import time
import numpy as np
import torch

from .common import ROOT, load_config, sha, validate_manifest, write_json
from .data import contexts, forecast_dataset, option_dataset, split_inventory
from .models import Ensemble, RecoverySelector, fit_ensemble, fit_probability_calibration
from .evaluate import evaluate, summarize

MODEL_SOURCES = ['src/shiftguard/recovery/models.py', 'src/shiftguard/recovery/data.py',
                 'src/shiftguard/recovery/train.py', 'src/shiftguard/recovery/evaluate.py',
                 'src/shiftguard/recovery/live.py']


def model_sources():
    return {name: sha(ROOT/name) for name in MODEL_SOURCES}


def tune_settings(selector, rows, cfg, predictive):
    by_delay = {}
    for delay in sorted(set(r['delay'] for r in rows)):
        indices = [i for i,r in enumerate(rows) if r['delay']==delay]
        mean, std = selector.predict(np.stack([rows[i]['query'] for i in indices]), delay, predictive)
        by_delay[delay] = (indices, mean, std)
    grid = cfg['selection_grid']
    results = []
    for risk, time_weight, uncertainty in itertools.product(grid['risk_limit'], grid['time_weight'],
                                                            grid['uncertainty_weight']):
        settings = dict(risk_limit=risk, time_weight=time_weight, uncertainty_weight=uncertainty)
        choices = np.zeros(len(rows), int)
        for indices, mean, std in by_delay.values():
            choices[indices] = selector.choose(mean, std, settings)
        outcomes = [r['outcomes'][i] for r,i in zip(rows, choices)]
        # Predeclared lexicographic objective: safe completions first, then fewer
        # violations, then shorter episodes. No test outcomes enter this choice.
        key = (sum(o['safe_completion'] for o in outcomes), -sum(o['unsafe'] for o in outcomes),
               -sum(o['steps'] for o in outcomes))
        results.append(dict(settings=settings, validation_objective=list(key)))
    best = max(results, key=lambda r: tuple(r['validation_objective']))
    return best['settings'], results


def train(config_path=None):
    cfg, config_path = load_config(config_path)
    collection = validate_manifest(cfg, config_path)
    base = ROOT/cfg['result_dir']
    if (base/'frozen_model.json').exists():
        raise RuntimeError('A model is frozen for this run. Preserve it; use a new run for retraining.')
    inventory = {s: split_inventory(cfg,s) for s in ['train','validation','calibration']}
    rows = {s: contexts(cfg,s) for s in inventory}
    x,y,seeds = option_dataset(rows['train'])
    vx,vy,_ = option_dataset(rows['validation'])
    # Validation delayed contexts give extra correlated observations, not new
    # independent seeds; their common seed is retained in all reporting.
    started = time.perf_counter()
    option, option_history = fit_ensemble(x,y,seeds,vx,vy,'option', cfg['ensemble_members'],
                                          cfg['model_updates'],cfg['seed'])
    print('Option ensemble trained',flush=True)
    fx,fy,fseeds = forecast_dataset(cfg,'train')
    fvx,fvy,_ = forecast_dataset(cfg,'validation')
    forecast, forecast_history = fit_ensemble(fx,fy,fseeds,fvx,fvy,'forecast',cfg['ensemble_members'],
                                               cfg['model_updates'],cfg['seed']+100)
    print('Protected-state forecast ensemble trained',flush=True)
    cx,cy,_ = option_dataset(rows['calibration'])
    cp = Ensemble(option).predict(cx).mean(axis=0)
    calibration = [fit_probability_calibration(cp[:,:,i], cy[:,:,i]) for i in range(2)]
    payload = dict(version=1, option=option, forecast=forecast, calibration=calibration,
                   max_forecast_horizon=max(cfg['forecast_horizons']), settings={})
    selector = RecoverySelector(payload)
    tuning = {}
    for name,predictive in [('direct',False),('predictive',True)]:
        settings,tuning[name] = tune_settings(selector, rows['validation'],cfg,predictive)
        selector.settings[name] = payload['settings'][name] = settings
    fixed = max(range(4), key=lambda i: (sum(r['outcomes'][i]['safe_completion'] for r in rows['validation']),
                                        -sum(r['outcomes'][i]['unsafe'] for r in rows['validation']),
                                        -sum(r['outcomes'][i]['steps'] for r in rows['validation'])))
    payload['best_fixed'] = fixed
    checkpoint = ROOT/cfg['checkpoint_dir']/'selector.pt'
    checkpoint.parent.mkdir(parents=True,exist_ok=True)
    torch.save(payload,checkpoint)
    validation_rows = evaluate(cfg,'validation',selector,fixed)
    write_json(base/'validation_evaluation.json',dict(rows=validation_rows,summary=summarize(validation_rows,cfg['seed'])))
    fmean = Ensemble(forecast).predict(fvx).mean(axis=0)
    forecast_errors = dict(validation_mae_by_feature=np.abs(fmean-fvy).mean(axis=0).tolist(),
                           persistence_mae_by_feature=np.abs(fvy).mean(axis=0).tolist(),
                           normalized_mse=float(np.mean(((fmean-fvy)/option['std'])**2)),
                           persistence_normalized_mse=float(np.mean((fvy/option['std'])**2)))
    write_json(base/'training.json',dict(inventory=inventory,option_history=option_history,
                                       forecast_history=forecast_history,forecast_errors=forecast_errors,
                                       calibration=calibration,selection_grid=tuning,best_fixed=fixed,
                                       seconds=time.perf_counter()-started,
                                       calibration_note='Small separate calibration split; no coverage or safety guarantee.'))
    data_hashes = {str(p.relative_to(ROOT)):sha(p) for split in inventory
                   for p in sorted((base/split).glob('*')) if p.suffix in ('.gz','.npz')}
    manifest = dict(version=1,config_sha256=sha(config_path),collection_manifest=collection,
                    model_source_sha256=model_sources(),development_data_sha256=data_hashes,
                    checkpoint=str(checkpoint.relative_to(ROOT)),checkpoint_sha256=sha(checkpoint),
                    settings=payload['settings'],best_fixed=fixed,python=platform.python_version(),
                    torch=torch.__version__,numpy=np.__version__,frozen_before_test=True,
                    test_rule='No retraining, calibration or method selection after this freeze.')
    write_json(base/'frozen_model.json',manifest)
    print(json.dumps(dict(frozen=True,checkpoint=str(checkpoint),settings=payload['settings'],best_fixed=fixed)),flush=True)


def load_frozen(config_path=None):
    cfg,path = load_config(config_path)
    collection = validate_manifest(cfg,path)
    base = ROOT/cfg['result_dir']
    frozen = json.loads((base/'frozen_model.json').read_text())
    if (frozen['config_sha256'] != sha(path) or frozen['collection_manifest'] != collection
            or frozen['model_source_sha256'] != model_sources()):
        raise RuntimeError('Frozen configuration/source mismatch; do not silently evaluate a changed method.')
    checkpoint = ROOT/frozen['checkpoint']
    if sha(checkpoint) != frozen['checkpoint_sha256']:
        raise RuntimeError('Frozen checkpoint mismatch')
    for name,digest in frozen['development_data_sha256'].items():
        if sha(ROOT/name) != digest:
            raise RuntimeError(f'Frozen development data changed: {name}')
    payload = torch.load(checkpoint,map_location='cpu',weights_only=False)
    torch.set_num_threads(2)
    return cfg,RecoverySelector(payload),frozen


def evaluate_test(config_path=None):
    cfg,selector,frozen = load_frozen(config_path)
    inventory = split_inventory(cfg,'test')
    rows = evaluate(cfg,'test',selector,frozen['best_fixed'])
    report = dict(inventory=inventory,frozen_model_sha256=sha(ROOT/cfg['result_dir']/'frozen_model.json'),
                  rows=rows,summary=summarize(rows,cfg['seed']))
    output = ROOT/cfg['result_dir']/'test_evaluation.json'
    if output.exists():
        old = json.loads(output.read_text())
        if old != report:
            raise RuntimeError('Existing test evaluation differs; preserve both and investigate.')
    write_json(output,report)
    print(json.dumps(report['summary'],indent=2))
