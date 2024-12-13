""" swbml trade header fragment """
from mwXMLObject import XMLObject

class swbClearingHouse(XMLObject):
    elements = ['partyId', 'partyName']

class swbClearingBroker(XMLObject):
    elements = ['partyId', 'partyName']

class swbPartyClearingBroker(XMLObject):
    root = 'swbPartyClearingBroker'
    elements = ['partyReference',
                ('swbClearingBroker', swbClearingBroker()) ]

class swbClientFund(swbClearingHouse):
    root = 'swbClientFund'

class swbPartyNettingString(XMLObject):
    root = 'swbPartyNettingString'
    elements = ['partyReference', 'swbNettingString']

class swbPartyCreditAcceptanceToken(XMLObject):
    root = 'swbPartyCreditAcceptanceToken'
    elements = ['partyReference', 'swbCreditIssuer', 'swbToken']

class swbTradeHeader(XMLObject):
    root = 'swbTradeHeader'

    elements = ['swbAutoProcessing',
                'swbAutoSendForClearing',
                'swbClientClearing',
                ('swbClearingHouse', swbClearingHouse()),
                ('swbPartyClearingBroker', swbPartyClearingBroker()),
                'swbExecutingBroker',
                'swbClearingClient',
                ('swbClientFund', swbClientFund()),
                ('swbPartyNettingString', swbPartyNettingString()),
                ('swbPartyCreditAcceptanceToken', swbPartyCreditAcceptanceToken()),
                'swbAnonymousTrade',
                'swbOTVConfirmation']

