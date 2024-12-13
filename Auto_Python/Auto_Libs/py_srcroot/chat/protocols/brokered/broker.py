from chat.process.algebra import O, A, X
from chat.protocols.direct.actions import *
from actions import *

Broker = lambda: submit + Consider
Consider = lambda: O | ConsiderOut | ConsiderIn
ConsiderOut = lambda: withdraw + Reconsider | acceptComplete + O
ConsiderIn = lambda: -rejectDK + Reconsider | -requestRevision + Reconsider
Reconsider = lambda: resubmit + Consider | Terminate
Terminate = lambda: terminate + O

BrokerAux = lambda: -submit + Accepting
Accepting = lambda: -accept + Accepted | -rejectDK + Accepting | -requestRevision + Accepting | -pickup + Accepting | -withdraw + Accepting | -terminate + Terminated | -resubmit + Accepting
Accepted = lambda: -acceptComplete + Finished | -rejectDK + Accepting | -requestRevision + Accepting | -withdraw + Accepting | -resubmit + Accepting
Finished = lambda: A
Terminated = lambda: X
