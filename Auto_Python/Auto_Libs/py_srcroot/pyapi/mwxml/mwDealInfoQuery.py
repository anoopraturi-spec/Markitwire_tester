""" Deal Info Query XML """
from mwXMLObject import XMLObject

class DealInfoQuery(XMLObject):
    root = 'DealInfoQuery'

    elements = ['StartTimestamp',
                'EndTimestamp',
                'tradeId',
                'EndTradeId',
                'DealState']

