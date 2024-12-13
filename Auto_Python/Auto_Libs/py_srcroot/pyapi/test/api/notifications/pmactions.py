"""API test script for notifications"""

from notifications import *
from pyapi.util import PyAPITestProgram

# Private Matching
# A is AI, B is PI

tests = []

# AI Submits first
tests.append([ "AS", "BS", "BR" ])

# PI Submits first
tests.append([ "BS", "AS", "BR" ])
#tests.append([ "BSD", "BA", "AS", "BR"])
#tests.append([ "BSD", "BT", "BP", "BA", "AS", "BR"])

#If a deletes the match before B submits, B's deal should never match
tests.append([ "AS", "AMD", "BS", "BW" ])

# PI Chats - AI never finds out about it :-(
tests.append([ "BS", "BM", "AS", "BM", "BR" ])

# AI can't chat on their own trade, although they can find the trade in their
# unmatched folder and chat on that - because no notifications are received
# the notifications tests cannot test it!
# AI Chats
tests.append([ "BS", "AM", "AS", "BR" ])
#tests.append([ "BS(,D)", "AD", "AS", "BR" ])

# Allocations matching
tests.append([ "AS(3)", "BS", "BR" ])
tests.append([ "AS(3)", "BS(3)", "BR" ])
tests.append([ "BS", "AS(3)", "BR"])
tests.append([ "BS(3)", "AS(3)", "BR"])

# PTE
tests.append([ "AS", "BS", "BR", "ASPT(,C)", "BSPT(,C)", "BR" ])
tests.append([ "AS", "BS", "BR", "ASPT(,A)", "BSPT(,A)", "BR" ])

# Transfers
tests.append([ "BS", "BT", "BP", "AS", "BR" ])
tests.append([ "BS", "BT", "AS", "BP", "BR" ])
tests.append([ "BS", "AS", "BT", "BP", "BR" ])
tests.append([ "BS", "BT", "BP", "BW" ])
tests.append([ "BS", "B5T(B2)", "B2P", "AS", "BR", "B1K"])
tests.append([ "BS", "AT(A3)", "A3P", "AA", "BR", "AR"])

# Transfer to multiple users
tests.append([ "BS", "BT(B2+B3)", "B2P", "AS", "BR" ])
tests.append([ "BS", "BT(B2+B3)", "AS(,,B3)", "B3P", "BR" ])

