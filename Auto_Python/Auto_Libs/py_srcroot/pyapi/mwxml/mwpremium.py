""" Swaption premium swdml fragment """
from mwXMLObject import XMLObject
from mwsharedxml import RejectReason, Reject, paymentAmount, paymentDate, dateAdjustments, businessCenters

class premium(XMLObject):
    root = 'premium'

    elements = ['payerPartyReference',
                'receiverPartyReference',
                ('paymentAmount', paymentAmount()),
                ('paymentDate', paymentDate())]

def MakePremium(amount, currency, date, centers, conv='MODFOLLOWING', hash=''):
    """ Convienience function to make a premium element """
    return premium(paymentDate(dateAdjustments(businessCenters(businessCenter=centers),
                                                               businessDayConvention=conv),
                               unadjustedDate=date),
                   paymentAmount(currency=currency, amount=amount),
                   payerPartyReference={'href':hash+'partyA'},
                   receiverPartyReference={'href':hash+'partyB'})

