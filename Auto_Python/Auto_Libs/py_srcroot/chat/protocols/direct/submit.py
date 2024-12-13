from chat.process.algebra import O, A
from actions import *

Sender = lambda: O & Out & Listen
Receiver = lambda: O & In & Listen

# receiving a pickup or a chat has no impact on a processes' available actions
# so we keep this running in a parallel process
Listen = lambda: -pickup + Listen

# CORE BEHAVIOUR
Out = lambda: submit + Wait
In = lambda: -submit + Pickup
Wait = lambda: O | AffirmIn | AffirmDeltaIn | Pull
PulledWait = lambda: O | AffirmIn | AffirmDeltaIn
Pickup = lambda: pickup + Consider | -pull + PulledPickup | AffirmDeltaPickupIn
PulledPickup = lambda: pickup + PulledWait | AffirmDeltaPickupIn
Consider = lambda: O | Affirm | AffirmDelta | Pulled
Reconsider = lambda: O | AffirmDelta
Affirm = lambda: affirm + Release
AffirmIn = lambda: -affirm + Release
AffirmDelta = lambda: affirmDelta + Wait
AffirmDeltaIn = lambda: -affirmDelta + Consider
AffirmDeltaPickupIn = lambda: -affirmDelta + Pickup
Pull = lambda: pull + Reconsider
Pulled = lambda: -pull + PulledWait
Release = lambda: release + Finished
Finished = lambda: A
