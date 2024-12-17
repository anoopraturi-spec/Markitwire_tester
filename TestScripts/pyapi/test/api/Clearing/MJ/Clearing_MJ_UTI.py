from pyapi.util import *
from pyapi.swxml import SetValue, GetValue, Parse, NodeDoesNotExist,Print,GetNode
from pyapi.deal import CompleteDirectDeal, CompleteBrokeredDeal
from pyapi.mwxml.mwPrivateData import *
from swig_pyapi import FpML_4_2, SWX_Clearing
from lxml import objectify
from pyapi.mwxml.mwSCML import *
from pyapi.mwxml.mwSinkUpdate import *
from datetime import date

class Test__D2C_ClearingUTI(PyAPITestCase):

    users = {'sender':      'CLR001bankAdapi1',
             'receiver':    'CLR001bankBdapi1',
             'clearer':     'lch_clear3'}
        
    trades = ('{{M:\MarkitWire_QTP\TradeData\SWDML\Clearing\C2C\D2C_SWDML_SEF.xml.swdml.xml}}',)

    def testClearing_D2C_ClearingUTI(self):
        """
        MWTestName = testClearing_D2D_ClearingUTI
        """
        print "\ntestClearing_D2D_ClearingUTI"
        for trade in self.trades:
                  
            self.sender.defaultLE, self.receiver.defaultLE, self.receiver.clearingBrokerLE, self.receiver.privateFundLE = 'CLR001BKLEA3', 'CLR001BKLEB2', 'CLR001BKLED3', 'CLR001BKLEB2'
            self.sender.bic, self.receiver.bic = self.sender.defaultLE, self.receiver.defaultLE
            self.sender.pd = PrivateData(
                        swESMAReporting(
                            swReportingTRs(
                                swRoute1Destination='DTCCETR',
                                swRoute1Intermediary='DTCCGTR'
                            ),
                            swObligatoryReporting='true',
                            swReportPTC='Yes if ESMA',
                            swReportCONF='Do Not Report',
                            swPriorUTI='PRIORBANKA1',
                            swPriorUTINamespace='PRIORBANKA',                            
                            swBlockUTI='BLOCKBANKA1',
                            swBlockUTINamespace='BLOCKBANKA'
                        ),
                        swDFReporting(
                            swPriorUSINamespace='1014567890',
                            swPriorUSI='1010PRIORA',
                            swBlockUSI='1010BLOCKA',
                            swBlockUSINamespace='1012567890'
                            ),
                            swTradingBookId='Book1'
                        ).toxml()

            self.receiver.pd = PrivateData(
                        swESMAReporting(
                            swReportingTRs(
                                swRoute1Destination='DTCCETR',
                                swRoute1Intermediary='DTCCGTR'
                            ),
                            swObligatoryReporting='true',
                            swReportPTC='Yes if ESMA',
                            swReportCONF='Do Not Report',
                            swPriorUTI='PRIORBANKB1',
                            swPriorUTINamespace='PRIORBANKB',                            
                            swBlockUTI='BLOCKBANKB1',
                            swBlockUTINamespace='BLOCKBANKB'
                        ),
                         swDFReporting(
                            swPriorUSINamespace='1014567891',
                            swPriorUSI='1010PRIORB',
                            swBlockUSI='1010BLOCKB',
                            swBlockUSINamespace='1012567891'
                            ),
                        swTradingBookId='Book1',
                        swClearingBrokerId=self.receiver.clearingBrokerLE,
                        swPrivateFundId=self.receiver.privateFundLE
                    ).toxml()


            deal = CompleteDirectDeal(self.sender, self.receiver, trade, submitOnly=True)
            if type(deal) is list:
                deal = deal[0]
            print trade, '-->', deal['dealId']

            deal['receiver'] = self.receiver.DealPickup(deal['receiver'], self.receiver.pd)
            deal['receiver'] = self.receiver.DealAffirm(deal['receiver'],'', self.receiver.pd,'')
            deal['receiver'] = self.receiver.DealRelease(deal['receiver'], self.receiver.pd)
            deal['sender'] = self.sender.waitFor({'dealId': deal['dealId'], 'newStateStr': 'Done'})['dvh']
            deal['sender'] = self.sender.DealRelease(deal['sender'], self.sender.pd)
            self.sender.waitFor({'dealId': deal['dealId'], 'majorVer': 2, 'contractState': 'Clearing', 'newStateStr': 'SentForClearing'})
            self.receiver.waitFor({'dealId': deal['dealId'], 'majorVer': 2, 'contractState': 'Clearing', 'newStateStr': 'SentForClearing'})

            clearedDate = date.today().isoformat()
           
            chXml = SCML(Accept(
                                RegulatoryReportingUpdate(
                                            ClearingServicePartyUpdate(
                                                LegalEntityID='CLR001BKLEB2',
                                                ClearedTradeUSI=ClearedTradeUSI(
                                                    Issuer='ClearedUSIBankB',
                                                    TradeID='ClearedUSIBankBb'),
                                                ClearedTradeUTI=ClearedTradeUSI(
                                                    Issuer='ClearedUTIBankB',
                                                    TradeID='ClearedUTIBankBb'),
                                                ClearedTradeTimestamp=clearedDate),
                                            ClearingServicePartyUpdate(
                                                LegalEntityID='CLR001BKLEA3',
                                                ClearedTradeUSI=ClearedTradeUSI(
                                                    Issuer='ClearedUSIBankA',
                                                    TradeID='ClearedUSIBankAa'),
                                                 ClearedTradeUTI=ClearedTradeUSI(
                                                    Issuer='ClearedUTIBankA',
                                                    TradeID='ClearedUTIBankAa'),
                                                ClearedTradeTimestamp=clearedDate)),
                                ClearingServiceTradeReference=deal['dealId']
                            ),
                            MatchingServiceTradeReference=deal['dealId'])
            
            #print Print(chXml)
            self.sender.verbose = True
            #Update Clearing
            dvh = self.clearer.waitFor({'dealId': deal['dealId'], 'newStateStr': 'SentForClearing'})['dvh']           
            dvh = self.clearer.DealUpdate(dvh,chXml)
  
            #Sender checks SWML
            deal['sender'] = self.sender.waitFor({'dealId': deal['dealId'], 'contractState': 'Clearing', 'newStateStr': 'RegisteredForClearing'})['dvh']
            swmlSideA = self.sender.DealGetSWML(swig_pyapi.SWML_RECOMMENDED, deal['sender'])
            #print swmlSideA
            self.assertEqual(GetValue(swmlSideA, '//swPrivateTradeEventReportingDetails/swPartyReportingRegimeInformation[1]/swRelatedTradeId[1]/swIssuer'), '1014567890')
            self.assertEqual(GetValue(swmlSideA, '//swPrivateTradeEventReportingDetails/swPartyReportingRegimeInformation[1]/swRelatedTradeId[1]/swTradeId'), '1010PRIORA')
            self.assertEqual(GetValue(swmlSideA, '//swPrivateTradeEventReportingDetails/swPartyReportingRegimeInformation[1]/swRelatedTradeId[1]/swRelationshipType'), 'PriorUSI')
            self.assertEqual(GetValue(swmlSideA, '//swPrivateTradeEventReportingDetails/swPartyReportingRegimeInformation[1]/swRelatedTradeId[2]/swIssuer'), '1012567890')
            self.assertEqual(GetValue(swmlSideA, '//swPrivateTradeEventReportingDetails/swPartyReportingRegimeInformation[1]/swRelatedTradeId[2]/swTradeId'), '1010BLOCKA')
            self.assertEqual(GetValue(swmlSideA, '//swPrivateTradeEventReportingDetails/swPartyReportingRegimeInformation[1]/swRelatedTradeId[2]/swRelationshipType'), 'BlockUSI')
            self.assertEqual(GetValue(swmlSideA, '//swPrivateTradeEventReportingDetails/swPartyReportingRegimeInformation[1]/swRelatedTradeId[3]/swIssuer'), 'ClearedUSIBankA')
            self.assertEqual(GetValue(swmlSideA, '//swPrivateTradeEventReportingDetails/swPartyReportingRegimeInformation[1]/swRelatedTradeId[3]/swTradeId'), 'ClearedUSIBankAa')
            self.assertEqual(GetValue(swmlSideA, '//swPrivateTradeEventReportingDetails/swPartyReportingRegimeInformation[1]/swRelatedTradeId[3]/swRelationshipType'), 'ClearedTradeUSI')
            self.assertEqual(GetValue(swmlSideA, '//swPrivateTradeEventReportingDetails/swPartyReportingRegimeInformation[1]/swRelatedTradeId[4]/swIssuer'), '104BA11213')
            self.assertEqual(GetValue(swmlSideA, '//swPrivateTradeEventReportingDetails/swPartyReportingRegimeInformation[1]/swRelatedTradeId[4]/swTradeId'), 'MARKITWIRE000000000000000%s'% deal['dealId'])
            self.assertEqual(GetValue(swmlSideA, '//swPrivateTradeEventReportingDetails/swPartyReportingRegimeInformation[1]/swRelatedTradeId[4]/swRelationshipType'), 'PrivateUSI')
            
            self.assertEqual(GetValue(swmlSideA, '//swPrivateTradeEventReportingDetails/swPartyReportingRegimeInformation[2]/swRelatedTradeId[1]/swIssuer'), 'PRIORBANKA')
            self.assertEqual(GetValue(swmlSideA, '//swPrivateTradeEventReportingDetails/swPartyReportingRegimeInformation[2]/swRelatedTradeId[1]/swTradeId'), 'PRIORBANKA1')
            self.assertEqual(GetValue(swmlSideA, '//swPrivateTradeEventReportingDetails/swPartyReportingRegimeInformation[2]/swRelatedTradeId[1]/swRelationshipType'), 'PriorUTI')
            self.assertEqual(GetValue(swmlSideA, '//swPrivateTradeEventReportingDetails/swPartyReportingRegimeInformation[2]/swRelatedTradeId[2]/swIssuer'), 'BLOCKBANKA')
            self.assertEqual(GetValue(swmlSideA, '//swPrivateTradeEventReportingDetails/swPartyReportingRegimeInformation[2]/swRelatedTradeId[2]/swTradeId'), 'BLOCKBANKA1')
            self.assertEqual(GetValue(swmlSideA, '//swPrivateTradeEventReportingDetails/swPartyReportingRegimeInformation[2]/swRelatedTradeId[2]/swRelationshipType'), 'BlockUTI')

            self.assertEqual(GetValue(swmlSideA, '//swClearedTradePrivateReportingDetails/swPartyTradeInformation/swRelatedTradeId/swIssuer'), 'ClearedUTIBankA')
            self.assertEqual(GetValue(swmlSideA, '//swClearedTradePrivateReportingDetails/swPartyTradeInformation/swRelatedTradeId/swTradeId'), 'ClearedUTIBankAa')

            #Receiver checks SWML
            deal['receiver'] = self.receiver.waitFor({'dealId': deal['dealId'], 'contractState': 'Clearing', 'newStateStr': 'RegisteredForClearing'})['dvh']
            swmlSideB = self.receiver.DealGetSWML(swig_pyapi.SWML_RECOMMENDED, deal['receiver'])
            #print swmlSideB
            self.assertEqual(GetValue(swmlSideB, '//swPrivateTradeEventReportingDetails/swPartyReportingRegimeInformation[1]/swRelatedTradeId[1]/swIssuer'), '1014567891')
            self.assertEqual(GetValue(swmlSideB, '//swPrivateTradeEventReportingDetails/swPartyReportingRegimeInformation[1]/swRelatedTradeId[1]/swTradeId'), '1010PRIORB')
            self.assertEqual(GetValue(swmlSideB, '//swPrivateTradeEventReportingDetails/swPartyReportingRegimeInformation[1]/swRelatedTradeId[1]/swRelationshipType'), 'PriorUSI')
            self.assertEqual(GetValue(swmlSideB, '//swPrivateTradeEventReportingDetails/swPartyReportingRegimeInformation[1]/swRelatedTradeId[2]/swIssuer'), '1012567891')
            self.assertEqual(GetValue(swmlSideB, '//swPrivateTradeEventReportingDetails/swPartyReportingRegimeInformation[1]/swRelatedTradeId[2]/swTradeId'), '1010BLOCKB')
            self.assertEqual(GetValue(swmlSideB, '//swPrivateTradeEventReportingDetails/swPartyReportingRegimeInformation[1]/swRelatedTradeId[2]/swRelationshipType'), 'BlockUSI')
            self.assertEqual(GetValue(swmlSideB, '//swPrivateTradeEventReportingDetails/swPartyReportingRegimeInformation[1]/swRelatedTradeId[3]/swIssuer'), 'ClearedUSIBankB')
            self.assertEqual(GetValue(swmlSideB, '//swPrivateTradeEventReportingDetails/swPartyReportingRegimeInformation[1]/swRelatedTradeId[3]/swTradeId'), 'ClearedUSIBankBb')
            self.assertEqual(GetValue(swmlSideB, '//swPrivateTradeEventReportingDetails/swPartyReportingRegimeInformation[1]/swRelatedTradeId[3]/swRelationshipType'), 'ClearedTradeUSI')

            self.assertEqual(GetValue(swmlSideB, '//swPrivateTradeEventReportingDetails/swPartyReportingRegimeInformation[2]/swRelatedTradeId[1]/swIssuer'), 'PRIORBANKB')
            self.assertEqual(GetValue(swmlSideB, '//swPrivateTradeEventReportingDetails/swPartyReportingRegimeInformation[2]/swRelatedTradeId[1]/swTradeId'), 'PRIORBANKB1')
            self.assertEqual(GetValue(swmlSideB, '//swPrivateTradeEventReportingDetails/swPartyReportingRegimeInformation[2]/swRelatedTradeId[1]/swRelationshipType'), 'PriorUTI')
            self.assertEqual(GetValue(swmlSideB, '//swPrivateTradeEventReportingDetails/swPartyReportingRegimeInformation[2]/swRelatedTradeId[2]/swIssuer'), 'BLOCKBANKB')
            self.assertEqual(GetValue(swmlSideB, '//swPrivateTradeEventReportingDetails/swPartyReportingRegimeInformation[2]/swRelatedTradeId[2]/swTradeId'), 'BLOCKBANKB1')
            self.assertEqual(GetValue(swmlSideB, '//swPrivateTradeEventReportingDetails/swPartyReportingRegimeInformation[2]/swRelatedTradeId[2]/swRelationshipType'), 'BlockUTI')

            self.assertEqual(GetValue(swmlSideB, '//swClearedTradePrivateReportingDetails/swPartyTradeInformation/swRelatedTradeId[1]/swIssuer'), 'ClearedUTIBankB')
            self.assertEqual(GetValue(swmlSideB, '//swClearedTradePrivateReportingDetails/swPartyTradeInformation/swRelatedTradeId[1]/swTradeId'), 'ClearedUTIBankBb')
            self.assertEqual(GetValue(swmlSideB, '//swClearedTradePrivateReportingDetails/swPartyTradeInformation/swRelatedTradeId[2]/swIssuer'), '0000452A')
            self.assertEqual(GetValue(swmlSideB, '//swClearedTradePrivateReportingDetails/swPartyTradeInformation/swRelatedTradeId[2]/swTradeId'), 'MARKITWIRE%s'% deal['dealId']+'0000000B')

class Test__Broker_ClearingUTI(PyAPITestCase):

    users = {'broker':          'CLR001brokerAbr1',
             'receiverA':       'CLR001bankAdapi1',
             'receiverB':       'CLR001bankBdapi1',
             'clearer':         'lch_clear3'}          
        
    trades = ('{{M:\MarkitWire_QTP\TradeData\SWBML\Clearing\CreditCentre\Broker_SEF_NoAnon_NoAuto_MtoNM_IRS_Token.xml.swbml.xml}}',)

    def testClearing_Broker_ClearingUTI(self):
        """
        MWTestName = testClearing_Broker_ClearingUTI
        """
        print "\ntestClearing_Broker_ClearingUTI"
        for trade in self.trades:
                  
            self.receiverA.defaultLE, self.receiverB.defaultLE, self.receiverB.clearingBrokerLE = 'CLR001BKLEA3', 'CLR001BKLEB2', 'CLR001BKLED3'
            self.receiverA.bic, self.receiverB.bic = self.receiverA.defaultLE, self.receiverB.defaultLE
            self.receiverA.pd = PrivateData(
                        swESMAReporting(
                            swReportingTRs(
                                swRoute1Destination='DTCCETR',
                                swRoute1Intermediary='DTCCGTR'
                            ),
                            swObligatoryReporting='true',
                            swReportPTC='Yes if ESMA',
                            swReportCONF='Do Not Report',
                            swPriorUTI='PRIORBANKA1',
                            swPriorUTINamespace='PRIORBANKA',                            
                            swBlockUTI='BLOCKBANKA1',
                            swBlockUTINamespace='BLOCKBANKA'
                        ),
                        swDFReporting(
                            swPriorUSINamespace='1014567890',
                            swPriorUSI='1010PRIORA',
                            swBlockUSI='1010BLOCKA',
                            swBlockUSINamespace='1012567890'
                            ),
                            swTradingBookId='Book1'
                        ).toxml()

            self.receiverB.pd = PrivateData(
                        swESMAReporting(
                            swReportingTRs(
                                swRoute1Destination='DTCCETR',
                                swRoute1Intermediary='DTCCGTR'
                            ),
                            swObligatoryReporting='true',
                            swReportPTC='Yes if ESMA',
                            swReportCONF='Do Not Report',
                            swPriorUTI='PRIORBANKB1',
                            swPriorUTINamespace='PRIORBANKB',                            
                            swBlockUTI='BLOCKBANKB1',
                            swBlockUTINamespace='BLOCKBANKB'
                        ),
                         swDFReporting(
                            swPriorUSINamespace='1014567891',
                            swPriorUSI='1010PRIORB',
                            swBlockUSI='1010BLOCKB',
                            swBlockUSINamespace='1012567891'
                            ),
                        swTradingBookId='Book1',
                        swClearingBrokerId=self.receiverB.clearingBrokerLE,
                    ).toxml()

            # Submit Brokered trade
            deal = CompleteBrokeredDeal(self.broker, self.receiverA, self.receiverB, trade, submitOnly=True)                
            if type(deal) is list:
                deal = deal[0]
            print deal, trade
          
            deal['receiverA'] = self.receiverA.DealPickup(deal['receiverA'], PrivateData(swTradingBookId='Book1').toxml())
            deal['receiverA'] = self.receiverA.waitFor({'dealId':deal['dealId'], 'newStateStr': 'PickedUp'})['dvh']
            deal['receiverB'] = self.receiverB.DealPickup(deal['receiverB'], self.receiverB.pd)
            deal['receiverB'] = self.receiverB.waitFor({'dealId':deal['dealId'], 'newStateStr': 'PickedUp'})['dvh']
            deal['receiverA'] = self.receiverA.DealAcceptAffirm(deal['receiverA'],self.receiverA.pd )  
            deal['receiverB'] = self.receiverB.DealAcceptAffirm(deal['receiverB'], "<PrivateData/>")            
            deal['receiverB'] = self.receiverB.waitFor({'dealId':deal['dealId'], 'newStateStr':'Done'})['dvh']
            deal['receiverB'] = self.receiverB.DealRelease(deal['receiverB'], "<PrivateData/>")
            deal['receiverA'] = self.receiverA.waitFor({'dealId':deal['dealId'], 'newStateStr':'Done'})['dvh']
            deal['receiverA'] = self.receiverA.DealRelease(deal['receiverA'], "<PrivateData/>")
            print "Deal released"
        
            clearedDate = date.today().isoformat()
           
            chXml = SCML(Accept(
                                RegulatoryReportingUpdate(
                                            ClearingServicePartyUpdate(
                                                LegalEntityID='CLR001BKLEB2',
                                                ClearedTradeUSI=ClearedTradeUSI(
                                                    Issuer='ClearedUSIBankB',
                                                    TradeID='ClearedUSIBankBb'),
                                                ClearedTradeUTI=ClearedTradeUSI(
                                                    Issuer='ClearedUTIBankB',
                                                    TradeID='ClearedUTIBankBb'),
                                                ClearedTradeTimestamp=clearedDate),
                                            ClearingServicePartyUpdate(
                                                LegalEntityID='CLR001BKLEA3',
                                                ClearedTradeUSI=ClearedTradeUSI(
                                                    Issuer='ClearedUSIBankA',
                                                    TradeID='ClearedUSIBankAa'),
                                                 ClearedTradeUTI=ClearedTradeUSI(
                                                    Issuer='ClearedUTIBankA',
                                                    TradeID='ClearedUTIBankAa'),
                                                ClearedTradeTimestamp=clearedDate)),
                                ClearingServiceTradeReference=deal['dealId']
                            ),
                            MatchingServiceTradeReference=deal['dealId'])
            
            #print Print(chXml)
            #self.sender.verbose = True
            #Update Clearing
            dvh = self.clearer.waitFor({'dealId': deal['dealId'], 'newStateStr': 'SentForClearing'})['dvh']           
            dvh = self.clearer.DealUpdate(dvh,chXml)
  
            #Sender checks SWML
            deal['receiverA'] = self.receiverA.waitFor({'dealId': deal['dealId'], 'contractState': 'Clearing', 'newStateStr': 'RegisteredForClearing'})['dvh']
            swmlSideA = self.receiverA.DealGetSWML(swig_pyapi.SWML_RECOMMENDED, deal['receiverA'])
            #print swmlSideA
            self.assertEqual(GetValue(swmlSideA, '//swPrivateTradeEventReportingDetails/swPartyReportingRegimeInformation[1]/swRelatedTradeId[1]/swIssuer'), '1014567890')
            self.assertEqual(GetValue(swmlSideA, '//swPrivateTradeEventReportingDetails/swPartyReportingRegimeInformation[1]/swRelatedTradeId[1]/swTradeId'), '1010PRIORA')
            self.assertEqual(GetValue(swmlSideA, '//swPrivateTradeEventReportingDetails/swPartyReportingRegimeInformation[1]/swRelatedTradeId[1]/swRelationshipType'), 'PriorUSI')
            self.assertEqual(GetValue(swmlSideA, '//swPrivateTradeEventReportingDetails/swPartyReportingRegimeInformation[1]/swRelatedTradeId[2]/swIssuer'), '1012567890')
            self.assertEqual(GetValue(swmlSideA, '//swPrivateTradeEventReportingDetails/swPartyReportingRegimeInformation[1]/swRelatedTradeId[2]/swTradeId'), '1010BLOCKA')
            self.assertEqual(GetValue(swmlSideA, '//swPrivateTradeEventReportingDetails/swPartyReportingRegimeInformation[1]/swRelatedTradeId[2]/swRelationshipType'), 'BlockUSI')
            self.assertEqual(GetValue(swmlSideA, '//swPrivateTradeEventReportingDetails/swPartyReportingRegimeInformation[1]/swRelatedTradeId[3]/swIssuer'), 'ClearedUSIBankA')
            self.assertEqual(GetValue(swmlSideA, '//swPrivateTradeEventReportingDetails/swPartyReportingRegimeInformation[1]/swRelatedTradeId[3]/swTradeId'), 'ClearedUSIBankAa')
            self.assertEqual(GetValue(swmlSideA, '//swPrivateTradeEventReportingDetails/swPartyReportingRegimeInformation[1]/swRelatedTradeId[3]/swRelationshipType'), 'ClearedTradeUSI')
            self.assertEqual(GetValue(swmlSideA, '//swPrivateTradeEventReportingDetails/swPartyReportingRegimeInformation[1]/swRelatedTradeId[4]/swIssuer'), '104BA11213')
            self.assertEqual(GetValue(swmlSideA, '//swPrivateTradeEventReportingDetails/swPartyReportingRegimeInformation[1]/swRelatedTradeId[4]/swTradeId'), 'MARKITWIRE000000000000000%s'% deal['dealId'])
            self.assertEqual(GetValue(swmlSideA, '//swPrivateTradeEventReportingDetails/swPartyReportingRegimeInformation[1]/swRelatedTradeId[4]/swRelationshipType'), 'PrivateUSI')
            
            self.assertEqual(GetValue(swmlSideA, '//swPrivateTradeEventReportingDetails/swPartyReportingRegimeInformation[2]/swRelatedTradeId[1]/swIssuer'), 'PRIORBANKA')
            self.assertEqual(GetValue(swmlSideA, '//swPrivateTradeEventReportingDetails/swPartyReportingRegimeInformation[2]/swRelatedTradeId[1]/swTradeId'), 'PRIORBANKA1')
            self.assertEqual(GetValue(swmlSideA, '//swPrivateTradeEventReportingDetails/swPartyReportingRegimeInformation[2]/swRelatedTradeId[1]/swRelationshipType'), 'PriorUTI')
            self.assertEqual(GetValue(swmlSideA, '//swPrivateTradeEventReportingDetails/swPartyReportingRegimeInformation[2]/swRelatedTradeId[2]/swIssuer'), 'BLOCKBANKA')
            self.assertEqual(GetValue(swmlSideA, '//swPrivateTradeEventReportingDetails/swPartyReportingRegimeInformation[2]/swRelatedTradeId[2]/swTradeId'), 'BLOCKBANKA1')
            self.assertEqual(GetValue(swmlSideA, '//swPrivateTradeEventReportingDetails/swPartyReportingRegimeInformation[2]/swRelatedTradeId[2]/swRelationshipType'), 'BlockUTI')

            self.assertEqual(GetValue(swmlSideA, '//swClearedTradePrivateReportingDetails/swPartyTradeInformation/swRelatedTradeId/swIssuer'), 'ClearedUTIBankA')
            self.assertEqual(GetValue(swmlSideA, '//swClearedTradePrivateReportingDetails/swPartyTradeInformation/swRelatedTradeId/swTradeId'), 'ClearedUTIBankAa')

            self.assertEqual(GetValue(swmlSideA, '//swPrivateData/swClearingStatus'), 'OK')
            self.assertEqual(GetValue(swmlSideA, '//swTradeHeader/swCreditAcceptanceToken/swCreditIssuer'), 'Bloomberg')
            self.assertEqual(GetValue(swmlSideA, '//swTradeHeader/swCreditAcceptanceToken/swToken'), 'TokenBBG123')
    
            #Receiver checks SWML
            deal['receiverB'] = self.receiverB.waitFor({'dealId': deal['dealId'], 'contractState': 'Clearing', 'newStateStr': 'RegisteredForClearing'})['dvh']
            swmlSideB = self.receiverB.DealGetSWML(swig_pyapi.SWML_RECOMMENDED, deal['receiverB'])
            #print swmlSideB
            self.assertEqual(GetValue(swmlSideB, '//swPrivateTradeEventReportingDetails/swPartyReportingRegimeInformation[1]/swRelatedTradeId[1]/swIssuer'), '1014567891')
            self.assertEqual(GetValue(swmlSideB, '//swPrivateTradeEventReportingDetails/swPartyReportingRegimeInformation[1]/swRelatedTradeId[1]/swTradeId'), '1010PRIORB')
            self.assertEqual(GetValue(swmlSideB, '//swPrivateTradeEventReportingDetails/swPartyReportingRegimeInformation[1]/swRelatedTradeId[1]/swRelationshipType'), 'PriorUSI')
            self.assertEqual(GetValue(swmlSideB, '//swPrivateTradeEventReportingDetails/swPartyReportingRegimeInformation[1]/swRelatedTradeId[2]/swIssuer'), '1012567891')
            self.assertEqual(GetValue(swmlSideB, '//swPrivateTradeEventReportingDetails/swPartyReportingRegimeInformation[1]/swRelatedTradeId[2]/swTradeId'), '1010BLOCKB')
            self.assertEqual(GetValue(swmlSideB, '//swPrivateTradeEventReportingDetails/swPartyReportingRegimeInformation[1]/swRelatedTradeId[2]/swRelationshipType'), 'BlockUSI')
            self.assertEqual(GetValue(swmlSideB, '//swPrivateTradeEventReportingDetails/swPartyReportingRegimeInformation[1]/swRelatedTradeId[3]/swIssuer'), 'ClearedUSIBankB')
            self.assertEqual(GetValue(swmlSideB, '//swPrivateTradeEventReportingDetails/swPartyReportingRegimeInformation[1]/swRelatedTradeId[3]/swTradeId'), 'ClearedUSIBankBb')
            self.assertEqual(GetValue(swmlSideB, '//swPrivateTradeEventReportingDetails/swPartyReportingRegimeInformation[1]/swRelatedTradeId[3]/swRelationshipType'), 'ClearedTradeUSI')

            self.assertEqual(GetValue(swmlSideB, '//swPrivateTradeEventReportingDetails/swPartyReportingRegimeInformation[2]/swRelatedTradeId[1]/swIssuer'), 'PRIORBANKB')
            self.assertEqual(GetValue(swmlSideB, '//swPrivateTradeEventReportingDetails/swPartyReportingRegimeInformation[2]/swRelatedTradeId[1]/swTradeId'), 'PRIORBANKB1')
            self.assertEqual(GetValue(swmlSideB, '//swPrivateTradeEventReportingDetails/swPartyReportingRegimeInformation[2]/swRelatedTradeId[1]/swRelationshipType'), 'PriorUTI')
            self.assertEqual(GetValue(swmlSideB, '//swPrivateTradeEventReportingDetails/swPartyReportingRegimeInformation[2]/swRelatedTradeId[2]/swIssuer'), 'BLOCKBANKB')
            self.assertEqual(GetValue(swmlSideB, '//swPrivateTradeEventReportingDetails/swPartyReportingRegimeInformation[2]/swRelatedTradeId[2]/swTradeId'), 'BLOCKBANKB1')
            self.assertEqual(GetValue(swmlSideB, '//swPrivateTradeEventReportingDetails/swPartyReportingRegimeInformation[2]/swRelatedTradeId[2]/swRelationshipType'), 'BlockUTI')

            self.assertEqual(GetValue(swmlSideB, '//swClearedTradePrivateReportingDetails/swPartyTradeInformation/swRelatedTradeId[1]/swIssuer'), 'ClearedUTIBankB')
            self.assertEqual(GetValue(swmlSideB, '//swClearedTradePrivateReportingDetails/swPartyTradeInformation/swRelatedTradeId[1]/swTradeId'), 'ClearedUTIBankBb')
            self.assertEqual(GetValue(swmlSideB, '//swClearedTradePrivateReportingDetails/swPartyTradeInformation/swRelatedTradeId[2]/swIssuer'), '0000452A')
            self.assertEqual(GetValue(swmlSideB, '//swClearedTradePrivateReportingDetails/swPartyTradeInformation/swRelatedTradeId[2]/swTradeId'), 'MARKITWIRE%s'% deal['dealId']+'0000000B')

            self.assertEqual(GetValue(swmlSideB, '//swPrivateData/swClearingStatus'), 'OK')
            self.assertEqual(GetValue(swmlSideB, '//swTradeHeader/swCreditAcceptanceToken/swCreditIssuer'), 'CREDIT_CENTRE')
            self.assertEqual(GetValue(swmlSideB, '//swTradeHeader/swCreditAcceptanceToken/swToken'), 'TokenCC123')
           
if __name__ == "__main__":
    main_test()