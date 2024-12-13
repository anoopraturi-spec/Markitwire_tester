"""
Python Script: Copy MarkitWire Client logs to \\filerc-wyn\
08/08/2012: Also uploads ALM Logs to the filer

Author: Stephen Swannell
"""

import os
import shutil
import zipfile

#try:
clientLogPath = os.getenv("SW_TRACE_FILE") if os.environ.has_key("SW_TRACE_FILE") else r"C:\Logs"
hostName = os.getenv("COMPUTERNAME")

def _mkdirIfNotExist(path):
    if not os.path.isdir(destPath):
        os.makedirs(destPath)

#               Source Path                  Destination Path
UploadPaths = [(clientLogPath,               '\\\\lon7netappdv01-cifs2\\robots\\Logs\\' + hostName + '\\ClientLogs'),
               (r'C:\ALMLogs\TDExtendedAPI', '\\\\lon7netappdv01-cifs2\\robots\\Logs\\' + hostName + '\\ALMLogs\\TDExtendedAPI'),
               (r'C:\ALMLogs\Webgate',       '\\\\lon7netappdv01-cifs2\\robots\\Logs\\' + hostName + '\\ALMLogs\\Webgate')]
        
        
def _delete_file(filename):
    try:
        os.remove(filename)
        print '---Deleted {filename}'.format(filename=filename)
    except WindowsError as e:
        print '{filename} could not be deleted'.format(filename=filename)

        
def _copyAndDeleteFiles(srcPath, destPath):
    if not os.path.isdir(srcPath):
        print '{srcPath} does not exist'.format(srcPath=srcPath)
        return
        
    _mkdirIfNotExist(destPath)
    #loop through all files in the directory
    sourceFiles = os.listdir(srcPath)
    for files in sourceFiles:    
        #compute current (old) & new file locations
        oldLoc = os.path.join(srcPath, files)
        
        if files[-4:] == '.zip':
            _delete_file(oldLoc)
            continue
            
        oldLocZip = os.path.join(srcPath, files + '.zip')
        newLocZip = os.path.join(destPath, files + '.zip')
        with zipfile.ZipFile(oldLocZip, 'w', zipfile.ZIP_DEFLATED) as myzip:
            myzip.write(oldLoc)
    
        if os.path.isfile(newLocZip):
            print '***File {newLocZip} exists. Not overwriting.'.format(newLocZip=newLocZip)
        else:
            shutil.copy2(oldLocZip, newLocZip)
            print '+++File {oldLocZip} copied to {newLocZip}'.format(oldLocZip=oldLocZip, newLocZip=newLocZip)
        
        _delete_file(oldLoc)
        
        _delete_file(oldLocZip)

##########################################################################
# Upload All Logs
##########################################################################
for srcPath, destPath in UploadPaths:
    _copyAndDeleteFiles(srcPath, destPath)
    
#except Exception as e:
#    print "!!!An exception occurred during Upload of Log files: " + e.message