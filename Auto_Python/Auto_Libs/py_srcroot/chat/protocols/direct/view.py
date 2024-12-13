from chat.process.view import View, Order

######
# Model view
#####

order = Order(
    roles = [ 'sender', 'receiver', 'core', 'aux' ],
    actions = [ 'submit', 'pickup', 'affirm', 'release', 'affirmDelta', 'pull', 'reject', 'withdraw', 'close', 'transfer', 'transferPickup', 'chat', 'uniamend', 'submitDraft', 'amendDraft', 'deleteDraft' ])

colors = {
    'direct.sender': 'red',
    'direct.sender.core': 'red',
    'direct.sender.aux': 'pink',
    'direct.receiver': 'blue',
    'direct.receiver.core': 'blue',
    'direct.receiver.aux': 'steelblue' }

weights = {
    'submit': 150,
    'pickup': 300,
    'affirm': 150,
    'release': 150,
    'affirmDelta': 50,
    'pull': 0,
    'reject': 0,
    'withdraw': 0,
    'close': 150,
    'transfer': 0,
    'transferPickup': 0,
    'chat': 0,
    'uniamend': 0,
    'submitDraft': 0,
    'amendDraft': 0,
    'deleteDraft': 0 }

view = View(order = order, colors = colors, weights = weights, role_weight = 50)

######
# Notifications tests view aka 'raw' view
# Here we deal with action codes like S, P, R rather than submit, pull, release
#####


def strip(action):
    return action.split('(')[0]

class RawActionOrder(object):

    def __init__(self, action_order):

        self.action_order = {}
        for k, v in action_order.iteritems():
            self.__setitem__(k,v)

    def __setitem__(self, key, value):

        self.action_order[strip(key)] = value

    def __getitem__(self, key):
        return self.action_order[strip(key)]

class RawOrder(Order):

    def __init__(self, roles, actions):

        Order.__init__(self, roles, actions)
        self.action_order = RawActionOrder(self.action_order)

raw_order = RawOrder(
    roles = [ 'A', 'B' ],
    actions = 'S SA P A R L J W K T M U SD DD DU'.split())

raw_colors = {
    'direct.A': 'red',
    'direct.B': 'blue' }

class RawWeights(object):

    simple_weights = {
        'S': 150,
        'SA': 0,
        'P': 300,
        'A': 150,
        'R': 150,
        'L': 0,
        'J': 0,
        'W': 0,
        'K': 150,
        'T': 0,
        'M': 0,
        'U': 50,
        'SD': 0,
        'DD': 0,
        'DU': 0 }

    def __getitem__(self, key):

        return RawWeights.simple_weights[strip(key)]

raw_weights = RawWeights()

raw_view = View(order = raw_order, colors = raw_colors, weights = raw_weights, role_weight = 50)
