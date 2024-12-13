"""
This script is used to generate the Component Function Coverage html report.
This is find all component=xyz tests to show the level of functionality covered by that component
"""

import nose
import os

from core.plugins import AttributeCoverageReport


if __name__ == '__main__':
    base_path = r"C:\perforce\testing\MarkitWire_QTP\Auto_Python\KeywordTest"
    #argv = sys.argv[:]
    argv = []
    argv.insert(1, "-vs")
    argv.insert(1, "-a test_level=Component")
    argv.insert(1, "--collect-only")
    argv.insert(1, "--with-attribute-coverage")
    argv.insert(1, "--report-type=ComponentFunctionCoverage")
    argv.insert(1, "--report-file={}".format(os.path.join(base_path, r"platform_unification\reports\ComponentFunctionCoverage.html")))

    argv.insert(0, os.path.join(base_path, r"platform_unification\reports\test_component_details.py"))
    argv.insert(0, "fake")
    print argv
    nose.main(argv=argv, addplugins=[AttributeCoverageReport()])