""" Give up sdwml fragment """
from mwXMLObject import XMLObject

class swCustomerTransaction(XMLObject):
    elements = ['swCustomer', 'swPrimeBroker' ]

class swInterDealerTransaction(XMLObject):
    elements = ['swExecutingDealer', 'swPrimeBroker' ]

class swGiveUp(XMLObject):
    root = 'swGiveUp'

    elements = [('swCustomerTransaction', swCustomerTransaction()),
                ('swInterDealerTransaction', swInterDealerTransaction())]

