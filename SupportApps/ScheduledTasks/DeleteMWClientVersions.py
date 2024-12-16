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
    hdlr = logging.FileHandler(r'\\filerc-wyn\robots\ScheduledTaskLogs\\%i_DeleteMWVersions.log' % (id))
    formatter = logging.Formatter('%(asctime)s %(levelname)s %(message)s')
    hdlr.setFormatter(formatter)
    thisLogger.addHandler(hdlr) 
    thisLogger.setLevel(logging.DEBUG)
        
def DeleteDirStructure(dirToDelete):
    global thisLogger
    thisLogger.info('Deleting contents of directory: %s' % (dirToDelete))
    try:
        def on_rm_error( func, path, exc_info):
            # path contains the path of the file that couldn't be removed
            # let's just assume that it's read-only and unlink it.
            os.chmod( path, stat.S_IWRITE )
            os.unlink( path )
        shutil.rmtree(dirToDelete, onerror=on_rm_error)
    except Exception, e:
        thisLogger.error(e)

def DeleteMWClientVersions(pcName, verList, procId):
    global thisLogger
    SetupLogger(procId)
    basepath = os.path.join('\\\\', pcName, 'C$', 'Clients')
    thisLogger.info('MWClient Version basepath: %s' % (basepath))
    for dir in os.listdir(basepath):
        if dir not in verList:
            DeleteDirStructure(os.path.join(basepath, dir))

def runProcesses(pargs):
    try:
        procs = []
        machines = open(pargs.machineFile).readlines()
        with open(pargs.keepVersionFile) as f:
            keepVers = [line.strip() for line in f]
        for machine in machines:
            procs.append(Process(target=DeleteMWClientVersions, args=(machine.strip(), keepVers, len(procs)+1)))
       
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
    parser.add_argument('--keepVersionFile', default='', help='Full file path to keep client version file')
    
    pargs = parser.parse_args()
    runProcesses(pargs)
    
    
