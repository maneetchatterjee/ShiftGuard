from __future__ import annotations

import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def write_json(path, value):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_suffix(path.suffix + '.tmp')
    temporary.write_text(json.dumps(value, indent=2, allow_nan=False) + '\n', encoding='utf-8')
    temporary.replace(path)


def load_config(path=None):
    path = Path(path or ROOT / 'configs/recovery.json').resolve()
    cfg = json.loads(path.read_text())
    seen = set()
    for name, split in cfg['splits'].items():
        seeds = set(range(split['start'], split['start'] + split['count']))
        if seeds & seen:
            raise ValueError(f'Seed overlap in {name}')
        seen |= seeds
    if cfg['options'] != [0, 80, 160, -1]:
        raise ValueError('The current option schema requires [0,80,160,-1].')
    return cfg, path


def collection_manifest(cfg, config_path):
    names = ['src/shiftguard/recovery/common.py', 'src/shiftguard/recovery/task.py',
             'src/shiftguard/recovery/features.py', 'src/shiftguard/recovery/collect.py',
             'src/shiftguard/recovery_snapshots.py', 'src/shiftguard/experiments.py',
             'src/shiftguard/runtime.py', 'src/shiftguard/safety.py',
             'vendor/safevla/src/safevla/env.py', 'vendor/safevla/src/safevla/perception.py',
             'vendor/safevla/bench/safebench/layer.py']
    return dict(config_sha256=sha(config_path), policy_sha256=sha(ROOT / cfg['policy_checkpoint']),
                source_sha256={name: sha(ROOT / name) for name in names})


def validate_manifest(cfg, config_path):
    path = ROOT / cfg['result_dir'] / 'collection_manifest.json'
    current = collection_manifest(cfg, config_path)
    if path.exists() and json.loads(path.read_text()) != current:
        raise RuntimeError('Collection source/config/checkpoint changed. Preserve this run and use a new result directory.')
    if not path.exists():
        write_json(path, current)
    return current
