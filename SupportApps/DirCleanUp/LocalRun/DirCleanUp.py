__author__ = 'Stephen.Swannell'

import os
import sys
import time
import datetime

directories = {'C:\Logs',
               os.path.join('C:\Docume~1', 'Robot', 'LocalS~1', 'Temp'),
               os.path.join('C:\Users', 'Robot', 'LocalS~1', 'Temp'),
               os.path.join('C:\ALMLogs', 'TDExtendedAPI'),
               os.path.join('C:\ALMLogs', 'Webgate'),
               'C:\WebGateClient',
               'C:\TDExtendedAPI',
               'C:\Temp',
               os.path.join('C:\WINDOWS', 'Temp')}

def makeLogFile():
    logDir = r'C:\MSTestConfig'
    if not os.path.exists(logDir):
        os.makedirs(logDir)
    logFile = os.path.join(logDir, r'DirCleanUp.log')
    return logFile

class OutputRedirector():
    """
    Context manager to re-direct stdout and stderr to a logger file.
    """
    def __init__(self):
        self.logFile = makeLogFile()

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

class DirCleanUp():
    def __init__(self):
        self.secondsInADay = 24 * 60 * 60
        self.hourForFileDeletion = 48
        self.now = time.time()

    def getTimestamp(self, fomrat='%d-%m-%Y %H:%M:%S'):
        return datetime.datetime.fromtimestamp(time.time()).strftime(fomrat)

    def IsFileOldEnough(self, fileN):
        if (os.path.isfile(fileN)):
            if (os.stat(fileN).st_mtime < self.now - (float(self.hourForFileDeletion)/float(24)) * self.secondsInADay):
                print 'Detected old file: %s' % (fileN)
                return True
        return False

    def DeleteFile(self, dirN, fileN):
        if self.IsFileOldEnough(os.path.join(dirN, fileN)):
            print 'Deleting file: %s' % os.path.join(dirN, fileN)
            try:
                os.system('DEL /F /S /Q "%s"' % os.path.join(dirN, fileN))
            except Exception, e:
                print e

    def IsDirEmpty(self, dirN):
        if os.path.isdir(dirN) and os.listdir(dirN)==[]:
            return True
        return False

    def DeleteEmptyDir(self, dirN):
        if self.IsDirEmpty(dirN):
           print "Deleting empty directory: %s" % (dirN)
           os.system(r'RD /S /Q "%s"' % (dirN))

    def runDirCleanUp(self):
        with OutputRedirector():
            print '-'*100
            print 'Starting file deletion at: %s' % (self.getTimestamp())
            for delDir in directories:
                print 'Processing directory: %s' % delDir
                for (dirpath, dirnames, filenames) in os.walk(delDir):
                    for fileN in filenames:
                        self.DeleteFile(dirpath, fileN)

if __name__ == '__main__':
    runCleanUp = DirCleanUp()
    runCleanUp.runDirCleanUp()