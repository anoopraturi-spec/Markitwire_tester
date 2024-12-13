import sys
import xmlrpclib

name = sys.argv[1]
s = xmlrpclib.ServerProxy('http://localhost:16999')
print 'Creating %s...' % name
entityId = s.createEntity(name)
print ' entity id = %s' % entityId

s.applyOverlays(entityId)

print s.getValidity(entityId)
