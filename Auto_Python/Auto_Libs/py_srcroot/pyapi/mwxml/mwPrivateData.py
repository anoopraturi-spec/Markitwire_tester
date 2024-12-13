from mwXMLObject import XMLObject
from mwsharedxml import swBrokerageAmount, swDSMatchWorkflowFields, swDFReporting, swFeeDFReporting, swPriorDFReporting, swPBClientDFReporting, swAssociatedFuture, \
        swESMAReporting, swPriorESMAReporting, swPBClientESMAReporting, \
        swHKMAReporting, swPriorHKMAReporting, swPBClientHKMAReporting, \
        swJFSAReporting, swPriorJFSAReporting, swPBClientJFSAReporting, swReportingTRs, swCreditNovationESMAReporting

class swNormalisation(XMLObject):
    elements = ['swNormalisationDate',
                'swOriginalTradeDate',
                'swOriginalEffectiveDate',
                'swOriginalTerminationDate']

class PrivateData(XMLObject):
    root = 'PrivateData'

    def __init__(self, *args, **content):
        if len(args) and hasattr(args[0], 'books'):
            # Default our book id if passed an APISession as first arg
            self.swTradingBookId = args[0].books[0]
            args = args[1:]
        super(PrivateData, self).__init__(*args, **content)

    elements = ['swPrivateTradeId',
                'swTradingBookId',
                'swBrokerPartyId',
                'swBrokerTradeId',
                'swSalesCredit',
                ('swBrokerageAmount', swBrokerageAmount()),
                'swExecutionMode',
                ('swNormalisation', swNormalisation()),
                'swBatchId',
                ('swAssociatedFuture', swAssociatedFuture()),
                'swSwaptionExercise',
                'swAdditionalField',
                'swReAffirmNotRequired',
                'swInterOpTradeId',
                'swOtherPartyInterOpTradeId',
                'swInterOpSupplementId',
                'swOldPrivateTradeId',
                'swDSMatchSupplementId',
                'swNettingString',
                'swClearingBrokerId',
                'swPrivateFundId',
                'swClearingBatchId',
                'swMarginRunPreference',
                'swOutgoingReAffirmsNovation',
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
                ('swPriorDFReporting', swPriorDFReporting()),
                'swNovationExecutionTradeId',
                ('swPBClientDFReporting', swPBClientDFReporting()),
                ('swJFSAReporting', swJFSAReporting()),
                ('swPriorJFSAReporting', swPriorJFSAReporting()),
                ('swPBClientJFSAReporting', swPBClientJFSAReporting()),
                ('swESMAReporting', swESMAReporting()),
                ('swPriorESMAReporting', swPriorESMAReporting()),
                ('swPBClientESMAReporting', swPBClientESMAReporting()),
                ('swHKMAReporting', swHKMAReporting()),
                ('swPriorHKMAReporting', swPriorHKMAReporting()),
                ('swPBClientHKMAReporting', swPBClientHKMAReporting()),
                ('swCreditNovationESMAReporting', swCreditNovationESMAReporting())]

