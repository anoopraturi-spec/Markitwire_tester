from chat.process.algebra import A
from chat.protocols.direct.actions import *
import chat.protocols.direct.submit as s
from actions import *

Out = lambda: novate + s.Wait
In = lambda: -novate + s.Pickup
AffirmDelta = lambda: affirmDelta + s.Wait | amendFee + s.Wait
AffirmDeltaIn = lambda: -affirmDelta + s.Consider | -amendFee + s.Consider
AffirmDeltaPickupIn = lambda: -affirmDelta + s.Pickup | -amendFee + s.Pickup
Release = lambda: A


