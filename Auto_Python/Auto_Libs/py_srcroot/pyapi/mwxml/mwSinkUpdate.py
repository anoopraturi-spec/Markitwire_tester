from mwXMLObject import XMLObject
from mwPrivateData import swBrokerageAmount, swDSMatchWorkflowFields, swDFReporting, swFeeDFReporting, swPBClientDFReporting, swAssociatedFuture, \
        swESMAReporting, swPBClientESMAReporting, \
        swHKMAReporting, swPBClientHKMAReporting, \
        swJFSAReporting, swPBClientJFSAReporting
from mwsharedxml import swCreditNovationClearingStatus, swReportingTRs

class swPrivateData(XMLObject):
    elements = ['swPrivateBookingState',
                'swPrivateDealSinkComment',
                'swPrivateDealSinkConfirmation',
                'swPrivateTradeId',
                'swTradingBookId',
                'swBrokerPartyId',
                'swBrokerTradeId',
                'swSalesCredit',
                ('swBrokerageAmount', swBrokerageAmount()),
                'swExecutionMode',
                'swSendForClearing',
                'swBatchId',
                ('swAssociatedFuture', swAssociatedFuture()),
                'swNettingString',
                'swAdditionalField',
                'swInterOpTradeId',
                'swOtherPartyInterOpTradeId',
                'swClearingBrokerId',
                'swPrivateFundId',
                'swClearingBatchId',
                'swMarginRunPreference',
                'swClearingHouseId',
                ('swDSMatchWorkflowFields', swDSMatchWorkflowFields()),
                'swClearIfEligible',
                'swSendForConfirmation',
                'swTraderId',
                'swOriginatingEvent',
                'swPriceFormingEvent',
                'swExecutionDateTime',
                'swExecutionVenueType',
                'swBrokerLocation',
                'swDeskLocation',
                'swTraderLocation',
                'swSalesLocation',
                'swBranchLocation',
                'swBranchId',
                'swBeneficiaryIdPrefix',
                'swBeneficiaryIdValue',
                'swOffPlatformVerificationType',
                'swOffPlatformConfirmationType',
                'swOffPlatformConfirmedTimestamp',
                'swNonStandardTerms',
                'swCollateralized',
                'swCollateralPortfolioCode',
                'swCommercialActivity',
                'swTradingCapacity',
                'swMTMMessageId',
                ('swDFReporting', swDFReporting()),
                ('swFeeDFReporting', swFeeDFReporting()),
                'swNovationExecutionTradeId',
                ('swPBClientDFReporting', swPBClientDFReporting()),
                ('swCreditNovationClearingStatus', swCreditNovationClearingStatus()),
                ('swJFSAReporting', swJFSAReporting()),
                ('swPBClientJFSAReporting', swPBClientJFSAReporting()),
                ('swESMAReporting', swESMAReporting()),
                ('swPBClientESMAReporting', swPBClientESMAReporting()),
                ('swHKMAReporting', swHKMAReporting()),
                ('swPBClientHKMAReporting', swPBClientHKMAReporting())]

class SinkUpdate(XMLObject):
    root = 'SinkUpdate'

    elements = [('swPrivateData', swPrivateData())]

    defaults = {'swPrivateData': swPrivateData()}

    def __init__(self, *args, **content):
        super(SinkUpdate, self).__init__(*args, **content)

        if not hasattr(self.swPrivateData, 'swTradingBookId'):
            # Default our book id if passed an APISession
            for arg in args:
                if hasattr(arg, 'books'):
                    self.swPrivateData.swTradingBookId = arg.books[0]
                    return
