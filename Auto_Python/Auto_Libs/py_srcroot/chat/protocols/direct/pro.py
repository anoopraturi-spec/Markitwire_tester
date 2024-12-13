# build direct process from a combination of xml and constructors

# sketch

import chat.process.factory as factory
from chat.process.process import Protocol
from constructors import Chat, Reject, Withdraw

def get_core_uri(file):

    def get_abs_path(path):

        from os.path import dirname, abspath,join
        directory = dirname(file)
        xml = abspath(join(directory, path))
        return xml

    return 'xml:' + get_abs_path('core.xml')

P, path, source = factory.create(get_core_uri(__file__))

process_map = dict((name, P[name]) for name in P)

Chat(process_map)
Reject(process_map)
Withdraw(process_map)

direct = Protocol('direct', **process_map)

