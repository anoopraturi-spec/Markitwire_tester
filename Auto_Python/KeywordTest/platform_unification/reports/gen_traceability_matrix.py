"""
This script is used to generate the Traceability Matrix csv file
"""

import nose
import os

from core.plugins import AttributeCoverageReport


if __name__ == '__main__':
    base_path = r"C:\perforce\testing\MarkitWire_QTP\Auto_Python\KeywordTest"
    argv = []
    argv.insert(1, "-vs")
    argv.insert(1, "--collect-only")
    argv.insert(1, "--with-attribute-coverage")
    argv.insert(1, "--report-type=TraceabilityMatrix")
    argv.insert(1, "--report-file={}".format(r"C:\Temp\TraceabilityMatrix.csv"))
    argv.insert(0, os.path.join(base_path, r"platform_unification\reports\test_traceability_matrix.py"))
    argv.insert(0, "fake")
    print argv
    nose.main(argv=argv, addplugins=[AttributeCoverageReport()])