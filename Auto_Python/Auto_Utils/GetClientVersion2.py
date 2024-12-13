"""
Get pyapi dependencies and setup junction
"""

import urllib2
import tarfile
import zipfile
import sys
import os
import io
import shutil
import os.path
import stat
import glob
from cStringIO import StringIO
from threading import Thread
from subprocess import Popen, PIPE, call


class Unbuffered(io.TextIOBase):
    def __init__(self, stream):
        self.stream = stream

    def write(self, data):
        self.stream.write(data)
        self.stream.flush()

    def __getattr__(self, attr):
        return getattr(self.stream, attr)


def setupJunction(args):
    # 5. junction
    junction_file = r'M:\MarkitWire_QTP\Auto_Python\Auto_Utils\junction.exe'
    #junction_file = r'C:\Perforce\Testing\MarkitWire_QTP\Auto_Python\Auto_Utils\junction.exe'
    junction_dst = '{loc}\{sw_version}\AutoPython\{bits}_{type}'.format(**vars(args))
    junction_subst = r'C:\AutoPythonSWAPI'
    Unbuffered(sys.stdout).write("INFO  : Setting up junction from {0} to {1}\n".format(junction_subst, junction_dst))
    call([junction_file, '-d', junction_subst])
    p = Popen([junction_file, junction_subst, junction_dst])
    ret = p.wait()


def copytree(src, dst):
    names = os.listdir(src)

    if not os.path.isdir(dst):
        os.makedirs(dst)
    errors = []
    for name in names:
        srcname = os.path.join(src, name)
        dstname = os.path.join(dst, name)
        try:
            if os.path.isdir(srcname):
                # Copy Folder
                copytree(srcname, dstname)
            else:
                # Copy file
                # Will raise a SpecialFileError for unsupported file types
                shutil.copy2(srcname, dstname)
        # continue with other files
        except Exception, why:
            errors.append((srcname, dstname, str(why)))
    if errors:
        raise Exception(errors)


def get_client_files(args):
    Unbuffered(sys.stdout).write("\n" + "-" * 60 + "\n")
    Unbuffered(sys.stdout).write("INFO  : Configuring Client Files for version: {sw_version}\n".format(**vars(args)))
    Unbuffered(sys.stdout).write("INFO  : Collating all files in : {loc}\{sw_version}\AutoPython\n".format(**vars(args)))

    # If client version dir exists and args.redo = 'True' then delete
    if os.path.exists("{loc}\{sw_version}\AutoPython\{bits}_{type}".format(**vars(args))):
        if args.redo == 'True':
            Unbuffered(sys.stdout).write("INFO  : Path already exists. Deleting contents before continuing..\n")
            os.chmod("{loc}\{sw_version}\AutoPython\{bits}_{type}".format(**vars(args)), stat.S_IWUSR)
            os.system('rmdir /S /Q \"{loc}\{sw_version}\AutoPython\{bits}_{type}\"'.format(**vars(args)))
        else:
            Unbuffered(sys.stdout).write("INFO  : Directory structure exists. NOT recreating.\n")
            if args.type == 'API':
                setupJunction(args)
            return True

    if args.type == 'API':
        # 1. swapi and pyapi files
        base = 'file:////filerc-hbx/BUILDS$/{sw_version}/'.format(**vars(args))
        file_fomrat = '{sw_version}_{{}}_{platform}_{bits}.{ext}'.format(**vars(args))

        # py_base = 'file:////filerc-hbx/BUILDS$/{py_version}/'.format(**vars(args))
        # py_file_fomrat = '{py_version}_{{}}_{platform}_{bits}.{ext}'.format(**vars(args))

        Unbuffered(sys.stdout).write("INFO  : Getting SWAPI files from file %s\n" % (file_fomrat.format('api')))
        download_and_extract(base + file_fomrat.format('api'), args)
        # Unbuffered(sys.stdout).write("INFO  : Getting PYAPI files from file %s\n" % (py_file_fomrat.format('pyapi')))
        # download_and_extract(py_base + py_file_fomrat.format('pyapi'), args)
        # Only need to do this is versions differ
        # if args.py_version != args.sw_version:
        #     Unbuffered(sys.stdout).write("INFO  : Getting BIN files from file %s\n" % (file_fomrat.format('pyapi')))
        #     download_and_extract(base + file_fomrat.format('pyapi'), args, True)
        Unbuffered(sys.stdout).write("INFO  : Getting BIN files from file {0}\n".format(file_fomrat.format('pyapi')))
        download_and_extract(base + file_fomrat.format('pyapi'), args, True)

        # 2. pyapi.ini file
        if False:
            pyapi_ini_base = r'M:\MarkitWire_QTP\SupportApps\GetPyCOM\qtp\pyapi.ini'
            Unbuffered(sys.stdout).write("INFO  : Getting pyapi cfg files from file {0}\n".format(pyapi_ini_base))
            pyapi_ini_locs = ['{loc}\{sw_version}\AutoPython\{bits}_{type}\py_srcroot'.format(**vars(args)),
                              '{loc}\{sw_version}\AutoPython\{bits}_{type}\\bin'.format(**vars(args))]
            for location in pyapi_ini_locs:
                Unbuffered(sys.stdout).write("INFO  : Copying to {0}\n".format(location))
                shutil.copy(pyapi_ini_base, location)

        # 4. sw_api.h
        if False:
            pycp_cppexe = 'c:\python27\pycparser-2.04\utils\cpp.exe'
            sw_api_src = '{loc}\{sw_version}\AutoPython\{bits}_{type}\sw_api_inc\sw_api.h'.format(**vars(args))
            sw_api_dst = '{loc}\{sw_version}\AutoPython\{bits}_{type}\qtp\sw_api.h'.format(**vars(args))
            Unbuffered(sys.stdout).write("INFO  : Parsing {0} with output at {1}\n".format(sw_api_src, sw_api_dst))
            p = Popen([pycp_cppexe, sw_api_src, sw_api_dst],
                      cwd='{loc}\{sw_version}\AutoPython\{bits}_{type}\sw_api_inc'.format(**vars(args)))
            ret = p.wait()

        setupJunction(args)


def download_and_extract(url, args, binFiles=None):
    if binFiles is None:
        f = urllib2.urlopen(url)
        memfile = StringIO()
        memfile.write(f.read())
        memfile.seek(0)
        extractpath = '{loc}\{sw_version}\AutoPython\{bits}_{type}'.format(**vars(args))

        Unbuffered(sys.stdout).write("INFO  : Extracting {0} to {1}\n".format(url, extractpath))
        if args.ext == 'zip':
            with zipfile.ZipFile(file=memfile, mode='r') as zf:
                zf.extractall(path=extractpath)
        else:
            with tarfile.open(fileobj=memfile, mode='r:gz') as tf:
                tf.extractall(path='{loc}/'.format(**vars(args)))
    else:
        binList = ['bin/_swig_pyapi.pyd',
                   'bin/swig_pyapi.py']
        f = urllib2.urlopen(url)
        memfile = StringIO()
        memfile.write(f.read())
        memfile.seek(0)
        extractpath = '{loc}\{sw_version}\AutoPython\{bits}_{type}'.format(**vars(args))

        with zipfile.ZipFile(file=memfile, mode='r') as zf:
            for name in zf.namelist():
                #Unbuffered(sys.stdout).write("INFO  : Found file %s\n" % name)
                if name in binList:
                    Unbuffered(sys.stdout).write("INFO  : Getting {0} from {1} to {2}\n".format(name, url, extractpath))
                    if args.ext == 'zip':
                        zf.extract(name, path=extractpath)


def main(args):
    # Make dir for log output
    logDir = os.path.dirname(args.logFile)
    if not os.path.exists(logDir):
        os.makedirs(logDir)
    # Redirect stdout to our log file.

    sys.stdout = open(args.logFile, 'a')

    global root
    platforms = {'linux2': ('linux', '/opt/python-2.7-{bits}/bin/python'),
                 'sunos5': ('solaris10', '#solaris python path'),
                 'win32':  ('win', 'C:\\Python27\\python.exe')}

    args.platform, python_format = platforms[args.platform]
    args.ext = 'tar.gz' if args.platform != 'win' else 'zip'
    python = python_format.format(**vars(args))

    root = os.path.abspath('{loc}/{sw_version}/AutoPython/{bits}_{type}'.format(**vars(args)))

    if args.py_version == '':
        args.py_version = args.sw_version

    get_client_files(args)

if __name__ == '__main__':
    import argparse

    parser = argparse.ArgumentParser()
    parser.add_argument('--sw_version', default='SW_10_2_186522', help='MarkitWire API version')
    parser.add_argument('--py_version', default='', help='Dev PyAPI Framework version. E.g. SW_10_0_179232')
    parser.add_argument('--bits', type=int, default=32, choices=[32, 64], help='API bitness')
    parser.add_argument('--platform', default=sys.platform)
    parser.add_argument('--loc', default='C:\Clients')
    parser.add_argument('--redo', default='False', choices=['True', 'False'], help='If files exist then delete')
    parser.add_argument('--type', default='API', choices=['API', 'TC'], help='Client type to extract')
    parser.add_argument('--logFile', default='C:\MSTestConfig\GetClientVersion.log', help='path of output log file')

    args = parser.parse_args()
    main(args)
    # exit
