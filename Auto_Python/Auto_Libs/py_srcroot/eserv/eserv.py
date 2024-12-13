from SimpleXMLRPCServer import SimpleXMLRPCServer
from SocketServer import ThreadingMixIn

import traceback

import eservimpl
trace = eservimpl._trace

# Server config
hostname = 'localhost'
port = 16999

# Define a simple XMLRPC server which handles requests in seperate
# threads
class MyXMLRPCServer(ThreadingMixIn, SimpleXMLRPCServer): pass

# Implement server side exception handling
class ExceptionHandlingWrapper(object):

    def __init__(self, module):
        self.module = module

    def _dispatch(self, method, args):
        trace('Wrapper calling %s%s' % (method, args))
        try:
            retval = getattr(self.module, method)(*args)
            trace('Returning from %s: %s' % (method, str(retval)))
            return retval
        except:
            traceback.print_exc()

if __name__ == "__main__":
    # Create XMLRPC server
    trace('Creating server @ %s:%i' % (hostname, port))
    server = MyXMLRPCServer((hostname, port),
        allow_none=True)

    server.register_introspection_functions()

    server.register_instance(ExceptionHandlingWrapper(eservimpl))

    trace('Starting server')
    server.serve_forever()

