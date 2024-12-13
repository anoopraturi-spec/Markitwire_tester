"""Demonstrates using eservimpl to create an IRS trade and get
the swdml representation thereof.
"""

import eservimpl
from pyscal import static_data
entityId = eservimpl.createEntity('Single Currency Interest Rate Swap')

def set(attr, val):
    eservimpl.setAttribute(entityId, attr, val)

set('Currency', 'GBP')
set('Tenor', '1y')

eservimpl.nextButton(entityId)

set('Book ID', 'Book1')
set('Party A', static_data.traderA.defaultLE.bic)
set('Party B', static_data.traderB.defaultLE.bic)
set('Direction A', 'Pay')
set('Notional', '5000000')
set('Fixed Rate', '5.0')

swml = eservimpl.getSwml(entityId)
swdml = eservimpl.getSwdml(entityId)
