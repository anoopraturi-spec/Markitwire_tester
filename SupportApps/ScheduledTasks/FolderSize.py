"""
NOTE:
1. Must be run from a VM due to access permissions to the C$ share
2. Each process writes to its own log under \\filerc-wyn\robots\ScheduledTaskLogs

"""

from multiprocessing import Process
import time
import os
import shutil
import logging
import stat

thisLogger = None

def SetupLogger(id):
    global thisLogger
    thisLogger = logging.getLogger(__name__)
    hdlr = logging.FileHandler(r'\\lon7netappdv01-cifs2\robots\ScheduledTaskLogs\\%i_FolderSize.log' % (id))
    formatter = logging.Formatter('%(asctime)s %(levelname)s %(message)s')
    hdlr.setFormatter(formatter)
    thisLogger.addHandler(hdlr) 
    thisLogger.setLevel(logging.DEBUG)

def get_size(start_path):
    total_size = 0
    for dirpath, dirnames, filenames in os.walk(start_path):
        for f in filenames:
            fp = os.path.join(dirpath, f)
            total_size += os.path.getsize(fp)
    return total_size

def GetDirectorySize(dirToSize):
    global thisLogger
    try:
        thisLogger.info('Size of directory: %s [%s]' % (dirToSize, get_size(dirToSize)))
    except Exception, e:
        thisLogger.error(e)

def VMDirSize(pcList, procId):
    global thisLogger
    SetupLogger(procId)
    print pcList
    for pcName in pcList:
        basepath = os.path.join('\\\\', pcName.strip(), 'C$', 'Documents and Settings', 'All Users', 'Application Data', 'Symantec', 'Symantec Endpoint Protection', '12.1.1000.157.105', 'Data', 'CmnClnt', 'ccSubSDK')
        GetDirectorySize(basepath)

def runProcesses(pargs):
    try:
        procs = []
        machines = open(pargs.machineFile).readlines()
        chunks=[machines[x:x+10] for x in xrange(0, len(machines), 10)]
        for chunk in chunks:
            procs.append(Process(target=VMDirSize, args=(chunk, len(procs)+1)))
        for p in procs:
            p.start()
        for p in procs:
            p.join()
    except Exception, e:
        print e
        
if __name__ == '__main__':
    import argparse

    parser = argparse.ArgumentParser()
    parser.add_argument('--machineFile', default='', help='Full file path to machine name file')
    
    pargs = parser.parse_args()
    runProcesses(pargs)
    
    
