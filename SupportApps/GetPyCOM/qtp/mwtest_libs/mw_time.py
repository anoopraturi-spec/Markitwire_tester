''' Script: mw_time
'''

import datetime, time

def getTimestamp(fomrat='%Y-%m-%d %H:%M:%S'):
    return datetime.datetime.fromtimestamp(time.time()).strftime(fomrat)

def getLastUpdateTime():
    ''' returns a timestamp for now in the format needed to OR XML
    '''
    return datetime.datetime.fromtimestamp(time.time()).strftime('%a, %b %d, %Y %H:%M:%S')

def delayFor(delay, show=False):
    if show: print 'sleeping for %s' % str(delay)
    time.sleep(delay)