import unittest
import sys
import argparse
from core.logs import OutputRedirector

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument('--module', help='module filename', default='test*.py')
    args = parser.parse_args()

    test_suite = unittest.TestLoader().discover('.', pattern=args.module)
    with OutputRedirector():
        unittest.TextTestRunner(sys.stdout, verbosity=1).run(test_suite)