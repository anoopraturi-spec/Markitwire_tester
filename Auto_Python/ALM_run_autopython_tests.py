#!/usr/bin/env python
from __future__ import print_function
import sys
import os
import subprocess

             #ALM:MWQTPArea
basePaths = {'LocalC':      r'C:\Perforce\Testing\MarkitWire_QTP',
             'LocalN':      r'N:\Perforce\Testing\MarkitWire_QTP',
             'Development': r'',
             'Release':     r'M:\MarkitWire_QTP'}


def removePyCOMPaths(path):
    result = ''
    for x in path.split(';'):
        if not 'PYCOM' in x.upper():
            result = os.pathsep.join([result, x])
    return ''.join(result)


class setupEnviron():
    def __init__(self, args):
        # Parameters from ALM for running a test
        os.environ['AUTOPYTHON_TEST_BASEPATH'] = basePaths[args.mwQTPArea]
        os.environ['AUTOPYTHON_TEST_TRADEDATA'] = args.tradeData
        os.environ['AUTOPYTHON_TEST_USERMAP'] = args.userMap
        os.environ['AUTOPYTHON_TEST_TESTNAME'] = args.testName
        os.environ['AUTOPYTHON_TEST_TESTPROCESS'] = args.testProcess
        os.environ['AUTOPYTHON_TEST_COMMUNITY'] = args.testCommunity

        # Check M drive is mapped
        if args.mwQTPArea == 'Release' and not os.path.exists('M:'):
            raise Exception('M: must be mapped to \\\\ln17pdgtsapp01\\QTPEnv when QTP Area is Release.')

        os.environ['AUTOPYTHON_LOG'] = args.logFile

        # Client area variables
        os.environ['SW_UNIT_TEST_CLIENT'] = r'C:\AutoPythonSWAPI'

        # Python Library area variables

        os.environ['SW_UNIT_TEST_AUTOLIBS'] = os.path.join(os.environ['AUTOPYTHON_TEST_BASEPATH'],
                                                           'Auto_Python',
                                                           'Auto_Libs')

        os.environ['SW_UNIT_TEST_SRCROOT'] = os.environ['SW_UNIT_TEST_AUTOLIBS']
        os.environ['SW_UNIT_TEST_PYSRCROOT'] = os.path.join(os.environ['SW_UNIT_TEST_AUTOLIBS'],
                                                            'py_srcroot')

        os.environ['PYTHONPATH'] = removePyCOMPaths(os.environ['PYTHONPATH'])
        os.environ['PYTHONPATH'] = os.pathsep.join([os.getenv('PYTHONPATH'),
                                                os.environ['SW_UNIT_TEST_AUTOLIBS'],
                                                os.environ['SW_UNIT_TEST_PYSRCROOT'],
                                                os.path.join(os.environ['SW_UNIT_TEST_CLIENT'],
                                                             'bin')])

        os.environ['SW_UNIT_TEST_INIROOT'] = os.path.join(os.environ['AUTOPYTHON_TEST_BASEPATH'],
                                                          'Auto_Python',
                                                          'Auto_Utils')

        os.environ['PATH'] = removePyCOMPaths(os.environ['PATH'])
        os.environ['PATH'] = os.pathsep.join([os.getenv('PATH'),
                                              os.path.join(os.environ['SW_UNIT_TEST_CLIENT'],
                                                           'lib')])

        os.environ['SW_UNIT_TEST_HOST'] = args.hosts
        os.environ['SW_UNIT_TEST_DB'] = args.db

    def __enter__(self):
        pass

    def __exit__(self, exc_type, exc_val, exc_tb):
        pass


def runAutoPythonWrapper(args):
    with setupEnviron(args):
        try:
            ret = 0  # if test passes it returns nothing so set to pass
            spArgs = (r'C:\Python27\python.exe', args.testFile)
            if args.pattern != '':
                spArgs = spArgs + ('-p', args.pattern)

            subprocess.check_output(spArgs, shell=True)
        except subprocess.CalledProcessError as e:
            ret = e.returncode
        except Exception, e:
            with open(args.logFile, 'a') as f:
                print(str(e), file=f)
            ret = 101
        finally:
            sys.exit(ret)

if __name__ == '__main__':
    import argparse

    parser = argparse.ArgumentParser()
    parser.add_argument('--hosts', default='devbld01:19092', help='semicolon separated servers to run against')
    parser.add_argument('--db', default='dev', help='Specify database for chosen environment')
    parser.add_argument('--testFile', default='', help='fullpath to py test file. leave blank for all tests to be run')
    #Note: logFile - if default is used then maybe problems if diff threads are writing to file!
    parser.add_argument('--logFile', default='C:\MSTestConfig\ALM_run_autopython_tests.log',
                        help='full path of output log file')
    parser.add_argument('--pattern', default='', help='Pattern to identifiy test in the PyAPI script')
    parser.add_argument('--mwQTPArea', default='Release', help='Specify the base path for AutoPython libs and tests')
    parser.add_argument('--tradeData', default='', help='Specify the path to the trade data file.')
    parser.add_argument('--userMap', default='', help='Specify the path to the user mapping file')
    parser.add_argument('--testName', default='', help='Specify the test name')
    parser.add_argument('--testProcess', default='', help='Specify the path to the test process sheet file')
    parser.add_argument('--testCommunity', default='', help='Specify the path to the test community file')

    args = parser.parse_args()
    runAutoPythonWrapper(args)
