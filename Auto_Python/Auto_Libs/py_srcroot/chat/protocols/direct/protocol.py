from chat.process.algebra import Model, Process, Arrow
from chat.process.process import Protocol

import submit as core
import submitaux as aux

from actions import *

# algebraic model
core_model = Model([ core.Sender, core.Receiver ], core)
aux_model = Model([ aux.Sender, aux.Receiver ], aux)

# categorise actions - where do actions go from and where to

s,r = 'sender', 'receiver'
sa, ra = [], []
core, aux = 'core', 'aux'

subsequent_core_globals = [ pickup, affirm, affirmDelta, pull ]
core_globals = [ submit ] + subsequent_core_globals
aux_globals = [  chat, withdraw, reject ]

def add(arrows, actions, senders, receivers):
    arrows += [ Arrow(senders, action, receivers) for action in actions ]

for other, arrows in (r, sa), (s, ra):

    # out
    add(arrows, core_globals, core, [other, aux])
    add(arrows, aux_globals, aux, other)
    add(arrows, [release], core, aux)

    # in
    add(arrows, subsequent_core_globals, other, core)
    add(arrows, aux_globals, other, aux)

# everyone sees the submit
ra.append(Arrow(s, submit, [ core, aux ]))

# now build the following protocol hierarchy:
#
#                     direct
#                 /           \
#            sender          receiver
#           /      \        /       \
#         core      aux   core      aux
#
# the aux processes can see the corresponding core processes

# Leaf nodes
senderCore = Process(core_model.Sender, sa)
senderAux = Process(aux_model.Sender, sa)
receiverCore = Process(core_model.Receiver, ra)
receiverAux = Process(aux_model.Receiver, ra)

# Interior nodes
sender = Protocol('sender', core = senderCore, aux = senderAux)
receiver = Protocol('receiver', core = receiverCore, aux = receiverAux)
direct = Protocol('direct', sender = sender, receiver = receiver)
