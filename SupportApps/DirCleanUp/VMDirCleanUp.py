__author__ = 'Stephen.Swannell'

"""
NOTE:
1. Each process writes to its own log under \\filerc-wyn\robots\ScheduledTaskLogs

"""

from multiprocessing import Process
import os
import logging
from subprocess import *

thisLogger = None

directories = {'pc': ('Logs',
                      os.path.join('Docume~1', 'Robot', 'LocalS~1', 'Temp'),
                      os.path.join('Users', 'Robot', 'LocalS~1', 'Temp'),
                      os.path.join('ALMLogs', 'TDExtendedAPI'),
                      os.path.join('ALMLogs', 'Webgate'),
                      'WebGateClient',
                      'TDExtendedAPI',
                      'Temp',
                      os.path.join('WINDOWS', 'Temp')),
               'filer': ()}

def SetupLogger(id):
    global thisLogger
    thisLogger = logging.getLogger(__name__)
    hdlr = logging.FileHandler(r'\\filerc-wyn\robots\ScheduledTaskLogs\\%i_DirCleanUp.log' % (id))
    formatter = logging.Formatter('%(asctime)s %(levelname)s %(message)s')
    hdlr.setFormatter(formatter)
    thisLogger.addHandler(hdlr)
    thisLogger.setLevel(logging.DEBUG)

def CleanDirectories(pcList, procId):
    global thisLogger
    SetupLogger(procId)
    for pcName in pcList:
        #TODO: C Drive necessary?
        #args = r'C:\Perforce\testing\MarkitWire_QTP\SupportApps\DirCleanUp\DirCleanUp.bat %s %s %s' % (pcName.strip(), "\"%s\"" % (";".join(directories['pc'])), '12')
        args = r'C:\Shares\QTPEnv\MarkitWire_QTP\SupportApps\DirCleanUp\DirCleanUp.bat %s %s %s' % (pcName.strip(), "\"%s\"" % (";".join(directories['pc'])), '12')
        print args
        os.system(args)

def runProcesses(pargs):
    try:
        procs = []
        machines = open(pargs.machineFile).readlines()
        chunks=[machines[x:x+10] for x in xrange(0, len(machines), 10)]
        for chunk in chunks:
            procs.append(Process(target=CleanDirectories, args=(chunk, len(procs)+1)))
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



