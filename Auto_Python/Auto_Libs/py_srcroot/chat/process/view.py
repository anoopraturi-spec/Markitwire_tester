from heapq import heappush, heappop

import pygraphviz as pgv

from state import Equivalent, Comparable

def get_by_convention(path, view_name = 'view'):

    protocol = path[0]

    prefix = 'chat.protocols.'
    temp_view_module = __import__(prefix + protocol + ".view", globals(), locals(), [ view_name ], -1)
    view = temp_view_module.__dict__[view_name]

    return view(path)

def write(agraph, file, format = None):
    import os
    dir = os.path.dirname(file)
    if dir and not os.path.isdir(dir):
        os.makedirs(dir)

    if file.endswith('.dot'):
        agraph.write(file)
    else:
        agraph.draw(file, prog = 'dot', format = format)

class FsaView(object):
    """Look like a finite state automaton."""

    def initial_node_properties(self, node, properties, view_properties):
        view_properties['shape'] = 'doublecircle'

    def terminal_node_properties(self, node, properties, view_properties):
        view_properties['style'] = 'bold'

def View(**kargs):

    return lambda path: ProcessGraphView(path = path, **kargs)

class ColorResolver(object):

    def __init__(self, path, colors):

        self.path = path
        self.colors = colors
        self.cache = {}

    def __call__(self, name):

        if name in self.cache:
            color = self.cache[name]
            return color

        color = self.find(name)
        if not color:
            raise KeyError('Cannot resolve ' + name)
        self.cache[name] = color
        return color

    def find(self, name):

        path = list(self.path)

        while path:
            p = '.'.join(path + [name])
            if p in self.colors:
                return self.colors[p]
            path.pop()
        return None

class ProcessGraphView(FsaView):
    """Look like a process graph."""

    def __init__(self, path, order, colors, weights, role_weight):

        self.path = path
        self.order = order
        self.color = ColorResolver(path, colors)
        self.colors = colors
        self.weights = weights
        self.role_weight = role_weight

    def terminal_node_properties(self, node, properties, view_properties):

        if properties['terminal'] != 'good':
            view_properties['style'] = 'filled,bold'
            view_properties['fillcolor'] = 'grey'
        else:
            view_properties['style'] = 'bold'

    def arrow_properties(self, process, arrow, view_properties):

        action = arrow.action.name
        role = arrow.action.sender
        view_properties['label'] = action

        weight = self.weights[action]

        view_properties['color'] = self.color(role)
        if role not in process.interior:
            view_properties['style'] = 'dashed'
        else:
            weight += self.role_weight

        view_properties['weight'] = str(weight)

    def terminal_group_properties(self, view_properties):

        view_properties['rank'] = 'same'

    def color(self, name):
        return self.color(name)

class Order(object):

    def __init__(self, roles, actions):

        self.role_order = dict((role, i) for i, role in enumerate(roles))
        self.action_order = dict((action, i) for i, action in enumerate(actions))

    def less(self, arrow1, arrow2):

        if self.action_order[arrow1.action.name] < self.action_order[arrow2.action.name]:
            return True

        if self.action_order[arrow1.action.name] > self.action_order[arrow2.action.name]:
            return False

        if arrow1.source < arrow2.source:
            return True

        if arrow1.source > arrow2.source:
            return False

        if self.role_order[arrow1.action.sender] < self.role_order[arrow2.action.sender]:
            return True

        if self.role_order[arrow1.action.sender] > self.role_order[arrow2.action.sender]:
            return False

        if arrow2.target < arrow2.target:
            return True

        return False

class Arrow(Equivalent, Comparable):

    def __init__(self, order, source, target, action, properties):
        self.order = order
        self.source = source
        self.action = action
        self.target = target
        self.properties = properties
        self.__tuple = (source, target, action)

    def __eq__(self, other):

        return self.source == other.source and self.action == other.action and self.target == other.target

    def __lt__(self, other):
        return self.order.less(self, other)

    def __hash__(self):
        return hash(self.__tuple)

class GraphBuilder(object):

    def __init__(self, process, view):

        self.process = process
        self.view = view

        self.A = pgv.AGraph(strict = False, directed = True)

        self.arrows = []
        self.node_index = {}

        self.node_properties = {}
        self.arrow_properties = {}
        self.terminal_group_properties = {}
        self.initialise()

    def initialise(self):
        self.create_node_properties()
        self.create_arrows()
        self.create_arrow_properties()
        self.create_initial_node_properties()
        self.create_terminal_node_properties()
        self.create_terminal_group_properties()
        self.create_agraph()

    def create_node_properties(self):
        for node in self.process.G.nodes_iter():
            self.node_properties[node] = {}

    def create_arrows(self):

        index = 0
        arrows = []

        def add(source, index, arrows):
            if source in self.node_index:
                return index

            self.node_index[source] = index
            for _, t, action, props in self.process.G.edges(source, keys=True, data=True):
                arrow = Arrow(
                    order = self.view.order,
                    source = source,
                    target = t,
                    action = action,
                    properties = props)

                heappush(arrows, arrow)

            return index + 1

        def take(index, arrows):
            arrow = heappop(arrows)
            self.arrows.append(arrow)
            if arrow.target not in self.node_index:
                index = add(arrow.target, index, arrows)
            return index

        index = add(self.process.initial, index, arrows)

        while arrows:
            index = take(index, arrows)

    def create_arrow_properties(self):
        for arrow in self.arrows:
            view_properties = {}
            self.arrow_properties[arrow] = view_properties
            self.view.arrow_properties(self.process, arrow, view_properties)

    def create_initial_node_properties(self):

        node = self.process.initial
        props = {}
        self.view.initial_node_properties(node, props, self.node_properties[node])

    def create_terminal_node_properties(self):

        for node, props in self.process.terminals(data=True):
            self.view.terminal_node_properties(node, props, self.node_properties[node])

    def create_terminal_group_properties(self):

        terminals = self.process.terminals()
        if len(list(terminals)) > 1:
            self.view.terminal_group_properties(self.terminal_group_properties)

    def create_agraph(self):

        def transform(node):
            return self.node_index[node]

        # Ian wants to view graphs as having 2 types of terminal
        # node - good and bad - and also for these to be plotted at the same
        # rank. That is causing issues so the following is bit hacky
        # if there are more than 2 terminal nodes we give up on trying to rank them.

        terminals = set([ node for node in self.process.terminals() ])
        nonterminals = [ node for node in self.process.G.nodes_iter() if node not in terminals ]
        tran_terminals = [ transform(node) for node in terminals ]

        A = self.A

        if len(terminals) <= 2:
            B = self.A.add_subgraph(
                tran_terminals, name = 'terminals', **self.terminal_group_properties)
        else:
            B = A

        for node in nonterminals:
            A.add_node(transform(node), **self.node_properties[node])
        for node in terminals:
            B.add_node(transform(node), **self.node_properties[node])

        for arrow in self.arrows:
            A.add_edge(transform(arrow.source), transform(arrow.target), **self.arrow_properties[arrow])

def create(process, view):

    gb = GraphBuilder(process, view)

    return gb.A, gb.node_index


