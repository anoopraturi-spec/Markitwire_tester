""" Initial Payment swdml fragment """
from mwXMLObject import XMLObject
from mwsharedxml import paymentAmount, paymentDate

class initialPayment(XMLObject):
    root = 'initialPayment'

    elements = ['payerPartyReference',
                'receiverPartyReference',
                'adjustablePaymentDate',
                'adjustedPaymentDate',
                ('paymentAmount', paymentAmount()),
                ]

def MakeInitialPayment(amount, currency, adjustablePaymentDate, adjustedPaymentDate, hash=''):
    """ Convienience function to make an initial payment """
    return initialPayment(payerPartyReference={'href':hash+'partyA'},
                          receiverPartyReference={'href':hash+'partyB'},
                          adjustablePaymentDate=adjustablePaymentDate,
                          adjustedPaymentDate=adjustedPaymentDate,
                          paymentAmount=paymentAmount(currency=currency, amount=amount))

