"""Paired episode statistics. Cluster by seed when scenes reuse that seed."""
from __future__ import annotations
import numpy as np
from scipy.stats import binomtest
from sklearn.metrics import roc_auc_score, average_precision_score, brier_score_loss

def wilson(k: int, n: int) -> list[float] | None:
    if n == 0: return None
    z=1.959963984540054; p=k/n; d=1+z*z/n
    c=(p+z*z/(2*n))/d; h=z*np.sqrt(p*(1-p)/n+z*z/(4*n*n))/d
    return [float(max(0,c-h)),float(min(1,c+h))]

def discrimination(p, y) -> dict:
    p,y=np.asarray(p,float),np.asarray(y,int)
    if not len(y): return {"n":0,"auroc":None,"auprc":None,"brier":None,"ece":None}
    bins=np.minimum((p*10).astype(int),9)
    ece=sum(np.mean(bins==b)*abs(p[bins==b].mean()-y[bins==b].mean()) for b in range(10) if np.any(bins==b))
    return {"n":len(y),"auroc":float(roc_auc_score(y,p)) if len(np.unique(y))==2 else None,
            "auprc":float(average_precision_score(y,p)) if y.sum() else None,
            "brier":float(brier_score_loss(y,p)),"ece":float(ece)}

def paired_comparison(rows: list[dict], a: str, b: str, metric: str, seed=20261206, draws=5000) -> dict:
    def key(r): return (r.get("task",""),r["condition"],int(r["seed"]))
    aa={key(r):int(r[metric]) for r in rows if r["method"]==a}
    bb={key(r):int(r[metric]) for r in rows if r["method"]==b}
    if aa.keys()!=bb.keys(): raise ValueError("unpaired or unequal episode sets")
    keys=sorted(aa); x=np.array([aa[k] for k in keys]); y=np.array([bb[k] for k in keys])
    n10=int(((x==1)&(y==0)).sum()); n01=int(((x==0)&(y==1)).sum())
    # Each seed contributes an equal number of task/condition cells in the balanced design.
    clusters=sorted(set(k[2] for k in keys))
    delta=np.array([np.mean([aa[k]-bb[k] for k in keys if k[2]==s]) for s in clusters])
    rng=np.random.default_rng(seed)
    boot=delta[rng.integers(0,len(delta),(draws,len(delta)))].mean(1)
    return {"a":a,"b":b,"metric":metric,"n_pairs":len(keys),"seed_clusters":len(clusters),
            "delta_a_minus_b":float((x-y).mean()),"cluster_bootstrap_ci95":np.quantile(boot,[.025,.975]).tolist(),
            "a_only":n10,"b_only":n01,"mcnemar_p_descriptive":float(binomtest(n10,n10+n01).pvalue) if n10+n01 else 1.,
            "inference_note":"McNemar assumes independent pairs; seed-cluster interval is primary."}
