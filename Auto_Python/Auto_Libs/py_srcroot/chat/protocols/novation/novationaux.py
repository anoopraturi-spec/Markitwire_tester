from chat.process.algebra import O
import chat.protocols.direct.submitaux as aux
from chat.protocols.direct.actions import *
from actions import *

Outgoing = lambda: -novate + aux.PickedUp & aux.Listen
Incoming = lambda: -novate + aux.Pending & aux.Listen
Remaining = lambda: -novate + aux.Pending & aux.Listen

# changed this definition to allow the fee to change
PickedUpIn = lambda: -affirm + aux.PickedUp | -affirmDelta + aux.PickedUp | -pull + aux.PickedUp | -release + aux.Finished | -amendFee + aux.PickedUp
