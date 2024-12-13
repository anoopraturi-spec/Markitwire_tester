"""cherrypy app that exposes eserv functionality
"""

import json

import cherrypy

import eserv.eservimpl as the_server

def getServer():
    return the_server

class Entities(object):

    def create(self, entityTypeName):
        return json.dumps(getServer().createEntity(str(entityTypeName)))

    def createFromSwdml(self, swdml, recipientXml, privateDataXml):
        return json.dumps(getServer().createEntityFromSwdml(str(swdml), str(recipientXml), str(privateDataXml)))

    def index(self):
        retval = ''
        entityIds = getServer().listEntities()
        count = len(entityIds)
        if count == 0:
            retval += 'There are no entities available on this server'
        elif count == 1:
            retval += 'There is one entity available on this server:'
        else:
            retval += 'There are %i entities available on this server:' % count
        for entityId in getServer().listEntities():
            retval += '<br/><a href="static/view.html?entityid=%s&view=%s">%s</a><br/>' % (entityId, 'LFDT', entityId)
        return json.dumps(retval)

    def new(self):
        # TODO: This should probably be in a seperate file
        return """
<html>
    <head>
        <title>
            Create new entity
        </title>
    </head>
    <body>
        <form action="../entities" method="POST">
            Entity type: <input type="text" name="entityTypeName"/>
            <input type="submit"/>
        </form>
    </body>
</html>
"""

    # TODO: Get rid of this horrible code which just echoes the
    # methods in eservimpl
    def delete(self, entityId):
        getServer().deleteEntity(str(entityId))
    def postChange(self, entityId, view, pageId, controlId, snapshot, value):
        return json.dumps(getServer().postChangeEx(str(entityId), str(view), str(pageId), str(controlId), str(value), str(snapshot)))
    def next(self, entityId):
        getServer().nextButton(entityId)
        return json.dumps('')
    def getdiffs(self, s1, s2):
        return json.dumps(getServer().getSnapshotDiffs(str(s1), str(s2)))
    def getSwml(self, entityId):
        return json.dumps(getServer().getSwml(entityId))
    def getSwdml(self, entityId):
        return json.dumps(getServer().getSwdml(entityId))
    def setAttribute(self, entityId, name, value):
        return json.dumps(getServer().setAttribute(entityId, str(name), str(value)))

    def getViewDiffs(self, entityId, view, snapshot, timeout):
        retval = getServer().getViewDiffs(entityId, str(view), snapshot, timeout)
        return json.dumps(retval)
    def getPageDiffs(self, entityId, view, snapshot, timeout):
        retval = getServer().getPageDiffs(entityId, str(view), snapshot, timeout)
        return json.dumps(retval)
    def getControlDiffs(self, entityId, view, page, snapshot, timeout):
        retval = getServer().getControlDiffs(entityId, str(view), str(page), snapshot, timeout)
        return json.dumps(retval)

# You need to have routes installed for this to work
# http://routes.groovie.org/ howvever it's worth it
# because it allows us to do cool stuff
routes_dispatcher = cherrypy.dispatch.RoutesDispatcher()
#routes_dispatcher.mapper.explicit = False

controller = Entities()

# Map uris to bits of python code
routes_dispatcher.connect(None, '/entities',     controller=controller, action="create", conditions=dict(method=['POST']))
routes_dispatcher.connect(None, '/entities/swdml',     controller=controller, action="createFromSwdml", conditions=dict(method=['POST']))
routes_dispatcher.connect(None, '/entities',     controller=controller, action="index",  conditions=dict(method=['GET']))
routes_dispatcher.connect(None, '/entities/new', controller=controller, action="new",    conditions=dict(method=['GET']))

#routes_dispatcher.connect(None, '/entities/:id',       controller=controller, action="delete",     conditions=dict(method=['DELETE']))
routes_dispatcher.connect(None, '/entities/{entityId}/{view}/{pageId}/{controlId}', controller=controller, action="postChange", conditions=dict(method=['POST']))
routes_dispatcher.connect(None, '/entities/{entityId}/attributes/{name}', controller=controller, action="setAttribute", conditions=dict(method=['POST']))
routes_dispatcher.connect(None, '/entities/{entityId}/next',  controller=controller, action="next",       conditions=dict(method=['POST']))
routes_dispatcher.connect(None, '/entities/{entityId}/swml',       controller=controller, action="getSwml",        conditions=dict(method=['GET']))
routes_dispatcher.connect(None, '/entities/{entityId}/swdml',       controller=controller, action="getSwdml",        conditions=dict(method=['GET']))
#routes_dispatcher.connect(None, '/entities/{entityId}/{view}', controller=controller, action="get",        conditions=dict(method=['GET']))
routes_dispatcher.connect(None, '/diffs/{s1}/{s2}',      controller=controller, action="getdiffs",   conditions=dict(method=['GET']))

# diff between snapshot and current for view
routes_dispatcher.connect(None, '/entities/{entityId}/{view}/{snapshot}', controller=controller, action="getPageDiffs", conditions=dict(method=['GET']))
routes_dispatcher.connect(None, '/entities/{entityId}/{view}/{page}/{snapshot}', controller=controller, action="getControlDiffs", conditions=dict(method=['GET']))

# Serves up the dynamic editing view
#routes_dispatcher.connect(None, '/entities/:id/:view/edit', controller=controller, action="view", conditions=dict(method=['GET']))

#routes_dispatcher.connect(None, '/getViewDiffs',    controller=controller, action="getViewDiffs")
#routes_dispatcher.connect(None, '/getPageDiffs',    controller=controller, action="getPageDiffs")
#routes_dispatcher.connect(None, '/getControlDiffs', controller=controller, action="getControlDiffs")
#routes_dispatcher.connect(None, '/postChanges',     controller=controller, action="postChanges")
#routes_dispatcher.connect(None, '/postChanges',     controller=controller, action="postChanges2")

print routes_dispatcher.mapper

config = {
    '/': {
        #'request.dispatch': cherrypy.dispatch.MethodDispatcher()},
        'request.dispatch': routes_dispatcher,
    },
    'global': {
        'server.socket_host': '0.0.0.0',
    },
    '/static': {
        'tools.staticdir.on': True,
        'tools.staticdir.dir': '/home/jkauffman/develop2/dev/dev/tcweb/webclient',
    },
    }

class Tcweb(cherrypy.Application):

    def __init__(self, script_name):
        config = {
            '/': {
                #'request.dispatch': cherrypy.dispatch.MethodDispatcher()},
                'request.dispatch': routes_dispatcher,
            },
            '/static': {
                'tools.staticdir.on': True,
                'tools.staticdir.dir': '/home/jkauffman/develop2/dev/dev/tcweb/webclient',},
            }
        cherrypy.Application.__init__(self, root, script_name, config)

if __name__ == "__main__":
    cherrypy.quickstart(None, '/tcweb', config)

