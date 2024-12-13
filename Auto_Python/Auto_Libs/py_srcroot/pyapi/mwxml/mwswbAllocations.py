""" swbml allocations fragment """

from mwXMLObject import XMLObject
from mwswAllocations import allocatedNotional, independentAmount, paymentDetail, paymentAmount

class allocatedNotional(XMLObject):
    root = 'allocatedNotional'

    elements = [ 'currency', 'amount' ]

class swbAllocation(XMLObject):
    elements = ['swbStreamReference',
                'buyerPartyReference',
                'sellerPartyReference',
                'payerPartyReference',
                'receiverPartyReference',
                ('allocatedNotional', allocatedNotional()),
                ('independentAmount', independentAmount()),
                'swbBrokerTradeId',
#TODO                ('otherPartyPayment', otherPartyPayment()),
#TODO                ('swbPartyClearingBroker', swbPartyClearingBroker()),
#TODO                ('swbPartyNettingString', swbPartyNettingString()),
                ]

class swbAllocations(XMLObject):
    root = 'swbAllocations'

    elements = [('swbAllocation', swbAllocation())]

