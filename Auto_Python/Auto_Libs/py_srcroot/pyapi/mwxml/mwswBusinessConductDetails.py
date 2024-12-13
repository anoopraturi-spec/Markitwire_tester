""" Business Conduct Details """
from mwXMLObject import XMLObject

class swMidMarketPrice(XMLObject):
    root ='swMidMarketPrice'
    elements = ['swAmount',
                'swCurrency',
                'swUnit']

class swBusinessConductDetails(XMLObject):
    root = 'swBusinessConductDetails'
    elements = [('swMidMarketPrice', swMidMarketPrice())]

