""" Broker clearing status query """
from mwXMLObject import XMLObject

class BrokerClearingStatusQuery(XMLObject):
    root = 'BrokerClearingStatusQuery'
    elements = ['StartTimestamp', 'EndTimestamp', 'tradeId', 'EndTradeId', 'BrokerTradeId']

