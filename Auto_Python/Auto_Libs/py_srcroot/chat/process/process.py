import networkx as nx
from state import Tuplet, Comparable, Notification
import graph

class Action(Tuplet):

    def __init__(self, name, sender):

        self.name = name
        self.sender = sender

        if self.__class__ == Action:
            self.post_initialise()

class Process(object):

    def __init__(self, name, initial, interior):

        self.name = name
        self.initial = initial
        self.interior = interior

    def project(self):
        raise NotImplementedError, 'Pruning is only defined on protocols'

    def transitions(self):
        """Process->{ Action: (Process, Receivers)"""
        raise NotImplementedError

    def terminal(self):
        """Process->None or Process->str

        Return the terminal type if the process is terminal."""
        raise NotImplementedError

    def is_output(self, action):
        return action.sender in self.interior

    def is_input(self, action):
        return action.sender not in self.interior

    def is_leaf(self):

        return True

class GraphProcess(Process, Comparable):

    def __init__(self, name, initial, interior = None, G = None):

        if not interior:
            interior = set([name])

        Process.__init__(self, name, initial, interior)

        if not G:
            self.G = nx.MultiDiGraph(name = name)
            self.G.add_node(initial)
        else:
            self.G = G
        self.__tuple = (initial, G)

    def minimise(self):
        self.G, self.initial = graph.minimise(self.G, self.initial)

    def transitions(self):

        def make_process(initial):
            return GraphProcess(
                name = self.name,
                initial = initial,
                interior = self.interior,
                G = self.G)

        trans = {}
        for s,t,k,d in self.G.edges_iter(self.initial, keys=True, data=True):
            trans[k] = (make_process(t), set(d['receivers']))
        return trans

    def __hash__(self):
        return hash(self.__tuple)

    def __eq__(self, other):
        return self.__tuple == other.__tuple

    def __lt__(self,other):
        return self.__tuple < other.__tuple

    def terminal(self):

        return self.G.node[self.initial].get('terminal')

    def add_state(self, state, terminal = None):

        if terminal:
            self.G.add_node(state, terminal = terminal)
        else:
            self.G.add_node(state)

    def add_transition(self, source, target, action, receivers, data = None, notifications = None):

        if not data:
            data = {}
        data['receivers'] = receivers

        if notifications:
            for n in notifications:
                assert type(n) == Notification
            data['notifications'] = notifications
            
        self.G.add_edge(source, target, key = action, **data)

    def terminals(self, data=False):

        for n,d in self.G.nodes_iter(data=True):
            kind = d.get('terminal')
            if kind:
                if data:
                    yield (n, d)
                else:
                    yield n

    def graph(self):
        return self.G

def join_processes(P1, P2, name, term_type = 'good'):
    """Join the terminals or one process to the initial of another."""

    def to_graph_process(P):

        if not isinstance(P, Process):
            P = P.to_process(name)
        if not isinstance(P, GraphProcess):
            P = generate(P)

        return P

    P1 = to_graph_process(P1)
    P2 = to_graph_process(P2)

    def is_right_type(d):
        return d.get('terminal') == term_type

    terminals1 = set([ t for t,d in P1.terminals(data=True) if is_right_type(d)])
    assert terminals1
    #if not terminals1:
    #    return P1

    G1, mapping1 = graph.convert_nodes_to_numbers(P1.G)
    initial1 = mapping1[P1.initial]

    G2, mapping2 = graph.convert_nodes_to_numbers(P2.G, max(G1.nodes_iter()) + 1)

    P = GraphProcess(
        name = name,
        initial = initial1)

    G = P.G

    for u,d in G1.nodes_iter(data=True):
        if d.get('terminal') == term_type:
            d = dict(d)
            del d['terminal']
        G.add_node(u,d)

    for u,d in G2.nodes_iter(data=True):
        G.add_node(u,d)

    def add_edges(H):

        for u,v,k,d in H.edges_iter(keys=True, data=True):
            G.add_edge(u,v,k,d)

    add_edges(G1)
    add_edges(G2)

    def connect(m, n):

        # move
        for u,v,k,d in G.edges_iter(n, keys=True, data=True):
            G.add_edge(m, v, k, d)

        back = []

        for u2,v2,k2,d2 in G.edges_iter(keys=True, data=True):
            if v2 == n:
                back.append((u2, m, k2, d2))

        for u,v,k,d in back:
            G.add_edge(u,v,k,d)

    initial2 = mapping2[P2.initial]

    terminals1 = [mapping1[term] for term in terminals1]

    for terminal in terminals1:

        connect(terminal, initial2)

    G.remove_node(initial2)

    return P

class NondeterminismError(Exception):

    pass

def assert_deterministic(P):
    """Check that a graph process is deterministic."""

    if not graph.is_deterministic(P.G):
        pass
        #raise NondeterminismError()

def generate(P):
    """Create a graph process from an abstract process."""

    GP = GraphProcess(name = P.name, initial = P.initial, interior = P.interior)

    boundary = set([P.initial])
    processes = { P.initial: P }
    states = set()

    while boundary:

        next_gen = set()
        for source in boundary:
            P = processes[source]
            term = P.terminal()
            if term:
                GP.add_state(P.initial, terminal = term)
            initial = P.initial
            for action, (Q, receivers) in P.transitions().iteritems():
                next_gen.add(Q.initial)
                processes[Q.initial] = Q
                GP.add_transition(initial, Q.initial, action, receivers)

        states.update(boundary)
        boundary = next_gen.difference(states)

    return GP

class Mode(object):
    OUT = 'out'
    IN = 'in'

class NettedAction(Action):

    def __init__(self, P, interior, name, sender, receivers, mode):

        Action.__init__(self, name, sender)
        self.interior = interior
        self.processes = { P.name: P }
        self.recs = receivers
        self.mode = mode

    def __iadd__(self, other):
        self.processes.update(other.processes)

        if self.mode is other.mode:
            self.recs |= other.recs
        else:
            if self.mode is Mode.OUT:
                self.recs -= other.recs
            else:
                self.mode = Mode.OUT
                self.recs = other.recs - self.recs
        return self

    def is_output(self):
        return self.mode is Mode.OUT

    def is_blocked(self):

        if self.is_output():
            return bool(self.recs & self.interior)
        else:
            return self.sender in self.interior

    def receivers(self):

        # when we ask for receivers we should
        # be at a point where the following invariants hold

        if self.mode is Mode.OUT:
            assert self.sender in self.interior
        else:
            assert self.recs <= self.interior, 'receivers: %s, interior: %s, action: %s' % (self.recs, self.interior, self)
        if self.is_blocked():
            return None

        return self.recs

    def __repr__(self):

        repr =  'NettedAction('
        repr += 'name=%s' % self.name
        repr += ',sender=%s' % self.sender
        repr += ',mode=%s' % self.mode
        repr += ',interior=%s' % self.interior
        repr += ',receivers='
        repr += self.recs.__repr__()
        repr += ')'
        return repr

class Protocol(Process, Tuplet):

    class History(object):

        def __init__(self, original, generated):

            self.original = original
            self.generated = generated

    def __init__(self,
                 name,
                 interior = None,
                 history = None,
                 **processes):

        Tuplet.__init__(self)

        if history == None:
            history = {}

        for role, P in processes.iteritems():
            A = P
            if not isinstance(P, GraphProcess):
                if hasattr(P, 'to_process'):
                    P = P.to_process(role)
                GP = generate(P)
                A = abstract(GP, role)
                history[role] = Protocol.History(P, GP)

            # this is to cover the case where protocol
            # generated from xml
            if role not in history:
                history[role] = Protocol.History(P, P)

            setattr(self, role, A)

        if self.__class__ == Protocol:
            self.post_initialise()

        if not interior:
            interior = set(role for role in self)

        self.history = history

        Process.__init__(self, name = name, initial = self, interior = interior)

    def is_leaf(self):

        return False

    def children(self):

        return [ self.history[role].original for role in self ]

    def project(self):

        parent = generate(self)
        self.project_through_hierarchy(parent)
        return parent

    def project_through_hierarchy(self, parent):

        for role in self:

            history = self.history[role]

            projected = project(parent, role)
            #setattr(history, 'projected', projected)

            generated = history.generated
            #setattr(history, 'orig_gen', generated)

            proj_nodes = projected.G.number_of_nodes()
            gen_nodes = generated.G.number_of_nodes()

            generated = trace_through_abstraction(projected, generated)
            #setattr(history, 'traced', generated)

            history.generated = generated
            self[role] = abstract(generated, role)

            original = self.history[role].original
            if not original.is_leaf():
                original.project_through_hierarchy(generated)

    def minimise(self):
        assert False
        for P in self.processes.values():
            P.minimise()

    def transitions(self):

        def net(nets, action, P, role, receivers, mode):

            na = NettedAction(P, self.interior, action.name, action.sender, receivers, mode)
            if action in nets:
                nets[action] += na
            else:
                nets[action] = na

        nets = {}

        for role in self:
            P = self[role]
            transitions = P.transitions()

            for action, (Q, receivers) in transitions.iteritems():
                if action.sender == role:
                    mode = Mode.OUT
                else:
                    mode = Mode.IN

                net(nets, action, Q, role, receivers, mode)

        def make_protocol(changed_processes):
            new_processes = dict((role, self[role]) for role in self)
            new_processes.update(changed_processes)

            assert all ([ isinstance(p, GraphProcess) for p in new_processes.values() ]), new_processes
            return Protocol(
                name = self.name,
                interior = self.interior,
                history = self.history,
                **new_processes)

        transitions = {}

        for action, netted in nets.iteritems():

            receivers = netted.receivers()
            if receivers != None:
                assert action not in transitions
                transitions[action] = (make_protocol(netted.processes), receivers)

        return transitions

    def terminal(self):
        """What terminal do you return for a product?

        This is only really going to work if we can compose terminals or rank them.
        For now hardcode a ranking.
        """
        terms = [ self[role].terminal() for role in self ]
        if 'bad' in terms:
            return 'bad'
        elif 'good' in terms:
            return 'good'
        else:
            return None

def filter_process(process, filter = lambda s,t,action,data: True):
    P = GraphProcess(
        name = process.name,
        initial = process.initial,
        interior = process.interior)
    P.G = graph.filter(process.G, process.initial, filter)
    return P

def filter(P, filter):

    if P.is_leaf():
        if not isinstance(P, GraphProcess):
            P = generate(P)
        return filter_process(P, filter = filter)
    else:
        processes = {}
        for name in P:
            processes[name] = filter_process(P[name], filter = filter)

        return Protocol(name = P.name, **processes)

def exclude(P, actions):
    actions = set(actions)
    return filter(P, lambda s,t,action,data: action.name not in actions)

def include(P, actions):
    actions = set(actions)
    return filter(P, lambda s,t,action,data: action.name in actions)

def transform(GP, node_fun = None, edge_fun = None, data_fun = None):

    G, mapping = graph.transform(GP.G, node_fun, edge_fun, data_fun)
    initial = mapping[GP.initial]

    return GraphProcess(
        name = GP.name,
        initial = initial,
        interior = GP.interior,
        G = G)

def project(parent, role):

    def equiv(u,v):
            return u[role] == v[role]

    partition = graph.create_partition(parent.G.nodes(), equiv)

    H, node_map = graph.quotient_graph(parent.G, parent.initial, partition)
    H.name = role

    P = GraphProcess(name = role, initial = node_map[parent.initial], G = H)

    return P

def trace_through_abstraction(abstract, concrete):

    role = concrete.name

    def equiv(abstract_action, concrete_action, abstract_data, concrete_data):
        if abstract_action.name != concrete_action.name:
            return False

        if concrete_action.sender in concrete.interior:
            return abstract_action.sender == role
        else:
            return concrete_action.sender == abstract_action.sender

    trace = graph.trace(abstract.G, abstract.initial, concrete.G, concrete.initial, equiv)
    new_concrete = filter_process(concrete, lambda s,t,k,d: (s,t,k) in trace)

    return new_concrete

def abstract(P, name):

    def map_role(r):

        if r in P.interior:
            return name
        else:
            return r

    def map_action(a):
        return Action(name = a.name, sender = map_role(a.sender))

    def map_data(d):
        d = dict(d)
        d['receivers'] = set(map_role(r) for r in d['receivers'])
        return d

    interior = set([name])

    # if no change to interior then no need for abstraction
    simple = interior == P.interior

    if simple:
        AP = P
    else:
        AP = transform(P, edge_fun = map_action, data_fun = map_data)
        AP.interior = interior

    assert_deterministic(AP)
    return AP

def get_process_tree(P, path = [], process_tree = []):

    if path == []:
        processes = [ ([], generate(P)) ]
    else:
        processes = []

    if not P.is_leaf():
        for role in P:
            new_path = path + [ role ]
            processes.append((new_path, P[role]))
            Q = P.history[role].original
            processes += get_process_tree(Q, path + [ role ])

    return processes

def trace(P, Q, data = False):

    def data_equiv(l, r, ld, rd):
        if l != r:
            return False
        if ld != rd:
            print 'ld = ', ld
            print 'rd = ', rd
            return False
        return True

    if data:
        #match = lambda l, r, ld, rd: l == r and ld == rd
        match = data_equiv
    else:
        match = lambda l, r, ld, rd: l == r

    return graph.trace(P.G, P.initial, Q.G, Q.initial, match)

