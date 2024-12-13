from chat.process.algebra import O, A, X
from actions import *
import chat.protocols.direct.submit as s

# where once we would have released now we accept
Release = lambda: O | Accept
Accept = lambda: -accept + AcceptAffirm | -requestRevision + s.Consider
AcceptAffirm = lambda: -affirm + release + A

# below is to handle reject and withdraw
Aux = lambda: -submit + PickedUp

PickedUp = lambda: O | PickedUpOut | PickedUpIn | PickedUpOtherIn
PickedUpOut = lambda: withdraw + X
PickedUpIn = lambda: -affirm + PickedUp | -affirmDelta + PickedUp | -pull + PickedUp | -release + O
PickedUpOtherIn = lambda: -withdraw + Close | -reject + Close | -rejectPB + RejectedPB

RejectedPB = lambda: continueNew + X | withdraw + X

Close = lambda: close + X
