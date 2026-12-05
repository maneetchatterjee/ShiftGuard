"""Small ensemble with true episode bootstrap multiplicities; not a VLA."""
import numpy as np

def train_risk_ensemble(x,y,groups,members=5,epochs=30,seed=0,log=print):
    import torch
    from safevla.risk import RiskNet,RiskModel
    x,y,groups=np.asarray(x,np.float32),np.asarray(y,np.float32),np.asarray(groups)
    mean=x.mean(0);std=x.std(0)+1e-3;xt=torch.from_numpy((x-mean)/std);yt=torch.from_numpy(y)
    episode_ids=np.unique(groups);models=[]
    for k in range(members):
        rng=np.random.default_rng(seed+k);torch.manual_seed(seed+k)
        sampled=rng.choice(episode_ids,len(episode_ids),replace=True)
        index=np.concatenate([np.flatnonzero(groups==g) for g in sampled])
        model=RiskNet(x.shape[1]);opt=torch.optim.AdamW(model.parameters(),lr=.002,weight_decay=.0001)
        for epoch in range(epochs):
            order=rng.permutation(index)
            for start in range(0,len(order),1024):
                batch=order[start:start+1024]
                loss=torch.nn.functional.binary_cross_entropy_with_logits(model(xt[batch]),yt[batch])
                opt.zero_grad();loss.backward();opt.step()
        log(f'risk member {k} final unweighted BCE={float(loss.detach()):.6f}')
        models.append(model.eval())
    return RiskModel(models,mean,std)
