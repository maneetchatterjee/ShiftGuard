import argparse
from shiftguard.recovery.train import train, evaluate_test

if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--config')
    parser.add_argument('--evaluate-test', action='store_true')
    args = parser.parse_args()
    (evaluate_test if args.evaluate_test else train)(args.config)
