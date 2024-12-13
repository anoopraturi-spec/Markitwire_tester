"""
This script is used to generate the Component Coverage html report.
This is find all level=Component tests to show full component coverage
"""

import nose
import os

from core.plugins import AttributeCoverageReport


if __name__ == '__main__':
    base_path = r"C:\perforce\testing\MarkitWire_QTP\Auto_Python\KeywordTest"
    argv = []
    argv.insert(1, "-vs")
    argv.insert(1, "-a test_level=Component")
    argv.insert(1, "--collect-only")
    argv.insert(1, "--with-attribute-coverage")
    argv.insert(1, "--report-type=ComponentCoverage")
    argv.insert(1, "--report-file={}".format(r"C:\Temp\ComponentCoverage.csv"))

    argv.insert(0, os.path.join(base_path, r"platform_unification\reports\test_component_details.py"))
    argv.insert(0, "fake")
    nose.main(argv=argv, addplugins=[AttributeCoverageReport()])