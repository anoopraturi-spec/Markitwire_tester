# marshalling process graphs to / from xml

from state import Notification
from process import GraphProcess, Action, Protocol
from xml.etree.ElementTree import ElementTree, Element, SubElement

def marshal_value(value):
    return str(value)

def unmarshal_value(value):

    try:
        return int(value)
    except ValueError:
        pass

    try:
        return float(value)
    except ValueError:
        pass

    return value

def create_xml_from_protocol(protocol, path, deep = True):

    def create_xprotocol():

        name = '.'.join(path)
        if protocol.is_leaf():
            xprotocol = Element('process', name = name)
            add_states(protocol, xprotocol)
            add_transitions(protocol, xprotocol)
        elif deep:
            xprotocol = Element('protocol', name = name)
            add_protocols(protocol, xprotocol)
        else:
            xprotocol = Element('process', name = name)
            add_states(process, xprocess)
            add_transitions(process, xprocess)

        return xprotocol

    def add_protocols(parent, xprotocol):

        from operator import attrgetter
        children = sorted(parent.children(), key = attrgetter('name'))
        for child in children:
            add_protocol(parent, child, xprotocol)

    def add_protocol(parent, child, xprotocol):

        if child.is_leaf():
            add_process(parent[child.name], xprotocol)
        else:
            xprotocol = SubElement(xprotocol, 'protocol', name = child.name)
            add_protocols(child, xprotocol)

    def add_process(process, xprotocol):

        xprocess = SubElement(xprotocol, 'process', name = process.name)
        add_states(process, xprocess)
        add_transitions(process, xprocess)

    def add_states(process, xprocess):
        states = SubElement(xprocess, 'states', initial = str(process.initial))

        G = process.G
        for u, d in G.nodes_iter(data=True):
            add_state(states, u, d)

    def add_state(states, state, data):
        s = SubElement(states, 'state', id = str(state))
        for name, value in data.iteritems():
            s.set(name, value)

    def add_transitions(process, xprocess):
        xtransitions = SubElement(xprocess, 'transitions')

        G = process.G

        from operator import itemgetter
        trans = sorted(G.edges(keys=True, data=True),
                       key = itemgetter(0,1,2))

        for source, target, action, data in trans:
            add_transition(xtransitions, source, target, action, data)

    def add_transition(xtransitions, source, target, action, data):

        transition = SubElement(
            xtransitions, 'transition',
            source = str(source),
            target = str(target),
            sender = action.sender,
            action = action.name,
            receivers = data['receivers'])

        receivers = data.get('receivers', '')
        for name, value in data.iteritems():
            if name == 'receivers':
                transition.set('receivers', ' '.join(value))
            elif name == 'notifications':
                if value:
                    for n in value:
                        add_notification(transition, n)
            else:
                transition.set(name, marshal_value(value))

    def add_notification(xtransition, notification):

        xnotification = SubElement(
            xtransition, 'notification',
            name = notification.name)

    return create_xprotocol()

def create_protocol_from_xml(protocoldoc):

    import networkx as nx

    def get_id(node):
        return node.attrib['id']

    def named(procs):

        return dict((p.name, p) for p in procs)

    def create_top():

        xprotocol = protocoldoc.getroot()
        path = xprotocol.get('name').split('.')
        name = path[-1]

        if xprotocol.tag == 'protocol':
            subprotocols = create_protocols(xprotocol)
            return Protocol(name, **named(subprotocols)), path
        else:
            assert xprotocol.tag == 'process'
            return create_process(xprotocol), path

    def create_protocols(xprotocols):

        return [
            create_protocol(xprotocol) for xprotocol in xprotocols ]

    def create_protocol(xprotocol):

        if xprotocol.tag == 'process':
            return create_process(xprotocol)

        subprocesses = create_protocols(xprotocol)

        return Protocol(xprotocol.get('name'), **named(subprocesses))

    def create_process(xprocess):

        name = xprocess.get('name')
        process = add_states(xprocess, name)
        add_transitions(process, xprocess)

        return process

    def add_states(xprocess, name):

        states = xprocess.find('states')
        initial = states.get('initial')
        process = GraphProcess(name = name, initial = initial)

        for state in states:
            s = get_id(state)
            terminal = state.get('terminal')
            process.add_state(s, terminal)

        return process

    def add_transitions(process, xprocess):

        transitions = xprocess.find('transitions')
        for transition in transitions:
            add_transition(process, transition)

    def add_transition(process, transition):

        data = {}
        for k,v in transition.items():
            if k in ('source', 'target', 'sender', 'action', 'receivers'):
                continue
            data[k] = unmarshal_value(v)

        receivers = set(transition.get('receivers', '').split())

        xnotifications = transition.findall('notification')
        notifications = [ Notification(name = n.get('name')) for n in xnotifications ]

        process.add_transition(
            source = transition.get('source'),
            target = transition.get('target'),
            action = Action(name = transition.get('action'), sender = transition.get('sender')),
            receivers = receivers,
            data = data,
            notifications = notifications)

    return create_top()

def get_protocol(protocol):

    return read(protocol)

def read(file = None):
    doc = ElementTree(file = file)
    return create_protocol_from_xml(doc)

def write(protocol, file):
    xml = create_xml_from_protocol(protocol)
    doc = ElementTree(xml)
    doc.write(file)
