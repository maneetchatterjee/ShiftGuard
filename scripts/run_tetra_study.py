"""CPU/software-rendered Tetra entry point; isolated workers after torch training."""
import argparse
import multiprocessing as mp
from types import SimpleNamespace

if __name__ == '__main__':
    # Forking an already-trained torch process can inherit OpenMP locks.
    mp.set_start_method('spawn',force=True)
    parser = argparse.ArgumentParser()
    parser.add_argument('--workers',type=int,default=8)
    args = parser.parse_args()
    from run_recovery_study import run
    run(SimpleNamespace(config='configs/recovery_tetra.json',workers=args.workers,
                        wait_development=False,skip_live=False))
