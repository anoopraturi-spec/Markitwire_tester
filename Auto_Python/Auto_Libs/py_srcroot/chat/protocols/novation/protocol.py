from chat.process.algebra import Model, Process, Arrow
from chat.process.process import Protocol, join_processes

import chat.protocols.direct.submit as sub
import chat.protocols.direct.submitaux as subaux
from chat.protocols.direct.actions import *
from actions import *

import phase1
import remaining as rem

# algebraic model
phase1_model = Model([ sub.Receiver, sub.Sender ], sub, phase1)
direct_model = Model([ sub.Sender, sub.Receiver ], sub)
remaining_model = Model(
    [ rem.Remaining, rem.Proxy, rem.Remaining2, rem.Remaining3 ], sub, rem)

# some names
i, o, r, real, proxy, core, aux = [ set([x]) for x in ('incoming', 'outgoing', 'remaining', 'real', 'proxy', 'core', 'aux') ]

# who receives what
def add(arrows, actions, senders, receivers):
    arrows += [ Arrow(senders, action, receivers) for action in actions ]

# outgoing

arrows = []
add(arrows, [ novate, submit, affirm, affirmDelta ], core, i|r)
add(arrows, [ affirm, affirmDelta ], i, core)
add(arrows, [ pull, amendFee ], core, i)
add(arrows, [ pull, amendFee ], i, core)
add(arrows, [ pickup ], i|r, core)

outgoing_core1 = Process(phase1_model.Sender, arrows = arrows)

arrows = []

add(arrows, [ affirm ], i|r, core)
add(arrows, [ pickup ], r, core)

outgoing_core2 = Process(direct_model.AffirmIn, arrows)

outgoing_core = join_processes(outgoing_core1, outgoing_core2, 'core')

outgoing = Protocol(
    'outgoing',
    core = outgoing_core)

# incoming

arrows = []
add(arrows, [ affirm, affirmDelta, pickup ], core, o|r)
add(arrows, [ novate, affirm, affirmDelta ], o, core)
add(arrows, [ pull, amendFee ], core, o)
add(arrows, [ pull, amendFee ], o, core)
add(arrows, [ pickup ], r, core)

incoming_core1 = Process(phase1_model.Receiver, arrows)

arrows = []
add(arrows, [ affirm, pickup ], r, core)
add(arrows, [ affirm ], core, o|r)
add(arrows, [ affirmDelta, pull ], core, r)
add(arrows, [ affirmDelta, pull ], r, core)

incoming_core2 = Process(direct_model.PulledWait, arrows)

incoming_core = join_processes(incoming_core1, incoming_core2, 'core')

incoming = Protocol(
    'incoming',
    core = incoming_core)

# remaining

arrows = []
add(arrows, [ novate ], o, core)
add(arrows, [ pickup, affirm, affirmDelta ], i|o, core)
add(arrows, [ pickup ], core, i|o)

remaining_core1 = Process(remaining_model.Remaining, arrows)

arrows = []
add(arrows, [ affirm ], i, core)
add(arrows, [ affirmDelta, pull ], i, core)
add(arrows, [ affirmDelta, pull ], core, i)
add(arrows, [ pickup, affirm ], core, i|o)

remaining_core2 = Process(remaining_model.Remaining2, arrows)

arrows = []
add(arrows, [ affirm ], proxy, core)

remaining_core3 = Process(remaining_model.Remaining3, arrows)

remaining_core = join_processes(remaining_core1, remaining_core2, 'core')
remaining_core = join_processes(remaining_core, remaining_core3, 'core', term_type = 'early')

arrows = []
add(arrows, [ affirm ], proxy, real)
remaining_proxy = Process(remaining_model.Proxy, arrows)

remaining_real = Protocol(
    'real',
    core = remaining_core)

remaining = Protocol(
    'remaining',
    real = remaining_real,
    proxy = remaining_proxy)

# top level

novation = Protocol(
    'novation',
    outgoing = outgoing,
    incoming = incoming,
    remaining = remaining)
