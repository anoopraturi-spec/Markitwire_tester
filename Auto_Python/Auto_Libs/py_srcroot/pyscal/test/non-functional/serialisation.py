#! /usr/bin/env python

"""Print stats for entity serialisation
"""

import pyscal
import _pyscal
from _pyscal import DM_Compressed, DM_Uncompressed
import pyscal.factoryplus

import datetime
import os
import sys
import zlib

from pyscal.test import PyscalTestProgram, PyscalTestCase

fw = pyscal.factoryplus.FactoriesWrapper()

entities = []

# Create an IRS
entity = pyscal.Entity("Single Currency Interest Rate Swap", fw.factories)
entity['Currency'] = 'USD'
entity['Tenor'] = '1y'
entity.nextButton()
entity['Direction A'] = 'Pay'
entity['Party A'] = pyscal.static_data.traderA.defaultLE.bic
entity['Party B'] = pyscal.static_data.traderB.defaultLE.bic
entity['Book ID'] = 'Book1'
entity['Fixed Rate' ] = 5.0
entity['Notional'] = 1000000
assert [] ==  entity.errors(), entity.errors()
entity.applicationId = 100
entity.entity.SetState(_pyscal.EntityState(_pyscal.ES_Saving), True)
entity.entity.SetState(_pyscal.EntityState(_pyscal.ES_Uncommitted), True)
entity.entity.SetState(_pyscal.EntityState(_pyscal.ES_Saved), True)
entities.append(entity)

# OIS
entity = pyscal.Entity("OIS", fw.factories)
entity['Currency'] = 'USD'
entity.nextButton()
entity['Direction A'] = 'Pay'
entity['Party A'] = pyscal.static_data.traderA.defaultLE.bic
entity['Party B'] = pyscal.static_data.traderB.defaultLE.bic
entity['Book ID'] = 'Book1'
entity['Fixed Rate' ] = 5.0
entity['Notional'] = 1000000
assert [] ==  entity.errors(), entity.errors()
entity.applicationId = 101
entity.entity.SetState(_pyscal.EntityState(_pyscal.ES_Saving), True)
entity.entity.SetState(_pyscal.EntityState(_pyscal.ES_Uncommitted), True)
entity.entity.SetState(_pyscal.EntityState(_pyscal.ES_Saved), True)
entities.append(entity)

# CDS Index
entity = pyscal.Entity("CDS Index", fw.factories)
entity["Index Source"] = "RED Index"
entity["Index Name"] = "Dow Jones CDX.NA.HY.4-V1"
entity["Index Series"] = 4
entity["Index Version"] = 1
entity["Index ID"] = "2I65BRAE02005-04-08"
entity["Index Std ID"] = "2I65BRAE0"
entity["Fixed Rate"] = 3.60000
entity["Default Fixed Rate"] = 3.60000
entity["Start Date"] = "14/04/2005"
entity["Index Term"] = "5y"
entity["End Date"] = "20/06/2010"
entity["Currency"] = "USD"
entity["Default Currency"] = "USD"
entity["Index Annex Date"] = "08/04/2005"
entity["Index Family"] = "CDX"
entity["Docs Type"] = "CDX NA"
entity["Default Docs Type"] = "CDX NA"
entity["Docs Type External Name"] = "CDX.NA"
entity["Index Category"] = "CDX NA"
entity["Index Is Trancheable"] = "true"
entity.nextButton()
entity['Party A'] = pyscal.static_data.traderA.defaultLE.bic
entity['Party B'] = pyscal.static_data.traderB.defaultLE.bic
entity['Book ID'] = 'Book1'
entity['Docs Type Used'] = "STS"
entity['Notional'] = 1000000
entity['Fixed First Payment Date'] = datetime.date.today()
entity['Fixed Payment Freq'] = '3m'
entity['STS Date'] = datetime.date.today()
entity['STS Name'] = 'CDXTranche'

# FIXME: "'The contractual terms supplement of CDXTranche is not valid for index Dow Jones CDX.NA.HY.4-V1"
#assert [] ==  entity.errors(), entity.errors()
#entity.applicationId = 102
#entity.entity.SetState(_pyscal.EntityState(_pyscal.ES_Saving), True)
#entity.entity.SetState(_pyscal.EntityState(_pyscal.ES_Uncommitted), True)
#entity.entity.SetState(_pyscal.EntityState(_pyscal.ES_Saved), True)
#entities.append(entity)

verbose = False
for entity in entities:

    compressed = _pyscal.pdf_entity_Serialise(entity.entity)
    if verbose:
        print entity.compoundTypeName,  'compressed size: %i' % len(compressed)

    import timeit
    n = 10
    t = timeit.Timer('_pyscal.pdf_entity_Serialise(entity.entity)', 'from __main__ import entity; import _pyscal')
    total = t.timeit(n)
    if verbose:
        print entity.compoundTypeName, 'compress: %s' % (total / n)

    t = timeit.Timer('_pyscal.pdf_entity_Deserialise(entity.entityFactory, compressed)', 'from __main__ import entity, compressed; import _pyscal')
    total = t.timeit(n)
    if verbose:
        print entity.compoundTypeName, 'decompress: %s' % (total / n)

