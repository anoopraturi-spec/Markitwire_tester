from chat.process.algebra import O, A, X
from actions import *

Sender = lambda: -submit + PickedUp & Listen
Receiver = lambda: -submit + Pending & Listen
Listen = lambda: -chat + Listen

Pending = lambda: O | PendingOut | PendingIn | PendingOtherIn
PendingOut = lambda: chat + Pending | uniamend + Pending | transfer + Pending | reject + X
PendingIn = lambda: -pickup + PickedUp
PendingOtherIn = lambda: -withdraw + X | -reject + X

PickedUp = lambda: O | PickedUpOut | PickedUpIn | PickedUpOtherIn
PickedUpOut = lambda: chat + PickedUp | uniamend + PickedUp | transfer + PendingTransferPickup | withdraw + FinishedBad
PickedUpIn = lambda: -affirm + Affirmed | -affirmDelta + PickedUp | -pull + PickedUp | -release + Finished
PickedUpOtherIn = lambda: -withdraw + Close | -reject + Close

PendingTransferPickup = lambda: transferPickup + PickedUp | PickedUpOtherIn
PendingTransferAffirmed = lambda: transferPickup + Affirmed

Affirmed = lambda: -release + Finished | chat + Affirmed | uniamend + Affirmed | transfer + PendingTransferAffirmed
Close = lambda: close + FinishedBad | uniamend + Close
FinishedBad = lambda: X | uniamend + FinishedBad
Finished = lambda: uniamend + Finished

