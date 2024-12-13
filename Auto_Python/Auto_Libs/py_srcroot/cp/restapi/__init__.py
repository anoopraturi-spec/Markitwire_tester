import cherrypy
import cherrypy.lib.auth_basic
import cherrypy.lib.cptools as cptools
import pyapi.util
import sys
from xml.dom.minidom import parseString

import os
current_dir = os.path.dirname(os.path.abspath(__file__))

sessions = {}
tms_server = None

def getsession():
    """Return a pyapi APITestSession instance for the current session"""
    return sessions[cherrypy.request.login]

def authenticate(realm, username, password):
    """Handle basic http authentication by logging into the api"""
    try:
        session = sessions[username]
    except KeyError:
        session = sessions[username] = pyapi.util.APITestSession(host=tms_server)

    try:
        if session.lh is None:
            session.Login(username, password)
            session._passwd = password
        else: #already logged in
            assert session._passwd == password

        return True
    except Exception, e:
        print e
        return False

def insertStylesheetPI(document, stylesheet_uri):
    """Insert a stylesheet processing instruction into a dom instance"""
    pi = document.createProcessingInstruction("xml-stylesheet", "type='text/xsl' href='%s'" % stylesheet_uri)
    document.insertBefore(pi, document.documentElement)
    return document

class Deal(object):

    def index(self, participant, username):
        xml = getsession().GetActiveDealInfo()
        mtype = cptools.accept(['text/html', 'text/xml'])
        if mtype == 'text/html':
            document = insertStylesheetPI(parseString(xml), '/restapi/stylesheets/active_deal_index.xsl')
            return document.toxml('utf-8')
        else:
            return xml

    def swml(self, participant, username, dvh, version='9999.0'):
        return getsession().DealGetSWML(str(version), str(dvh))

    def swdml(self, participant, username, dvh, version='9999.0'):
        return getsession().DealGetSWDML(str(version), str(dvh))

    def fpml(self, participant, username, dvh, version='4.9'):
        # spot the inconsistency with the other DealGetXML
        # methods. Luckily for restful api users this kind of
        # nonsense is hidden from them
        # FIXME: This call has been removed.
        assert False

    def info(self, participant, username, dvh):
        # FIXME: Use DealGetXML
        return getsession().DealGetInfo(str(dvh))

# Set up the routes dispatcher.
# You need to have routes installed for this to work
# http://routes.groovie.org/
routes_dispatcher = cherrypy.dispatch.RoutesDispatcher()
routes_dispatcher.mapper.explicit = False

routes_dispatcher.connect(None, '/{participant}/{username}/deals', controller=Deal())
routes_dispatcher.connect(None, '/{participant}/{username}/deals/{dvh}', controller=Deal(), action='info')
routes_dispatcher.connect(None, '/{participant}/{username}/deals/{dvh}/{action}', controller=Deal())

class RestAPI(cherrypy.Application):

    def __init__(self, script_name):
        config = {
                '/': {'request.dispatch': routes_dispatcher,
                      'tools.staticdir.root': current_dir,
                      'tools.auth_basic.on': True,
                      'tools.auth_basic.realm': 'Please provide your markitWIRE login credentials',
                      'tools.auth_basic.checkpassword': authenticate,},
                'global': {'server.socket_host': '0.0.0.0',
                           'server.socket_port': 8098,},
                '/static': {'tools.staticdir.on': True,
                            'tools.staticdir.dir': 'static'},
                '/stylesheets': {'tools.staticdir.on': True,
                                 'tools.staticdir.dir': 'stylesheets'},
            }
        cherrypy.Application.__init__(self, None, script_name, config)
