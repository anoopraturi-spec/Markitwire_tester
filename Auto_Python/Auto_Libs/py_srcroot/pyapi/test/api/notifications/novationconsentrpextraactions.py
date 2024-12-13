"""novation consent rp tests definition"""

import itertools, novation_actions

affirmWithChangesTests = [
# Happy Paths
[ "OS", "IP", "RP", "IA", "RA", "OF", "IA", "RA", "OA", "IR", "RR", "OR" ],
[ "OS", "RP", "RA", "IP", "IA", "OF", "IA", "OA", "IR", "RR", "OR" ],
# Multiple Happy Paths
[ "OS", "IP", "RP", "IA", "RA", "OF", "IA", "RA", "OF", "IA", "RA", "OA", "IR", "RR", "OR" ],
[ "OS", "RP", "RA", "IP", "IA", "OF", "IA", "OF", "IA", "OA", "IR", "RR", "OR" ],
# ArgueFeeAgainEarlyAffirmOutgoingPulls2
[ "OS", "IP", "RP", "RA", "OL", "OA", "IF", "OF", "IA", "OF", "OL", "OA", "IA", "OA", "RR", "IR", "OR" ],
# ArgueFeeAgainEarlyAffirmIncomingChangesConfirmation
[ "OS", "IP", "RP", "RA", "IA", "OF", "IAC(NR)", "OA", "RA", "OA", "RR", "IR", "OR" ],
# RemainingPullsToCancelEarlyAffirm
[ "OS", "IP", "RP", "RA", "RL", "IA", "RA", "OF", "IA", "RA", "OA", "RR", "IR", "OR" ],
# OutgoingChangesConfirmationToCancelEarlyAffirm
[ "OS", "RP", "RA", "IP", "IA", "OAC(NR)", "IA", "RA", "OA", "IR", "RR", "OR" ],
# OutgoingChangesConfirmation1
[ "OS", "RP", "IP", "IA", "RA", "OAC(NR)", "IA", "RA", "OA", "IR", "RR", "OR" ],
# OutgoingChangesConfirmation2
[ "OS", "RP", "IP", "IA", "RA", "OAC(ND)", "IA", "RA", "OA", "IR", "RR", "OR" ],
# OutgoingChangesNovatedAmount
[ "OS", "IP", "OL", "OAC(NA)", "IA", "RP", "RA", "OA", "IR", "RR", "OR" ],
# Outgoing pulls after fee agreed
[ "OS", "IP", "IA", "RP", "OL", "OAC(ND)", "IA", "RA", "OA", "IR", "RR", "OR" ],
[ "OS", "IP", "IA", "RP", "OL", "OA", "RA", "OA", "IR", "RR", "OR" ],
[ "OS", "IP", "IA", "RP", "RA4", "OL", "OA", "IA", "RA", "OA", "IR", "RR", "OR" ],
[ "OS", "IP", "IA", "RP", "RA4", "IA4", "OL", "OA", "RA", "OA", "IR", "RR", "OR" ],
[ "OS", "IP", "IA", "OL", "OF", "IA", "RP", "RA", "OA", "IR", "RR", "OR" ],
[ "OS", "IP", "IA",  "OL", "OAC(ND)", "IA", "RP", "RA", "OA", "IR", "RR", "OR" ],
[ "OS", "IP", "IA",  "OL", "OAC(ND)", "RP", "RA", "IA", "OA", "IR", "RR", "OR" ],
# Outgoing pulls
[ "OS", "IP", "RP", "RA", "OL", "OA", "IA", "OA", "IR", "RR", "OR" ],
[ "OS", "IP", "RP", "RA", "OL", "OAC(NA)", "RA", "IA", "OA", "IR", "RR", "OR" ],
[ "OS", "IP", "RP", "RA", "OL", "OF", "IA", "OA", "IR", "RR", "OR" ],
[ "OS", "IP", "RP", "OL", "OF", "RA", "IA", "OA", "IR", "RR", "OR" ],
[ "OS", "IP", "RP", "RA", "OL", "OAC(NA)", "RUN", "IA", "RA", "OA", "IR", "RR", "OR" ],
[ "OS", "IP", "RP", "RA", "OL", "OAC(NA)", "IA", "RUN", "RA", "OA", "IR", "RR", "OR" ],
[ "OS", "IP", "RP", "RA", "OL", "OAC(NA)", "RT", "RP", "RA", "IA", "OA", "IR", "RR", "OR" ],
[ "OS", "IP", "RP", "RA", "OL", "OAC(NA)", "IT", "IP", "RA", "IA", "OA", "IR", "RR", "OR" ],
[ "OS", "IP", "RP", "RA", "OL", "OAC(NA)", "IT", "IP", "IA", "RA", "OA", "IR", "RR", "OR" ],
[ "OS", "IP", "RP", "RUN", "RA", "OL", "OAC(NA)", "IA", "RA", "OA", "IR", "RR", "OR" ],
[ "OS", "RP", "OM", "OL", "OAC(PA)", "IP", "IA", "RA", "OA", "OR", "IR", "RR"],
[ "OS", "RP", "OL", "OA", "RA", "OM", "IP", "IA", "OA", "RR", "IR", "OR" ],
[ "OS", "RP", "OL", "OAC(PA)", "RA", "OM", "IP", "IA", "OA", "RR", "IR", "OR" ],
[ "OS", "RP", "OL", "OM", "RA", "OA", "IP", "IA", "OA", "RR", "IR", "OR" ],
[ "OS", "RP", "IP", "IA", "OL", "OA", "RA", "OA", "RR", "IR", "OR" ],
[ "OS", "RP", "IP", "IA", "OM", "OL", "OAC(NA)", "IA", "RA", "OA", "RR", "IR", "OR" ],
]

# Remove any outgoing actions and anything else that fails or is supposed to fail...
# Incoming pulls, and both incoming and remaining withdraw and rejects are not available
actionsToRemove = set(["IJ", "IL", "IW", "IAC(NT)", "IAC(NFT)", "RJ", "RW", "RUO", "R2UO", "R1T(R3)"])
affirmWithNoChangesTests = [actionSequence for actionSequence in novation_actions.tests if not len(set(actionSequence).intersection(actionsToRemove))]
affirmWithNoChangesTests = [actionSequence for actionSequence in affirmWithNoChangesTests
                                if "OR" not in actionSequence or
                                   not actionSequence.insert(min(actionSequence.index("OR"), actionSequence.index("IR"), actionSequence.index("RR")), "OA")]
affirmWithNoChangesTests = [actionSequence for actionSequence in affirmWithNoChangesTests
                                if not "OP" in actionSequence or
                                   ("OA" in actionSequence and actionSequence.index("OP") < actionSequence.index("OA"))]
tests = []
tests.extend(affirmWithNoChangesTests)
tests.extend(affirmWithChangesTests)

