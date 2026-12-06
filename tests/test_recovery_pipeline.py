"""Synthetic plumbing fixture, not evidence of robot performance."""
import gzip
import json
from pathlib import Path
import numpy as np
import pytest
import importlib.util
from types import SimpleNamespace

pytest.importorskip('torch')
from shiftguard.recovery import common, data, train as training, live, report as reporting, collect as collecting


def test_freeze_before_test_then_reject_changed_development_data(tmp_path,monkeypatch):
    for module in [common,data,training]:
        monkeypatch.setattr(module,'ROOT',tmp_path)
    monkeypatch.setattr(common,'collection_manifest',lambda cfg,path: {'fixture': True})
    monkeypatch.setattr(training,'model_sources',lambda: {'fixture': 'stable'})
    cfg = dict(result_dir='results',checkpoint_dir='weights',
               splits={name:dict(start=seed,count=1) for name,seed in
                       [('train',10),('validation',20),('calibration',30),('test',40)]},
               conditions=['nominal'],anchors=[2],delays={s:[0] for s in ['train','validation','calibration','test']},
               options=[0,80,160,-1],option_names=['resume','geometry80','geometry160','geometry'],
               max_steps=20,forecast_stride=1,forecast_horizons=[1,2],
               ensemble_members=1,model_updates=25,seed=123,
               selection_grid=dict(risk_limit=[.3],time_weight=[.1],uncertainty_weight=[0.]))
    path = tmp_path/'config.json'
    path.write_text(json.dumps(cfg))

    def write_group(split):
        seed = cfg['splits'][split]['start']
        directory = tmp_path/'results'/split
        directory.mkdir(parents=True)
        outcome = dict(task_success=True,native_success=True,unsafe=False,safe_completion=True,
                       steps=12,abort=False)
        context = dict(context_id=str(seed),anchor=2,delay_steps=0,apply_step=2,
                       query_array='query_0',current_array='current_0',
                       options=[dict(outcome={**outcome,'steps':12+i}) for i in range(4)])
        group = dict(seed=seed,condition='nominal',startup_failure=None,terminal_anchors=[],
                     fidelity_exact=True,contexts=[context],geometry_outcome=outcome)
        with gzip.open(directory/f'{seed}_nominal.json.gz','wt') as handle:
            json.dump(group,handle)
        states = np.linspace(0,.2,10,dtype=np.float32)[:,None]*np.ones((10,48),np.float32)
        np.savez_compressed(directory/f'{seed}_nominal.npz',query_0=states[2],current_0=states[2],
                            trunk_x=states,trunk_steps=np.arange(10))

    for split in ['train','validation','calibration']:
        write_group(split)
    training.train(path)
    assert (tmp_path/'results/frozen_model.json').exists()
    assert not (tmp_path/'results/test').exists()
    with pytest.raises(RuntimeError,match='Incomplete test'):
        training.evaluate_test(path)
    write_group('test')
    training.evaluate_test(path)
    report = json.loads((tmp_path/'results/test_evaluation.json').read_text())
    assert report['summary']['methods']['predictive']['cases'] == 1
    assert report['inventory']['seeds'] == [40]
    # Resume the real supervisor around the completed fixture. Collection is
    # replaced here because the fixture records are synthetic, not real resets.
    real_root = Path(__file__).resolve().parents[1]
    spec = importlib.util.spec_from_file_location('recovery_study_runner',real_root/'scripts/run_recovery_study.py')
    runner = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(runner)
    monkeypatch.setattr(runner,'ROOT',tmp_path)
    monkeypatch.setattr(reporting,'ROOT',tmp_path)
    collected = []
    monkeypatch.setattr(collecting,'collect',lambda path,splits,workers:collected.extend(splits))
    runner.run(SimpleNamespace(config=path,workers=1,wait_development=False,skip_live=True))
    assert collected == ['test']
    assert json.loads((tmp_path/'results/pipeline_status.json').read_text())['state'] == 'completed'
    # Exercise the asynchronous executor in real moving simulation using the
    # synthetic fixture model. This checks scheduling, never task competence.
    pytest.importorskip('mujoco')
    cfg_live,selector,frozen = training.load_frozen(path)
    checkpoint = real_root/'checkpoints/diagnostic/policy.pt'
    if checkpoint.exists():
        from shiftguard.experiments import vendor_paths
        cfg_live['policy_checkpoint'] = str(checkpoint)
        monkeypatch.setattr(live,'ROOT',tmp_path)
        monkeypatch.setattr(live,'vendor_paths',lambda _:vendor_paths(real_root))
        monkeypatch.setattr(live,'load_frozen',lambda _:(cfg_live,selector,frozen))
        execution = live.run_live(path,920001,'nominal',2,1,'predictive',False)
        assert execution['decision']['pending_physics_steps'] == 1
        assert execution['decision']['apply_step'] == 3
        assert execution['outcome']['steps'] == 20
        assert len(execution['trace']) == 20
    development = tmp_path/'results/train/10_nominal.npz'
    with development.open('ab') as handle:
        handle.write(b'changed')
    with pytest.raises(RuntimeError,match='development data changed'):
        training.load_frozen(path)
