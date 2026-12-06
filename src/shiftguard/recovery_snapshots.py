"""In-memory branching for the fixed-model custom V4 adapter.

Research infrastructure, not a new recovery algorithm. Full MjData and control/
perception memory are restored together. This does not support LIBERO or cached
VLA action chunks; those require their own policy-state and model-state adapters.
"""
from __future__ import annotations

import copy
import random
from dataclasses import dataclass

import numpy as np


@dataclass
class V4Snapshot:
    model_identity: int
    data: object
    model_arrays: dict
    environment: dict
    perception: dict
    task_state: object
    estimate: object
    layer: object
    python_rng: object
    numpy_rng: object


def capture_v4(adapter, layer) -> V4Snapshot:
    env = adapter.twin
    if adapter.name != 'safevla_custom_v4':
        raise ValueError('This snapshot implementation is specific to the custom V4 adapter.')
    return V4Snapshot(
        model_identity=id(env.model), data=copy.copy(env.data),
        model_arrays={k: getattr(env.model, k).copy() for k in env.defaults},
        environment=copy.deepcopy({k: v for k, v in vars(env).items()
                                   if k not in ('model', 'data', 'twist')}),
        perception=copy.deepcopy({k: v for k, v in vars(adapter.perception).items()
                                  if k not in ('env', 'renderer')}),
        task_state=copy.deepcopy(adapter.task_state),
        estimate=copy.deepcopy(adapter.estimate),
        layer=copy.deepcopy(layer, {id(env): env}),
        python_rng=random.getstate(), numpy_rng=np.random.get_state())


def restore_v4(adapter, snapshot: V4Snapshot):
    env = adapter.twin
    if id(env.model) != snapshot.model_identity:
        raise ValueError('Restore requires the same compiled model and episode.')
    for key, value in snapshot.model_arrays.items():
        getattr(env.model, key)[:] = value
    for key in list(vars(env)):
        if key not in ('model', 'data', 'twist'):
            delattr(env, key)
    vars(env).update(copy.deepcopy(snapshot.environment))
    env.data = copy.copy(snapshot.data)
    for key in list(vars(adapter.perception)):
        if key not in ('env', 'renderer'):
            delattr(adapter.perception, key)
    vars(adapter.perception).update(copy.deepcopy(snapshot.perception))
    adapter.task_state = copy.deepcopy(snapshot.task_state)
    adapter.estimate = copy.deepcopy(snapshot.estimate)
    adapter.initial = env.initial
    random.setstate(snapshot.python_rng)
    np.random.set_state(snapshot.numpy_rng)
    # The current BC policy is deterministic and stateless. Future stochastic/
    # chunked policies must explicitly implement policy-cache and RNG snapshots.
    return copy.deepcopy(snapshot.layer, {id(env): env})


def physical_signature(adapter):
    """Includes velocities, actuator/control state and solver warm starts."""
    env = adapter.twin
    return np.concatenate([env.data.qpos, env.data.qvel, env.data.act,
                           env.data.ctrl, env.data.qacc_warmstart, env.q_cmd,
                           env.data.mocap_pos.ravel(), env.data.mocap_quat.ravel(),
                           [env.data.time]])
