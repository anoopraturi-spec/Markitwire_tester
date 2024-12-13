from chat.process.view import View, Order

# view to let you look at api notification traces

def strip(action):
    return action.split('(')[0]

class MyActionOrder(object):

    def __init__(self, action_order):

        self.action_order = {}
        for k, v in action_order.iteritems():
            self.__setitem__(k,v)

    def __setitem__(self, key, value):

        self.action_order[strip(key)] = value

    def __getitem__(self, key):
        return self.action_order[strip(key)]

class MyOrder(Order):

    def __init__(self, roles, actions):

        Order.__init__(self, roles, actions)
        self.action_order = MyActionOrder(self.action_order)

order = MyOrder(
    roles = [ 'A', 'B' ],
    actions = 'S SA P A R L J W K T M U SD DD DU'.split())

colors = {
    'direct_raw.A': 'red',
    'direct_raw.B': 'blue' }

class Weights(object):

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

        return Weights.simple_weights[strip(key)]

weights = Weights()

view = View(order = order, colors = colors, weights = weights, role_weight = 50)

