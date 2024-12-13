from chat.process.algebra import Model, Process, Arrow
from chat.process.process import Protocol

from chat.protocols.direct.actions import *
from actions import *

import broker as b
import side as s
import chat.protocols.direct.submit as directcore
# algebraic model

broker_model = Model([ b.Broker, b.BrokerAux ], b)
side_model = Model([ s.Side ], directcore, s)

# phase1 routing

a,b,k = 'A','B','broker'
ab = [ a,b ]
core, aux = 'core', 'aux'
ka_aux, kb_aux = 'Aaux', 'Baux'

broker_core_to_sides = [ submit, resubmit, withdraw, terminate, acceptComplete ]
broker_core_from_sides = [ requestRevision, rejectDK ]
broker_core_to_aux = [ submit, acceptComplete, withdraw, terminate, resubmit ]
broker_aux_from_sides = [ accept, rejectDK, requestRevision, pickup ]
side_to_broker = [ pickup, accept, requestRevision, rejectDK ]
side_from_broker = [ submit, acceptComplete, withdraw, resubmit, terminate ]
side_from_other_side = [ requestRevision, rejectDK ]

def add(arrows, actions, senders, receivers):
    arrows += [ Arrow(senders, action, receivers) for action in actions ]

k_arrows, a_arrows, b_arrows = [], [], []

add(k_arrows, broker_core_to_sides, core, ab)
add(k_arrows, broker_core_from_sides, ab, core)
add(k_arrows, broker_core_to_aux, core, [ ka_aux, kb_aux ])

for arrows, side, k_aux, other in (a_arrows,a,ka_aux,b), (b_arrows,b,kb_aux,a):
    add(k_arrows, broker_aux_from_sides, side, k_aux)
    add(arrows, side_from_broker, k, side)
    add(arrows, side_to_broker, side, k)
    add(arrows, side_from_other_side, other, side)

brokerCore = Process(broker_model.Broker, k_arrows)
brokerAaux = Process(broker_model.BrokerAux, k_arrows)
brokerBaux = Process(broker_model.BrokerAux, k_arrows)
broker = Protocol(
    'broker',
    core = brokerCore,
    Aaux = brokerAaux,
    Baux = brokerBaux)

sideA = Process(side_model.Side, a_arrows)
sideB = Process(side_model.Side, b_arrows)

brokered = Protocol('brokered', broker = broker, A = sideA, B = sideB)
