"""novation tests definition"""

from notifications import *

tests = [
# HappyPathEarlyAffirm
[ "OS", "RP", "RA", "IP", "IA", "IR", "OR", "RR" ],
# RemainingUniamends
[ "OS",  "RP", "IP", "IA", "OM", "RUN", "RAC(NR)", "IA", "RUN", "RUN", "IR", "OR", "RR" ],
# RemainingUniamendsIncomingArgues
[ "OS", "RP", "IP", "IA", "OM", "RUN", "RAC(NR)", "IAC(NR)", "RUN", "RA", "RUN", "IR", "OR", "RR" ],
# RemainingArguesUniamends
[ "OS", "RP", "IP", "IA", "OM", "RUN", "RA", "RUN", "RUN", "IR", "OR", "RR" ],
# Chatty Happy Path
[ "OS", "OM", "IP", "IM", "OM", "IA", "RP", "RM", "OM", "IM", "RA", "OM", "IM", "RM", "IR", "OR", "RR" ],
# Chatty Happy Path2
[ "OS", "OM", "IM", "OM", "RP", "RM", "OM", "IM", "RA", "OM", "IM", "RM", "IP", "IA", "IR", "OR", "RR" ],
# ChattyPhase2
[ "OS", "IP", "IA", "RP", "RAC(NR)", "OM", "IAC(NR)", "IM", "RM", "RA", "IR", "OR", "RR" ],
# Chatty Early Pickup Path
[ "OS", "OM", "IP", "RP", "IM", "RM", "OM", "IA", "RM", "OM", "IM", "RA", "OM", "IM", "RM", "IR", "OR", "RR" ],
# Chatty Early Pickup Path2
[ "OS", "OM", "RP", "IM", "RM", "OM", "RM", "OM", "IM", "RA", "OM", "IM", "RM", "IP", "IA", "IR", "OR", "RR" ],
# Chatty1
[ "OS",  "IP", "IM", "IA", "RP", "RA", "IR", "OR", "RR" ],
# Chatty2
[ "OS", "OM", "OW" ],
# Chatty3
[ "OS", 'OM', 'RP', 'IM', 'OW', 'RK'],
# Chatty4
[ "OS", 'RP', 'OM', 'OL', 'OM', 'OW', 'RK'],
# Chatty5
[ "OS", 'RP', 'OM', 'OL', 'IM', 'OW', 'RK'],
# Chatty6
[ "OS", 'RP', 'OM', 'OL', 'RM', 'OW', 'RK'],
# Chatty7
[ "OS", "RP", "IP", "IA", "OM", "RUN", "RA", "RUN", "RUN", "RM", "IR", "OR", "RR" ],
# Chatty with Uniamends before
[ "OS", "RP", "IP", "IA", "OUO", "OM", "IUN", "IM", "OUO", "RM", "IUN", "RM", "RA", "IR", "OR", "RR" ],
[ "OS", "RP", "IP", "IA", "IUN", "OM", "OUO", "IM", "OUO", "RM", "IUN", "RM", "RA", "IR", "OR", "RR" ],
# OutgoingTransferReject
[ "OS", "OT", "IJ"],
[ "OS", "OT", "OP", "IJ", "OK"],
# Bug31720 refers to the use of the old DVH and not the nov conf. So the tests below will
# pass but to fully test the bug the transfer action needs to be extended to use the old DVH.
# Bug31720a
[ "OS", "OLO", "OLI", "OT", "IJ"],
# Bug31720b
[ "OS", "OT", "O2LO", "O2LI", "OP", "IJ", "OK"],
# Bug31720c
#[ "OS", "OLO", "OLI", "OT", "IJ", "OP", "OK"],
# Bug31428a
[ "OS", "RP", "IJ", "RK", "OK", "OUO", "RUN"],
# Bug31428b
[ "OS", "RP", "IJ", "RK", "OK", "OUO", "RUO"],
# Bug31428c
[ "OS", "RP", "IJ", "OK", "RK", "OUO", "RUN"],
# Bug31428d
[ "OS", "RP", "IJ", "OK", "RK", "OUO", "RUO"],
# Bug31485
[ "OS", "ILO", "ILI", "OL", "IJ", "OK"],
# Bug29058
[ "OS", "OT", "OP", "IP", "IA", "RJ", "OK", "IK"],
# Bug38000
[ "OS", "OT", "OP", "IP", "IA", "RP", "RA", "RR", "IR", "OR" ],
[ "OS", "OT", "OP", "OW" ],
# ArgueFee1
[ "OS", "IP", "IF", "OA", "RP", "RA", "RR", "IR", "OR" ],
# ArgueFee2
[ "OS", "IP", "IF", "RP", "OA", "RA", "RR", "IR", "OR" ],
# ArgueFee3
[ "OS", "IP", "RP", "IF", "OA", "RA", "RR", "IR", "OR" ],
# ArgueFeeEarlyAffirm
[ "OS", "RP", "RA", "IP", "IF", "OA", "RR", "IR", "OR" ],
# ArgueFeeEarlyAffirm2
[ "OS", "RP", "IP", "RA", "IF", "OA", "RR", "IR", "OR" ],
# ArgueFeeAgain1
[ "OS", "IP", "IF", "OF", "IA", "RP", "RA", "RR", "IR", "OR" ],
# ArgueFeeAgain2
[ "OS", "IP", "IF", "RP", "OF", "IA", "RA", "RR", "IR", "OR" ],
# ArgueFeeAgain3
[ "OS", "IP", "RP", "IF", "OF", "IA", "RA", "RR", "IR", "OR" ],
# ArgueFeeAgain4
[ "OS", "IP", "RP", "OL", "OA", "IA", "RA", "RR", "IR", "OR"],
# ArgueFeeAgain5
[ "OS", "IP", "RP", "OL", "OA", "IF", "OF", "IA", "RA", "RR", "IR", "OR"],
# ArgueFeeAgainEarlyAffirmOutgoingPulls1
[ "OS", "IP", "RP", "RA", "OL", "OA", "IA", "RR", "IR", "OR" ],
# ArgueFeeAgainEarlyAffirmOutgoingPulls2
[ "OS", "IP", "RP", "RA", "OL", "OA", "IF", "OF", "IA", "RR", "IR", "OR" ],
# ArgueFeeAgainIncomingPulls3
[ "OS", "IP", "IF", "IL", "IF", "OA", "RP", "RA", "RR", "IR", "OR" ],
# ArgueFeeAgainEarlyAffirm
[ "OS", "IP", "RP", "RA", "IF", "OF", "IA", "RR", "IR", "OR" ],
# 4WayInPhase1_1
[ "OS", "IP", "IA4", "OA", "RP", "RA", "RR", "IR", "OR" ],
# 4WayInPhase1_2
[ "OS", "IP", "IA4", "RP", "OA", "RA", "RR", "IR", "OR" ],
# 4WayInPhase1_3
[ "OS", "IP", "RP", "IA4", "OA", "RA", "RR", "IR", "OR" ],
# 4WayInPhase1_4
[ "OS",  "RP", "IP", "IA4", "OA", "RA", "RR", "IR", "OR" ],
# 4WayInPhase1_5
[ "OS",  "IP", "RP", "IA4", "IL", "IA", "OA", "RA", "RR", "IR", "OR" ],
# 4WayInPhase1_EarlyAffirm
[ "OS",  "RP", "IP", "IA4", "RA", "OA", "RR", "IR", "OR" ],
# 4WayInPhase1EarlyAffirm
[ "OS",  "RP", "RA", "IP", "IA4", "OA", "RA", "RR", "IR", "OR" ],
# 4WayInPhase1TwoEarlyAffirms
[ "OS", "RP", "RA", "IP", "IA4", "RA", "OA", "RR", "IR", "OR" ],
# 4WayInPhase2_1
[ "OS", "IP", "IA", "RP", "RA4", "IA", "RR", "IR", "OR" ],
# 4WayInPhase2_2
[ "OS", "IP", "RP", "IA", "RA4", "IA", "RR", "IR", "OR" ],
# 4WayInPhase2_3
[ "OS", "RP", "IP", "IA", "RA4", "IA", "RR", "IR", "OR" ],
# 4WayAgainInPhase2_1
[ "OS", "IP", "IA", "RP", "RA4", "IA4", "RA", "RR", "IR", "OR" ],
# 4WayAgainInPhase2_2
[ "OS", "IP", "RP", "IA", "RA4", "IA4", "RA", "RR", "IR", "OR" ],
# 4WayAgainInPhase2_3
[ "OS", "RP", "IP", "IA", "RA4", "IA4", "RA", "RR", "IR", "OR" ],
# ActionPermutation2
[ "OS", "IP", "RP", "IA", "RA", "RR", "IR", "OR" ],
# ActionPermutation3
[ "OS", "RP", "IP", "IA", "RA", "RR", "IR", "OR" ],
# ActionPermutation4
[ "OS", "RP", "IP", "RA", "IA", "RR", "IR", "OR" ],
# Disabled due to Bug33743
# Bug24754a
[ "OS", "IP", "IF", "OUO", "OA", "RP", "RA", "RR", "IR", "OR" ],
# The symmetric case of the above
[ "OS", "IP", "IF", "OF", "IUN", "IA", "RP", "RA", "RR", "IR", "OR" ],
# Even logging out and back in doesn't work around it
# Bug24754a2
[ "OS", "IP", "IF", "OUO", "OLO", "OLI", "OA", "RP", "RA", "RR", "IR", "OR" ],
# Bug24754b
[ "OS", "IP", "IF", "OA", "OUO", "RP", "RA", "RR", "IR", "OR" ],
# Bug24754c
[ "OS", "IP", "IF", "OA", "RP", "OUO", "RA", "RR", "IR", "OR" ],
# Bug24754d
[ "OS", "IP", "IF", "OA", "RP", "RA", "OUO", "RR", "IR", "OR" ],
# Disabled due to Bug33743
# Bug24754e
[ "OS", "IP", "IF", "OUO", "OA", "OUO", "RP", "OUO", "RA", "OUO", "RR", "OUO", "IR", "OUO", "OR" ],
# RemainingReject
[ "OS", "RJ", "OK" ],
# IncomingReject
[ "OS", "IJ", "OK" ],
# IncomingPickupRemainingReject1
[ "OS", "IP", "RJ", "IK", "OK" ],
# IncomingPickupRemainingReject2
[ "OS", "IP", "RJ", "OK", "IK" ],
# IncomingPickupAffirmRemainingReject1
[ "OS", "IP", "IA", "RJ", "IK", "OK" ],
# IncomingPickupAffirmRemainingReject1
[ "OS", "IP", "IA", "RJ", "OK", "IK" ],
# RemainingPickupIncomingReject1
[ "OS", "RP", "IJ", "OK", "RK" ],
# RemainingPickupIncomingReject2
[ "OS", "RP", "IJ", "RK", "OK" ],
# EarlyAffirmIncomingWithdraw... Bug 40131
[ "OS", "IP", "RP", "RA", "IW", "RK", "OK" ],
# IncomingWithdraw
[ "OS", "IP", "IW", "OK" ],
# IncomingWithdrawAfterRemainingPickup1
[ "OS", "IP", "RP", "IW", "OK", "RK" ],
# IncomingWithdrawAfterRemainingPickup2
[ "OS", "RP", "IP", "IW", "OK", "RK" ],
# RemainingWidthraw
[ "OS", "RP", "RW", "OK" ],
# IncomingPickupRemainingWidthraw1
[ "OS", "IP", "RP", "RW", "OK", "IK" ],
# IncomingPickupRemainingWidthraw2
[ "OS", "RP", "IP", "RW", "OK", "IK" ],
# IncomingPickupAffirmRemainingWidthraw1
[ "OS", "IP", "IA", "RP", "RW", "OK", "IK" ],
# IncomingPickupAffirmRemainingWidthraw2
[ "OS", "IP", "RP", "IA", "RW", "OK", "IK" ],
# IncomingPickupAffirmRemainingWidthraw3
[ "OS", "RP", "IP", "IA", "RW", "OK", "IK" ],
# OutgoingWidthdraw
[ "OS", "OW" ],
# IncomingPickupOutgoingWidthdraw
[ "OS", "IP", "OW", "IK" ],
# RemainingPickupOutgoingWidthdraw
[ "OS", "RP", "OW", "RK" ],
# BothPickupOutgoingWidthdraw
[ "OS", "IP", "RP", "OW", "IK", "RK" ],
# IncomingPickupAffirmOutgoingWidthdraw
[ "OS", "IP", "IA", "OW", "IK" ],
# IncomingPickupAffirmRemainingPickupOutgoingWidthdraw1
[ "OS", "IP", "IA", "RP", "OW", "IK", "RK" ],
# IncomingPickupAffirmRemainingPickupOutgoingWidthdraw2
[ "OS", "IP", "RP", "IA", "OW", "IK", "RK" ],
# IncomingPickupAffirmRemainingPickupOutgoingWidthdraw3
[ "OS", "RP", "IP", "IA", "OW", "IK", "RK" ],
# RemainingPullsToCancelEarlyAffirm1
[ "OS", "IP", "RP", "RA", "RL", "IA", "RA", "RR", "IR", "OR" ],
# RemainingPullsToCancelEarlyAffirm2
[ "OS", "IP", "RP", "RA", "RL", "RA", "IA", "RR", "IR", "OR" ],
# RemainingPullsToCancelEarlyAffirm3
[ "OS", "IP", "RP", "RA", "RL", "RA", "RL", "RA", "IA", "RR", "IR", "OR" ],
# RemainingPullsToCancelEarlyAffirm4
[ "OS", "IP", "RP", "RA", "RL", "RA", "RL", "IA", "RA", "RR", "IR", "OR" ],
# RemainingEarlyAffirmsOutgoingPullsToAffirmWithChanges
[ "OS", "RP", "RA", "IP", "OL", "OF", "IA", "RR", "IR", "OR" ],
# RemainingEarlyAffirmsOutgoingPullsToAffirmWithNoChanges
[ "OS", "RP", "RA", "IP", "OL", "OA", "IA", "RR", "IR", "OR" ],
# OutgoingPullsAffirms4WayRemainingEarlyAffirm
[ "OS", "OL", "OA4", "RP", "RA", "IP", "IA", "RR", "IR", "OR" ],
# OutgoingPullsAffirms4WayRemainingEarlyAffirm2
#[ "OS", "IP", "RP", "RA", "OL", "OA4", "RA", "IA", "IR", "RR", "OR"],
# OutgoingPullsAdjustsFeeRemainingEarlyAffirm1
[ "OS", "OL", "OF", "RP", "RA", "IP", "IA", "RR", "IR", "OR" ],
# OutgoingPullsAdjustsFeeRemainingEarlyAffirm2
[ "OS", "OL", "RP", "RA", "OF", "IP", "IA", "RR", "IR", "OR" ],
# RemainingEarlyAffirmsOutgoingPullsToAffirm4Way
[ "OS", "RP", "RA", "IP", "OL", "OA4", "IA", "RA", "RR", "IR", "OR" ],
# RemainingEarlyAffirmsOutgoingPullsToAffirmWithNoChanges1
[ "OS", "IP", "OL", "RP", "RA", "OA", "IA", "RR", "IR", "OR" ],
# RemainingEarlyAffirmsOutgoingPullsToAffirmWithNoChanges2
[ "OS", "OL", "IP", "RP", "RA", "OA", "IA", "RR", "IR", "OR" ],
# Incoming Transfer
[ "OS", "IP", "IT", "IP", "IW", "OK" ],
# Remaining Transfer
[ "OS", "RP", "RT", "RP", "RW", "OK" ],
# Everyone Transfers
[ "OS", "OT", "OP", "RP", "RT", "RP", "IP", "IT", "IP", "IW", "OK", "RK" ],
# Bug 40000
[ "OS", "IP", "IF", "IL", "RP", "RA", "OW", "IK", "RK" ],
# OutgoingPullsRemainingEarlyAffirmsOutgoingAffirms4Way
[ "OS", "OL", "RP", "RA", "OA4", "IP", "IA", "RA", "RR", "IR", "OR"],
# OutgoingPullsRemainingEarlyAffirms1
[ "OS", "OL", "RP", "RA", "OA", "IP", "IA", "RR", "IR", "OR"],
# OutgoingPullsRemainingEarlyAffirms2
[ "OS", "RP", "OL", "RA", "OA", "IP", "IA", "RR", "IR", "OR"],
# OutgoingPullsAdjustsFeeIncomingArguesOutgoingPullsAgain
[ "OS", "OL", "RP", "RA", "OF", "IP", "IF", "OF", "OL", "OA", "IA", "RR", "IR", "OR" ],
# OutgoingPullsAdjustsFeeIncomingArguesOutgoingPullsAgainIncomingArguesFeeAgainPullsAffirmsBack
[ "OS", "OL", "RP", "RA", "OF", "IP", "IF", "OF", "OL", "OA", "IF", "IL", "IA", "OA", "RR", "IR", "OR" ],
# OutgoingPullsAffirmsAgainWithdraws
[ "OS", "OL", "OA", "OW" ],
# OutgoingPullsAdjustsFeeIncomingPickupOutgoingWithdraws
[ "OS", "OL", "OF", "IP", "OW", "IK" ],
# OutgoingPullsCancelsPullRemainingEarlyAffirms
[ "OS", "OL", "OA", "IP", "RP", "RA", "IA", "RR", "IR", "OR"],
# RemainingEarlyAffirm1
[ "OS", "RP", "RA", "RL", "IP", "IA", "RA", "RR", "IR", "OR" ],
# RemainingEarlyAffirm2
[ "OS", "RP", "RA", "IP", "RL", "IA", "RA", "RR", "IR", "OR" ],
# RemainingEarlyAffirmIncomingAffirmsNewTrade
[ "OS", "RP", "RA", "IP", "IAC(NT)", "RA", "RR", "IR", "OR"],
# RemainingEarlyAffirmIncomingAffirmsNewTrade2
[ "OS", "RP", "RA", "IP", "IUN", "IAC(NT)", "IUN", "RA", "RR", "IR", "OR"],
# RemainingEarlyAffirmIncomingAffirmsNewTradeAndFee1
[ "OS", "RP", "RA", "IP", "IAC(NFT)", "OA", "RA", "RR", "IR", "OR"],
# RemainingEarlyAffirmIncomingAffirmsNewTradeAndFee2
[ "OS", "RP", "RA", "IP", "IAC(NFT)", "RA", "OA", "RR", "IR", "OR"],
# Test for bug MWDEV-35085
[ "*<", "O2LO", "OS", "OT", "O1GDVH", "OLI", "OGDVH(O1)", "*>", "OP", "IP", "IA", "RP", "RA", "IR", "OR", "RR" ],
#TODO FIX:
#[ "*<", "O2LO", "OS", "OT", "OLI", "OGDVH(O1)", "*>", "OP", "IP", "IA", "RP", "RA", "IR", "OR", "RR" ],
#[ "*<", "O2LO", "OS", "OT", "OLI", "OGDVH(O1)", "*>", "IP", "IA", "RP", "RA", "IR", "RR", "OP", "OR" ],
[ "OS", "IP", "IA", "RP", "RA4", "RL", "RA", "IA4", "IL", "IA", "RA", "IR", "RR", "OR" ]
]

ac = [ "RP", "RA", "IP", "IA", "IR", "RR" ]
for pre in range(len(ac)):
    for post in range(pre, len(ac)):
        actionSequence = [ "OS" ] + ac[0 : pre] + [ "OT" ] + ac[ pre : post ] +  [ "OP" ] + ac[ post : ] + [ "OR" ]
        tests.append(actionSequence)

for actionSequence in [
    [ "OS", "RP", "RA", "OW", "RK" ],
    [ "OS", "RP", "RA", "OW", "RK", "RUN" ],
    [ "OS", "RP", "RA", "OW", "RUN", "RK" ],
#   Bug 33743
    [ "OS", "RP", "RA", "RUN", "OW", "RK" ],
    [ "OS", "RP", "RA", "RUO", "OW", "RK" ],
    [ "OS", "RP", "RUN", "RA", "OW", "RK" ],
    [ "OS", "RP", "RA", "OW", "RK", "OUO" ],
    [ "OS", "RP", "RA", "OW", "OUO", "RK" ],
    [ "OS", "RP", "RA", "OUO", "OW", "RK" ],
    [ "OS", "RP", "OUO", "RA", "OW", "RK" ],
    [ "OS", "OUO", "RP", "RA", "OW", "RK" ],
    ]:
    tests.append(actionSequence)

for actionSequence in [
    [ "OS", "OUO", "IP", "IA", "RP", "RA", "RR", "IR", "OR" ],
    [ "OS", "IP", "OUO", "IA", "RP", "RA", "RR", "IR", "OR" ],
    [ "OS", "IP", "IA", "OUO", "RP", "RA", "RR", "IR", "OR" ],
    [ "OS", "IP", "IA", "RP", "OUO", "RA", "RR", "IR", "OR" ],
    [ "OS", "IP", "IA", "RP", "RA", "OUO", "RR", "IR", "OR" ],
    [ "OS", "IP", "IA", "RP", "RA", "RR", "OUO", "IR", "OR" ],
    [ "OS", "IP", "IA", "RP", "RA", "RR", "IR", "OUO", "OR" ],
    [ "OS", "IP", "IA", "RP", "RA", "RR", "IR", "OR", "OUO" ],
    ]:
    tests.append(actionSequence)

for actionSequence in [
    [ "OS", "IP", "IUN", "IA", "RP", "RA", "RR", "IR", "OR" ],
    [ "OS", "IP", "IA", "IUN", "RP", "RA", "RR", "IR", "OR" ],
    [ "OS", "IP", "IA", "RP", "IUN", "RA", "RR", "IR", "OR" ],
    [ "OS", "IP", "IA", "RP", "RA", "IUN", "RR", "IR", "OR" ],
    [ "OS", "IP", "IA", "RP", "RA", "RR", "IUN", "IR", "OR" ],
    [ "OS", "IP", "IA", "RP", "RA", "RR", "IR", "IUN", "OR" ],
    [ "OS", "IP", "IA", "RP", "RA", "RR", "IR", "OR", "IUN" ],
    ]:
    tests.append(actionSequence)

for actionSequence in [
    [ "OS", "RP", "RUN", "IP", "IA", "RA", "RR", "IR", "OR" ],
    [ "OS", "RP", "IP", "RUN", "IA", "RA", "RR", "IR", "OR" ],
    [ "OS", "RP", "IP", "IA", "RUN", "RA", "RR", "IR", "OR" ],
    [ "OS", "RP", "IP", "IA", "RA", "RUN", "RR", "IR", "OR" ],
    [ "OS", "RP", "IP", "IA", "RA", "RR", "RUN", "IR", "OR" ],
    [ "OS", "RP", "IP", "IA", "RA", "RR", "IR", "RUN", "OR" ],
    [ "OS", "RP", "IP", "IA", "RA", "RR", "IR", "OR", "RUN" ],
    ]:
    tests.append(actionSequence)

for actionSequence in [
    [ "OS", "RP", "RUO", "IP", "IA", "RA", "RR", "IR", "OR" ],
    [ "OS", "RP", "IP", "RUO", "IA", "RA", "RR", "IR", "OR" ],
    [ "OS", "RP", "IP", "IA", "RUO", "RA", "RR", "IR", "OR" ],
    [ "OS", "RP", "IP", "IA", "RA", "RUO", "RR", "IR", "OR" ],
    [ "OS", "RP", "IP", "IA", "RA", "RR", "RUO", "IR", "OR" ],
    [ "OS", "RP", "IP", "IA", "RA", "RR", "IR", "RUO", "OR" ],
    [ "OS", "RP", "IP", "IA", "RA", "RR", "IR", "OR", "RUO" ],
    ]:
    tests.append(actionSequence)

#Bug33386
for actionSequence in [
    [ "OS", "OUO", "RP", "RA", "IP", "IA", "IR", "RR", "OR" ],
    [ "OS", "RP", "OUO", "RA", "IP", "IA", "IR", "RR", "OR" ],
    [ "OS", "RP", "RA", "OUO", "IP", "IA", "IR", "RR", "OR" ],
    [ "OS", "RP", "RA", "IP", "OUO", "IA", "IR", "RR", "OR" ],
    [ "OS", "RP", "RA", "IP", "IA", "OUO", "IR", "RR", "OR" ],
    [ "OS", "RP", "RA", "IP", "IA", "IR", "OUO", "RR", "OR" ],
    [ "OS", "RP", "RA", "IP", "IA", "IR", "RR", "OUO", "OR" ],
    [ "OS", "RP", "RA", "IP", "IA", "IR", "RR", "OR", "OUO" ],
    ]:
    tests.append(actionSequence)

for actionSequence in [
    [ "OS", "IP", "IF", "OA", "RP", "RW", "IK", "OK" ],
    [ "OS", "IP", "IF", "RP", "OA", "RW", "IK", "OK" ],
    [ "OS", "IP", "RP", "IF", "OA", "RW", "IK", "OK" ],
    [ "OS", "IP", "IF", "OA", "RP", "IW", "RK", "OK" ],
    [ "OS", "IP", "IF", "RP", "OA", "IW", "RK", "OK" ],
    [ "OS", "IP", "RP", "IF", "OA", "IW", "RK", "OK" ],
    [ "OS", "IP", "IF", "OA", "RP", "OW", "RK", "IK" ],
    [ "OS", "IP", "IF", "RP", "OA", "OW", "RK", "IK" ],
    [ "OS", "IP", "RP", "IF", "OA", "OW", "RK", "IK" ]
    ]:
    tests.append(actionSequence)

# Pre-pickup transfers
tests.append([ "OS", "RT", "RP", "IT", "IP", "IA", "RA", "IR", "RR", "OR" ])
tests.append([ "OS", "RT", "RP", "IP", "IA", "RA", "IR", "RR", "OR" ])
tests.append([ "OS", "RP", "IT", "IP", "IA", "RA", "IR", "RR", "OR" ])
tests.append([ "OS", "RT", "RP", "RA", "IT", "IP", "IA", "IR", "RR", "OR" ])

# Submission to multiple users
tests.append([ "OS(,,R1+R2)", "IP", "IA", "RP", "RA", "IR", "RR", "OR" ])
tests.append([ "OS(,,R1+R2)", "R1T(R3)", "IP", "IA", "RP", "RA", "IR", "RR", "OR" ])
tests.append([ "OS(,,R1+R2)", "IP", "R1T(R3)", "IA", "RP", "RA", "IR", "RR", "OR" ])
tests.append([ "OS(,,R1+R2)", "IP", "IA", "R1T(R3)", "RP", "RA", "IR", "RR", "OR" ])

tests.append([ "OS(,I1+I2,)", "IP", "IA", "RP", "RA", "IR", "RR", "OR" ])
tests.append([ "OS(,I1+I2,)", "I1T(I3)", "IP", "IA", "RP", "RA", "IR", "RR", "OR" ])
tests.append([ "OS(,I1+I2,)", "RP", "I1T(I3)", "IP", "IA", "RA", "IR", "RR", "OR" ])
tests.append([ "OS(,I1+I2,)", "RP", "RA", "I1T(I3)", "IP", "IA", "IR", "RR", "OR" ])

for actionSequence in Combine([ [ "OS", "IP", "IA", "RP", "RA" ] ], Permute([ "RR", "IR", "OR"])):
    tests.append(actionSequence)

# A common thing in prod is for a 3rd party to uniamend trades at various
# points and this seems to commonly cause cache problems
umap = { "OUO":"O2UO", "RUO":"R2UO", "RUN":"R2UN", "IUN":"I2UN" }
for actionSequence in tests:
    t = [umap.get(x, x) for x in actionSequence]
    if t != actionSequence:
        tests.append(t)

