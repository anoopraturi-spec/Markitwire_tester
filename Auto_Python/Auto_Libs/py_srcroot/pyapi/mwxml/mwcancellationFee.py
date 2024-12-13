""" Cancellation Fee XML """
from mwXMLObject import XMLObject
from mwsharedxml import paymentAmount, paymentDate, dateAdjustments, businessCenters

class cancellationFee(XMLObject):
    root = 'cancellationFee'

    elements = ['payReceiveDirection',
                ('paymentAmount', paymentAmount()),
                ('paymentDate', paymentDate())]

def MakeCancellationFee(amount, currency, date, centers, conv='MODFOLLOWING', direction='Pay'):
    """ Convienience function to make cancellationFee XML """
    return cancellationFee(paymentDate(dateAdjustments(businessCenters(businessCenter=centers),
                                                                       businessDayConvention=conv),
                                       unadjustedDate=date),
                           paymentAmount(currency=currency, amount=amount),
                           payReceiveDirection=direction)
