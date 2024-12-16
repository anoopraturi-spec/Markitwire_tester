__author__ = 'Stephen.Swannell'

from multiprocessing import Process
import os
import logging
import subprocess
import sys

thisLogger = None

def SetupLogger():
    global thisLogger
    thisLogger = logging.getLogger(__name__)
    #logFileName = r'\\filerc-wyn\robots\ScheduledTaskLogs\GetVMFreeSpace.log'
    #logFileName = r'C:\Perforce\testing\MarkitWire_QTP\SupportApps\DirCleanUp\GetVMFreeSpace.log'
    logFileName = r'C:\Shares\QTPEnv\MarkitWire_QTP\SupportApps\DirCleanUp\GetVMFreeSpace.log'
    try:
        os.remove(logFileName)
    except OSError:
        pass

    hdlr = logging.FileHandler(logFileName)
    formatter = logging.Formatter('%(message)s')
    hdlr.setFormatter(formatter)
    thisLogger.addHandler(hdlr)
    thisLogger.setLevel(logging.DEBUG)

def GetFreeSpace(pcFile):
    global thisLogger
    SetupLogger()
    pcList = open(pcFile).readlines()
    for pcName in pcList:
        try:
            ret = 0
            #gfsArgs = r'C:\Perforce\testing\MarkitWire_QTP\SupportApps\DirCleanUp\GetVMFreeSpace.bat %s' % (pcName.strip())
            gfsArgs = r'C:\Shares\QTPEnv\MarkitWire_QTP\SupportApps\DirCleanUp\GetVMFreeSpace.bat %s' % (pcName.strip())
            out = subprocess.check_output(gfsArgs,stderr=subprocess.STDOUT,shell=False)
        except subprocess.CalledProcessError as e:
            ret = e.returncode
            out = e.output
        except Exception, e:
            thisLogger.info('Exception on subprocess %s' % str(e))
            out = str(e)
            ret = 0
        finally:
            thisLogger.info('Available disk space on %s : %s MB' % (pcName.strip(), str(ret)))
    #os.system(r'C:\Perforce\testing\MarkitWire_QTP\SupportApps\DirCleanUp\EmailGetVMFreeSpace.bat "C:\Perforce\testing\MarkitWire_QTP\SupportApps\DirCleanUp\GetVMFreeSpace.log"')
    os.system(r'C:\Shares\QTPEnv\MarkitWire_QTP\SupportApps\DirCleanUp\EmailGetVMFreeSpace.bat "C:\Shares\QTPEnv\MarkitWire_QTP\SupportApps\DirCleanUp\GetVMFreeSpace.log"')

if __name__ == '__main__':
    import argparse

    parser = argparse.ArgumentParser()
    parser.add_argument('--machineFile', default='', help='Full file path to machine name file')

    pargs = parser.parse_args()
    GetFreeSpace(pargs.machineFile)



