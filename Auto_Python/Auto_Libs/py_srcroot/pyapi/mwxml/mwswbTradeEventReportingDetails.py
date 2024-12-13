""" Trade reporting event SWBML fragment """
from mwXMLObject import XMLObject

class swbUniqueTransactionId(XMLObject):
    elements = ['swbIssuer',
                'swbTradeId']

    attributes = {'swbIssuer': {'issuerIdScheme': 'http://www.fpml.org/coding-scheme/external/cftc/issuer-identifier'},
                  'swbTradeId': {'tradeIdScheme': 'http://www.fpml.org/coding-scheme/external/unique-transaction-identifier'}}

class swbReportTo(XMLObject):
    elements = ['swbDestination',
                'swbIntermediary',
                'swbReportingOption']

class swbReportingRegimeInformation(XMLObject):
    elements = ['swbJurisdiction',
                'swbSupervisoryBodyCategory',
                ('swbReportTo', swbReportTo()),
                ('swbUniqueTransactionId', swbUniqueTransactionId()),
                'swbObligatoryReporting',
                'swbReportingCounterpartyReference',
                'swbMandatoryClearingIndicator']

class swbDFReporting(XMLObject):
    elements = ['swbBlockUSI', 'swbBlockUSINamespace']

class swbPrivateData(XMLObject):
    elements = ['swbExecutionDateTime',
                ('swbDFReporting', swbDFReporting())]

class swbTradeEventReportingDetails(XMLObject):
    root = 'swbTradeEventReportingDetails'

    elements = [('swbReportingRegimeInformation', swbReportingRegimeInformation()),
                ('swbPrivateData', swbPrivateData())]

#####
class swbRelatedParty(XMLObject):
    elements = ['swbPartyReference',
                'swbRole',
                'swbType']

    attributes = {'swbRole': {'partyRoleScheme': 'http://www.fpml.org/coding-scheme/party-role'},
                  'swbType': {'partyRoleTypeScheme': 'http://www.fpml.org/coding-scheme/party-role-type'}}

class swbRelatedBusinessUnit(XMLObject):
    pass

class swbRelatedPerson(XMLObject):
    pass

class swbTimestamps(XMLObject):
    elements = ['swbCleared',
                'swbConfirmed']

class swbPartyTradeInformation(XMLObject):
    elements = [('swbRelatedParty', swbRelatedParty()),
                ('swbRelatedBusinessUnit',swbRelatedBusinessUnit()),
                ('swbRelatedPerson',swbRelatedPerson()),
                ('swbTimestamps', swbTimestamps()),
                'swbExecutionDateTime',
                'swbNonStandardTerms',
                'swbCollateralizationType',
                'swbExecutionVenueType',
                'swbVerificationMethod',
                'swbConfirmationMethod']

class swbEventId(XMLObject):
    elements = ['swbEventIdentifier',
                'swbBulkProcessingEventId']

class swbRelatedTradeId(XMLObject):
    elements = ['swbIssuer',
                'swbTradeId',
                'swbRelationshipType']

    attributes = {'swbIssuer': {'issuerIdScheme': 'http://www.fpml.org/coding-scheme/external/cftc/issuer-identifier'},
                  'swbTradeId': {'tradeIdScheme': 'http://www.fpml.org/coding-scheme/external/unique-transaction-identifier'}}

class swbReportingSpecification(XMLObject):
    elements = ['swbReportingPurpose',
                'swbReportingInstruction']

    attributes = {'swbReportingPurpose': {'swReportingPurposeScheme': 'http://www.markitwire.com/spec/2012/coding-scheme/reporting-purpose'},
                  'swbReportingInstruction': {'swReportingInstructionScheme': 'http://www.markitwire.com/spec/2012/coding-scheme/reporting-specification'}}

class swbPartyReportingRegimeInformation(XMLObject):
    elements = ['swbJurisdiction',
                'swbSupervisoryBodyCategory',
                ('swbEventId', swbEventId()),
                ('swbRelatedTradeId', swbRelatedTradeId()),
                'swbEndUserException',
                ('swbReportingSpecification', swbReportingSpecification()),
                'swbLargeSizeTrade']

    attributes = { 'swbJurisdiction': {'swJurisdictionNameScheme': 'http://www.markitwire.com/spec/2012/coding-scheme/jurisdicton-name'},
                   'swbSupervisoryBodyCategory': {'swSupervisoryBodyCategoryScheme': 'http://www.markitwire.com/spec/2012/coding-scheme/supervisory-body-category'}}

class swbPrivatePartyTradeEventReportingDetails(XMLObject):
    root = 'swbPrivatePartyTradeEventReportingDetails'

    elements = ['swbPartyReference',
                'swbPriceFormingEvent',
                ('swbPartyTradeInformation', swbPartyTradeInformation()),
                ('swbPartyReportingRegimeInformation', swbPartyReportingRegimeInformation())]
