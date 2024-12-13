""" Give up swbml fragment """
from mwXMLObject import XMLObject

class swbCustomerTransaction(XMLObject):
    elements = ['swbCustomer', 'swbPrimeBroker']

class swbInterDealerTransaction(XMLObject):
    elements = ['swbExecutingDealer', 'swbPrimeBroker']

class swbExecutingDealerCustomerTransaction(XMLObject):
    elements = ['swbExecutingDealer']

class swbGiveUp(XMLObject):
    root = 'swbGiveUp'

    elements = [('swbCustomerTransaction', swbCustomerTransaction()),
                ('swbInterDealerTransaction', swbInterDealerTransaction()),
                ('swbExecutingDealerCustomerTransaction', swbExecutingDealerCustomerTransaction())]

