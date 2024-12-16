__author__ = 'Stephen.Swannell'

"""
NOTE:
1. Each process writes to its own log under \\filerc-wyn\robots\ScheduledTaskLogs

"""

from multiprocessing import Process
import os
import sys
import time
import subprocess

parentDir = r'C:\Shares\QTPEnv\MarkitWire_QTP'
#parentDir = r'C:\Perforce\Testing\MarkitWire_QTP'

directories = {'C:\Logs',
               os.path.join('C:\Docume~1', 'Robot', 'LocalS~1', 'Temp'),
               os.path.join('C:\Users', 'Robot', 'LocalS~1', 'Temp'),
               os.path.join('C:\ALMLogs', 'TDExtendedAPI'),
               os.path.join('C:\ALMLogs', 'Webgate'),
               'C:\WebGateClient',
               'C:\TDExtendedAPI',
               'C:\Temp',
               os.path.join('C:\WINDOWS', 'Temp')}

def makeLogFile(fileId):
    logDir = r'C:\Logs'
    if not os.path.exists(logDir):
        os.makedirs(logDir)
    logFile = os.path.join(logDir, r'%s_VMDirCleanUp.log' % str(fileId))
    return logFile

class OutputRedirector():
    """
    Context manager to re-direct stdout and stderr to a logger object.
    """
    def __init__(self, procId):
        self.logFile = makeLogFile(procId)

    def getLogFile(self):
        return self.logFile

    def __enter__(self):
        self.stdout_bkup = sys.stdout
        self.stderr_bkup = sys.stderr
        sys.stdout = open(self.logFile, 'a')
        sys.stderr = open(self.logFile, 'a')

    def __exit__(self, exc_type, exc_val, exc_tb):
        if exc_type is None:
            pass
        else:
            print exc_type, exc_val, exc_tb
        sys.stdout = self.stdout_bkup
        sys.stderr = self.stderr_bkup

class VMDirCleanUp():
    def __init__(self):
        pass

    def CleanDirectories(self, pcList, procId):
        with OutputRedirector(procId):
            for pcName in pcList:
                print 'Processing computer: %s' % pcName.strip()
                copyArgs = 'xcopy /z %s \\\\%s\c$\MSTestConfig' % (os.path.join(parentDir, 'SupportApps', 'DirCleanUp', 'VMDirCleanUp.bat'),
                           pcName.strip())
                print copyArgs
                os.system(copyArgs)

                for delDir in directories:
                    print 'Processing directory: %s' % delDir
                    args = '%s \\\\%s -u %s -p %s %s %s >> %s' % (os.path.join(parentDir, 'SupportApps', 'DirCleanUp', 'PSTools', 'PsExec.exe'),
                                                                pcName.strip(),
                                                                pcName.strip() + '\\robot',
                                                                'Machine1',
                                                                'C:\MSTestConfig\VMDirCleanUp.bat',
                                                                delDir,
                                                                makeLogFile(procId) + '_remote.log')
                    print args
                    p = subprocess.Popen(args, shell=True)
                    ret = p.wait()

    def runProcesses(self, pargs):
        try:
            procs = []
            machines = open(pargs.machineFile).readlines()
            chunks=[machines[x:x+10] for x in xrange(0, len(machines), 10)]
            for chunk in chunks:
                procs.append(Process(target=self.CleanDirectories, args=(chunk, len(procs)+1)))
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
    clean = VMDirCleanUp()
    clean.runProcesses(pargs)



