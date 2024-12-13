from chat.process.algebra import O, A, X
from actions import *

Side = lambda: -submit + Pickup
Pickup = lambda: pickup + Consider | RejectDK | RevisionOtherPrePickup
Consider = lambda: accept + AwaitComplete | RequestRevision | RejectDK | RevisionOther
AwaitComplete = lambda: -acceptComplete + A | RevisionOther
RejectDK = lambda: rejectDK + ResubmitAfterReject
RequestRevision = lambda: requestRevision + RevisionRequested
RevisionRequested = lambda: O | Resubmit | RequestRevision | RejectDK
RevisionOtherPrePickup = lambda: O | -rejectDK + ResubmitPrePickup | -requestRevision + ResubmitPrePickup | -withdraw + ResubmitPrePickup
ResubmitPrePickup = lambda: -resubmit + Pickup | Terminated | pickup + Resubmit
RevisionOther = lambda: -rejectDK + Resubmit | -requestRevision + Resubmit | -withdraw + Resubmit
Resubmit = lambda: -resubmit + Consider | Terminated
ResubmitAfterReject = lambda: -resubmit + Pickup
Terminated = lambda: -terminate + X


