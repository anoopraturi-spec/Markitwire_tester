import factory, process

def get_algebraic_protocols():
    """Return all supported algebraic protocol specifications.

    Returns supported protocols as names e.g. direct, brokered, novation..
    If you want to fetch the protocol, you need to create the uri algebra:direct etc."""
    return factory.get_algebraic_protocols()

class Process(object):
    """User-friendly protocol class to be used as chatviz agreed api.

    The process.Process and its descendants contain lots of intermediate objects needed principally for calculating projections. However, all you need most of the time is the hierarchical structure and an graph to render. We keep the object to be drawn in the PG attribute and the original process in P.

    An additional piece of ugliness is that usually you want the view to decide the numbers on nodes, but not if you are working with xml (it would be really confusing to have the numbers change on you). However, even if you are working with xml you should renumber if you have projected or minimised as these operations will have renumbered anyway."""

    def __init__(self, uri = None, parent = None, name = None, project = False):

        assert uri or parent and name

        # self.P holds the protocol structure
        # self.PG holds what we are going to actually draw

        self.project = project

        if uri:
            self.parent = None
            self.P, self.path, self.source, self.view_name = factory.create(uri)

            if project:
                self.PG = self.P.project()
            else:
                self.PG = process.generate(self.P)

        else:
            self.parent = parent
            self.P = self.parent.P.history[name].original

            self.PG = self.parent.P[name]
            self.view_name = self.parent.view_name
            assert isinstance(self.PG, process.GraphProcess)

            self.path = self.parent.path + [ name ]

        if self.parent:
            self.source = parent.source

        def get_children(P):

            if P.is_leaf():
                return []
            else:
                return [
                    Process(
                        parent = self,
                        name = child,
                        project = self.project) for child in P ]

        self.children = dict((process.P.name, process) for process in get_children(self.P))

        self.S = None
        self.numbering = None

        self.__create_view()

    def __set_PG(self, PG):

        self.PG.G = PG.G
        self.PG.initial = PG.initial
        if self.parent:
            PGp = self.parent.P[self.P.name]
            PGp.G = PG.G
            PGp.initial = PG.initial

    def __create_view(self):

        import view as v

        view = v.get_by_convention(path = self.path, view_name = self.view_name)

        self.S, self.numbering = v.create(self.PG, view)

        node_fun = lambda node: self.numbering[node]

        self.__set_PG(process.transform(self.PG, node_fun = node_fun))

    def get_actions(self):

        G = self.PG.G

        return set(k.name for u,v,k in G.edges_iter(keys=True))

    def get_hierarchy(self):

        hierarchy = [ self ]
        parents = [ self ]
        while parents:
            children = []
            for P in parents:
                children += P.children.values()
            hierarchy += children
            parents = children

        return dict(('.'.join(P.path), P) for P in hierarchy)

    def is_leaf(self):
        return not self.children

    def draw(self, directory = None, suffix = 'dot', file = None):
        """Draw the process.

        file may be either a file handle or a path."""

        if not file:
            directory = directory or self.path[0]
            name = '.'.join(self.path)
            file = '%s/%s.%s' % (directory, name, suffix)

        import view as v

        v.write(self.S, file = file)

    def draw_hierarchy(self, directory = None, suffix = 'dot', file = None, url_fun = None, map_file = None):

        import view as v

        view = v.get_by_convention(path = self.path, source = self.source)

        colormap = view.color.colors

        import pygraphviz as pgv

        A = pgv.AGraph(strict = True, directed = True, name = self.P.name)

        hierarchy = self.get_hierarchy()

        paths = sorted(hierarchy.keys())
        for path in paths:
            process = hierarchy[path]
            name = process.path[-1]
            id = '_'.join(process.path)

            props = { 'label': name }
            if url_fun:
                url = url_fun(process.path)
                props['URL'] = url

            if process is self:
                A.add_node(path, **props)
            else:
                props['fontcolor'] = colormap[path]

                A.add_node(id, **props)
                parent_id = '_'.join(process.path[0:-1])
                A.add_edge(parent_id, id)

        if not file:
            directory = directory or self.path[0]
            name = 'hierarchy'
            file = '%s/%s.%s' % (directory, name, suffix)

        if map_file:
            v.write(A, file = map_file, format = 'cmapx')

        v.write(A, file = file)

    def dump(self, directory = None, file = None, deep = True):

        from xml.etree.ElementTree import ElementTree
        from chat.process.processxml import create_xml_from_protocol

        P = deep and self.P or self.PG

        xprotocol = create_xml_from_protocol(P, self.path, deep = deep)

        if not file:
            directory = directory or self.path[0]
            import os
            if not os.path.isdir(directory):
                os.makedirs(directory)
            name = '.'.join(self.path)
            file = '%s/%s.xml' % (directory, name)

        doc = ElementTree(xprotocol)
        from xml.dom.minidom import parseString
        doc.write(file, encoding = 'UTF-8')

    def minimise(self, deep = False):

        self.PG.minimise()
        self.__set_PG(self.PG)
        self.__create_view()

        if deep:
            for name, process in self.children.iteritems():
                process.minimise(deep = True)

    def include(self, actions, deep = False):
        """Include only the following actions in the protocols."""
        self.__set_PG(process.include(self.PG, actions))
        self.__create_view()

        if deep:
            for name, P in self.children.iteritems():
                P.include(actions, deep = True)

    def exclude(self, actions, deep = False):
        """Exclude the following actions."""
        self.__set_PG(process.exclude(self.PG, actions))
        self.__create_view()

        if deep:
            for name, P in self.children.iteritems():
                P.exclude(actions, deep = True)

    def __getitem__(self, name):

        return self.children[name]

    def __iter__(self):

        return (name for name in self.children)

