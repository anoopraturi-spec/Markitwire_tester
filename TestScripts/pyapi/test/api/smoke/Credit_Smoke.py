# A port of the QTP Production Smoke tests for Credit

from swig_pyapi import *
from pyapi.util import *
from pyapi.swxml import *
from pyapi.deal import CompleteDirectDeal,CompleteMatchDeal, CompleteNovationDeal, _convertDeal, GetUserGroupId, getPD
import time
try:
    from pyapi.swxml import GetNovationNewPartiesHrefMap
except ImportError:
    # Older version of pyapi do not contain this function
    try:
        from test_swxml import GetNovationNewPartiesHrefMap
    except Exception as e:
        print e

def CompleteBackloadAndNovateDeal(outgoing, incoming, remaining, path, newRemaining=None, newRemainingLE=None,
                                  partial=False, **kwargs):
    swdml = _convertDeal(path, **kwargs)
    hrefs = GetNovationNewPartiesHrefMap(swdml, is4Way=(newRemaining is not None))
    swdml, recXml = swxml.ReaddressNovationDeal(swdml,
                outgoing, incoming, remaining, newRemaining, newRemainingLE,
                partial=partial, group_id_cb=GetUserGroupId, partyHrefs=hrefs,
                **kwargs)
    if kwargs.get('confOverride'):
        swdml = kwargs['confOverride'](swdml)
    fn = outgoing.SubmitNewBackloadAndNovateDeal
    baseFn = fn
    if kwargs.get('afterSubmit'):
        fn = lambda swdml, pd, receiver, msg: kwargs['afterSubmit'](who = outgoing, dvh = baseFn(swdml, pd, receiver, msg), swdml = swdml, **kwargs)
    dvh = fn(swdml, getPD(outgoing, None, fn), recXml, "By pyapi")
    return CompleteNovationDeal(outgoing, incoming, remaining, dvh, newRemaining, newRemainingLE,
                                isNovationConsentDeal=True, partial=partial, **kwargs)

class CreditSmoke_Allocations(PyAPITestCase):
    credit_swdml = ('{{M:\MarkitWire_QTP\TradeData\SWDML\CDSIndex\4_9\WithAllocations\CDSIndex_CDX.EM.12.xml.swdml.xml}}',)
    
    users = {'sender':       'MWTESTbankAdapi1',
             'receiver':     'MWTESTbankBt15'}

    def testCreditSmoke_Allocations(self):
        """
        MWTestName = SMK_Allocate_DAPI2DGUI
        MWTestProcess = Exported\Smoke\V31\SMK_Allocate_DAPI2DGUI.txt
        """
        print '\ntestCreditSmoke_Allocations:'
        for trade in self.credit_swdml:
            self.sender.defaultLE, self.receiver.defaultLE = 'MWTESTBKLEA1', 'MWTESTBKLEB1'
            deal = CompleteDirectDeal(self.sender, self.receiver, trade)[0]
            
            # Wait for Allocated - released notifications
            self.sender.waitFor({'dealId':deal['dealId'], 'contractState': 'Allocated', 'newStateStr':'Released'})
            # Wait for the child trades to be released
            criteria = { 'contractState': 'New-Allocation', 'newStateStr': 'Released', 'swAllocatedParentTradeId': deal['dealId'] }
            nfs = [self.sender.waitFor(criteria)['dealId'] for i in xrange(1)]
            print '--',trade,'->','dealId:',deal['dealId'],'childIds:',nfs

class CreditSmoke_AutoMatch(PyAPITestCase):
    credit_swdml = ('{{M:\MarkitWire_QTP\TradeData\SWDML\CDSIndex\Matching\CDSIndex_SWDML.xml}}',
                    '{{M:\MarkitWire_QTP\TradeData\SWDML\CDSMatrix\Matching\Prod_CDSMatrix_SWDML.xml}}',)
    
    users = {'sender':       'MWTESTbankAmapi1',
             'receiver':     'MWTESTbankBmapi1'}
    
    def ReverseDealReceiverPayer(self, deal):
        return ReverseDeal(deal, (('receiverPartyReference', 'payerPartyReference'),))

    def ReverseDealBuyerSeller(self, deal):
        return ReverseDeal(deal, (('sellerPartyReference', 'buyerPartyReference'),))

    def ReverseCalcAgent(self, deal):
        return ReverseDeal(deal, (('calculationAgentPartyReference', None),))

    def _generateNotional(self):
        return str(int(time.strftime('%Y%j%H%M%S')) - 2010000000000) + '.' + str(int(time.time() * 100) % 100)

    def _updateNotional(self, swdml, notional):
        swdml = Parse(swdml)
        product = GetValue(swdml, 'swProductType')
        if product == 'CDS Index' or product == 'CDS Matrix':
            xpath = '//fpml:protectionTerms/fpml:calculationAmount/fpml:amount'
        else:
            raise ValueError('unhandled product type: %s' % product)
    
        for node in EvalXPath(swdml, xpath):
            node.text = unicode(notional)
        return swdml
    
    def _updateNotionalAndSwitchDir(self, swdml, notional):
        # Original SWDML
        #print Print(swdml)
        # Update Notional
        ret_swdml = self._updateNotional(swdml, notional)
        #print Print(ret_swdml)

        # Switch payer/receiver
        ret_swdml = self.ReverseDealReceiverPayer(ret_swdml)
        #print Print(ret_swdml)

        # Switch seller/buyer
        ret_swdml = self.ReverseDealBuyerSeller(ret_swdml)

        # Switch CalculationAgent
        ret_swdml = self.ReverseCalcAgent(ret_swdml)
    
        #print Print(ret_swdml)
        return ret_swdml

    def __CheckXML(self, session, matchInfoXML, **kwargs):
        """
        ;//updatedTrade[@action='Alleged']<<CHECK_ATTRIBUTE>>tradeRef==MW-$Param#DealId#;
        ;//tradeIdentifier[@id='MW-$Param#DealId#']/fpml:partyReference<<CHECK_ATTRIBUTE>>href==requester-0;
        ;//tradeIdentifier[@id='MW-$Param#DealId#']/fpml:tradeId==$Param#DealId#;
        ;//party[@id='requester-0']/fpml:partyId==<<GetLEBICFromLEName>>$Param#SenderLE#;
        ;//party[@id='requester-0']/fpml:partyName==$Param#SenderLE#;
        """
        debug = False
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
    
    def testCreditSmoke_AutoMatch(self):
        """
        MWTestName = API_Credit_Automatch
        MWTestProcess = Exported\Smoke\V31\API_Credit_Automatch.txt
        """
        print '\ntestCreditSmoke_AutoMatch:'
        for trade in self.credit_swdml:
            self.sender.defaultLE, self.receiver.defaultLE = 'MWTESTBKLEA1', 'MWTESTBKLEB1'
            self.sender.SetCapability(swig_pyapi.SW_CAP_MATCHINFO_NOTIFICATIONS, 1)
            self.receiver.SetCapability(swig_pyapi.SW_CAP_MATCHINFO_NOTIFICATIONS, 1)
            notional = self._generateNotional()
            
            deal_a = CompleteDirectDeal(self.sender, self.receiver, trade, override=lambda swdml: self._updateNotional(swdml, notional))[0]

            # MatchInfo Notifications
            matchInfoArgs = ({'tradeRef': deal_a['dealId'],
                              'tradeRefActions': ['Alleged'],
                              'compRow': True,
                              'partyRef': 'requester-0',
                              'Req0PartyId': self.sender.defaultLE,
                              'Req0PartyName': 'MWTESTbklegalentityA1'
                              })
            xml = self.__WaitForMatchInfoNotification(self.sender, deal_a['dealId'], **matchInfoArgs)

            matchInfoArgs = ({'tradeRef': deal_a['dealId'],
                              'tradeRefActions': ['CptyAlleged'],
                              'partyRef': 'requester-0',
                              'Req0PartyId': self.sender.defaultLE,
                              'Req0PartyName': 'MWTESTbklegalentityA1'
                              })
            xml = self.__WaitForMatchInfoNotification(self.receiver, deal_a['dealId'], **matchInfoArgs)

            deal_b = CompleteDirectDeal(self.receiver, self.sender, trade, override=lambda swdml: self._updateNotionalAndSwitchDir(swdml, notional))[0]

            # MatchInfo Notifications
            matchInfoArgs = ({'tradeRef': deal_a['dealId'],
                              'tradeRefActions': ['Done'],
                              'partyRef': 'requester-0',
                              'tradeRefWithdrawn': deal_b['dealId'],
                              'tradeRefWithdrawnActions': ['CptyAlleged', 'MatchWithdrawn'],
                              'partyRefWithdrawn': 'counterparty-0',
                              'Req0PartyId': self.sender.defaultLE,
                              'Req0PartyName': 'MWTESTbklegalentityA1',
                              'Cpty0PartyId': self.receiver.defaultLE,
                              'Cpty0PartyName': 'MWTESTbklegalentityB1',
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
                              'Req0PartyName': 'MWTESTbklegalentityA1',
                              'Cpty0PartyId': self.receiver.defaultLE,
                              'Cpty0PartyName': 'MWTESTbklegalentityB1'
                              })
            xml = self.__WaitForMatchInfoNotification(self.receiver, deal_a['dealId'], **matchInfoArgs)
            
            # Get the survivor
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
            swml = self.sender.DealGetSWML(swig_pyapi.SWML_RECOMMENDED, deal['sender'])
            self.assertEqual(GetValue(swml, '//swml:swPrivateData/swml:swPrivateBookingState'), 'Released')
            self.assertEqual(GetValue(swml, '//swml:swHeader/swml:swTradeStatus'), 'New-Match')
            self.assertEqual(GetValue(swml, '//swml:swHeader/swml:swTradeVersionId'), '1')
            self.assertEqual(GetValue(swml, '//swml:swHeader/swml:swReplacedTradeId'), str(withdrawn['dealId']))

            withdrawn['sender'] = self.receiver.DealGetVersionHandle(withdrawn['dealId'], swig_pyapi.SWS_LATESTVERSION, swig_pyapi.SWS_LATESTVERSION, swig_pyapi.SWS_MYSIDE)
            swml = self.receiver.DealGetSWML(swig_pyapi.SWML_RECOMMENDED, withdrawn['sender'])
            self.assertEqual(GetValue(swml, '//swml:swPrivateData/swml:swPrivateBookingState'), 'Withdrawn')
            self.assertEqual(GetValue(swml, '//swml:swHeader/swml:swTradeStatus'), 'New-Match')
            self.assertEqual(GetValue(swml, '//swml:swHeader/swml:swTradeVersionId'), '1')

            self.sender.SetCapability(swig_pyapi.SW_CAP_MATCHINFO_NOTIFICATIONS, 0)
            self.receiver.SetCapability(swig_pyapi.SW_CAP_MATCHINFO_NOTIFICATIONS, 0)
            print '--',trade,'->','dealId:',deal['dealId'],'withdrawn:',withdrawn['dealId']
    
class CreditSmoke_CCDetailTrade(PyAPITestCase):
    credit_swdml = ('{{M:\MarkitWire_QTP\TradeData\SWDML\OfflineTradeCredit\CeqC\Detail_OR_CDS_Index_4Way_Partial.xml}}',)
    
    users = {'Transferor':     'MWTESTbankAdapi6',
             'Transferee':     'MWTESTbankBdapi6',
             'RemainingParty': 'MWTESTbankCdapi6'}

    def testCreditSmoke_CCDetailTrade(self):
        """
        MWTestName = CeqC_DetailTrade_API
        MWTestProcess = Exported\Smoke\V31\CeqC_DetailTrade_API.txt
        """
        print '\ntestCreditSmoke_CCDetailTrade:'
        for trade in self.credit_swdml:
            self.Transferor.pd = PrivateData(swTradingBookId='Book1').toxml()
            self.Transferee.pd = PrivateData(swTradingBookId='Book1', swPrivateTradeId='EE12345').toxml()
            self.RemainingParty.pd = PrivateData(swTradingBookId='Book1', swPrivateTradeId='RP12345').toxml()
            self.Transferor.defaultLE, self.Transferee.defaultLE, self.RemainingParty.defaultLE = 'MWTESTBKLEA1', 'MWTESTBKLEB1', 'MWTESTBKLEC1'

            deal = CompleteBackloadAndNovateDeal(self.Transferor, self.Transferee, self.RemainingParty, trade)
            swml = self.Transferee.DealGetSWML(swig_pyapi.SWML_RECOMMENDED, deal['newdeal'][0]['incoming'])
            self.assertEqual(GetValue(swml, '//swml:swPrivateData/swml:swPrivateTradeId'), 'EE12345')
            swml = self.RemainingParty.DealGetSWML(swig_pyapi.SWML_RECOMMENDED, deal['newdeal'][0]['remaining'])
            self.assertEqual(GetValue(swml, '//swml:swPrivateData/swml:swPrivateTradeId'), 'RP12345')
            print '--',trade,'->','olddeal:',deal['olddeal'][0]['dealId'],'confirmation:',deal['confirmation'][0]['dealId'],'newdeal:',deal['newdeal'][0]['dealId']

class CreditSmoke_CCSummaryTrade(PyAPITestCase):
    credit_swdml = ('{{M:\MarkitWire_QTP\TradeData\SWDML\OfflineTradeCreditSummary\CeqC\Summary_OR_CDSIndex_Allocated.xml}}',)
    
    users = {'Transferor':     'MWTESTbankAdapi7',
             'Transferee':     'MWTESTbankBmapi4',
             'RemainingParty': 'MWTESTbankCdapi6'}

    def ReverseDealReceiverPayer(self, deal):
        return ReverseDeal(deal, (('receiverPartyReference', 'payerPartyReference'),))

    def ReverseDealBuyerSeller(self, deal):
        return ReverseDeal(deal, (('sellerPartyReference', 'buyerPartyReference'),))

    def ReverseCalcAgent(self, deal):
        return ReverseDeal(deal, (('calculationAgentPartyReference', None),))

    def _generateNotional(self):
        return str(int(time.strftime('%Y%j%H%M%S')) - 2010000000000) + '.' + str(int(time.time() * 100) % 100)

    def _updateNotional(self, swdml, notional):
        swdml = Parse(swdml)
        product = GetValue(swdml, 'swProductType')
        if product == 'Offline Trade Credit Summary':
            xpath = '//fpml:trade/fpml:creditDefaultSwap/fpml:protectionTerms/fpml:calculationAmount/fpml:amount'
        else:
            raise ValueError('unhandled product type: %s' % product)
    
        for node in EvalXPath(swdml, xpath):
            node.text = unicode(notional)
        return swdml
    
    def _updateNotionalAndSwitchDir(self, swdml, notional):
        # Original SWDML
        #print Print(swdml)
        # Update Notional
        ret_swdml = self._updateNotional(swdml, notional)
        #print Print(ret_swdml)

        # Switch payer/receiver
        ret_swdml = self.ReverseDealReceiverPayer(ret_swdml)
        #print Print(ret_swdml)
        return ret_swdml

    @staticmethod
    def parseSampleTrade(path):
        return swxml.Parse(PyAPITestCase.readSrcFile(path.strip('{}')))
    
    def testCreditSmoke_CCSummaryTrade(self):
        """
        MWTestName = CeqC_SummaryTrade_API
        MWTestProcess = Exported\Smoke\V31\CeqC_SummaryTrade_API.txt
        """
        print '\ntestCreditSmoke_CCSummaryTrade:'
        for trade in self.credit_swdml:
            deal_a = {}
            deal_b = {}
            self.Transferor.pd = PrivateData(swTradingBookId='Book1').toxml()
            self.Transferee.pd = PrivateData(swTradingBookId='Book1').toxml()
            self.RemainingParty.pd = PrivateData(swTradingBookId='Book1').toxml()
            self.Transferor.defaultLE, self.Transferee.defaultLE, self.RemainingParty.defaultLE = 'MWTESTBKLEA1', 'MWTESTBKLEB1', 'MWTESTBKLEC1'

            notional = self._generateNotional()
            swdml = self.parseSampleTrade(trade)
            
            swdml_a = self._updateNotional(swdml, notional)
            swdml_a = ReaddressDirectDeal(swdml_a, self.Transferor, self.Transferee, self.RemainingParty)
            deal_a['sender'] = self.Transferor.SubmitNewDirectDeal(swdml_a, self.Transferor.pd, self.Transferee.getRecipientXml('partyB'), '')
            deal_a['dealId'], deal_a['Version'], deal_a['privateVersion'], deal_a['side'] = self.Transferor.DealGetIDVersionsAndSide(deal_a['sender'])

            #FIXME: ideally self.Transferee should remove Allocation details from swdml prior to submission
            swdml_b = self._updateNotionalAndSwitchDir(swdml, notional)
            swdml_b = ReaddressDirectDeal(swdml_b, self.Transferee, self.Transferor, self.RemainingParty)
            deal_b['sender'] = self.Transferee.SubmitNewMatchDeal(swdml_b, self.Transferee.pd, self.Transferor.getRecipientXml('partyA'), '')
            deal_b['dealId'], deal_b['Version'], deal_b['privateVersion'], deal_b['side'] = self.Transferee.DealGetIDVersionsAndSide(deal_b['sender'])

            # The matchers deal should be withdrawn by a match with the OR's deal
            self.assertEqual(self.Transferee.waitFor({'swReplacedByTradeId':deal_a['dealId'], 'newStateStr':'WithdrawnByMatch'})['dealId'], deal_b['dealId'])

            # release to enable amending
            deal_a['sender'] = self.Transferor.waitFor({'dealId':deal_a['dealId'], 'newState':swig_pyapi.SWDS_AffirmedDeal})['dvh']
            deal_a['sender'] = self.Transferor.DealRelease(deal_a['sender'], self.Transferor.pd)
            print '--',trade,'->','dealId:',deal_a['dealId'],'withdrawn:',deal_b['dealId']

if __name__ == "__main__":
    main_test()
