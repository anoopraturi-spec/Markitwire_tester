"""API test script for notifications"""

from notifications import *

tests = [
[ "AS", "PP", "BP", "BA", "PCA", "PRA", "ARN", "BRN", "PRB" ],
[ "AS", "BP", "PJ", "ACNPB", "BK", "BPN", "BAN", "ARN", "BRN" ],
[ "AS", "PP", "BP", "PJ", "ACNPB", "BK", "BPN", "BAN", "ARN", "BRN" ],
#[ "AS", "PP", "BP", "PJ", "AT", "AP", "ACNPB", "BK", "BPN", "BAN", "ARN", "BRN" ],
[ "AS", "PJ", "AW" ],
[ "AS", "BP", "PJ", "AW", "BK" ],
[ "AS", "PP", "PJ", "AW" ],
[ "AS", "PP", "BP", "PJ", "AW", "BK" ],
[ "AS", "BP", "BA", "PP", "PRR", "AA", "BA", "PCA", "PRA", "ARN", "BRN", "PRB" ],
[ "AS", "PP", "BP", "BA", "PRR", "AA", "BA", "PCA", "PRA", "ARN", "BRN", "PRB" ],
[ "AS", "PP", "BP", "BA", "PRR", "AA", "AL", "AA",
              "BA", "PRR", "AA", "BA", "PCA", "PRA", "ARN", "BRN", "PRB" ],
[ "AS", "PP", "BP", "BA", "PRR", "AA", "AL", "AA",
              "BAC", "BL", "BA", "AA", "PRR", "AA", "BA", "PCA", "PRA", "ARN", "BRN", "PRB" ],
[ "AS", "BP", "BAC", "AA", "PP",
                    "PRR", "AA", "BA", "PCA", "PRA", "ARN", "BRN", "PRB" ],
[ "AS", "PP", "BP", "BAC", "AA",
                    "PRR", "AA", "BA", "PCA", "PRA", "ARN", "BRN", "PRB" ],
[ "AS", "AL", "AA", "PJ", "AW" ],
[ "AS", "AL", "AA", "PJ", "BP", "AW", "BK" ],
[ "AS", "BP", "BA", "PP", "PRR", "AW", "BK", "PK" ],
[ "*LO", "*LI", "BLO", "AS", "BLI", "PJ", "AW"],
[ "*LO", "*LI", "BLO", "AS", "BLI", "PJ", "ACNPB", "BPN", "BAN", "ARN", "BRN"],
[ "AS", "AT", "AP", "AL", "AW"],
[ "AS", "AT", "AP", "PP", "BP", "BA", "PCA", "PRA", "ARN", "BRN", "PRB"],
]

# Pre-Pickup Transfers
subtests = [
[ "AS", "AT", "BP", "BA", "PP", "PC", "PAA", "PAB", "PRA", "BRN", "PRB", "APN", "ARN" ],
[ "AS", "AT", "BP", "BA", "PP", "PCA", "PRA", "BRN", "PRB", "APN", "ARN" ],
[ "AS", "BP", "AT", "BA", "PP", "PCA", "PRA", "BRN", "PRB", "APN", "ARN" ],
[ "AS", "BP", "BA", "AT", "PP", "PCA", "PRA", "BRN", "PRB", "APN", "ARN" ],
[ "AS", "BP", "BA", "PP", "AT", "PCA", "PRA", "BRN", "PRB", "APN", "ARN" ],
[ "AS", "AT(A2+A3)", "BP", "BA", "PP", "PCA", "PRA", "BRN", "PRB", "A2PN", "A2RN" ],
[ "AS", "AT(A2+A3)", "A2P", "BP", "BA", "PP", "PCA", "PRA", "BRN", "PRB", "A2RN" ],
[ "AS", "BT", "BP", "BA", "PP", "PCA", "PRA", "BRN", "PRB", "ARN" ],
]

for actionSequence in subtests:
    tests.append(actionSequence)

# Drafts
tests.append([ "ASD(,,U)", "ADD" ])
tests.append([ "ASD(,,U)", "AT", "AP", "ADD" ])
tests.append([ "ASD(,,U)", "ADU(U)", "ADD" ])
tests.append([ "ASD", "ADD" ])
tests.append([ "ASD", "ADU", "ADD" ])
tests.append([ "ASD", "AA", "BP", "BA", "PP", "PCA", "PRA", "ARN", "BRN", "PRB" ])
tests.append([ "ASD", "ADU", "AA", "BP", "BA", "PP", "PCA", "PRA", "ARN", "BRN", "PRB" ])

tests.append([ "ASD", "ADU(D1,E1)", "ADD" ])
#tests.append([ "ASD", "ADU(D1,E1)", "AA", "DP", "DA", "PP", "PCA", "PRA", "ARN", "DRN", "PRB" ])

for actionSequence in \
    Combine( \
        Combine( \
            Permute(["BP", "BA", "PP"], [ ["BP", "BA"] ]),
            [ [ "PC" ] ]
        ), \
        Permute(["PAA", "PRA", "ARN", "PAB", "BRN", "PRB"], [ ["PAA", "PRA"], ["PAA", "ARN"], ["PAB", "PRB"], ["PAB", "BRN"] ]) \
    ):
        tests.append(["AS"] + actionSequence)
