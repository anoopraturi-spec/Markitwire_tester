#!/usr/bin/env python

import sys, os, io
import os.path
from Queue import Queue
from cStringIO import StringIO
from threading import Thread
import subprocess

class PyApiTest(object):
    def __init__(self, item):
        self.path = item
        self.fullpath = os.path.join(root, self.path)
        self.logdir = os.path.dirname(self.fullpath).replace('py_srcroot','log')
        self.env = os.environ.copy()
        #self.env['SW_TRACE_FILE'] = self.logdir
        self.env['SW_TRACE_FILESTEM'] = os.path.basename(self.fullpath)

class Unbuffered(io.TextIOBase):
    def __init__(self, stream):
        self.stream = stream
    def write(self, data):
        self.stream.write(data)
        self.stream.flush()
    def __getattr__(self, attr):
        return getattr(self.stream, attr)

def worker(python, q):
    #sys.stdout = Unbuffered(sys.stdout)
    global exitcode
    exitcode = 0
    out = "no output from test"
    while True:
        test = q.get()        
        try:
            os.makedirs(test.logdir)
            print test.logdir
        except WindowsError:
            pass

        try:
            spArgs = (python, '-u', test.path)
            out = subprocess.check_output(spArgs,stderr=subprocess.STDOUT,shell=False)
        except subprocess.CalledProcessError as e:
            exitcode = e.returncode
            out = e.output

        except Exception, e:
            print 'Exception on subprocess',str(e)
            out = str(e)
            exitcode = 101
            
        finally:
            q.task_done()
            print out
            
def main(args):
    
    # Make dir for log output
    logDir = os.path.dirname(args.logFile)
    if not os.path.exists(logDir):
        os.makedirs(logDir)
    # Redirect stdout to our log file.
    #if args.debug == 'F':
    #sys.stdout = open(args.logFile, 'w')
    #sys.stderr = open(args.logFile, 'w')
    
    global root
    platforms = {'linux2': ('linux', '/opt/python-2.7-{bits}/bin/python'),
                 'sunos5': ('solaris10', '#solaris python path'),
                 'win32': ('win', 'C:\\Python27\\python.exe')}

    #environs is currently used to alter user names across envs
                #name          #isClientFacing
    environs = {'local':            'no',
                'T_H_Rig_1':        'no',
                'T_H_Rig_2':        'no',
                'T_H_Rig_3':        'no',
                'T_H_Rig_4':        'no',
                'T_H_Rig_5':        'no',
                'T_H_Rig_6':        'no',
                'T_H_Rig_7':        'no',
                'T_H_Rig_8':        'no',
                'Overnight_Dev':    'no',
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
    
    os.environ['SW_ENV_NAME'] = args.env
    os.environ['SW_CLIENTFACING'] = environs[args.env]

    args.platform, python_format = platforms[args.platform]
    args.ext = 'tar.gz' if args.platform != 'win' else 'zip'
    python = python_format.format(**vars(args))

    root = r"C:\\PyCOM"	#os.path.abspath('{tmp}/{sw_version}'.format(**vars(args)))
    lib = os.path.join(root, 'lib')
    bin = os.path.join(root, 'bin')

    os.environ['SW_UNIT_TEST_BLDROOT'] = root
    os.environ['SW_UNIT_TEST_SRCROOT'] = root
    os.environ['SW_UNIT_TEST_HOST'] = args.hosts
    
    os.environ['PYTHONPATH'] = os.pathsep.join([bin, os.path.join(root, 'py_srcroot')])
    if args.platform == 'win':
        os.environ['PATH'] = os.pathsep.join([os.getenv('PATH'), lib])
    else:
        os.environ['LD_LIBRARY_PATH'] = lib

    q = Queue()
    for x in xrange(args.jobs):
        t = Thread(target=worker, args=(python, q, ))
        t.daemon = True
        t.start()

    if args.testFile == '':
    # XXX temporarily run only 4 tests
        import itertools
        for testfile in itertools.islice(f, 0, 500):
            q.put(PyApiTest(testfile.rstrip()))
    else:
        q.put(PyApiTest(args.testFile))

    q.join()
    if exitcode > 0:
        sys.exit(1)

    # TODO concat log files


if __name__ == '__main__':
    import argparse

    parser = argparse.ArgumentParser()
    parser.add_argument('--sw_version', default='SW_9_2_146150', help='MarkitWire API version')
    parser.add_argument('-b', '--bits', type=int, default=32, choices=[32, 64], help='API bitness')
    parser.add_argument('-j', '--jobs', type=int, default=12, help='Parallel job workers')
    parser.add_argument('--hosts', default='devbld01:19092', help='semicolon separated servers to run against')
    parser.add_argument('--platform', default=sys.platform)
    parser.add_argument('--tmp', default='./tmp')
    parser.add_argument('--db', default='dev_w')
    parser.add_argument('--env', default='UNKNOWN', help='Which env is test running on')
    parser.add_argument('-t', '--testFile', default='', help='specific fullpath to py test file. leave blank for all tests to be run')
    # Note: logFile - if default is used then maybe problems if diff threads are writing to file!
    parser.add_argument('--logFile', default='C:\MSTestConfig\ALM_run_pyapi_tests.log', help='full path of output log file')
    parser.add_argument('--debug', choices=['T','F'], default='F', help='Turn on when debugging scripts')
    
    args = parser.parse_args()
    main(args)
    # exit
