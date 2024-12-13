""" swdml allocations fragment """

from mwXMLObject import XMLObject
from mwsharedxml import swUniqueTransactionId, paymentAmount
from mwadditionalPayment import additionalPayment

class allocatedNotional(XMLObject):
    root = 'allocatedNotional'

    elements = [ 'currency', 'amount' ]

class swAllocationReportingDetails(XMLObject):
    root = 'swAllocationReportingDetails'

    elements = ['swJurisdiction',
                ('swUniqueTransactionId', swUniqueTransactionId()),
                'swObligatoryReporting',
                'swReportingCounterpartyReference']

class paymentDetail(XMLObject):
    root = 'paymentDetail'

    elements = [('paymentAmount', paymentAmount())]

class independentAmount(XMLObject):
    root = 'independentAmount'

    elements = ['payerPartyReference',
                'receiverPartyReference',
                ('paymentDetail', paymentDetail())]

class swAllocation(XMLObject):
    elements = ['swStreamReference',
                'buyerPartyReference',
                'sellerPartyReference',
                'payerPartyReference',
                'receiverPartyReference',
                ('allocatedNotional', allocatedNotional()),
                'swAllocatedNumberOfOptions',
                'swAllocatedVegaNotional',
                'swAllocatedVarianceAmount',
                'swFixedAmount',
                'swIAExpected',
                ('independentAmount', independentAmount()),
                ('additionalPayment', additionalPayment()),
                'swPrivateTradeId',
                'swAdditionalField',
                'swClearingBroker', # FIXME: Complex type?
                'swSalesCredit',
                ('swAllocationReportingDetails', swAllocationReportingDetails()) ]

class swAllocations(XMLObject):
    root = 'swAllocations'

    elements = [('swAllocation', swAllocation())]

