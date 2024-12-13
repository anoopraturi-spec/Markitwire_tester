import processxml
import algebra
import process
import trace

class ProtocolUriError(Exception):

    pass


def get_algebraic_protocols():
    """Return supported protocols."""

    return [ 'direct', 'brokered', 'novation', 'primebroker' ]

def create_imitator(protocol):

    imitator = 'imitator'
    if protocol == 'eu':
        protocol = 'direct'
        imitator = 'eu_imitator'

    module = 'chat.protocols.' + protocol
    temp_protocol_module = __import__(
        'chat.protocols.' + protocol + '.imitate',
        globals(),
        locals(),
        [tracer], -1)

    return temp_protocol_module.__dict__[imitator]

def create(uri):
    """Factory method for fetching a protocol from various sources.

    Return protocol, root protocol name, source and view."""

    def get_object(python_path):

        assert len(python_path) >= 2, python_path

        module_name = '.'.join(python_path[:-1])
        object_name =  python_path[-1]

        temp_module = __import__(module_name, globals(), locals(), [ object_name ])
        obj = temp_module.__dict__[ object_name ]

        return obj

    def get_protocol(python_path):

        obj = get_object(python_path)
        assert isinstance(obj, process.Protocol), python_path

        return obj

    def get_process(python_path):

        obj = get_object(python_path)
        assert isinstance(obj, process.Process), python_path

        return obj

    splat = uri.split(':')
    source = splat[0]
    view_name = 'view'

    if source == 'xml':
        if len(splat) == 3:
            source, view_name, protocol = splat
            view_name = view_name + '_view'
        else:
            source, protocol = splat
        P, path = processxml.get_protocol(protocol)

    elif source == 'algebra':
        source, path = splat
        path = path.split('.')
        protocol_name = path[0]

        P = get_protocol([ 'chat', 'protocols', protocol_name, 'protocol', protocol_name ])

        if len(path) > 1:
            for name in path[1:]:
                P = P.history[name].original

    elif source == 'protocol':

        python_path = splat[1]
        P = get_protocol(python_path.split('.'))
        path = [ P.name ]

    elif source == 'process':

        python_path = splat[1]
        P = get_process(python_path.split('.'))
        path = [ P.name ]

    elif source in ('trace', 'imitate'):
        if len(splat) != 3:
            raise ProtocolUriError('trace URI must be of form trace:protocol:python-module')
        view_name = 'raw_view'
        source, protocol, module = splat
        P = trace.get_protocol(protocol, module, source = source)
        path = [ protocol ]
    else:
        raise ProtocolUriError('URI not recognised')

    return P, path, source, view_name


