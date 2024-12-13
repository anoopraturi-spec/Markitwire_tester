from chat.protocols.direct.actions import *
import chat.protocols.direct.submit as s
from actions import *

Outgoing = lambda: -affirm + s.AffirmIn
Incoming = lambda: -affirm + s.PulledWait

