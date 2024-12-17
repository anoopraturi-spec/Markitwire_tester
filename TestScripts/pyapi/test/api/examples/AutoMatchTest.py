# Credit Matching for CDSIndex and CDSMatrix products
# Zenoss Test#6


from swig_pyapi import *
from pyapi.util import *
from pyapi.swxml import *
from pyapi.deal import CompleteDirectDeal,CompleteMatchDeal
from pyapi.swxml import SetValue, GetValue, Parse, NodeDoesNotExist,Print,GetNode
import time

class Test__Equity_AutoMatch(PyAPITestCase):
    #credit_swdml = ('{{M:\MarkitWire_QTP\TradeData\SWDML\CDSIndex\Matching\CDSIndex_SWDML.xml}}',
    #                '{{M:\MarkitWire_QTP\TradeData\SWDML\CDSMatrix\Matching\Prod_CDSMatrix_SWDML.xml}}',)
    trade_swdml = ('{{C:\\Perforce\\testing\\MarkitWire_QTP\\TradeData\\SWDML\\EquityIndexSwap\\4.9\\Matching\\EIS_Eur_2007.xml}}',)
    
    tLogin = time.time()

    maDates = {'testvip03.ldn.sw.com':         {'Equity Index Swap': '2005-03-22',
                                     'Equity Share Swap': '2005-03-22'},
                }

    users = {'sender':       'TST066bankAmapi1',
             'receiver':     'TST066bankBmapi1'}
    
    def ReverseDealReceiverPayer(self, deal):
        return ReverseDeal(deal, (('receiverPartyReference', 'payerPartyReference'),))

    def ReverseDealBuyerSeller(self, deal):
        return ReverseDeal(deal, (('sellerPartyReference', 'buyerPartyReference'),))

    def ReverseCalcAgent(self, deal):
        return ReverseDeal(deal, (('calculationAgentPartyReference', None),))

    def _generateUnits(self):
        return str(int(time.strftime('%Y%j%H%M%S')) % 100000000)
        #return str(int(time.strftime('%Y%j%H%M%S')) - 2010000000000) + '.' + str(int(time.time() * 100) % 100)
    def getMasterAgreementDate(self, swdml, product):
        # Get running environment
        runEnv = os.environ.get('SW_UNIT_TEST_HOST', ':').split(':')[0]
        
        # Lookup date in global dictionary
        return self.maDates[runEnv][product]
    
    def SetMasterAgreementDate(self, xml, product):
        xpath = "//fpml:trade/fpml:documentation/fpml:masterConfirmation/fpml:masterConfirmationDate"
        xml = SetValue(xml, xpath, self.getMasterAgreementDate(xml, product))
        f=open("outputxml","w")
        print >>f, xml
        f.close
        return xml
    
    def _updateNotional(self, swdml, units):
        
        swdml = Parse(swdml)
        print swdml
        #print Print(swdml)
        product = GetValue(swdml, 'swProductType')
        if product == 'Equity Index Swap' or product == 'Equity Share Swap':
            xpathnotional = '//fpml:notional/fpml:notionalAmount/fpml:amount'
            xpathunits = '//fpml:underlyer/fpml:singleUnderlyer/fpml:openUnits'
        else:
            raise ValueError('unhandled product type: %s' % product)
        price = GetValue(swdml,'//fpml:rateOfReturn/fpml:initialPrice/fpml:netPrice/fpml:amount')
        print price
        print units
        notional=str(float(units)/float(price))
        print notional
        for node in EvalXPath(swdml,xpathunits):
            node.text = unicode(notional)
        for node in EvalXPath(swdml,xpathnotional):
            node.text = unicode(units)
            #node=EvalXPath(swdml, xpathunits)
        #node.text = unicode(units)
        #node=EvalXPath(swdml, xpathnotional)
                    
        # Update Master Agreement Date
        #swdml = self.SetMasterAgreementDate(swdml, product)
        
        #print unicode(swdml)
        #swdml = Parse(swdml)
        f=open("output","w")
        print >>f, Print(swdml)
        f.close
        return swdml
    
    def _updateNotionalAndSwitchDir(self, swdml, units):
        # Update Notional
        ret_swdml = self._updateNotional(swdml, units)

        # Switch payer/receiver
        ret_swdml = self.ReverseDealReceiverPayer(ret_swdml)

        # Switch seller/buyer
        ret_swdml = self.ReverseDealBuyerSeller(ret_swdml)

        # Switch CalculationAgent
        ret_swdml = self.ReverseCalcAgent(ret_swdml)
    
        return ret_swdml

    def __CheckXML(self, session, matchInfoXML, **kwargs):
        """
        ;//updatedTrade[@action='Alleged']<<CHECK_ATTRIBUTE>>tradeRef==MW-$Param#DealId#;
        ;//tradeIdentifier[@id='MW-$Param#DealId#']/fpml:partyReference<<CHECK_ATTRIBUTE>>href==requester-0;
        ;//tradeIdentifier[@id='MW-$Param#DealId#']/fpml:tradeId==$Param#DealId#;
        ;//party[@id='requester-0']/fpml:partyId==<<GetLEBICFromLEName>>$Param#SenderLE#;
        ;//party[@id='requester-0']/fpml:partyName==$Param#SenderLE#;
        """
        debug = True
        checkTradeRef = kwargs.get('tradeRef', False)
        checkTradeRefActions = kwargs.get('tradeRefActions', False)
        checkTradeRefWithdrawn = kwargs.get('tradeRefWithdrawn', False)
        checkTradeRefWithdrawnActions = kwargs.get('tradeRefWithdrawnActions', False)
        checkComparisonRow = kwargs.get('compRow', False)
        checkPartyRef = kwargs.get('partyRef', False)
        checkPartyRefWithdrawn = kwargs.get('partyRefWithdrawn', False)
        checkRequester0PartyId = kwargs.get('Req0PartyId', False)
        checkRequester0PartyName = kwargs.get('Req0PartyName', False)
        checkCounterparty0PartyId = kwargs.get('Cpty0PartyId', False)
        checkCounterparty0PartyName = kwargs.get('Cpty0PartyName', False)
        
        if checkTradeRef:
            if checkTradeRefActions:
                # Check required actions are present
                if debug:
                    print 'Checking required TradeRefActions actions are present'
                actions = EvalXPath(matchInfoXML, '//mi:matchInfo/updatedTrade/@action')
                self.assertTrue(set(checkTradeRefActions).issubset(actions))
                # Check tradeRef exists is required actions
                if debug:
                    print 'Checking TradeRefActions have expected TradeRef'
                for action in checkTradeRefActions:
                    tradeRef = EvalXPath(matchInfoXML, '//mi:matchInfo/updatedTrade[@action="%s"]/@tradeRef' % action)
                    self.assertEquals(tradeRef, ['MW-%s' % checkTradeRef])
                    if checkPartyRef:
                        if debug:
                            print 'Checking required partyRef'
                        partyRef = EvalXPath(matchInfoXML, '//mi:matchInfo/updatedTrade[@action="%s"]/@partyRef' % action)
                        self.assertEquals(partyRef, [checkPartyRef])
                        partyRef = EvalXPath(matchInfoXML, '//mi:matchInfo/tradeIdentifier[@id="MW-%s"]/fpml:partyReference/@href' % checkTradeRef)
                        self.assertEquals(partyRef, [checkPartyRef])
                        partyRef = EvalXPath(matchInfoXML, '//mi:matchInfo/party/@id')
                        self.assertTrue(set([checkPartyRef]).issubset(partyRef))
            
            # Check expected tradeIdentifiers exist
            if debug:
                print 'Checking tradeIdentifiers have expected TradeRef'
            expected = ['MW-%s' % checkTradeRef]
            if checkTradeRefWithdrawn:
                expected = ['MW-%s' % checkTradeRef, 'MW-%s' % checkTradeRefWithdrawn]
            tradeRef = EvalXPath(matchInfoXML, '//mi:matchInfo/tradeIdentifier/@id')
            self.assertTrue(set(expected).issubset(tradeRef))
                
            tradeRef = GetValue(matchInfoXML, '//mi:matchInfo/tradeIdentifier[@id="MW-%s"]/fpml:tradeId[1]' % checkTradeRef)
            self.assertEquals(str(tradeRef), str(checkTradeRef))
            
            if checkComparisonRow:
                if debug:
                    print 'Checking comparisonRow have correct TradeRef'
                tradeRef = EvalXPath(matchInfoXML, '//mi:matchInfo/comparisonRow/@tradeRef')
                expected = [] if checkComparisonRow == '<<XPATH_NOT_FOUND>>' else ['MW-%s' % checkTradeRef]
                self.assertEquals(tradeRef, expected)
                
        if checkTradeRefWithdrawn:
            if checkTradeRefWithdrawnActions:
                if debug:
                    print 'Checking required TradeRefWithdrawnActions actions are present'
                # Check required actions are present
                actions = EvalXPath(matchInfoXML, '//mi:matchInfo/updatedTrade/@action')
                self.assertTrue(set(checkTradeRefWithdrawnActions).issubset(actions))
                # Check tradeRef exists is required actions
                if debug:
                    print 'Checking TradeRefWithdrawnActions have expected TradeRef'
                for action in checkTradeRefWithdrawnActions:
                    tradeRef = EvalXPath(matchInfoXML, '//mi:matchInfo/updatedTrade[@action="%s"]/@tradeRef' % action)
                    self.assertEquals(tradeRef, ['MW-%s' % checkTradeRefWithdrawn])
                    if checkPartyRefWithdrawn:
                        if debug:
                            print 'Checking required partyRefWithdrawn'
                        partyRef = EvalXPath(matchInfoXML, '//mi:matchInfo/updatedTrade[@action="%s"]/@partyRef' % action)
                        self.assertEquals(partyRef, [checkPartyRefWithdrawn])
                        partyRef = EvalXPath(matchInfoXML, '//mi:matchInfo/tradeIdentifier[@id="MW-%s"]/fpml:partyReference/@href' % checkTradeRefWithdrawn)
                        self.assertEquals(partyRef, [checkPartyRefWithdrawn])
                        partyRef = EvalXPath(matchInfoXML, '//mi:matchInfo/party/@id')
                        self.assertTrue(set([checkPartyRefWithdrawn]).issubset(partyRef))
            
        
        if checkRequester0PartyId:
            partyId = GetValue(matchInfoXML, '//mi:matchInfo/party[@id="requester-0"]/fpml:partyId')
            self.assertEquals(partyId, checkRequester0PartyId)
        
        if checkRequester0PartyName:
            partyName = GetValue(matchInfoXML, '//mi:matchInfo/party[@id="requester-0"]/fpml:partyName')
            self.assertEquals(partyName, checkRequester0PartyName)

        if checkCounterparty0PartyId:
            partyId = GetValue(matchInfoXML, '//mi:matchInfo/party[@id="counterparty-0"]/fpml:partyId')
            self.assertEquals(partyId, checkCounterparty0PartyId)
        
        if checkCounterparty0PartyName:
            partyName = GetValue(matchInfoXML, '//mi:matchInfo/party[@id="counterparty-0"]/fpml:partyName')
            self.assertEquals(partyName, checkCounterparty0PartyName)
            
    def __WaitForMatchInfoNotification(self, session, dealId, cs = "New-Match", **kwargs):
        matchInfoXML = Parse(
            session.waitFor(
                {'dealId':dealId, 'contractState':'%s' % cs, 'newState':swig_pyapi.SWDS_MatchInfo})['newStateStr'])
        self.__CheckXML(session, matchInfoXML, **kwargs)
        return matchInfoXML
    
    def testEquity_AutoMatch(self):
        """
        MWTestName = API_Equity_Automatch
        MWTestProcess = Exported\Smoke\V31\API_Credit_Automatch.txt
        """
        print '\n##TIMER',
        print 'Login=%.4f' % (time.time()-self.tLogin),
        for trade in self.trade_swdml:
            #file = trade[5:-12]
            self.sender.defaultLE, self.receiver.defaultLE = 'TST066BKLEA1', 'TST066BKLEB1'
            self.sender.SetCapability(swig_pyapi.SW_CAP_MATCHINFO_NOTIFICATIONS, 1)
            self.receiver.SetCapability(swig_pyapi.SW_CAP_MATCHINFO_NOTIFICATIONS, 1)
            self.sender.verbose=True
            #self.receiver.verbose=True
            units = self._generateUnits()
            print '\nUnits#'+ units
            tSubmitA = time.time()
            print '\nStarting deal----------'
            deal_a = CompleteDirectDeal(self.sender, self.receiver, trade, override=lambda swdml: self._updateNotional(swdml, units))
            print deal_a
            #self.user.waitFor({deal_a['dealId']: 1})
            print '\nDone------'
            matchInfoArgs = ({'tradeRef': deal_a['dealId'],
                              'tradeRefActions': ['Alleged'],
                              'compRow': True,
                              'partyRef': 'requester-0',
                              'Req0PartyId': self.sender.defaultLE,
                              'Req0PartyName': 'TST066bklegalentityA1'
                              })
            xml = self.__WaitForMatchInfoNotification(self.sender, deal_a['dealId'], **matchInfoArgs)

            matchInfoArgs = ({'tradeRef': deal_a['dealId'],
                              'tradeRefActions': ['CptyAlleged'],
                              'partyRef': 'requester-0',
                              'Req0PartyId': self.sender.defaultLE,
                              'Req0PartyName': 'TST066bklegalentityA1'
                              })
            xml = self.__WaitForMatchInfoNotification(self.receiver, deal_a['dealId'], **matchInfoArgs)
            #print file + '_MatchInfoNotificationsA=%.4f' % (time.time()-tMINotifsA),

            #tSubmitB = time.time()
            deal_b = CompleteDirectDeal(self.receiver, self.sender, trade, override=lambda swdml: self._updateNotionalAndSwitchDir(swdml, units))
            #print file + '_SubmitB=%.4f' % (time.time()-tSubmitB),

            tMINotifsB = time.time()
            # MatchInfo Notifications
            matchInfoArgs = ({'tradeRef': deal_a['dealId'],
                              'tradeRefActions': ['Done'],
                              'partyRef': 'requester-0',
                              'tradeRefWithdrawn': deal_b['dealId'],
                              'tradeRefWithdrawnActions': ['CptyAlleged', 'MatchWithdrawn'],
                              'partyRefWithdrawn': 'counterparty-0',
                              'Req0PartyId': self.sender.defaultLE,
                              'Req0PartyName': 'TST066bklegalentityA1',
                              'Cpty0PartyId': self.receiver.defaultLE,
                              'Cpty0PartyName': 'TST066bklegalentityB1',
                              'compRow': '<<XPATH_NOT_FOUND>>'
                              })
            xml = self.__WaitForMatchInfoNotification(self.sender, deal_a['dealId'], **matchInfoArgs)

            matchInfoArgs = ({'tradeRef': deal_a['dealId'],
                              'tradeRefActions': ['Done'],
                              'partyRef': 'requester-0',
                              'tradeRefWithdrawn': deal_b['dealId'],
                              'tradeRefWithdrawnActions': ['Alleged', 'MatchWithdrawn'],
                              'partyRefWithdrawn': 'counterparty-0',
                              'Req0PartyId': self.sender.defaultLE,
                              'Req0PartyName': 'TST066bklegalentityA1',
                              'Cpty0PartyId': self.receiver.defaultLE,
                              'Cpty0PartyName': 'TST066bklegalentityB1'
                              })
            xml = self.__WaitForMatchInfoNotification(self.receiver, deal_a['dealId'], **matchInfoArgs)
            #print file + '_MatchInfoNotificationsB=%.4f' % (time.time()-tMINotifsB),

            # Get the survivor
            tMatchTrades = time.time()
            deal = {}
            withdrawn = {}
            for who, role, candidate in ((self.sender, 'sender', deal_a), (self.receiver, 'receiver', deal_b)):
                n = who.waitFor({'dealId':set((deal_a['dealId'], deal_b['dealId'])),
                                 'contractState':'New-Match', 'newState':swig_pyapi.SWDS_DealUpdated, 'newStateStr':'Released'})
                deal['dealId'] = n['dealId']
                deal['majorVer'] = n['majorVer']
                deal[role] = n['dvh']
                if deal['dealId'] != candidate['dealId']:
                    withdrawn['dealId'] = candidate['dealId']
            #print file + '_MatchTrades=%.4f' % (time.time()-tMatchTrades),

            tGetSWMLActive = time.time()
            swml = self.sender.DealGetSWML(swig_pyapi.SWML_RECOMMENDED, deal['sender'])
            #print file + '_GetSWMLActive=%.4f' % (time.time()-tGetSWMLActive),
            self.assertEqual(GetValue(swml, '//swml:swPrivateData/swml:swPrivateBookingState'), 'Released')
            self.assertEqual(GetValue(swml, '//swml:swHeader/swml:swTradeStatus'), 'New-Match')
            self.assertEqual(GetValue(swml, '//swml:swHeader/swml:swTradeVersionId'), '1')
            self.assertEqual(GetValue(swml, '//swml:swHeader/swml:swReplacedTradeId'), str(withdrawn['dealId']))

            tGetSWMLWithdrawn = time.time()
            withdrawn['sender'] = self.receiver.DealGetVersionHandle(withdrawn['dealId'], swig_pyapi.SWS_LATESTVERSION, swig_pyapi.SWS_LATESTVERSION, swig_pyapi.SWS_MYSIDE)
            swml = self.receiver.DealGetSWML(swig_pyapi.SWML_RECOMMENDED, withdrawn['sender'])
            #print file + '_GetSWMLWithdrawn=%.4f' % (time.time()-tGetSWMLWithdrawn),
            self.assertEqual(GetValue(swml, '//swml:swPrivateData/swml:swPrivateBookingState'), 'Withdrawn')
            self.assertEqual(GetValue(swml, '//swml:swHeader/swml:swTradeStatus'), 'New-Match')
            self.assertEqual(GetValue(swml, '//swml:swHeader/swml:swTradeVersionId'), '1')

            self.sender.SetCapability(swig_pyapi.SW_CAP_MATCHINFO_NOTIFICATIONS, 0)
            self.receiver.SetCapability(swig_pyapi.SW_CAP_MATCHINFO_NOTIFICATIONS, 0)

if __name__ == "__main__":
    main_test()
