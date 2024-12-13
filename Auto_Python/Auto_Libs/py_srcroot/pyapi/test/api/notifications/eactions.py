"""API test script for notifications"""

from notifications import *
from pyapi.util import PyAPITestProgram
import pyapi.test.api.nonfunctional.util as nf_util

tests = []

# Swaptions

tests.append([ "AS(,S)", "BP", "BA", "AR", "BR", "ASPE", "BP", "BA", "AR", "BR" ])

# Negative test cases - exercise not allowed for allocated trades
tests.append([ "AS(2,S)", "BP", "BA", "AR", "BR"])
tests.append([ "AS(,S)", "BP", "BA(2)", "AA", "AR", "BR"])
tests.append([ "AS(,S)", "BP", "BA", "AR", "BR", "ASA(,2)", "BP", "BA", "AR", "BR"])

# Counterparty proposes exercise - this currently demonstrates BUG35223
#tests.append([ "*<", "AS(,S)", "BP", "BA", "AR", "BR", "*>", "BSPE", "AP", "AA", "BR", "AR" ])
# Shortcut for new physical exercise
npe = [ "*<", "AS(,S)", "BP", "BA", "AR", "BR", "ASPE", "*>" ]
# Reverse release order
tests.append(npe + [ "BP", "BA", "BR", "AR" ])
# A changes their mind
tests.append(npe + [ "AW" ])
tests.append(npe + [ "BP", "AW", "BK" ])

# B doesn't like it
tests.append(npe + [ "BJ", "AK" ])
tests.append(npe + [ "BP", "BW", "AK" ])
tests.append(npe + [ "BP", "BW", "ASPE", "BP", "BA", "AR", "BR" ])

# Pulls
tests.append(npe + [ "AL", "AA", "BP", "BA", "AR", "BR" ])
tests.append(npe + [ "AL", "BP", "AA", "BA", "AR", "BR" ])
tests.append(npe + [ "BP", "AL", "AA", "BA", "AR", "BR" ])

# Transfer
tests.append(npe + [ "AT", "AP", "BP", "BA", "AR", "BR" ])
tests.append(npe + [ "AT", "BP", "AP", "BA", "AR", "BR" ])
tests.append(npe + [ "AT", "BP", "BA", "AP", "AR", "BR" ])
tests.append(npe + [ "AT", "BP", "BA", "BR", "AP", "AR" ])

