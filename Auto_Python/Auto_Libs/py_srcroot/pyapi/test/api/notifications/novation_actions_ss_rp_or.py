"""novation tests definition"""

from notifications import *

tests = [
[ "RS", "IP", "IAC(NR)", "RM", "RUN", "RA", "RUN", "RUN", "IR", "RR" ],
[ "RS", "IP", "RM", "RUN", "IAC(NR)", "RAC(NR)", "RUN", "IA", "RUN", "IR", "RR" ],
[ "RS", "IP", "IA", "RM", "RUN", "RUN", "IR", "RR" ],
[ "RS", "RM", "IP", "IM", "RM", "IA", "RM", "IM", "RM", "IR", "RR" ],
[ "RS", "RM", "IM", "RM", "IM", "RM", "IP", "IA", "IR", "RR" ],
[ "RS", "IP", "IM", "IA", "IR", "RR" ],
[ "RS", "RM", "RW" ],
[ "RS", 'RM', 'IM', 'RW'],
[ "RS", 'IP', 'RM', 'RL', 'RM', 'RW', 'IK'],
[ "RS", 'IP', 'RM', 'RL', 'IM', 'RW', 'IK'],
[ "RS", "IP", "IA", "RM", "RUN", "RM", "IR", "RR" ],
[ "RS", "RT", "RP", "IJ", "RK"],
#[ "RS", "RLO", "RLI", "RT", "IJ", "RP", "RK"],
[ "RS", "RT", "R2LO", "R2LI", "RP", "IJ", "RK"],
#[ "RS", "IJ", "RK", "RUO", "RUN"],
[ "RS", "IJ", "RK", "RUO"],
[ "RS", "ILO", "ILI", "RL", "IJ", "RK" ],
[ "RS", "RT", "RP", "IP", "IA", "RR", "IR" ],
[ "RS", "IP", "RL", "RA", "IA", "RR", "IR" ],
[ "RS", "IP", "RL", "RA", "IF", "RR", "IR" ],
[ "RS", "IP", "IA4", "RA", "RR", "IR" ],
[ "RS", "IP", "IF", "IUN", "RR", "IR" ],
[ "RS", "IP", "IF", "RUO", "RLO", "RLI", "RR", "IR" ],
[ "RS", "IP", "IF", "RUO", "RR", "IR" ],
[ "RS", "IP", "IF", "RUO", "RR", "RUO", "IR", "RUO" ],
[ "RS", "IJ", "RK" ],
[ "RS", "IP", "RL", "RA", "RL", "RA", "IA", "RR", "IR" ],
[ "RS", "IP", "RL", "RA", "RL", "IA", "RA", "RR", "IR" ],
[ "RS", "RL", "IP", "RA", "IA", "RR", "IR" ],
[ "RS", "IP", "IT", "IP", "IW", "RK" ],
[ "RS", "RT", "RP", "RW" ],
[ "RS", "RT", "RP", "IP", "IT", "IP", "IW", "RK" ],
[ "RS", "RL", "RA", "IP", "IF", "RR", "IR" ],
[ "RS", "RL", "RA", "RW" ],
[ "RS", "RL", "IP", "RW", "IK" ],
[ "RS", "RL", "RA", "IP", "IA", "RR", "IR" ],
[ "RS", "RL", "IP", "IA", "RA", "RR", "IR" ],
[ "RS", "IP", "IAC(NFT)", "RA", "RR", "IR" ],
[ "RS", "RL", "RA4", "IP", "IA", "RR", "IR" ],
[ "RS", "RL", "IP", "RA4", "IUN", "IA", "RR", "IR" ],
[ "RS", "RL", "IP", "RA4", "IAC(NR)", "RA", "RR", "IR" ],
]

ac = [ "IP", "IA", "IR" ]
for pre in range(len(ac)):
    for post in range(pre, len(ac)):
        actionSequence = [ "RS" ] + ac[0 : pre] + [ "RT" ] + ac[ pre : post ] + [ "RP" ] + ac[ post : ] + [ "RR" ]
        tests.append(actionSequence)

for actionSequence in [
    [ "RS", "RW" ],
    [ "RS", "RW", "RUN" ],
    [ "RS", "RUN", "RW" ],
    [ "RS", "RW", "RUO" ],
    [ "RS", "RUO", "RW" ],
    ]:
    tests.append(actionSequence)

for actionSequence in [
    [ "RS", "IP", "IUN", "IA", "RR", "IR" ],
    [ "RS", "IP", "IA", "IUN", "RR", "IR" ],
    [ "RS", "IP", "IA", "RR", "IUN", "IR" ],
    [ "RS", "IP", "IA", "RR", "IR", "IUN" ],
    ]:
    tests.append(actionSequence)

for actionSequence in [
    [ "RS", "RUN", "IP", "IA", "RR", "IR" ],
    [ "RS", "IP", "RUN", "IA", "RR", "IR" ],
    [ "RS", "IP", "IA", "RUN", "RR", "IR" ],
    [ "RS", "IP", "IA", "RR", "RUN", "IR" ],
    [ "RS", "IP", "IA", "RR", "IR", "RUN" ],
    ]:
    tests.append(actionSequence)

for actionSequence in [
    [ "RS", "RUO", "IP", "IA", "RR", "IR" ],
    [ "RS", "IP", "RUO", "IA", "RR", "IR" ],
    [ "RS", "IP", "IA", "RUO", "RR", "IR" ],
    [ "RS", "IP", "IA", "RR", "RUO", "IR" ],
    [ "RS", "IP", "IA", "RR", "IR", "RUO" ],
    ]:
    tests.append(actionSequence)

for actionSequence in [
    [ "RS", "RUO", "IP", "IA", "IR", "RR" ],
    [ "RS", "IP", "RUO", "IA", "IR", "RR" ],
    [ "RS", "IP", "IA", "RUO", "IR", "RR" ],
    [ "RS", "IP", "IA", "IR", "RUO", "RR" ],
    [ "RS", "IP", "IA", "IR", "RR", "RUO" ],
    ]:
    tests.append(actionSequence)

for actionSequence in [
    [ "RS", "IP", "IW", "RK" ],
    [ "RS", "IP", "RW", "IK" ],
    ]:
    tests.append(actionSequence)

for actionSequence in Combine([ [ "RS", "IP", "IA" ] ], Permute([ "RR", "IR"])):
    tests.append(actionSequence)

# A common thing in prod is for a 3rd party to uniamend trades at various
# points and this seems to commonly cause cache problems
umap = { "RUO":"R2UO", "RUN":"R2UN", "IUN":"I2UN" }
for actionSequence in tests:
    t = [umap.get(x, x) for x in actionSequence]
    if t != actionSequence:
        tests.append(t)

for actionSequence in tests[:]:
    test = actionSequence[:]
    test[0] = 'RS(N)'
    tests.append(test)

