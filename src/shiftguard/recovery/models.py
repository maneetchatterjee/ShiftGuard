"""Small CPU ensembles for option outcomes and protected-state prediction.

These models predict measured simulator outcomes. Their probabilities are not
safety certificates. Bootstrap units are complete layout seeds, not transitions.
"""
from __future__ import annotations
import copy
import numpy as np
import torch
from torch import nn
from scipy.optimize import minimize
from scipy.special import expit, logit


class MLP(nn.Module):
    def __init__(self, inputs, outputs):
        super().__init__()
        self.net = nn.Sequential(nn.Linear(inputs, 96), nn.SiLU(), nn.Linear(96, 96),
                                 nn.SiLU(), nn.Linear(96, outputs))

    def forward(self, x):
        return self.net(x)


def bootstrap_indices(seeds, rng):
    unique = np.unique(seeds)
    # Concatenation retains repeated cluster multiplicity, unlike np.isin.
    return np.concatenate([np.flatnonzero(seeds == seed)
                           for seed in rng.choice(unique, len(unique), replace=True)])


def _scaler(x):
    mean, std = np.mean(x, axis=0), np.std(x, axis=0)
    return mean.astype(np.float32), np.maximum(std, .02).astype(np.float32)


def _loss(prediction, target, kind):
    if kind == 'option':
        logits = prediction.reshape(-1, 4, 3)
        binary = nn.functional.binary_cross_entropy_with_logits(logits[:, :, :2], target[:, :, :2])
        cost = nn.functional.mse_loss(logits[:, :, 2].sigmoid(), target[:, :, 2])
        return binary + cost
    return nn.functional.smooth_l1_loss(prediction, target)


def fit_ensemble(x, y, seeds, vx, vy, kind, members=5, updates=700, seed=0):
    torch.set_num_threads(2)
    mean, std = _scaler(x)
    if kind == 'forecast':
        target_mean, target_std = _scaler(y)
        y, vy = (y-target_mean)/target_std, (vy-target_mean)/target_std
    else:
        target_mean = target_std = None
    tx, ty = torch.from_numpy((x-mean)/std), torch.from_numpy(y)
    tvx, tvy = torch.from_numpy((vx-mean)/std), torch.from_numpy(vy)
    outputs = 12 if kind == 'option' else y.shape[1]
    states, histories = [], []
    for member in range(members):
        torch.manual_seed(seed+member)
        rng = np.random.default_rng(seed+member)
        model = MLP(x.shape[1], outputs)
        optimizer = torch.optim.AdamW(model.parameters(), lr=.0015, weight_decay=.02)
        pool = bootstrap_indices(seeds, rng)
        best_loss, best, best_step = float('inf'), None, 0
        history = []
        for step in range(1, updates+1):
            sample = rng.choice(pool, min(256, len(pool)), replace=True)
            optimizer.zero_grad(set_to_none=True)
            loss = _loss(model(tx[sample]), ty[sample], kind)
            loss.backward()
            optimizer.step()
            if step % 25 == 0 or step == updates:
                with torch.no_grad():
                    value = float(_loss(model(tvx), tvy, kind))
                history.append(dict(update=step, validation_loss=value))
                if value < best_loss:
                    best_loss, best_step, best = value, step, copy.deepcopy(model.state_dict())
        states.append(best)
        histories.append(dict(member=member, selected_update=best_step, validation_loss=best_loss,
                              history=history))
    return dict(kind=kind, inputs=x.shape[1], outputs=outputs, mean=mean, std=std,
                target_mean=target_mean, target_std=target_std, states=states), histories


class Ensemble:
    def __init__(self, payload):
        self.payload = payload
        self.models = []
        for state in payload['states']:
            model = MLP(payload['inputs'], payload['outputs'])
            model.load_state_dict(state)
            model.eval()
            self.models.append(model)

    def predict(self, x):
        x = np.asarray(x, np.float32)
        if x.ndim == 1:
            x = x[None]
        z = torch.from_numpy((x-self.payload['mean'])/self.payload['std'])
        with torch.no_grad():
            values = torch.stack([model(z) for model in self.models]).numpy()
        if self.payload['kind'] == 'option':
            return expit(values.reshape(len(self.models), len(x), 4, 3))
        return values * self.payload['target_std'] + self.payload['target_mean']


def fit_probability_calibration(probabilities, targets):
    """Regularized logistic calibration on a separate episode split.

    Pool options so four tiny option-specific calibrators do not fit four labels.
    A finite regularized fit is retained even for a single-class calibration set.
    """
    score = logit(np.clip(np.asarray(probabilities).ravel(), 1e-5, 1-1e-5))
    target = np.asarray(targets).ravel()
    def objective(theta):
        z = theta[0]*score + theta[1]
        return np.mean(np.logaddexp(0, z)-target*z) + .01*((theta[0]-1)**2+theta[1]**2)
    fit = minimize(objective, np.array([1., 0.]), method='L-BFGS-B', bounds=[(0., 5.),(-5.,5.)])
    if not fit.success or not np.isfinite(fit.fun):
        raise RuntimeError(f'Probability calibration failed: {fit.message}')
    return fit.x.tolist()


def calibrated(values, calibration):
    result = np.array(values, copy=True)
    for channel in range(2):
        slope, intercept = calibration[channel]
        result[..., channel] = expit(slope*logit(np.clip(result[..., channel], 1e-5, 1-1e-5))+intercept)
    # Safe completion cannot exceed the complement of the violation probability.
    result[..., 0] = np.minimum(result[..., 0], 1-result[..., 1])
    return result


class RecoverySelector:
    def __init__(self, payload):
        self.option = Ensemble(payload['option'])
        self.forecast = Ensemble(payload['forecast'])
        self.calibration = payload['calibration']
        self.horizon = payload['max_forecast_horizon']
        self.settings = payload.get('settings', {})

    def predict(self, query, delay=0, predictive=True):
        query = np.asarray(query, np.float32)
        if query.ndim == 1:
            query = query[None]
        if delay < 0 or delay > self.horizon:
            raise ValueError('Delay outside the trained prediction horizon; keep protective control.')
        if predictive and delay:
            inputs = np.c_[query, np.full(len(query), delay/self.horizon, np.float32)]
            futures = query[None] + self.forecast.predict(inputs)
            # Propagate both dynamics-model and outcome-model disagreement.
            estimates = np.concatenate([self.option.predict(future) for future in futures], axis=0)
        else:
            estimates = self.option.predict(query)
        estimates = calibrated(estimates, self.calibration)
        return estimates.mean(axis=0), estimates.std(axis=0)

    @staticmethod
    def choose(mean, std, settings):
        risk = mean[..., 1] + settings['uncertainty_weight']*std[..., 1]
        utility = (mean[..., 0] - settings['time_weight']*mean[..., 2]
                   - settings['uncertainty_weight']*std[..., 0])
        admissible = risk <= settings['risk_limit']
        scores = np.where(admissible, utility, -np.inf)
        choices = np.argmax(scores, axis=-1)
        # Empty learned admissibility never becomes reject-all/abort.
        return np.where(np.any(admissible, axis=-1), choices, 3).astype(int)

    def select(self, query, delay=0, predictive=True, settings=None):
        mean, std = self.predict(query, delay, predictive)
        settings = settings or self.settings['predictive' if predictive else 'direct']
        return self.choose(mean, std, settings), mean, std
