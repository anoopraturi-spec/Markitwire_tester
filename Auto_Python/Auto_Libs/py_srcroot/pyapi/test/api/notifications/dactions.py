"""API test script for notifications"""
# -*- python-indent: 4 -*-

from notifications import *

tests = []
eu_tests = []

# New Trade shortcut
nt = ["*<", "AS", "BP", "BA", "AR", "BR", "*>" ]

# Happy paths
for actionSequence in Permute([ "BP", "BA", "AR", "BR" ], [ ["BP", "BA"], ["BA", "BR"], ["BA", "AR"] ]):
    tests.append([ "AS" ] + actionSequence)
    tests.append(nt + [ "ASA" ] + actionSequence)

# Uniamends
for actionSequence in Permute([ "AU", "BP", "BA", "AR", "BR" ], [ ["BP", "BA"], ["BA", "BR"], ["BA", "AR"] ]):
    tests.append([ "AS" ] + actionSequence)
    tests.append(nt + [ "ASA" ] + actionSequence)

# Uniamend with new value should overwrite it, and an empty value you clear it
# (we have checks for PD contents in DVHSets)
tests.append([ "AS", "AU(P,TI,7)", "AU(P,TI,8)", "BP", "BA", "AR", "BR" ])
tests.append([ "AS", "AU(P,TI,7)", "AU(P,TI,)", "BP", "BA", "AR", "BR" ])

# Test for bug MWDEV-35085
tests.append([ "*<", "A2LO", "AS", "AT", "ALI", "AGDVH(A1)", "*>", "AP", "BP", "BA", "AR", "BR" ])

# Test for bug 41644
tests.append([ "AS", "AU(P,AF60,T)", "AU(P,AF60,F)", "AU(P,AF60,T)", "BP", "BA", "AR(AF60,F)", "BR" ])

# Submit to multiple users
tests.append([ "AS(,,B1+B2)", "B2P", "BA", "AR", "BR" ])

# Transfer to multiple users
tests.append([ "AS", "BT(B2+B3)", "B2P", "BA", "AR", "BR" ])
tests.append([ "AS", "AT(A2+A3)", "BP", "BA", "A2P", "AR", "BR" ])
tests.append([ "AS", "AT(A2+A3)", "BJ" ])
tests.append([ "AS", "AT(A2+A3)", "BP", "BW" ])
tests.append([ "AS", "AT(A2+A3)", "BP", "A3P", "BW", "AK" ])

# Supertransfer
tests.append([ "AS", "A5T(A2)", "BP", "BA", "AP", "AR", "BR", "A1K" ])
tests.append([ "AS", "BP", "A5T(A2)", "BA", "AP", "AR", "BR", "A1K" ])
tests.append([ "AS", "BP", "BA", "A5T(A2)", "AP", "AR", "BR", "A1K" ])
tests.append([ "AS", "BP", "BA", "BR", "A5T(A2)", "AP", "AR", "A1K" ])

tests.append([ "AS", "A5T(A2)", "A1K", "BP", "BA", "AP", "AR", "BR" ])
tests.append([ "AS", "A5T(A2)", "BP", "A1K", "BA", "AP", "AR", "BR" ])
tests.append([ "AS", "A5T(A2)", "BP", "BA", "A1K", "AP", "AR", "BR" ])
tests.append([ "AS", "A5T(A2)", "BP", "BA", "AP", "A1K", "AR", "BR" ])
tests.append([ "AS", "A5T(A2)", "BP", "BA", "AP", "AR", "A1K", "BR" ])

tests.append([ "AS", "A5T(A2)", "A1K", "BP", "BA", "AP", "A5T(A1)", "AP", "AR", "BR", "A2K" ])
tests.append([ "AS", "A5T(A2)", "BP", "A1K", "BA", "AP", "A5T(A1)", "AP", "AR", "BR", "A2K" ])
tests.append([ "AS", "A5T(A2)", "BP", "BA", "A1K", "AP", "A5T(A1)", "AP", "AR", "BR", "A2K" ])
tests.append([ "AS", "A5T(A2)", "BP", "BA", "AP", "A1K", "A5T(A1)", "AP", "AR", "BR", "A2K" ])

tests.append([ "AS", "A5T(A2)", "AP", "AW", "A1K" ])
tests.append([ "AS", "A5T(A2)", "AP", "A1K", "AW" ])
tests.append([ "AS", "A5T(A2)", "A1K", "AP", "AW" ])

tests.append([ "ASD", "A5GDVH(A1)", "A5T(A2)", "AP", "A1GDVH(A1,1)", "A1K", "ADD" ])
tests.append([ "ASD", "A5GDVH(A1)", "A5T(A2)", "AP", "ADD", "A1GDVH(A1,1)", "A1K" ])
tests.append([ "ASD", "A5GDVH(A1)", "A5T(A2)", "AP", "ADD", "A1LO", "A1LI", "A1GDVH(A1,1)", "A1K" ])

# Pre-pickup supertransfer - B1 does not acknowledge
# This doesn't work as I'd expect.  B2 gets added to the users, but B1 is not removed
# B1 or B2 can pick up (i.e. it is as if the deal was originally addressed to both B1
# and B2).  Not sure if this was intentional or an accident, given SuperTransfer after
# pickup doesn't behave this way.
#tests.append([ "AS", "B5T(B2)", "BP", "BA", "AP", "AR", "BR" ])
#tests.append([ "AS", "B5T(B2)", "B1P", "B1A", "AP", "AR", "B1R" ])

#tests.append([ "AS", "B5T(B2)", "B5T(B1)", "BP", "BA", "AP", "AR", "BR" ])

# "Uniamend" by a 3rd party
tests.append([ "AS", "A2U", "BP", "BA", "AR", "BR" ])
tests.append([ "AS", "BP", "BW", "A2U", "AK" ])

# "Uniamend" private data on release
tests.append([ "AS", "AU(P,TI,9)", "BP", "BA", "AR(TI,)", "BR" ])

# An uniamend that doesn't change the data should not
# update the private version or send a notification
tests.append([ "AS", "AU(P,AF1,0)", "AU(N,AF1,0)", "BP", "BA", "AR", "BR" ])
tests.append([ "AS", "AU(P,AF1,0)", "BP", "AU(N,AF1,0)", "BA", "AR", "BR" ])
tests.append([ "AS", "AU(P,AF1,0)", "BP", "BA", "AU(N,AF1,0)", "AR", "BR" ])
tests.append([ "AS", "AU(P,AF1,0)", "BP", "BA", "AR", "AU(N,AF1,0)", "BR" ])
tests.append([ "AS", "AU(P,AF1,0)", "BP", "BA", "AR", "BR", "AU(N,AF1,0)" ])

tests.append([ "AS" ] + [ "AU" ] * 40 + [ "BP", "BA", "AR", "BR" ])

# An uniamend that updates the swPrivateDealSinkConfirmation alone should
# not cause an update
tests.append([ "AS", "AU(D,CF,1)", "BP", "BA", "AR", "BR" ])
tests.append([ "AS", "BP", "AU(D,CF,1)", "BA", "AR", "BR" ])
tests.append([ "AS", "BP", "BA", "AU(D,CF,1)", "AR", "BR" ])
tests.append([ "AS", "BP", "BA", "AR", "AU(D,CF,1)", "BR" ])
tests.append([ "AS", "BP", "BA", "AR", "BR", "AU(D,CF,1)" ])

for actionSequence in Permute([ "BU", "BP", "BA", "AR", "BR" ], \
    [ ["BP", "BU"], ["BP", "BA"], ["BA", "BR"], ["BA", "AR"] ]):
    tests.append([ "AS" ] + actionSequence)
    tests.append(nt + [ "ASA" ] + actionSequence)

for actionSequence in Permute([ "AU", "BU", "BP", "BA", "AR", "BR" ], \
    [ ["BP", "BU"], ["BP", "BA"], ["BA", "BR"], ["BA", "AR"] ]):
    tests.append([ "AS" ] + actionSequence)
    tests.append(nt + [ "ASA" ] + actionSequence)

# Transfers
for actionSequence in Permute([ "AT", "AP", "BP", "BA", "AR", "BR" ], \
    [ ["AT", "AP"], ["AP", "AR"], ["BP", "BA"], ["BA", "BR"], ["BA", "AR"] ]):
    tests.append([ "AS" ] + actionSequence)
    tests.append(nt + [ "ASA" ] + actionSequence)

tests.append(nt + [ "ASA", "BP", "AW", "BU(-1)", "BK" ])
#tests.append(nt + [ "ASPT", "BP", "BA", "AR", "BR" ])

tests.append([ "AS", "BT", "BP", "BA", "AR", "BR" ])

# Bug 45422
tests.append([ "AS", "BP", "BA(,3)", "BT", "AA", "AR", "BP", "BR" ])
tests.append([ "AS", "BP", "BA(,3)", "BT", "AA", "BP", "AR", "BR" ])
tests.append([ "AS", "BP", "BA(,3)", "BT", "AA", "BP", "BR", "AR" ])

tests.append([ "AS", "BP", "BT", "BP", "BA", "AR", "BR" ])
tests.append([ "AS", "BP", "BA", "BT", "BP", "AR", "BR" ])
tests.append([ "AS", "BP", "BA", "AR", "BT", "BP", "BR" ])

tests.append([ "AS", "BP", "BT", "AM", "BP", "AM", "BA", "AR", "BR" ])
tests.append([ "AS", "BP", "BA", "BT", "AM", "BP", "AM", "AR", "BR" ])

tests.append([ "AS", "AT", "BT", "AP", "BP", "BA", "AR", "BR" ])
tests.append([ "AS", "BT", "AT", "AP", "BP", "BA", "AR", "BR" ])
tests.append([ "AS", "BP", "BT", "AT", "AP", "BP", "BA", "AR", "BR" ])
tests.append([ "AS", "BP", "BT", "AT", "BP", "AP", "BA", "AR", "BR" ])
tests.append([ "AS", "BP", "BA", "BT", "AT", "AP", "BP", "AR", "BR" ])
tests.append([ "AS", "BP", "BA", "BT", "AT", "BP", "AP", "AR", "BR" ])
tests.append([ "AS", "BP", "AT", "BA", "BT", "BP", "AP", "AR", "BR" ])
tests.append([ "AS", "BP", "AT", "BA", "BT", "BP", "BR", "AP", "AR" ])

# Bug MWDEV-32160
tests.append([ "AS", "BP", "BM", "BA(,3)", "AT", "BM", "BT", "AP", "AA", "BP", "BR", "AR" ])


# Drafts
tests.append([ "ASD(,,U)", "ADD" ])
# MWDEV-35852
tests.append([ "ASD(,,U)", "AT", "AP", "ADD"])

#BUG37372
tests.append([ "ASD(,,U)", "ADU(U)", "ADD" ])
# Also want to submit unaddressed, modify unadressed, then address and affirm
# Also want to readdress to a different user
# Also want to readdress to a different participant
#END BUG37372
tests.append([ "ASD", "ADD" ])
tests.append([ "ASD", "ADU", "ADD" ])
tests.append([ "ASD", "AA", "BP", "BA", "AR", "BR" ])
tests.append([ "ASD", "ADU", "AA", "BP", "BA", "AR", "BR" ])

tests.append([ "ASD", "ADU(C1)", "ADD" ])
# MWDEV-23772
tests.append([ "ASD", "ADU(C1)", "AA", "CP", "CA", "CR", "AR" ])
tests.append([ "ASD", "ADU(C1)", "AA", "CP", "CA", "CR", "AR", "ASA", "CP", "CA", "CR", "AR" ])

# MWDEV-37263
tests.append([ "ASD", "ADU(C1)", "AA", "CP", "CA", "CR", "AR", "ASA", "CP", "CA", "CR", "AR", "*<", "APGE(1,0)", "APGE(2,0)", "ALD(1,0)", "ALD(2,0)", "*>" ])
tests.append([ "ASD", "ADU(C1)", "AA", "CP", "CA", "CR", "AR", "ASA", "CP", "CA", "CR", "AR", "*<", "APGE(1,0)", "APGE(2,0)", "ALD(2,0)", "ALD(1,0)", "*>" ])
tests.append([ "ASD", "ADU(C1)", "AA", "CP", "CA", "CR", "AR", "ASA", "CP", "CA", "CR", "AR", "*<", "APGE(1,0)", "APGE(2,0)", "APGE(2,1)", "ALD(2,0)", "ALD(1,0)", "ALD(2,1)", "*>" ])
tests.append([ "ASD", "ADU(C1)", "AA", "CP", "CA", "CR", "AR", "ASA", "CP", "CA", "CR", "AR", "*<", "APGE(1,0)", "APGE(2,0)", "ALD(1,0)", "ALD(2,0)", "*>", "CU" ])

tests.append([ "ASD", "AT", "AP", "AA", "BP", "BA", "AR", "BR" ])
tests.append([ "ASD", "AT", "A2P", "A2DU", "A2T(A1)", "A1P", "A1A", "A1T(A3)", "A3P", "BP", "BA", "A3R", "BR" ])

# Chats
# You can chat whenever you like until you release (NB the counterparty
# may not see any chats after they release).

for actionSequence in Permute([ "AM", "BP", "BA", "AR", "BR" ], \
    [ ["BP", "BA"], ["BA", "BR"], ["BA", "AR"], ["AM", "AR"] ]):
    tests.append([ "AS" ] + actionSequence)
    tests.append(nt + [ "ASA" ] + actionSequence)

for actionSequence in Permute([ "BM", "BP", "BA", "AR", "BR" ], \
    [ ["BP", "BA"], ["BA", "BR"], ["BA", "AR"], ["BM", "BR"] ]):
    tests.append([ "AS" ] + actionSequence)
    tests.append(nt + [ "ASA" ] + actionSequence)

for actionSequence in Permute([ "AM", "BM", "BP", "BA", "AR", "BR" ], \
    [ ["BP", "BA"], ["BA", "BR"], ["BA", "AR"], ["AM", "AR"], ["BM", "BR"] ]):
    tests.append([ "AS" ] + actionSequence)
    tests.append(nt + [ "ASA" ] + actionSequence)

# Two consecutive chats
tests.append([ "AS", "AM", "AM", "BM", "BM", "BP", "AM", "AM", "BM", "BM", "BA", "AM", "AM", "BM", "BM", "AR", "BR" ])

# Pulls and Login/Logouts
tests.append([ "ALO", "BLO", "ALI", "AS", "BLI", "AL", "AA", "BP", "BA", "AR", "BR" ])
tests.append([ "BLO", "AS", "BLI", "AL", "AA", "BP", "BA", "AR", "BR" ])
tests.append([ "AS", "BLO", "BLI", "AL", "AA", "BP", "BA", "AR", "BR" ])

# BUG: B is notified of the withdraw
#tests.append([ "BLO", "AS", "BLI", "AW" ])

# Pulls
tests.append([ "AS", "AL", "BM", "AW" ])

# The following tests will be run on an original test and an amendment
subtests = [
# Pulls
[ "AL", "AW" ],
[ "BP", "AL", "AW", "BK" ],
[ "AL", "AA", "BP", "BA", "AR", "BR" ],
[ "AL", "BP", "AA", "BA", "AR", "BR" ],
[ "BP", "AL", "AA", "BA", "AR", "BR" ],
[ "AL", "AA", "BP", "AL", "AA", "BA", "AR", "BR" ],
[ "AL", "AT", "AP", "AA", "BP", "BA", "AR", "BR"],

# Engineer a Uniamend/Bilateral change collision that should be resolved
[ "AL", "BP", "BU", "AA(,3)", "BA", "AR", "BR" ],

# Withdraw
[ "AW" ],
[ "BP", "BW", "AK" ],
[ "AU", "AW", "AU" ],
[ "BP", "AW", "BK" ],
[ "AU", "BP", "AU", "AW", "AU", "BK", "AU" ],
[ "BP", "BU", "AW", "BU", "BK", "BU" ],
[ "AU", "BP", "AU", "BU", "AW", "AU", "BU", "BK", "AU", "BU" ],
# Can transfer before cpty withdraws
[ "AT", "BP", "AP", "BW", "AK" ],

# Can't tranfer between withdraw and acknowlegde - much to BNP's frustration (BUG36849)
#[ "BP", "BW", "AT", "AP", "AK" ],

# Umm - A doesn't have to pickup before Ack if the transfer started before the withdraw - A bug?
# Can pickup but output DVH is same as input (BUG)
#[ "AT", "BP", "BW", "AP", "AK" ],
#[ "AT", "BJ", "AP", "AK" ],

[ "AT", "BP", "BW" ],

# Withdraw Chat
# You are not allowed to send chat's once the deal is withdrawn, but
# Sending chat's shouldn't stop you withdrawing.
[ "AM", "AW" ],
[ "BM", "AW" ],
[ "BM", "AM", "AW" ],
[ "BP", "BM", "AW", "BK"],
[ "AM", "BP", "AM", "AW", "BK" ],
[ "AM", "BP", "AM", "BM", "AW", "BK" ],

# Reject
[ "BJ", "AK" ],
[ "AU", "BJ", "AU", "AK", "AU" ],

#BUG 29102
#[ "AU", "BJ", "AU", "AK", "AU", "BU" ],

# RejectChat

# You are not allowed to send chat's once the deal is rejected, but
# Sending chat's shouldn't stop you rejecting.

[ "BM", "BJ", "AK" ],
[ "AM", "BJ", "AK" ],
[ "AM", "BM", "BJ", "AK" ],

# Bug 34465
[ "AT", "BP", "AP", "AL", "AW", "BK" ],
# Bug 34465 - When B logs in is important....
[ "AT", "BLO", "BLI", "BP", "AP", "AL", "AW", "BK" ]

]

for actionSequence in subtests:
    tests.append([ "AS" ] + actionSequence)
    tests.append(nt + [ "ASA" ] + actionSequence)

# Allocations

tests.append([ "AS(3)", "BP", "BA", "AR", "BR" ])
tests.append([ "AS", "BP", "BA(3)", "AA", "AR", "BR" ])

# Biamends

# B reJects Amendment
bja = [ "ASA", "BJ", "AK"]

# A Withdraws Amendment
awa = [ "ASA", "AW"]

# B Pickup, A Withdraws Amendment
bpawa = [ "ASA", "BP", "AW", "BK"]

# Happy Path A Amendment
hpaa = [ "ASA", "BP", "BA", "AR", "BR"]

# Happy Path B Amendment
hpba = [ "BSA", "AP", "AA", "BR", "AR"]

# Bug 35153
tests.append(nt + [ "ASA", "BLO", "BLI", "BGAD", "BP", "BA", "AR", "BR"])

# Draft amendments
tests.append(nt + [ "ASA(,,D)", "AA", "BP", "BA", "AR", "BR" ])
tests.append(nt + [ "ASA(,,D,,U)", "ADU", "AA", "BP", "BA", "AR", "BR" ])
tests.append(nt + [ "ASA(,,D,,U)", "ADU(U)", "ADD" ])
#tests.append(nt + [ "ASA(,,D)", "ADU(C1)", "ADD" ])
#tests.append(nt + [ "ASA(,,D)", "ADU(C1)", "AA", "CP", "CA", "CR", "AR" ])

tests.append(nt + hpba)
tests.append(nt + bja + bja)
tests.append(nt + bja + hpaa)
tests.append(nt + bja + hpba + hpaa + bja + bja + bja + hpaa + hpba + hpaa + awa + bpawa + hpaa)

def constructEuTests():
        def RemoveAllEUReleases(t):
            try:
                while True:
                    t.remove("BR")
            except ValueError:
                return t

        def ExcludeFromEUTests(t):
            def rindex(l, i):
                t = l[:]
                t.reverse()
                return len(l) - t.index(i) - 1

            def SplitIntoVersions(t):
                v = [ [] ]
                for k in t:
                    if k in ["ASA", "BSA"]:
                        v.append([])
                    v[-1].append(k)
                return v

            def ValueOrDefault(f, d):
                try:
                    return f()
                except ValueError:
                    return d

            for v in SplitIntoVersions(t):
                lastEUAffirm = ValueOrDefault(lambda: rindex(v, "BA"), -1)
                lastEURelease = ValueOrDefault(lambda: v.index("BR"), -1)
                lastBankAffirm = ValueOrDefault(lambda: rindex(v, "AA"), -1)
                lastBankRelease = ValueOrDefault(lambda: rindex(v, "AR"), -1)
                lastEUAmend = ValueOrDefault(lambda: rindex(v, "BA(,3)"), -1)
                lastAffirm = max(lastEUAffirm, lastBankAffirm)
                if lastEURelease != -1 and lastAffirm + 1 != lastEURelease and \
                        (lastAffirm + 2 != lastEURelease or lastAffirm + 1 != lastBankRelease) and \
                        lastEUAmend == -1:
                    return True
            return False

        # EU's Auto-release, therefore only a subset of the tests are
        # valid if an end user is involved - any which include an action between
        # the Affirm and Release must be excluded
        my_eu_tests = []
        broken_eu_tests = [
            # BEGIN BUG38574
            ['AS', 'BP', 'BU', 'AW', 'BU', 'BK', 'BU'],
            ['*<', 'AS', 'BP', 'BA', 'AR', 'BR', '*>', 'ASA', 'BP', 'BU', 'AW', 'BU', 'BK', 'BU'],
            ['*<', 'AS', 'BP', 'BA', 'AR', 'BR', '*>', 'ASA', 'AU', 'BP', 'AU', 'BU', 'AW', 'AU', 'BU', 'BK', 'AU', 'BU'],
            ['AS', 'BP', 'BA', 'AR', 'ASA', 'BP', 'BU', 'AW', 'BU', 'BK', 'BU'],
            ['AS', 'BP', 'BA', 'AR', 'ASA', 'BP', 'BU', 'AW', 'BU', 'BK', 'BU'],
            ['AS', 'AU', 'BP', 'AU', 'BU', 'AW', 'AU', 'BU', 'BK', 'AU', 'BU'],
            # END BUG38574
        ]
        for t in tests:
            if not ExcludeFromEUTests(t):
                eut = RemoveAllEUReleases(t[:])
                if not eut in my_eu_tests:
                    my_eu_tests.append(eut)
        return my_eu_tests

eu_tests = constructEuTests()


