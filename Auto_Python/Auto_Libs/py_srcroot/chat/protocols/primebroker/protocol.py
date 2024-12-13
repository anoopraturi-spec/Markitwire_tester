from chat.process.algebra import Model, Process, Arrow
from chat.process.process import Protocol

import chat.protocols.direct.submit as sub
from chat.protocols.direct.actions import *
from actions import *

import pb
import a as am
import b as bm

a,b,p, aux = (set([x]) for x in ('A', 'B', 'prime', 'aux'))

def add(arrows, actions, senders, receivers):
    arrows += [ Arrow(senders, action, receivers) for action in actions ]

a_model = Model([ sub.Sender, am.Aux ], sub, am)
b_model = Model([ sub.Receiver, bm.Aux ], sub, bm)
pb_model = Model([ pb.P, pb.Aux ], pb)

# A
a = set(['core'])
arrows = []
add(arrows, [ submit ], a, b|p)
add(arrows, [ pickup, affirm, reject ], b|p, a)
add(arrows, [ pickup, affirm, reject ], a, b|p)
add(arrows, [ affirmDelta, pull ], a, b)
add(arrows, [ affirmDelta, pull ], b, a)
add(arrows, [ accept, requestRevision ], p, a)
add(arrows, [ submit, affirm, affirmDelta, pull, release ], a, aux)
a_core = Process(a_model.Sender, arrows)

arrows = []
add(arrows, [ submit, affirm, affirmDelta, pull, release ], a, aux)
add(arrows, [ withdraw, reject ], b, aux)
add(arrows, [ rejectPB ], p, aux)
a_aux = Process(a_model.Aux, arrows)
A = Protocol('A', core = a_core, aux = a_aux)

a,b = set(['A']),set(['core'])

# B
arrows = []
add(arrows, [ submit ], a, b)
add(arrows, [ pickup, affirm, reject ], a|p, b)
add(arrows, [ pickup, affirm, reject ], b, a|p)
add(arrows, [ affirmDelta, pull ], a, b)
add(arrows, [ affirmDelta, pull ], b, a)
add(arrows, [ accept, requestRevision ], p, b)
add(arrows, [ pickup, affirm, affirmDelta, pull, release ], b, aux)
b_core = Process(b_model.Receiver, arrows)

arrows = []
add(arrows, [ submit ], a, aux)
add(arrows, [ pickup, affirm, affirmDelta, pull, release ], b, aux)
add(arrows, [ withdraw ], a, aux)
add(arrows, [ rejectPB ], p, aux)
b_aux = Process(b_model.Aux, arrows)

B = Protocol('B', core = b_core, aux = b_aux)

# P
b,p = set(['B']),set(['core'])

arrows = []
add(arrows, [ submit ], a, p)
add(arrows, [ pickup ], b, p)
add(arrows, [ pickup, affirm, reject, accept, requestRevision ], p, a|b)
add(arrows, [ affirm, reject ], a|b, p)
add(arrows, [ pickup, requestRevision, accept ], p, aux)
p_core = Process(pb_model.P, arrows)

arrows = []
add(arrows, [ submit ], a, aux)
add(arrows, [ pickup ], p, aux)
add(arrows, [ affirm ], a|b, aux)
add(arrows, [ accept, requestRevision ], p, aux)
add(arrows, [ reject, withdraw ], a|b, aux)
p_aux = Process(pb_model.Aux, arrows)

prime = Protocol('prime', core = p_core, aux = p_aux)
p = set(['prime'])

primebroker = Protocol('primebroker', A = A, prime = prime, B = B)
