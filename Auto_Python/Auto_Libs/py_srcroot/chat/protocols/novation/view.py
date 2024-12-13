from chat.process.view import View, Order
from actions import *
from chat.protocols.direct.actions import *

actions = [
    novate, pickup, affirm, release, affirmDelta, amendFee, pull, earlyAffirm, earlyPull, reject, withdraw, close, transfer, transferPickup, chat, uniamend ]

order = Order(
    roles = [ 'outgoing', 'incoming', 'remaining', 'phase1', 'phase2', 'core', 'aux', 'real', 'proxy' ],
    actions = [ action.name for action in actions ])

weights = {
    novate : 150,
    pickup : 300,
    affirm : 300,
    release : 150,
    affirmDelta : 50,
    amendFee: 50,
    pull : 0,
    earlyAffirm : 150,
    earlyPull : 0,
    reject : 0,
    withdraw : 0,
    close : 150,
    transfer : 0,
    transferPickup : 0,
    chat : 0,
    uniamend : 0 }

weights = dict((action.name, weights[action]) for action in weights)

colors = {
    'novation.outgoing': 'red',
    'novation.outgoing.core': 'red',
    'novation.outgoing.aux': 'grey',
    'novation.incoming': 'blue',
    'novation.incoming.core': 'blue',
    'novation.incoming.aux': 'grey',
    'novation.remaining': 'green',
    'novation.remaining.real': 'green',
    'novation.remaining.proxy': 'grey',
    'novation.remaining.real.core': 'green',
    'novation.remaining.real.aux': 'grey' }

view = View(order = order, colors = colors, weights = weights, role_weight = 50)
