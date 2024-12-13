""" Publishing XML """
from mwXMLObject import XMLObject
from mwsharedxml import RejectReason, Reject

class DSMatchReportingData(XMLObject):
    elements = ['USI', 'UPI']

class Update(XMLObject):
    elements = [('DSMatchReportingData', DSMatchReportingData())]

class TradeEnrich(Update):
    pass

class Accept(XMLObject):
    elements = [ 'MatchingTradeReference',
                 'AcceptText',
                 'ConfirmedTimestamp',
                ('Update', Update()) ]

    defaults = { 'AcceptText': 'Success' }

class AcceptTRI(XMLObject):
    elements = [ 'AcceptText',
                ('Update', Update()) ]

    defaults = { 'AcceptText': 'Success' }


class TRIUpdate(XMLObject):
    elements = ['MatchingTradeReference',
                ('Accept', AcceptTRI()),
                ('Reject', Reject())
               ]

class TradeEnrich(XMLObject):
    elements = [('TRIUpdate', TRIUpdate())]


class PML(XMLObject):
    root = 'PML'
    root_attributes = 'version="1.0"'

    elements = [ ('TradeEnrich', TradeEnrich()),
                 ('Accept', Accept()),
                 ('Reject', Reject()),
                 'MarkitWireTradeReference',
                 'MarkitWirePartyID'
                 ]

