"""API test script for notifications"""

from notifications import *

tests = [

# FirstAcceptAffirm
[ "KS", "AP", "ACA", "BP", "BC", "BA", "AR", "BR" ],
# SecondAcceptAffirm
[ "KS", "AP", "AC", "BP", "BCA", "AA", "AR", "BR" ],
# BothAcceptAffirm
[ "KS", "AP", "ACA", "BP", "BCA", "AR", "BR" ],
# BothAcceptAffirm2
[ "KS", "AP", "BP", "ACA", "BCA", "AR", "BR" ],
# RejectResubmitTwice1
[ "KS", "AJD", "KRS", "BJD", "KRS", "AP", "AC", "BP", "BC", "AA", "BA", "AR", "BR"],
# RejectResubmitTwice2
[ "KS", "AJD", "KRS", "AP", "BJD", "KRS", "AC", "BP", "BC", "AA", "BA", "AR", "BR"],
#BUG    "RejectResubmitTwice3
#[ "KS", "BP", "AJD", "KRS", "AP", "BJD", "KRS", "AP", "AC", "BP", "BC", "AA", "BA", "AR", "BR"],
# RejectWithdrawResubmit
[ "KS", "AJD", "KW", "KRS", "AP", "AC", "BP", "BC", "AA", "BA", "AR", "BR"],
# WithdrawWithdrawResubmit
[ "KS", "KW", "KW", "KRS", "AP", "AC", "BP", "BC", "AA", "BA", "AR", "BR"],
# RejectTerminate
[ "KS", "AP", "BP", "AJD", "KT", "BK"],
# Transfer1
[ "KS", "AP", "AT", "AP", "AC", "BP", "BC", "AA", "BA", "AR", "BR"],
# Transfer2
[ "KS", "AP", "AC", "AT", "AP", "BP", "BC", "AA", "BA", "AR", "BR"],
# Transfer3
[ "KS", "AP", "AC", "BP", "BC", "AA", "AT", "AP", "BA", "AR", "BR"],
# Transfer4
[ "KS", "AP", "AC", "BP", "BC", "AA", "BA", "AT", "AP", "AR", "BR"],
# Transfer Withdraw Transfer (MWDEV-25412)
[ "KS", "AT", "KW", "KRS", "AT", "KW", "KT"],
[ "KS", "AT", "KW", "KRS", "AT", "AP", "AJD", "KT"],
#[ "KS", "AT", "AP", "KW", "KRS", "AT", "AP", "AJD", "KT"],
#[ "KS", "AT", "KW", "AP", "KRS", "AT", "AP", "AJD", "KT"],
# MWDEV-24459
[ "KS", "AT", "KW", "KT"],
[ "KS", "AT", "AP", "KW", "KT", "AK"],
# Request Revision
[ "KS", "AP", "ARR", "KRS", "AC", "BP", "BC", "AA", "BA", "AR", "BR"],
# Both Request Revision, then broker resubmits
[ "KS", "AP", "ARR", "BP", "BRR", "KRS", "AC", "BC", "AA", "BA", "AR", "BR"],
# You can request revision many times
[ "KS", "AP", "ARR", "ARR", "ARR", "KRS", "AC", "BP", "BC", "AA", "BA", "AR", "BR"],
# Both Request Revision sequentially
[ "KS", "AP", "ARR", "KRS", "AC", "BP", "BRR", "KRS", "AC", "BC", "AA", "BA", "AR", "BR"],
# Bug 45488
[ "KS", "AP", "ACA", "KW", "KT", "AK" ],
[ "KS", "AP", "ACA", "AGAD", "KW", "KT", "AK" ],
[ "KS", "AP", "ACA", "ALO", "ALI", "AGAD", "KW", "KT", "AK" ],
[ "KS", "AP", "AC", "ALO", "ALI", "KW", "KT", "AK" ],
[ "KS", "AP", "AC", "ALO", "ALI", "AGAD", "KW", "KT", "AK" ],

[ "KS", "KW", "KRS", "AT", "AP", "ACA", "BP", "BC", "BA", "AR", "BR" ],
[ "KS", "KW", "KW", "KRS", "BP", "AP", "ACA", "BCA", "AR", "BR" ],

# Multiple Users

[ "KS(A1+A2)", "A1P", "ACA", "BP", "BCA", "AR", "BR" ],
[ "KS", "AJD", "KRS(A1+A2)", "A2P", "ACA", "BP", "BCA","AR", "BR"],
[ "KS", "AJD", "KRS(A2)", "A2P", "ACA", "BP", "BCA","AR", "BR"],

]

# Alternate happy paths
for actionSequence in Combine(Combine(\
    Permute(["AP", "AC", "BP", "BC"], [ ["AP", "AC"], ["BP", "BC"] ]), \
    Permute(["AA", "BA"])), \
    Permute(["AR", "BR"])):
        tests.append([ "KS" ] + actionSequence)

# Paths leading to termination
for actionSequence in Permute(["KW", "AP", "BP", "KT", "AK", "BK"], \
    [ ["AP", "KT"], ["BP", "KT"], ["KW", "KT"], ["KT", "AK"], ["KT", "BK"] ]):
        tests.append([ "KS" ] + actionSequence)

# Paths leading to resubmission after broker withdraws
for actionSequence in Combine(Combine( \
    Permute(["KW", "KRS", "AP", "AC", "BP", "BC"], [ ["KW", "KRS"], ["KRS", "AC"], ["KRS", "BC"], ["AP", "AC"], ["BP", "BC"] ]), \
    Permute(["AA", "BA"])), \
    Permute(["AR", "BR"])):
        tests.append([ "KS" ] + actionSequence)

for actionSequence in Combine( \
    Permute(["AJD", "KRS", "AP", "AC", "BP", "BC"], [ ["AJD", "KRS"], ["KRS", "AP"], ["KRS", "BC"], ["AP", "AC"], [ "BP", "BC" ] ]), \
    [ ["AA", "BA", "AR", "BR"] ]):
        tests.append([ "KS" ] + actionSequence)

# Bugs here
#for actionSequence in Combine( \
#    Permute(["AJD", "BJD", "KRS", "AP", "AC", "BP", "BC"], [ ["AJD", "KRS"], ["BJD", "KRS"], ["KRS", "AC"], ["KRS", "BC"], ["AP", "AC"], [ "BP", "BC" ] ]), \
#    [ ["AA", "BA", "AR", "BR"] ]):
#        tests.append([ "KS" ] + actionSequence)
