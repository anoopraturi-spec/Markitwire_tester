import swig_pyapi
import pprint

names = {}

def state_name(numeric_code):

    if numeric_code  in names:
        return names[numeric_code]

    for k, v in swig_pyapi.__dict__.iteritems():

        if k.startswith('SWDS_') and v == numeric_code:
            name = k[5:]
            names[v] = name
            return name

    # raise an error
    return names[numeric_code]

def dump_notification_names(stream):

    nv = dict(
        (name, value) for name, value in swig_pyapi.__dict__.iteritems() \
            if name.startswith('SWDS_'))

    for name in sorted(nv):

        print >> stream, '%s = %d' % (name, nv[name])

    print >> stream

class ActionTrace(object):

    def __init__(self, who, what, params = [] , excluded = None, notifications = None):
        self.who = who
        self.what = what
        self.params = params
        self.excluded = excluded
        self.notifications = notifications

    def expr(self):
        return (self.who, self.what, self.params, self.excluded, self.notifications)

    def code(self):
        return self.who + self.what


class TestTrace(object):
    pp = pprint.PrettyPrinter(indent=1)

    def __init__(self, test_name=None, path=None):
        self.test_name = test_name
        self.actions = []

    def append(self, action):
        self.actions.append(action)

    def dump(self, stream):

        if self.test_name is None:
            self.test_name = '_'.join(action.code() for action in self.actions)

        expr = self.pp.pformat([action.expr() for action in self.actions])

        print >> stream, "%s = \\\n%s\n" % (self.test_name, expr)

    def collect(self, tradeDvhs):

        action = self.actions[-1]
        notifications = {}
        excluded = {}
        for who, dvhs in tradeDvhs.iteritems():

            session = dvhs.session
            notifications[who] = session.waited_notifications
            session.waited_notifications = []

            excluded[who] = list(dvhs.excludeFns)

        action.notifications = notifications
        action.excluded = excluded

