""" Trade reporting event SWDML fragment """
from mwXMLObject import XMLObject
from mwsharedxml import swUniqueTransactionId

class swPriceNotation(XMLObject):
    root = 'swPriceNotation'
    elements = ['swAmount', 'swUnit']

    attributes = {'swUnit': {'unitScheme': 'http://www.markitwire.com/spec/2012/coding-scheme/price-quote-units'}}

class swAdditionalPriceNotation(swPriceNotation):
    root = 'swAdditionalPriceNotation'

class swReportableProduct(XMLObject):
    elements = ['swSecondaryAssetClass']

    attributes = {'swSecondaryAssetClass': {'assetClassScheme': 'http://www.fpml.org/coding-scheme/asset-class-simple'}}

class swReportingRegimeInformation(XMLObject):
    elements = ['swJurisdiction',
                'swSupervisoryBodyCategory',
                ('swUniqueTransactionId', swUniqueTransactionId()),
                'swObligatoryReporting',
                'swReportingCounterpartyReference',
                'swMandatoryClearingIndicator']

class EventTradeReportingDetails(XMLObject):
    elements = [('swReportingRegimeInformation', swReportingRegimeInformation()),
                ('swReportableProduct', swReportableProduct()),
                ('swPriceNotation', swPriceNotation()),
                ('swAdditionalPriceNotation', swAdditionalPriceNotation())]

class swNewNovatedTradeReportingDetails(EventTradeReportingDetails):
    root = 'swNewNovatedTradeReportingDetails'

class swNovationFeeTradeReportingDetails(EventTradeReportingDetails):
    root = 'swNovationFeeTradeReportingDetails'

class swTradeEventReportingDetails(EventTradeReportingDetails):
    root = 'swTradeEventReportingDetails'

    elements = EventTradeReportingDetails.elements + [
        ('swNewNovatedTradeReportingDetails', swNewNovatedTradeReportingDetails()),
        ('swNovationFeeTradeReportingDetails', swNovationFeeTradeReportingDetails())]

