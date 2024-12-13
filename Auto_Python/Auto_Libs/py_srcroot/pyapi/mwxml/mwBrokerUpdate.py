""" BrokerUpdate XML """
from mwXMLObject import XMLObject
from mwsharedxml import RejectReason, Reject

class Allocation(XMLObject):
    elements = ['TradeId']

class BrokerUpdate(XMLObject):
    root = 'BrokerUpdate'
    elements = ['Action', ('Allocation', Allocation())]
