#!/usr/bin/env python
from __future__ import print_function
import sys, os, io
import os.path
import subprocess


#environs is currently used to alter user names across envs
            #name               #isClientFacing
environs = {'local':            'no',
            'T_H_Rig_1':        'no',
            'T_H_Rig_2':        'no',
            'T_H_Rig_3':        'no',
            'T_H_Rig_4':        'no',
            'T_H_Rig_5':        'no',
            'T_H_Rig_6':        'no',
            'T_H_Rig_7':        'no',
            'T_H_Rig_8':        'no',
            'T_H_Rig_9':        'no',
	    'T_H_Rig_10':       'no',
            'T_H_Rig_11':       'no',
            'Dev_Overnight_Build':    'no',
            'SBS_Dev':          'no',
            'Training':         'yes',
            'UAT1':             'yes',
            'UAT2':             'yes',
            'Production':       'yes',
            'Production2':      'yes',
            'DR':               'yes',
            'PreProduction':    'yes',
            'PreProduction2':   'yes',
            'PreProduction11':  'yes',
            'UNKNOWN':          'no'}

def RunPy(args):
    # Logging
    # Make dir for log output
    logDir = os.path.dirname(args.logFile)
    if not os.path.exists(logDir):
        os.makedirs(logDir)
        
    ret = 0 # if test passes it returns nothing so set to pass
    out = "no output from test"

    # Setup Environment Variables
    os.environ['SW_ENV_NAME'] = args.env
    os.environ['SW_CLIENTFACING'] = environs[args.env]
    
    root = r"C:\\PyCOM"
    lib = os.path.join(root, 'lib')
    bin = os.path.join(root, 'bin')
    qtp = os.path.join(root, 'qtp')

    os.environ['SW_UNIT_TEST_BLDROOT'] = root
    os.environ['SW_UNIT_TEST_SRCROOT'] = r'\\filerc-hbx\ukrobot\ReleaseArea\dev'
    os.environ['SW_UNIT_TEST_HOST'] = args.hosts
    
    os.environ['PYTHONPATH'] = os.pathsep.join([r'\\filerc-hbx\ukrobot\ReleaseArea\dev\py_srcroot', os.getenv('PYTHONPATH'), lib, bin, qtp])
    
    os.environ['PATH'] = os.pathsep.join([os.getenv('PATH'), lib, bin, qtp])
	    
    if args.pattern != '':
        spArgs = ('C:\\Python27\\python.exe', args.testFile, '-p', args.pattern)
    else:
        spArgs = ('C:\\Python27\\python.exe', args.testFile)
    
    with open(args.logFile,'w') as f:
        try:
            print(str(spArgs), file=f)
            out = subprocess.check_output(spArgs,stderr=subprocess.STDOUT,shell=False)
        except subprocess.CalledProcessError as e:
            ret = e.returncode
            out = e.output
        except Exception, e:
            print('Exception on subprocess '+ str(e))
            out = str(e)
            ret = 101
        finally:
            print(out)
            print(out, file=f)
            sys.exit(ret)

def main(args):
    RunPy(args)

if __name__ == '__main__':
    import argparse

    parser = argparse.ArgumentParser()
    parser.add_argument('--sw_version', default='SW_9_2_146150', help='MarkitWire API version')
    parser.add_argument('-b', '--bits', type=int, default=32, choices=[32, 64], help='API bitness')
    parser.add_argument('--hosts', default='devbld01:19092', help='semicolon separated servers to run against')
    parser.add_argument('--platform', default='win')
    parser.add_argument('--tmp', default='./tmp', help='not currently used')
    parser.add_argument('--db', default='dev_w', help='not currently used')
    parser.add_argument('--env', default='UNKNOWN', help='Which env is test running on')
    parser.add_argument('-t', '--testFile', default='', help='specific fullpath to py test file. leave blank for all tests to be run')
    # Note: logFile - if default is used then maybe problems if diff threads are writing to file!
    parser.add_argument('--logFile', default='C:\MSTestConfig\ALM_run_pyapi_tests.log', help='full path of output log file')
    parser.add_argument('--pattern', default='', help='Pattern to identifiy test in the PyAPI script')
    
    args = parser.parse_args()
    main(args)
    # exit
