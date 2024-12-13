#!/usr/bin/env python

import urllib2
import tarfile
import zipfile
import sys, os, io
from Queue import Queue
from cStringIO import StringIO
from threading import Thread
from subprocess import Popen, PIPE

class PyApiTest(object):
    def __init__(self, item):
        self.path = item
        self.fullpath = os.path.join(root, self.path)
        self.logdir = os.path.dirname(self.fullpath).replace('py_srcroot','log')
        self.env = os.environ.copy()
        self.env['SW_TRACE_FILE'] = self.logdir
        self.env['SW_TRACE_FILESTEM'] = os.path.basename(self.fullpath)

def worker(python, q):
    global exitcode
    exitcode = 0
    while True:
        test = q.get()
        try:
            os.makedirs(test.logdir)
        except WindowsError:
            pass

        try:
            p = Popen([python, test.path], cwd=root, env=test.env)
            sys.stdout.write("%s %s\n" % (python, test.path))
            ret = p.wait()
            if ret == 0:
                sys.stdout.write("SUCCESS - %s\n" % test.path)
            else:
                sys.stderr.write("FAILED - %s - Exit %s\n" % (test.path, str(ret)))
            exitcode += ret
            
        finally:
            q.task_done()

def get_dependencies(args):
    base = 'http://devapp05:8888/candidates/{sw_version}/'.format(**vars(args))
    file_fomrat = '{sw_version}_{{}}_{platform}_{bits}.{ext}'.format(**vars(args))
    
    add_client_version(args)

    download_and_extract(base + file_fomrat.format('api'), args)
    download_and_extract(base + file_fomrat.format('pyapi'), args)

    return urllib2.urlopen(base + '{sw_version}_pyapi_test_files.txt'.format(**vars(args)))

def add_client_version(args):
    sql = "execute swav_ops.add_version(av_client_version_in => '{sw_version}')".format(**vars(args))
    p = Popen(['sqlplus', '-S', '/@{db}'.format(**vars(args))], stdin=PIPE, stdout=PIPE, stderr=PIPE)
    p.stdin.write(sql)
    (out, err) = p.communicate()
    sys.stderr.write(''.join([o for o in out if o != "\n"]))

def get_pyapi_ini(bin, branch='dev'):
    cmd = ['p4', 'print', '-o', bin + '/pyapi.ini', '-q', '//depot/' + branch + '/bldtools/ini/pyapi.ini_in']
    p = Popen(cmd)

def download_and_extract(url, args):
    f = urllib2.urlopen(url)
    memfile = StringIO()
    memfile.write(f.read())
    memfile.seek(0)
    extractpath = '{tmp}\{sw_version}'.format(**vars(args))

    sys.stdout.write("Extracting %s to %s\n" % (url, extractpath))
    if args.ext == 'zip':
        with zipfile.ZipFile(file=memfile, mode='r') as zf:
            zf.extractall(path=extractpath)

    else:
        with tarfile.open(fileobj=memfile, mode='r:gz') as tf:
            tf.extractall(path='{tmp}/'.format(**vars(args)))


def main(args):
    global root
    platforms = {'linux2': ('linux', '/opt/python-2.7-{bits}/bin/python'),
                 'sunos5': ('solaris10', '#solaris python path'),
                 'win32': ('win', 'C:\\Python27-64\\python.exe')}

    args.platform, python_format = platforms[args.platform]
    args.ext = 'tar.gz' if args.platform != 'win' else 'zip'
    python = python_format.format(**vars(args))

    root = os.path.abspath('{tmp}/{sw_version}'.format(**vars(args)))
    lib = os.path.join(root, 'lib')
    bin = os.path.join(root, 'bin')

    f = get_dependencies(args)

    get_pyapi_ini(bin)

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

    # XXX temporarily run only 4 tests
    import itertools
    for testfile in itertools.islice(f, 0, 500):
        q.put(PyApiTest(testfile.rstrip()))

    #q.put(os.path.join(root, 'py_srcroot/pyapi/test/bugs/bug28400.py'))

    q.join()
    if exitcode > 0:
        sys.exit(1)

    # TODO concat log files


if __name__ == '__main__':
    import argparse

    parser = argparse.ArgumentParser()
    parser.add_argument('--sw_version', default='SW_9_2_147207', help='MarkitWire API version')
    parser.add_argument('-b', '--bits', type=int, default=64, choices=[32, 64], help='API bitness')
    parser.add_argument('-j', '--jobs', type=int, default=14, help='Parallel job workers')
    parser.add_argument('--hosts', default='devbld09:19093', help='semicolon separated servers to run against')
    parser.add_argument('--platform', default=sys.platform)
    parser.add_argument('--tmp', default='./tmp')
    parser.add_argument('--db', default='dev_z')

    args = parser.parse_args()
    main(args)
    # exit
