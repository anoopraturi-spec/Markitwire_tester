"""API test script for notifications"""

tests = []

tests.append([ "AS", "BS" ])

#If a deletes the match before B submits, B's deal should never match
tests.append([ "AS", "AMD", "BS", "BMD" ])

# A Uniamending shouldn't prevent B's trade matching
tests.append([ "AS", "AU", "BS", "AU", "BU" ])

# A Uniamending shouldn't prevent A deleting the match and A can uniamend afterwards
tests.append([ "AS", "AU", "AMD", "AU" ])

# Amending it such that it no longer matches, B's deal should not match
tests.append([ "AS", "AMU", "BS", "AMD", "BMD" ])

# Amending it such that it no longer matches, B's deal should not match, until after B amends
tests.append([ "AS", "AMU", "BS", "BMU" ])

# Delete after amending
tests.append([ "AS", "AMU", "AMD" ])

# Delete after amending with uniamends
tests.append([ "AS", "AU", "AMU", "AU", "AMD", "AU" ])

# Allocations matching
tests.append([ "AS", "BS(3)" ])
tests.append([ "AS(3)", "BS(3)" ])
#Bug: the disabling of post trade events busted credit matching allocations. these trades are now stuck in major 2 limbo.
#tests.append([ "AS(3,C)", "BS(3)" ])
#Bug: SWDML bust
#tests.append([ "AS(,C)", "BS(3)" ])

# Add tests with credit trades
for test in tests[:]:
    if tests[-1][0] == 'AS':
        tests.append(test[:])
        tests[-1][0] = 'AS(,C)'

