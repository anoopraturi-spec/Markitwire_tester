""" Clearing XML """
from mwXMLObject import XMLObject
from mwsharedxml import RejectReason, Reject


class ClearedTradeUSI(XMLObject):
    elements = ['Issuer', 'TradeID']
    attributes = {'Issuer': {'issuerIdScheme': 'http://www.fpml.org/coding-scheme/external/cftc/issuer-identifier'},
                  'TradeID': {'tradeIdScheme': 'http://www.fpml.org/coding-scheme/external/unique-transaction-identifier'}}


class ClearingServicePartyUpdate(XMLObject):
    elements = ['LegalEntityID',
                ('ClearedTradeUSI', ClearedTradeUSI()),
                ('ClearedTradeUTI', ClearedTradeUSI()),
                'ClearedTradeTimestamp']


class RegulatoryReportingUpdate(XMLObject):
    elements = [('ClearingServicePartyUpdate', ClearingServicePartyUpdate())]


class ClearingServiceLEStatusUpdate(XMLObject):
    elements = ['LegalEntityID', 'StatusMessage']


class ClearingServiceLETradeReference(XMLObject):
    elements = ['LegalEntityID', 'TradeReference']


class StatusUpdate(XMLObject):
    elements = ['LchMatchedTradeReference',
                'ClearingServiceTradeReference',
                'ClearingServicePartyATradeReference',
                'ClearingServicePartyBTradeReference',
                ('ClearingServiceLETradeReference', ClearingServiceLETradeReference()),
                'ClearingServiceStatusUpdate',
                'ClearingServicePartyAStatusUpdate',
                'ClearingServicePartyBStatusUpdate',
                ('ClearingServiceLEStatusUpdate', ClearingServiceLEStatusUpdate()),
                'BlockClearing']


class Accept(XMLObject):
    elements = ['LchMatchedTradeReference',
                'ClearingServiceTradeReference',
                'ClearingServicePartyATradeReference',
                'ClearingServicePartyBTradeReference',
                'ClearingHouseUpfrontFeeSettlementDate',
                'ClearingHousePreferredISIN',
                ('ClearingServiceLETradeReference', ClearingServiceLETradeReference()),
                ('RegulatoryReportingUpdate', RegulatoryReportingUpdate()),
                ('ClearingServiceLEStatusUpdate', ClearingServiceLEStatusUpdate()),
                'AcceptText']

    defaults = {"AcceptText": 'OK'}


class AcceptDereclear(Accept):
    pass


class RejectDeclear(Reject):
    pass


class RejectDereclear(Reject):
    pass


class SCML(XMLObject):
    root = 'SCML'
    elements = [('StatusUpdate', StatusUpdate()),
                ('Accept', Accept()),
                ('Reject', Reject()),
                'AcceptDeclear',
                ('RejectDeclear', RejectDeclear()),
                ('AcceptDereclear', AcceptDereclear()),
                ('RejectDereclear', RejectDereclear()),
                ('RegulatoryReportingUpdate', RegulatoryReportingUpdate()),
                'MatchingService',
                'MatchingServiceTradeReference']

    defaults = {'MatchingService': 'SWIRE'}
