"""Deployment script for tcweb & restful api, based on script taken
from cherrypy docs.
"""

import os

import cherrypy

import cp.restapi
import cp.tcweb

def mountapps():
    cherrypy.tree.mount(cp.tcweb.Tcweb('/tcweb'))
    #cherrypy.tree.mount(cp.restapi.RestAPI('/restapi'))

def start():
    cherrypy.config.update({
        'log.error_file': os.path.join(os.path.dirname(__file__), 'site.log'),
        'environment': 'production',
        })
    mountapps()
    cherrypy.engine.start()

def serverless():
    """Start with no server (for mod_python or other WSGI HTTP servers).
        
    You can also use this mode interactively:
    >>> import cpdeploy
    >>> cpdeploy.serverless()
    """
    cherrypy.server.unsubscribe()
    start()

def serve():
    """Start with the builtin server."""
    cherrypy.config.update({'log.screen': True})
    cherrypy.config.update({'server.socket_host': '0.0.0.0'})
    mountapps()
    if hasattr(cherrypy.engine, "signal_handler"):
        cherrypy.engine.signal_handler.subscribe()
    if hasattr(cherrypy.engine, "console_control_handler"):
        cherrypy.engine.console_control_handler.subscribe()
    cherrypy.engine.start()
    cherrypy.engine.block()

if __name__ == "__main__":
    serve()

