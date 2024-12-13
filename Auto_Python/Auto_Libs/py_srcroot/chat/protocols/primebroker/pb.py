from chat.process.algebra import O, A, X
from actions import *

P = lambda: -submit + (O & Listen & Pickup)
Listen = lambda: -pickup + Listen
Pickup = lambda: pickup + WaitAffirm | -affirm + PickupAccept
WaitAffirm = lambda: -affirm + Accept
PickupAccept = lambda: pickup + Accept
Accept = lambda: accept + Affirm | requestRevision + WaitAffirm
Affirm = lambda: affirm + release + A

Aux = lambda: -submit + Pending

Pending = lambda: O | PendingOut | PendingIn | PendingOtherIn
PendingOut = lambda: rejectPB + X
PendingIn = lambda: -pickup + PickedUp
PendingOtherIn = lambda: -reject + X | -withdraw + X

PickedUp = lambda: O | PickedUpOut | PickedUpIn | PickedUpOtherIn
PickedUpOut = lambda: rejectPB + X
PickedUpIn = lambda: -requestRevision + PickedUp | -accept + O
PickedUpOtherIn = lambda: -reject + Close | -withdraw + Close
Close = lambda: close + X
