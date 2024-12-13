import xmlrpclib

s = xmlrpclib.ServerProxy('http://localhost:16999')
print s.listEntities()

