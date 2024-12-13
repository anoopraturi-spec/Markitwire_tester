"""API test script for notifications"""

from swig_pyapi import *
from pyapi.util import *
from notifications import *

########################################################
# See Bug 28885 - clearing house notifications flawed. #
########################################################

tests = []
# New Trade shortcut
nt = [ "*<", "AS", "BP", "BA", "AR", "BR", "*>" ]

tests.append(nt + [ "BSFC", "ASFC", "CAFC", "CDC" ])
tests.append(nt + [ "ASFC", "BSFC", "CAFC", "CDC" ])

tests.append(nt + [ "ASFC", "BSFC", "CCSU", "CAFC", "CDC" ])
tests.append(nt + [ "ASFC", "BSFC", "CAFC", "CCSU", "CDC" ])
tests.append(nt + [ "ASFC", "BSFC", "CCSU", "CAFC", "CCSU", "CDC" ])

#BUG37426
tests.append(nt + [ "ASFC", "BSFC", "CRFC", "ASA", "BP", "BA", "AR", "BR" ])
tests.append(nt + [ "ASFC", "BSFC", "CCSU", "CRFC", "ASA", "BP", "BA", "AR", "BR" ])

# New Cleared Trade shortcut
nct = [ "*<", "AS", "BP", "BA", "AR", "BR", "BSFC", "ASFC", "CAFC", "*>" ]

# Declear any time up to and including both Affirm
tests.append(nct + [ "CDC", "ASA", "BP", "BA", "AR", "BR", "BSFC", "ASFC", "CAFC"])
tests.append(nct + [ "ASA", "CDC", "BP", "BA", "AR", "BR", "BSFC", "ASFC", "CAFC"])
tests.append(nct + [ "ASA", "BP", "CDC", "BA", "AR", "BR", "BSFC", "ASFC", "CAFC"])
tests.append(nct + [ "ASA", "BP", "BA", "CDC", "AR", "BR", "BSFC", "ASFC", "CAFC"])

# Reject/Withdraw before declear and try again
tests.append(nct + [ "ASA", "BJ", "AK", "ASA", "BP", "BA", "CDC", "AR", "BR"])
tests.append(nct + [ "ASA", "BP", "BW", "AK", "ASA", "BP", "BA", "CDC", "AR", "BR"])
tests.append(nct + [ "ASA", "BP", "AW", "BK", "ASA", "BP", "BA", "CDC", "AR", "BR"])
tests.append(nct + [ "ASA", "AU", "BP", "BW", "AK"])

# Clearing house rejects - give up
tests.append(nct + [ "ASA", "BP", "BA", "CRDC", "AW", "BK"])

# Clearing house rejects - try again
tests.append(nct + [ "ASA", "BP", "BA", "CRDC", "AA", "CDC", "AR", "BR"])
tests.append(nct + [ "ASA", "BP", "BA", "CCSU", "CRDC", "AA", "CCSU", "CDC", "AR", "BR"])

# Clearing house rejects - try again, with amendment
tests.append(nct + [ "ASA", "BP", "BA", "CRDC", "AA(,2000000)", "BA", "CDC", "AR", "BR"])
tests.append(nct + [ "ASA", "BP", "BA", "CRDC", "AA(,2000000)", "BA", "CCSU", "CDC", "AR", "BR"])

# Drafts
#MWDEV-38209
#tests.append([ "*<", "*LO(X)", "A1LI(X)", "A2LI(X,^A1)", "D1LI(X,A2)", "ASD", "AT", "A1LO", "AP", "ADU(D1)", "AA", "DP", "DA", "DR", "AR", "ASFC", "DSFC", "CLI(X,A1)", "CLD(2,0)", "CGDVH(D1)", "CAFC", "*>" ])
tests.append([ "ASD", "AT", "A1LO", "AP", "ADU(D1)", "AA", "DP", "DA", "DR", "AR", "ASFC", "DSFC", "CLD(2,0)", "CAFC", "A1LI" ])
tests.append([ "ASD", "AT", "AP", "ADU(D1)", "AA", "DP", "DA", "DR", "AR", "ASFC", "DSFC", "CLD(2,0)", "CAFC" ])

