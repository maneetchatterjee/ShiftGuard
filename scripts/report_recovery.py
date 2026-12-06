import argparse
from shiftguard.recovery.report import build_report
if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--config')
    args = parser.parse_args()
    build_report(args.config)
