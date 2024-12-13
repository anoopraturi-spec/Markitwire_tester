"""
Python Script: Delete MarkitWire Client/QTP logs and screenshots from \\filerc-wyn\

Author: Stephen Swannell
"""

import os
import shutil
import os.path, time

try:
    hostName = 'LON14MSTST030' #os.getenv("COMPUTERNAME")
    secondsinaday = 24 * 60 * 60
    daystodelete = 31
 
    def olderthan(days,ftime):
        return (ftime < (time.time() - days * secondsinaday))

    #           File Path to delete                                                 Print Statement
    paths = [( '\\\\lon7netappdv01-cifs2\\robots\\Logs\\' + hostName + '\\ClientLogs',        'Deleting old Client logs: %s'),
             ( '\\\\lon7netappdv01-cifs2\\robots\\Logs\\' + hostName + '\\QTPLogs',           'Deleting old QTP Logs: %s'),
             ( '\\\\lon7netappdv01-cifs2\\robots\\Logs\\' + hostName + '\\QTPScreenshots\\',  'Deleting old QTP Screenshots: %s'),
             ( '\\\\lon7netappdv01-cifs2\\robots\\QTPScreenshots\\' + hostName,               'Deleting old old QTP Screenshots: %s') ]

    for path in paths:
        sourcePath, printMsg = path

        for f in os.listdir(sourcePath):
            filePath = os.path.join(sourcePath, f)
            if (os.path.isfile(filePath)) and (olderthan(daystodelete, os.stat(filePath).st_mtime)):
                print printMsg % f
                os.remove(filePath)
            
except:
    print "uh-oh"