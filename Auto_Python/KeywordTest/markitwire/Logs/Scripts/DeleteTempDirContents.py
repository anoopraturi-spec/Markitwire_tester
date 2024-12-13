"""
Python Script: Delete contents of %Temp% to reduce usage on VM HDD

Author: Stephen Swannell
"""

import os
import os.path
import shutil

def deleteTemp(hostName):
    try:
        if hostName == '': hostName = os.getenv("COMPUTERNAME")
        tempDir = os.getenv("TEMP")
        markitWireDir = os.path.join(tempDir, "MarkitWire")
        
        print 'Deleting contents of ', markitWireDir, ' for ', hostName
        try:
            shutil.rmtree(markitWireDir)
        except:
            pass
        
        #for f in os.listdir(markitWireDir):
        #    try:
        #        filePath = os.path.join(markitWireDir, f)
        #        if os.path.isfile(filePath):
        #            print 'Deleting file from MarkitWire Temp Dir: %s' % f
        #            os.remove(filePath)
        #    except OSError as e:
        #        pass
    except Exception as e:
        print "Exception: ", e

if __name__ == '__main__':
    deleteTemp("")