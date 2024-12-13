#! /usr/bin/env python

from _pyscal import *
from pyscal.util import *
import pyscal
import pyscal.factoryplus

import os
import sys

def setEntityDefaults(entity):

    entity['Trade Date'] = '2005-12-12'
    entity['Participant A'] = pyscal.static_data.bka.id
    entity['Participant B'] = pyscal.static_data.bkb.id
    entity['Party A'] = pyscal.static_data.traderA.defaultLE.bic
    entity['Party B'] = pyscal.static_data.traderB.defaultLE.bic
    entity['Book ID'] = 'Book 1'

def createEquityIndexOption(factories, equity_name, ric, exchange, docs_type, style, currency, primeBrokered=False):

    entity_type_name = 'Equity Index Option;1'
    entity = pyscal.Entity(entity_type_name, factories)

    entity['Equity Name'] = equity_name
    entity['Equity RIC'] = ric
    entity['Equity Exchange'] = exchange
    entity['Docs Type'] = docs_type
    entity['Currency'] = currency

    if primeBrokered:
        entity['Contract State'] = 'New-PrimeBrokered'

    entity.nextButton()

    if primeBrokered:
        entity['Contract State'] = 'PrimeBrokered'
        assert(entity.PB_IsPrimeBrokeredDeal())

    return entity

def createEquityShareOption(factories, equity_name, ric, exchange, isin, docs_type, style, currency, primeBrokered=False):

    entity_type_name = 'Equity Share Option;1'
    entity = pyscal.Entity(entity_type_name, factories)

    entity['Equity Name'] = equity_name
    entity['Equity RIC'] = ric
    entity['Equity Exchange'] = exchange
    entity['Equity ISIN'] = isin
    entity['Docs Type'] = docs_type
    entity['Currency'] = currency

    entity.nextButton()

    return entity

def createAnAmericanIndexOption(factories):
    return createEquityIndexOption(factories, 'DOW JONES INDU AVERAGE NDX', '.DJI', 'CBT', 'Americas Master', 'American', 'USD')

def createAnAmericanShareOption(factories):
    return createEquityShareOption(factories, 'DOW CHEMICAL ORD', 'DOW.N', 'NYS', '', 'Americas Master', 'American', 'USD')

def createAEuropeanIndexOption(factories):
    return createEquityIndexOption(factories, 'FTSE 100 INDEX', '.FTSE', 'LSE', 'European Master', 'European', 'GBP')

def createAEuropeanShareOption(factories):
    return createEquityShareOption(factories, 'BNP FTSE SUMM PRF', 'FSMq.L', 'LSE', 'GB00B0B8FC95', 'European Master', 'European', 'GBP')

def createAnAejIndexOption(factories):
    return createEquityIndexOption(factories, 'BOMBAY SE SENSEX INDEX', '.BSESN', 'BSE', 'AEJ Master', 'European', 'INR')

def createAnAejShareOption(factories):
    return createEquityShareOption(factories, 'BOMBAY BAROD ORD B', 'BBRL.BO', 'BSE', 'INE204E01012', 'AEJ Master', 'European', 'INR')

def createAJpyIndexOption(factories):
    return createEquityIndexOption(factories, 'NIKKEI 225 INDEX', '.N225', 'TYO', 'Japanese Master', 'European', 'JPY')

def createAJpyShareOption(factories):
    return createEquityShareOption(factories, 'AIRTECH JAPAN ORD', '6291.T', 'TYO', 'JP3688100001', 'Japanese Master', 'European', 'JPY')

def createOption(factories, region, type, primeBrokered=False):
    """Create entity based on region and type"""

    if region == 'jpy':
        region = 'japan'
    assert(region in ['americas', 'europe', 'aej', 'japan'])
    assert(type in ['index', 'share'])

    if region == 'aej':
        if type == 'index':
            entity = createAnAejIndexOption(factories)
        else:
            entity = createAnAejShareOption(factories)
    elif region == 'japan':
        if type == 'index':
            entity = createAJpyIndexOption(factories)
        else:
            entity = createAJpyShareOption(factories)
    elif region == 'europe':
        if type == 'index':
            entity = createAEuropeanIndexOption(factories)
        else:
            entity = createAEuropeanShareOption(factories)
    else:
        assert(region == 'americas')
        if type == 'index':
            entity = createAnAmericanIndexOption(factories)
        else:
            entity = createAnAmericanShareOption(factories)

    if primeBrokered:
        entity['Contract State'] = 'PrimeBrokered'
        assert(entity.PB_IsPrimeBrokeredDeal())

    return entity

def createEquityShareSwap(factories, equity_name, ric, exchange, isin, docs_type, tenor, bullet_equity):

    entity_type_name = 'Equity Share Swap;1'
    entity = pyscal.Entity(entity_type_name, factories)

    entity['Equity Name'] = equity_name
    entity['Equity RIC'] = ric
    entity['Equity Exchange'] = exchange
    entity['Equity Notional'] = '1000000'
    entity['Equity ISIN'] = isin
    entity['Docs Type'] = docs_type
    entity['Tenor'] = tenor
    entity['Currency'] = 'USD'
    entity['Bullet Equity'] = bullet_equity

    entity.nextButton()

    entity['Equity Holiday Centres'] = 'LON'
    entity['Dividend Payment Dates'] = 'Cash Settlement Payment Date'
    entity['Number Of Shares'] = 100
    entity['Equity Notional'] = '1000000'
    entity['Direction A'] = 'Pay'
    setEntityDefaults(entity)
    entity['Docs Sub Type'] = '2007 ISDA'
    entity['Master Confirmation Date'] = '2001-01-01'
    entity['Start Date'] = '2006-06-05'
    entity['End Date'] = '2010-06-14'
    entity['Equity Holiday Centres Edit'] = 'LON'

    ## new
    if not entity.isValid():
        print entity.validate()

    return entity

def createAEuropeanShareSwap(factories):

    return createEquityShareSwap(factories, 'ADDAX PETROLEUM CORPORATION ORD', 'AXC.L', 'LSE', '', 'European Master', '1y', False)

def createSwap(factories, region, type, primeBrokered=False):

    assert(region in ['americas', 'europe', 'aej', 'japan'])
    assert(type in ['index', 'share'])

    if region == 'europe' and type == 'share':
        entity = createAEuropeanShareSwap()
    else:
        raise NotImplementedError()

    if primeBrokered:
        entity['Contract State'] = 'PrimeBrokered'
        assert(entity.PB_IsPrimeBrokeredDeal())

    return entity

def createShareVarianceSwap(factories, equity_name, ric, exchange, isin, docs_type, currency):

    entity_type_name = 'Equity Share Variance Swap;1'

    entity = pyscal.Entity(entity_type_name, factories)

    entity['Equity Name'] = equity_name
    entity['Equity RIC'] = ric
    entity['Equity Exchange'] = exchange
    entity['Equity ISIN'] = isin
    entity['Docs Type'] = docs_type
    entity['Currency'] = currency

    entity.nextButton()

    return entity

def createAEuropeanShareVarianceSwap(factories):
    return createShareVarianceSwap(factories, 'ADDAX PETROLEUM CORPORATION ORD', 'AXC.L', 'LSE', '', 'European Master', 'GBP')

def createAnAmericanShareVarianceSwap(factories):
    return createShareVarianceSwap(factories, 'DOVER DOWNS GAM ORD', 'DDE.N', 'NYS', '', 'Americas Master', 'USD')

def createAnAejShareVarianceSwap(factories):
    return createShareVarianceSwap(factories, 'AQUA-TERRA ORD', 'AQUAol.SI', 'SES', 'SG1P22916685', 'AEJ Master', 'SGD')

def createAJpyShareVarianceSwap(factories):
    return createShareVarianceSwap(factories, 'CENTRAL JAPAN RY ORD', '9022.T', 'TYO', 'JP3566800003', 'Japanese Master', 'JPY')

def createDividendSwap(factories, equity_name, ric, exchange, isin, docs_type, currency):

    entity_type_name = 'Equity Share Dividend Swap'
    entity = pyscal.Entity(entity_type_name, factories)

    entity['Equity Name'] = equity_name
    entity['Equity RIC'] = ric
    entity['Equity Exchange'] = exchange
    entity['Equity ISIN'] = isin
    entity['Docs Type'] = docs_type
    entity['Currency'] = currency

    entity.nextButton()

    setEntityDefaults(entity)
    entity['Docs Sub Type'] = '2004 Interdealer'
    entity['Master Confirmation Date'] = '2001-01-01'
    entity['Start Date'] = '2006-06-05'
    entity['End Date'] = '2010-06-14'

    entity['Option Quantity'] = 100
    entity['Period Fixed Amount'] = '1'
    entity['Period Fixed Strike'] = '12.3'

#   if not entity.isValid():
#       print entity.validate()
    return entity

def createAnAmericanDividendSwap(factories):
    return createDividendSwap(factories, 'DOVER DOWNS GAM ORD', 'DDE.N', 'NYS', '', 'Americas Master', 'USD')

def createIndexVarianceSwap(factories, equity_name, ric, exchange, docs_type, currency):

    entity_type_name = 'Equity Index Variance Swap;1'

    entity = pyscal.Entity(entity_type_name, factories)

    entity['Equity Name'] = equity_name
    entity['Equity RIC'] = ric
    entity['Equity Exchange'] = exchange
    entity['Docs Type'] = docs_type
    entity['Currency'] = currency

    entity.nextButton()

    setEntityDefaults(entity)
    entity['Docs Sub Type'] = '2004 Interdealer'
    entity['Master Confirmation Date'] = '2001-01-01'
    entity['Strike'] = 100.0
    entity['Vega Notional'] = 100000.0
    entity['Start Date'] = '2006-06-05'
    entity['End Date'] = '2010-06-14'

#   if not entity.isValid():
#       print entity.validate()
    return entity

def createAnAmericanIndexVarianceSwap(factories):
    return createIndexVarianceSwap(factories, 'DOW JONES INDU AVERAGE NDX', '.DJI', 'CBT', 'Americas Master', 'USD')

def createAEuropeanIndexVarianceSwap(factories):
    return createIndexVarianceSwap(factories, 'FTSE 100 INDEX', '.FTSE', 'LSE', 'European Master', 'GBP')

def createAnAejIndexVarianceSwap(factories):
    return createIndexVarianceSwap(factories, 'BOMBAY SE SENSEX INDEX', '.BSESN', 'BSE', 'AEJ Master', 'INR')

def createAJpyIndexVarianceSwap(factories):
    return createIndexVarianceSwap(factories, 'NIKKEI 225 INDEX', '.N225', 'TYO', 'Japanese Master', 'JPY')

def createVarianceSwap(factories, region, type, primeBrokered=False):

    assert(region in ['americas', 'europe', 'aej', 'japan'])
    assert(type in ['index', 'share'])

    if type == 'share':

        if region == 'europe':
            entity = createAEuropeanShareVarianceSwap(factories)
        elif region == 'americas':
            entity = createAnAmericanShareVarianceSwap(factories)
        elif region == 'aej':
            entity = createAnAejShareVarianceSwap(factories)
        elif region == 'japan':
            entity = createAJpyShareVarianceSwap(factories)

    else:

        if region == 'europe':
            entity = createAEuropeanIndexVarianceSwap(factories)
        elif region == 'americas':
            entity = createAnAmericanIndexVarianceSwap(factories)
        elif region == 'aej':
            entity = createAnAejIndexVarianceSwap(factories)
        elif region == 'japan':
            entity = createAJpyIndexVarianceSwap(factories)

    if primeBrokered:
        entity['Contract State'] = 'PrimeBrokered'
        assert(entity.PB_IsPrimeBrokeredDeal())

    return entity
