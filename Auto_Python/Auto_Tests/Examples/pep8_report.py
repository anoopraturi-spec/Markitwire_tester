__author__ = 'Stephen.Swannell'

import os
import sys
from datetime import datetime
basePath = os.path.join('C:\\', 'perforce', 'testing', 'MarkitWire_QTP', 'Auto_Python')
sys.path.append(os.path.join(basePath, 'Auto_Libs'))
import pep8


class OutputRedirector():
    """
    Context manager to re-direct stdout and stderr to a file.
    """
    def __init__(self, file):
        self.file = file

    def __enter__(self):
        self.stdout_bkup = sys.stdout
        self.stderr_bkup = sys.stderr
        sys.stdout = sys.stderr = open(self.file, 'w+')

    def __exit__(self, exc_type, exc_val, exc_tb):
        if exc_type is None:
            pass
        else:
            print exc_type, exc_val, exc_tb
        sys.stdout = self.stdout_bkup
        sys.stderr = self.stderr_bkup


def generateIgnoreDirs():
    ignoreDirs = []
    for parentDir in [os.path.join(basePath, 'Auto_Libs', 'api'),
                      os.path.join(basePath, 'Auto_Libs', 'py_srcroot')]:
        for dirName, dirNames, fileNames in os.walk(parentDir):
            ignoreDirs.append(dirName)
    return ignoreDirs


def generatePEP8Reports():
    ignoreDirs = generateIgnoreDirs()
    pep8report = os.path.join(basePath, 'pep8report.txt')
    print 'PEP8 Report located at {0}'.format(pep8report)
    with OutputRedirector(file=pep8report):
        print '='*120
        header = 'PEP8 Report generated at {0}'.format(datetime.now().strftime("%H:%m %d-%m-%Y"))
        print header.center(120, ' ')
        print '='*120
        for dirpath, dirnames, filenames in os.walk(basePath):
            if dirpath not in ignoreDirs:
                for filename in sorted(filenames):
                    if filename.endswith('.py'):
                        print 'Performing PEP8 checks against file: {0}\n'.format(os.path.join(dirpath, filename))
                        # perform pep8 checks
                        try:
                            sys.argv = ["input", os.path.join(dirpath, filename)]
                            pep8._main()
                        except SystemExit:
                            pass
                        print '-'*120

generatePEP8Reports()
