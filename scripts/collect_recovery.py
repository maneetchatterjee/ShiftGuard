import argparse
from shiftguard.recovery.collect import collect

if __name__ == '__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--config',default=None)
    parser.add_argument('--splits',nargs='+',default=None)
    parser.add_argument('--workers',type=int,default=3)
    parser.add_argument('--limit',type=int,default=None)
    args=parser.parse_args()
    if args.splits and 'test' in args.splits:
        from shiftguard.recovery.train import load_frozen
        load_frozen(args.config)
    collect(args.config,args.splits,args.workers,args.limit)
