import argparse
from shiftguard.recovery.live import run_live

if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--config')
    parser.add_argument('--seed',type=int,default=910000)
    parser.add_argument('--condition',default='obstacle')
    parser.add_argument('--anchor',type=int,default=40)
    parser.add_argument('--delay',type=int,default=8)
    parser.add_argument('--method',default='predictive')
    parser.add_argument('--no-video',action='store_true')
    args = parser.parse_args()
    run_live(args.config,args.seed,args.condition,args.anchor,args.delay,args.method,not args.no_video)
