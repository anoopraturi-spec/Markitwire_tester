"""
Python Script: Delete MarkitWire Client/QTP logs and screenshots from \\filerc-wyn\

Author: Nick Walker
"""

import os
import os.path, time

secondsinaday = 24 * 60 * 60
daystodelete = 30
daystodeleteCL = 7
 
def olderthan(days,ftime):
    return (ftime < (time.time() - days * secondsinaday))
try:
    for dirpath, dirnames, filenames in os.walk('\\\\lon7netappdv01-cifs2\\robots\\Logs\\'):
        for f in filenames:
            filePath = os.path.join(dirpath, f)
            if (os.path.isfile(filePath)):
                if (filePath.find("ClientLogs") <> -1) and (olderthan(daystodeleteCL, os.stat(filePath).st_mtime)):
                    print 'Deleting old client log: %s' % filePath
                    os.remove(filePath)
                elif (olderthan(daystodelete, os.stat(filePath).st_mtime)):
                    print 'Deleting old log: %s' % filePath
                    os.remove(filePath)
except:
    print "Python Script Failed"