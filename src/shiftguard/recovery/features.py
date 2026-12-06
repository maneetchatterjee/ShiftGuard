"""Observed RGB-D estimates, proprioception and known execution history only."""
import numpy as np

POLICY_NAMES = ['ee_x','ee_y','ee_z','vel_x','vel_y','vel_z','width',
                'object_dx','object_dy','object_dz','goal_dx','goal_dy',
                'goal_object_dx','goal_object_dy','object_z','staleness']
DIM = 48


def encode(adapter, layer, proposal, estimate):
    from safevla.agent import ee_velocity
    from safevla.shield import Geometry
    env = adapter.twin
    policy = adapter.task_state.features(env.ee(), ee_velocity(env), env.gripper_width())
    qdot = env.cartesian_qdot(np.asarray(proposal['v']), proposal.get('omega'))
    geometry = Geometry(env, estimate)
    monitor = layer.inner.features(proposal, estimate, geometry, qdot, adapter.held())
    own = [env.steps / adapter.max_steps, layer.history.level, layer.history.last_magnitude,
           float(layer.inner.mode == 'detour'), layer.holds / 200.]
    result = np.r_[policy, monitor, own].astype(np.float32)
    if result.shape != (DIM,) or not np.isfinite(result).all():
        raise ValueError('Invalid observed recovery features')
    return result


def feature_names():
    from safebench.layer import FEATURES
    return ['policy.'+n for n in POLICY_NAMES] + ['monitor.'+n for n in FEATURES] + [
        'execution.time_fraction','execution.intervention_ewma','execution.last_correction',
        'execution.detour_mode','execution.hold_fraction']
