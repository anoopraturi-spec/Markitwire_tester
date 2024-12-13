import types
import networkx as nx

class Equivalent(object):

    def __eq__(self, other):
        return self == other or isinstance(other, self.__class__) and self.__dict__ == other.__dict__

    def __ne__(self, other):
        return not self.__eq__(other)

class Comparable(object):
    """Mixin so you just need to define __lt__"""

    def __le__(self, other):
        return self < other or self == other

    def __gt__(self, other):
        return other < self

    def __ge__(self, other):
        return other <= self

class Tuplet(Equivalent, Comparable):
    """A base class for things that you can put in sets, which print in an intelligible way and where you can override values with the call constructor.

    Acts like a tuplet, but where the positions have names."""

    def post_initialise(self):
        """Call this method at the end of initialization"""

        keys = [ key for key in self.__dict__.keys() if '__' not in key ]
        keys.sort()
        self.__keys = keys
        self.__tuple = tuple([self.__dict__[key] for key in keys])

    def __eq__(self, other):
        if not isinstance(other, self.__class__):
            return False
        return self.__tuple == other.__tuple

    def __hash__(self):
        return hash(self.__tuple)

    def __lt__(self, other):
        return self.__tuple < other.__tuple

    def __call__(self, **changes):
        args = dict([(k, changes.get(k, self.__dict__[k])) for k in self.__keys])
        return self.__class__(**args)

    def __getitem__(self, key):
        return self.__dict__[key]

    def __setitem__(self, key, value):
        self.__dict__[key] = value

    def __repr__(self):
        repr = self.__class__.__name__
        repr += '('
        values = [ '%s=%s' % (k,self.__dict__[k].__repr__()) for k in self.__keys]
        repr += ', '.join(values)
        repr += ')'
        return repr

    def __iter__(self):

        return (k for k in self.__keys)

class Notification(Tuplet):
    """Class for holding notification structures i.e. the things that you see in the api.


    At the moment all we care about are the names of the notifications (the newState)."""

    def __init__(self, name):

        self.name = name

        if self.__class__ == Notification:
            self.post_initialise()
