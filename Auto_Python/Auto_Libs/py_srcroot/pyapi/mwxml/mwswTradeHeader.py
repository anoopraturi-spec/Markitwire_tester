""" swml trade header fragment """
from mwXMLObject import XMLObject

class swClearingHouse(XMLObject):
    root = 'swClearingHouse'
    elements = ['partyId', 'partyName']

class swClearingBroker(XMLObject):
    elements = ['partyId', 'partyName']

class swPartyClearingBroker(XMLObject):
    root = 'swPartyClearingBroker'
    elements = ['partyReference',
                ('swClearingBroker', swClearingBroker()) ]

class swPartyNettingString(XMLObject):
    root = 'swPartyNettingString'
    elements = ['partyReference', 'swNettingString']

# FIXME: Sub elements are not complete
class swTradeHeader(XMLObject):
    root = 'swTradeHeader'

    elements = ['swManualConfirmationRequired',
                'swNovationExecution',
                'swMasterAgreementType',
                'swContractualDefinitions',
                'swClearingNotRequired',
                'swStandardSettlementInstructions',
                'swInteroperable',
                'swExternalInteropabilityId',
                'swInteropNettingString',
                'swNormalised',
                'swAutoSendForClearing',
                'swAutoProcessing',
                'swMandatoryClearing',
                'swObligationToClear',
                'swClientClearing',
                ('swClearingHouse', swClearingHouse()),
                ('swPartyClearingBroker', swPartyClearingBroker()),
                'swClearingBroker',
                ('swPartyNettingString', swPartyNettingString()),
                'swAnonymousTrade',
                'swOTVConfirmation',
                'swNettingString',
                'swDataMigrationId',
                'swClearedPhysicalSettlement',
                'swClearingTakeup',
                'swBackLoadingFlag',
                'swCCPValidationOverride',
                'swAssociatedTrades']

