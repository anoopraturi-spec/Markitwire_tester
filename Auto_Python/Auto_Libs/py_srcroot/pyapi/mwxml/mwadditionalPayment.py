""" Additional Payment swdml fragment """
from mwXMLObject import XMLObject
from mwsharedxml import RejectReason, Reject, paymentAmount, paymentDate, dateAdjustments, businessCenters

class additionalPayment(XMLObject):
    root = 'additionalPayment'

    elements = ['payerPartyReference',
                'receiverPartyReference',
                ('paymentAmount', paymentAmount()),
                ('paymentDate', paymentDate()),
                'paymentType']

def MakeAdditionalPayment(amount, currency, date, centers, conv='MODFOLLOWING', type='UnclassifiedFee', hash=''):
    """ Convienience function to make an additional payment """
    return additionalPayment(paymentDate(dateAdjustments(businessCenters(businessCenter=centers),
                                                                         businessDayConvention=conv),
                                         unadjustedDate=date),
                             paymentAmount(currency=currency, amount=amount),
                             payerPartyReference={'href':hash+'partyA'},
                             receiverPartyReference={'href':hash+'partyB'},
                             paymentType=type)

