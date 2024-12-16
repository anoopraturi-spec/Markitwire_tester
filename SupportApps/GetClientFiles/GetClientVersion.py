#!/usr/bin/env python
''' Get pyapi dependencies and setup junction '''
'''
Need to get swig files from sw_version file - SW_9_2A_154890_pyapi_win_32.zip - extract all files in bin folder
'''
import urllib2
import tarfile
import zipfile
import sys, os, io
import shutil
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

def setupJunction(location):
    # 5. junction
    junction_exe = os.path.join('M:\MarkitWire_QTP', 'SupportApps', 'Junction', 'junction.exe')
    junction_subst = r'C:\PyCOM'
    Unbuffered(sys.stdout).write("INFO  : Setting up junction from %s to %s\n" % (junction_subst, location))
    call([junction_exe, '-d', junction_subst])
    p = Popen([junction_exe, junction_subst, location])
    ret = p.wait()

def copytree(src, dst):
    names = os.listdir(src)
    
    if not os.path.isdir(dst):
        os.makedirs(dst)

    for name in names:
        srcname = os.path.join(src, name)
        dstname = os.path.join(dst, name)
        if os.path.isdir(srcname):
            # Copy Folder
            copytree(srcname, dstname)
        else:
            try:
                shutil.copy2(srcname, dstname)
            except IOError:
                os.chmod(dstname, stat.S_IWRITE)
                shutil.copy2(srcname, dstname)
                os.chmod(dstname, stat.S_IWRITE)
            finally:
                os.chmod(dstname, stat.S_IWRITE)
            
def getLatestPyCOMFiles(location):
    # 3. pycom files
    pycom_base = r'M:\MarkitWire_QTP\SupportApps\GetPyCOM\qtp'
    pycom_dest = os.path.join(location, 'qtp')
    Unbuffered(sys.stdout).write("INFO  : Getting PyCOM run files from dir %s\n" % (pycom_base))
    Unbuffered(sys.stdout).write("INFO  : Copying PyCOM run files to dir %s\n" % (pycom_dest))
    copytree(pycom_base, pycom_dest)

def build_sw_api_h_file(location):
    # 4. sw_api.h
    pycp_cppexe = 'c:\python27\pycparser-2.04\utils\cpp.exe'
    sw_api_src = os.path.join(location, 'sw_api_inc', 'sw_api.h')
    sw_api_dst = os.path.join(location, 'qtp', 'sw_api.h')
    Unbuffered(sys.stdout).write("INFO  : Parsing %s with output at %s\n" % (sw_api_src, sw_api_dst))
    p = Popen([pycp_cppexe, sw_api_src, sw_api_dst], cwd=os.path.join(location, 'sw_api_inc'))
    ret = p.wait()

def get_client_files(args):
    Unbuffered(sys.stdout).write("\n" + "-"*60 + "\n")
    Unbuffered(sys.stdout).write("INFO  : Configuring Client Files for version: {sw_version}\n".format(**vars(args)))
    Unbuffered(sys.stdout).write("INFO  : Collating all files in : {loc}\{sw_version}\n".format(**vars(args)))

    # If client version dir exists and args.redo = 'True' then delete
    if args.type == 'API':
        location = os.path.join(args.loc, args.sw_version, '{bits}_{type}_{style}'.format(bits=args.bits, type=args.type, style=args.style))
    else:
        location = os.path.join(args.loc, args.sw_version, '{bits}_{type}'.format(bits=args.bits, type=args.type))
    
    if os.path.exists(location):
        if args.redo == 'True':
            Unbuffered(sys.stdout).write("INFO  : Path already exists. Deleting contents before continuing..\n")
            os.chmod(location, stat.S_IWUSR)
            os.system('rmdir /S /Q \"{location}\"'.format(location=location))
        else:
            Unbuffered(sys.stdout).write("INFO  : Directory structure exists. NOT recreating but am getting latest PyCOM.\n")
            if args.type == 'API':
                getLatestPyCOMFiles(location)
                build_sw_api_h_file(location)
                setupJunction(location)
            return True

    if args.type == 'API':
        # 1. swapi and pyapi files
        base = 'file:////lon7netappdv01-cifs1/builds$/candidates/{sw_version}/'.format(**vars(args))
        
        if args.style == 'THIN':
            api_files = '{sw_version}_http_api_{platform}_{bits}.{ext}'.format(**vars(args))
        else:
            api_files = '{sw_version}_api_{platform}_{bits}.{ext}'.format(**vars(args))
            
        pyapi_files_alternate = '{sw_version}_pyapi_{platform}_{bits}.{ext}'.format(**vars(args))

        py_base = 'file:////lon7netappdv01-cifs1/builds$/candidates/{py_version}/'.format(**vars(args))
        pyapi_files = '{py_version}_pyapi_{platform}_{bits}.{ext}'.format(**vars(args))

        Unbuffered(sys.stdout).write("INFO  : Getting SWAPI files from file {s}\n".format(s=api_files))
        download_and_extract(base + api_files, args.ext, args.type, args.sw_version, args.loc, location)
        
        Unbuffered(sys.stdout).write("INFO  : Getting PYAPI files from file {s}\n".format(s=pyapi_files))
        download_and_extract(py_base + pyapi_files, args.ext, args.type, args.sw_version, args.loc, location)
        
        # Only need to do this is versions differ
        if args.py_version != args.sw_version:
            Unbuffered(sys.stdout).write("INFO  : Getting BIN files from file %s\n" % (pyapi_files_alternate))
            download_and_extract(base + pyapi_files_alternate, args.ext, args.type, args.sw_version, args.loc, location, True)

        #Create qtp dir
        qtp_dir ='{location}\qtp'.format(location=location)
        Unbuffered(sys.stdout).write("INFO  : Creating qtp dir at: %s\n" % (qtp_dir))
        if not os.path.exists(qtp_dir):
            os.makedirs(qtp_dir)
        
        # 2. pyapi.ini file
        pyapi_ini_base = r'M:\MarkitWire_QTP\SupportApps\GetPyCOM\qtp\pyapi.ini'
        Unbuffered(sys.stdout).write("INFO  : Getting pyapi configuration files from file %s\n" % (pyapi_ini_base))
        pyapi_ini_locs = ['{location}\\py_srcroot'.format(location=location),
                          '{location}\\bin'.format(location=location)]
        for p in pyapi_ini_locs:
            Unbuffered(sys.stdout).write("INFO  : Copying to %s\n" % (p))
            shutil.copy(pyapi_ini_base, p)
        
        # 3. pycom files
        try:
            getLatestPyCOMFiles(location)
        except Exception as e:
            Unbuffered(sys.stdout).write("ERROR  : {}\n".format(e.message))
                
        # 4. sw_api.h
        build_sw_api_h_file(location)
        
        setupJunction(location)

    elif args.type == 'TC':
        # 6. trader client
        base = 'file:////lon7netappdv01-cifs1/builds$/candidates/{sw_version}/'.format(**vars(args))
        
        file_format = '{sw_version}_client_{platform}_{bits}.{ext}'.format(**vars(args))

        Unbuffered(sys.stdout).write("INFO  : Getting Internal Client files from file %s\n" % file_format)
        download_and_extract(base + file_format, args.ext, args.type, args.sw_version, args.loc, location)

def download_and_extract(url, ext, type_, sw_version, loc, location, binFiles=None):
    if binFiles is None:
        f = urllib2.urlopen(url)
        memfile = StringIO()
        memfile.write(f.read())
        memfile.seek(0)
        
        Unbuffered(sys.stdout).write("INFO  : Extracting %s to %s\n" % (url, location))
        if ext == 'zip':
            if type_ == 'TC':
                # The zip file contains the client files inside a folder which has the name of the client version
                # We only want to get those files
                archive = zipfile.ZipFile(file=memfile, mode='r')
                for file in archive.namelist():
                    if file.startswith(sw_version + '/'):
                        archive.extract(file,path=location)
                
                # Now we want to move the files from 
                # C:\Clients\<client version>\32_TC\<client version>
                # To
                # C:\Clients\<client version>\32_TC
                for filename in os.listdir(os.path.join(location, sw_version)):
                    os.rename(os.path.join(location, sw_version, filename), os.path.join(location, filename))
                
                # And finally delete the client version folder
                # This is so they are stored in the structure expected by the tests
                os.rmdir(location + '/' + sw_version)
            else:
                with zipfile.ZipFile(file=memfile, mode='r') as zf:
                    for n in zf.namelist():
                        if not n.startswith('sample_trades/'):
                            zf.extract(n, path=location)
        else:
            with tarfile.open(fileobj=memfile, mode='r:gz') as tf:
                tf.extractall(path='{loc}/'.format(loc=loc))
    else:
        binList = ['bin/_swig_pyapi.pyd',
                   'bin/runpy.bat',
                   'bin/runpy.sh',
                   'bin/swig_pyapi.py']
        f = urllib2.urlopen(url)
        memfile = StringIO()
        memfile.write(f.read())
        memfile.seek(0)

        with zipfile.ZipFile(file=memfile, mode='r') as zf:
            for name in zf.namelist():
                if name in binList:
                    Unbuffered(sys.stdout).write("INFO  : Extracting file %s from %s to %s\n" % (name, url, location))
                    if ext == 'zip':
                        zf.extract(name, path=location)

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
                 'win32' : ('win', 'C:\\Python27\\python.exe')}

    args.platform, python_format = platforms[args.platform]
    args.ext = 'tar.gz' if args.platform != 'win' else 'zip'
    python = python_format.format(**vars(args))

    root = os.path.abspath('{loc}/{sw_version}/{bits}_{type}_{style}'.format(**vars(args)))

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
    parser.add_argument('--redo', default='False', choices=['True', 'False'], help='If files exist then delete existing')
    parser.add_argument('--type', default='API', choices=['API', 'TC'], help='Client type to extract')
    parser.add_argument('--logFile', default='C:\MSTestConfig\GetClientVersion.log', help='full path of output log file')
    parser.add_argument('--style', default='FAT', choices=['FAT', 'THIN'], help='Api style fat or thin')

    args = parser.parse_args()
    main(args)
    # exit
