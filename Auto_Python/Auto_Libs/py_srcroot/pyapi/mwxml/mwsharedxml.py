""" Share XML elements """
from mwXMLObject import XMLObject

class RejectReason(XMLObject):
    elements = ['ReasonCode', 'ReasonText']

    defaults = { 'ReasonCode': '42',
                 'ReasonText': 'Rejected' }

class Reject(XMLObject):
    elements = [('RejectReason', RejectReason())]

    defaults = { 'RejectReason': RejectReason() }

class businessCenters(XMLObject):
    elements = ['businessCenter' ]

class dateAdjustments(XMLObject):
    elements = ['businessDayConvention',
                ('businessCenters', businessCenters())]

class paymentAmount(XMLObject):
    elements = ['currency', 'amount', 'swIAPercentage' ]

class paymentDate(XMLObject):
    elements = ['unadjustedDate',
                ('dateAdjustments', dateAdjustments())]

class swBrokerageAmount(paymentAmount):
    pass

class swAssociatedFuture(XMLObject):
    elements = ['swFutureName',
                'swQuantity',
                'swDescription',
                'swMaturity',
                'swPrice']

class swDSMatchWorkflowFields(XMLObject):
    elements = ['swDSMatchComment',
                'swDSMatchSuperId',
                'swDSMatchDeskId',
                'swDSMatchDesignatedPartyId',
                'swDSMatchBrokerName']

class swDFReporting(XMLObject):
    elements = ['swEventIdentifier',
                'swEndUserException',
                'swReportRT',
                'swReportPET',
                'swReportCONF',
                'swReportLIFECYCLE',
                'swUSI',
                'swUSINamespace',
                'swRelatedTradeIdentifier',
                'swPriorUSI',
                'swPriorUSINamespace',
                'swBlockUSI',
                'swBlockUSINamespace',
                'swGTRBulkEventProcessingID',
                'swRegulatoryReportable',
                'swLargeSizeTrade']

class swFeeDFReporting(XMLObject):
    elements = ['swReportRT',
                'swUSI',
                'swUSINamespace',
                'swPriorUSI',
                'swPriorUSINamespace',
                'swBlockUSI',
                'swBlockUSINamespace',
                'swGTRBulkEventProcessingID',
                'swExecutionDateTime',
                'swBrokerLocation',
                'swDeskLocation',
                'swTraderLocation',
                'swSalesLocation',
                'swLargeSizeTrade']

class swPriorDFReporting(XMLObject):
    elements = ['swEventIdentifier',
                'swEndUserException',
                'swReportLIFECYCLE',
                'swBlockUSI',
                'swBlockUSINamespace',
                'swGTRBulkEventProcessingID',
                'swExecutionDateTime',
                'swBrokerLocation',
                'swDeskLocation',
                'swTraderLocation',
                'swSalesLocation',
                'swOffPlatformVerificationType',
                'swOffPlatformConfirmationType',
                'swOffPlatformConfirmedTimestamp',
                'swRegulatoryReportable',
                'swLargeSizeTrade']

class swPBClientDFReporting(XMLObject):
    elements = ['swEndUserException',
                'swReportPET',
                'swReportCONF',
                'swUSI',
                'swUSINamespace',
                'swPriorUSI',
                'swPriorUSINamespace',
                'swBlockUSI',
                'swBlockUSINamespace',
                'swGTRBulkEventProcessingID',
                'swExecutionDateTime',
                'swExecutionVenueType',
                'swBrokerLocation',
                'swDeskLocation',
                'swTraderLocation',
                'swSalesLocation',
                'swOffPlatformVerificationType',
                'swOffPlatformConfirmationType',
                'swOffPlatformConfirmedTimestamp',
                'swNonStandardTerms',
                'swCollateralized',
                'swRegulatoryReportable',
                'swLargeSizeTrade']

class swReportingTRs(XMLObject):
    elements = ['swRoute1Destination', 'swRoute1Intermediary']

class swESMAReporting(XMLObject):
    elements = ['swObligatoryReporting',
#                'swEndUserException',
                'swReportPTC',
                'swReportCONF',
                'swPriorUTI',
                'swPriorUTINamespace',
                'swBlockUTI',
                'swBlockUTINamespace',
                ('swReportingTRs', swReportingTRs())]

class swPriorESMAReporting(XMLObject):
    elements = ['swEventIdentifier',
                'swObligatoryReporting',
#                'swEndUserException',
                'swReportPTC',
                'swReportCONF',
                'swPriorUTI',
                'swPriorUTINamespace',
                'swBlockUTI',
                'swBlockUTINamespace',
                ('swReportingTRs', swReportingTRs())]

class swPBClientESMAReporting(XMLObject):
    elements = [#'swEndUserException',
                'swObligatoryReporting',
                'swReportPTC',
                'swReportCONF',
                'swPriorUTI',
                'swPriorUTINamespace',
                'swBlockUTI',
                'swBlockUTINamespace',
                ('swReportingTRs', swReportingTRs())]

class swHKMAReporting(XMLObject):
    elements = ['swObligatoryReporting',
#                'swEndUserException',
                'swReportPTC',
                'swReportCONF',
                'swPriorUTI',
                'swPriorUTINamespace',
                'swBlockUTI',
                'swBlockUTINamespace',
                ('swReportingTRs', swReportingTRs())]

class swPriorHKMAReporting(XMLObject):
    elements = ['swEventIdentifier',
                'swObligatoryReporting',
#                'swEndUserException',
                'swReportPTC',
                'swReportCONF',
                'swPriorUTI',
                'swPriorUTINamespace',
                'swBlockUTI',
                'swBlockUTINamespace',
                ('swReportingTRs', swReportingTRs())]

class swPBClientHKMAReporting(XMLObject):
    elements = [#'swEndUserException',
                'swObligatoryReporting',
                'swReportPTC',
                'swReportCONF',
                'swPriorUTI',
                'swPriorUTINamespace',
                'swBlockUTI',
                'swBlockUTINamespace',
                ('swReportingTRs', swReportingTRs())]

class swJFSAReporting(XMLObject):
    elements = ['swObligatoryReporting',
                'swEndUserException',
                'swReportPTC',
                'swReportCONF',
                'swPriorUTI',
                'swPriorUTINamespace',
                'swBlockUTI',
                'swBlockUTINamespace',
                ('swReportingTRs', swReportingTRs())]

class swPriorJFSAReporting(XMLObject):
    elements = ['swEventIdentifier',
                'swObligatoryReporting',
                'swEndUserException',
                'swReportPTC',
                'swReportCONF',
                'swPriorUTI',
                'swPriorUTINamespace',
                'swBlockUTI',
                'swBlockUTINamespace',
                ('swReportingTRs', swReportingTRs())]

class swPBClientJFSAReporting(XMLObject):
    elements = ['swEndUserException',
                'swObligatoryReporting',
                'swReportPTC',
                'swReportCONF',
                'swPriorUTI',
                'swPriorUTINamespace',
                'swBlockUTI',
                'swBlockUTINamespace',
                ('swReportingTRs', swReportingTRs())]

class swUniqueTransactionId(XMLObject):
    elements = ['swIssuer', 'swTradeId']

    attributes = {'swIssuer': {'issuerIdScheme': 'http://www.fpml.org/coding-scheme/external/cftc/issuer-identifier'},
                  'swTradeId': {'tradeIdScheme': 'http://www.fpml.org/coding-scheme/external/unique-transaction-identifier'}}

class novationExecutionUniqueTransactionId(swUniqueTransactionId):
    root = 'novationExecutionUniqueTransactionId'

class swCreditNovationClearingStatus(XMLObject):
    elements = ['swCCPClearingStatus',
                'swCCPClearingFailureReason',
                'swEECCPTradeId',
                'swRPCCPTradeId',
                'swEEClearedTradeUSI',
                'swEEClearedTradeUSINamespace',
                'swRPClearedTradeUSI',
                'swRPClearedTradeUSINamespace',
                'swCCPClearingTimestamp']

class Dispute(XMLObject):
    root = 'Dispute'
    elements = ['Type', 'Message']

class swCreditNovationESMAReporting(XMLObject):
    elements = ['swESMAEEObligatoryReporting',
                'swESMARPObligatoryReporting']

