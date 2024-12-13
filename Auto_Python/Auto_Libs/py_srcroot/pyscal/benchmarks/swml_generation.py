"""mark pascal performance benchmark

Test swml generation for IRS and FRA.

run by run_benchmarks.sh: 0m23.050s

"""

import pyscal
import pyscal.factoryplus

fw = pyscal.factoryplus.FactoriesWrapper()

def makeFRA():
    entity = pyscal.Entity("FRA", fw.factories)
    entity['Currency'] = 'USD'
    entity['Start Date Tenor'] = '1m'
    entity['End Date Tenor'] = '1y'
    entity.nextButton()
    entity.applicationId = 30000
    entity['Direction A'] = 'Buy'
    entity['Party A'] = pyscal.static_data.traderA.defaultLE.bic
    entity['Party B'] = pyscal.static_data.traderB.defaultLE.bic
    entity['Book ID'] = 'Book1'
    entity['Fixed Rate'] = 5.0
    entity['Notional'] = 1000000
    return entity

def makeIRS():
    entity = pyscal.Entity("Single Currency Interest Rate Swap", fw.factories)
    entity['Currency'] = 'USD'
    entity['Tenor'] = '1y'
    entity.nextButton()

    entity['Party A'] = pyscal.static_data.traderA.defaultLE.bic
    entity['Party B'] = pyscal.static_data.traderB.defaultLE.bic
    entity['Fixed Rate'] = 5.0
    entity['Notional'] = 1000000
    entity['Book ID'] = 'Book1'
    entity['Direction A'] = 'Pay'
    entity['Have Break'] = True
    return entity

for entity in [makeFRA(), makeIRS()]:
    for i in range(5001):
        entity.generateSWML()

