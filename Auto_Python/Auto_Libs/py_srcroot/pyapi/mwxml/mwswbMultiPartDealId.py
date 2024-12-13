""" Multi-part broker deal id """
from mwXMLObject import XMLObject

class swbMultiPartDealId(XMLObject):
    root = 'swbMultiPartDealId'

    elements = ['swbBrokerTradeId', 'swbBrokerLegId']

