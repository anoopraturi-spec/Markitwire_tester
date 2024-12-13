from chat.process.algebra import O, A, TerminalProcess
import chat.protocols.direct.submit as s
from chat.protocols.direct.actions import *
from actions import *

E = TerminalProcess('early')

Remaining = lambda: O & RemainingIn & RemainingListen
RemainingListen = lambda: -pickup + RemainingListen #| -chat + RemainingListen
RemainingIn = lambda: -novate + RemainingPickup
RemainingPickup = lambda: pickup + EarlyAffirm | -affirm + Remaining2Pickup | -affirmDelta + RemainingPickup
EarlyAffirm = lambda: earlyAffirm + EarlyWait | -affirm + A | -affirmDelta + EarlyAffirm
EarlyWait = lambda: earlyPull + EarlyAffirm | -affirm + E | -affirmDelta + EarlyAffirm

Remaining2Pickup = lambda: pickup + A

Proxy = lambda: affirm + O

# remaining when no early affirm
Remaining2 = lambda: O | s.Affirm | s.AffirmDelta

# remaining after an early affirm
Remaining3 = lambda: -affirm + s.Release
