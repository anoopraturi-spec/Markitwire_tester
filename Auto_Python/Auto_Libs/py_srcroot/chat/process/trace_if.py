# some classes that make do not use other chat classes
# or pyapi notifications classes
# these can be used for reading/writing an intermediate
# format which is readable and shareable between
# pyapi notifications tests and the chat model code

class TraceAction(object):

    def __init__(self, who, what, params, available, notifications):

        def hack(avail):

            hacked_avail = [ a for a in avail if a not in ('SFC', 'SPB') ]
            return sorted(hacked_avail)

        self.who = who
        self.what = what
        self.params = params
        self.available = dict((role, hack(avail)) for role, avail in available.iteritems())
        self.notifications = notifications

    def expr(self):

        return (self.who, self.what, self.params, self.available, self.notifications)

    def strip(self):
        """Strip out the things that we aren't going to compare."""

        for name in self.notifications:
            notifications = self.notifications[name]
            self.notifications[name] = [ { 'newState' : n['newState'] } for n in notifications if n['newState'] != 35 ]

    def equivalent(self, other):

        l = (self.who, self.what, self.params, self.available)
        r = (other.who, other.what, other.params, other.available)
        return l == r

class Trace(object):

    def __init__(self, name, actions, strip_actions = False, strip_properties = False):

        self.name = name
        self.actions = strip_actions and self.strip_actions(actions) or actions
        if strip_properties:
            for action in self:
                action.strip()

    def equivalent(self, other):

        m, n = len(self.actions), len(other.actions)

        if m != n:
            return False

        return all (self.actions[i].equivalent(other.actions[i]) for i in xrange(m))

    def dump(self, stream):

        import pprint
        pp = pprint.PrettyPrinter(indent=1)

        expr = pp.pformat([action.expr() for action in self.actions])

        print >> stream, "%s = \\\n%s\n" % (self.name, expr)

    def strip_actions(self, actions):

        def reject(action):

            return action.who == '*' or action.what in ('LO', 'LI', 'GAD')

        return [ act for act in actions if not reject(act) ]

    def __iter__(self):

        for action in self.actions:
            yield action

    def __len__(self):

        return len(self.actions)

class Traces(object):

    def __init__(self, module = None, strip_actions = True, strip_properties = False):

        if not module:
            self.traces = {}
            return

        import sys

        if isinstance(module, str):
            __import__(module)
            module = sys.modules[module]

        def include(name):
            return not name.startswith('_') and not name.startswith('SWDS_')

        names = sorted([ name for name in module.__dict__ if include(name) ])

        def build_trace(name):
            t = module.__dict__[name]
            actions = [
                TraceAction(
                    who = action[0],
                    what = action[1],
                    params = action[2],
                    available = action[3],
                    notifications = action[4]) for action in t ]
            return Trace(name, actions, strip_actions, strip_properties)

        
        traces = dict((name, build_trace(name)) for name in names if not 'LI' in name)

        self.traces = traces

    def __getitem__(self, name):

        return self.traces.__getitem__(name)

    def __setitem__(self, name, trace):

        self.traces[name] = trace

    def __delitem__(self, name):

        del(self.traces[name])

    def __iter__(self):

        return (name for name in sorted(self.traces.keys()))

    def __len__(self):
        return len(self.traces)

    def dump(self):

        import sys
        for name in self:
            self[name].dump(sys.stdout)

def equivalent(trace1, trace2):
    """Two traces are equivalent if they share enough in common.

    We call this function to compare a model and a test trace.
    Initially we are only attempting to model available actions."""

    return trace1.equivalent(trace2)
