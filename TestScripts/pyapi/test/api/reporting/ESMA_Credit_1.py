__author__ = 'Stephen.Swannell'

from auto_reporting_base import *
from pyapi.util import *
from pyapi.deal import CompleteDirectDeal, CompleteBilateralClearingDeal
from pyapi.mwxml.mwPrivateData import *
from pyapi.mwxml.mwSCML import *
from pyapi.mwxml.mwSinkUpdate import *

from Trades import *

class ESMA_Credit_1(CreditAutoReportingBase):
    users = { 'sender':           'SRTbankAdapi1_ES5',
              'receiver':         'SRTbankBdapi1_ES5',
              'senderMatcher':    'SRTbankAmatcher1_ES5',
              'receiverMatcher':  'SRTbankBmatcher1_ES5',
              'clearingHouseUser':'lchsa_esma_cr5'}
    les =   {'senderLE':          'SRTBKLEA_ES5',
             'receiverLE':        'SRTBKLEB_ES5',
             'senderLE2':         'SRTBKLEA2_ES5',
             'receiverLE2':       'SRTBKLEB2_ES5',
             'senderLE_MJ5':      'SRTBKLEA1_MJ5',
             'receiverLE_MJ5':    'SRTBKLEB1_MJ5',
             'clearingHouseLE':   'BACPFRPPE'}

    trades = getattr(TradeFiles, 'credit_swdml')
    cmx_trades = getattr(TradeFiles, 'cmx_swdml')

    permissionFiles = [os.path.join(MARKITWIRE_QTP_PATH, r'TestPermissions\Reporting\pyapi\ESMA\ESMA_PartSetup_Credit.txt'),
                       os.path.join(MARKITWIRE_QTP_PATH, r'TestPermissions\Reporting\pyapi\ESMA\ESMA_RepSetup_Credit.txt'),
                       os.path.join(MARKITWIRE_QTP_PATH, r'TestPermissions\Reporting\pyapi\ESMA\ESMA_Clearing_Credit.txt'),]
    permissionDelay = 20

    @gen_curried_tests(trade=trades)
    def test_ESMA_DirectDeal(self, trade):
        """TSF-6391: ESMA: Credit - Simple Generic Non-Matching"""
        try:
            """Setup reporting"""
            self.sender.defaultLE, self.receiver.defaultLE = self.les['senderLE'], self.les['receiverLE']
            self.sender.bic, self.receiver.bic = self.sender.defaultLE, self.receiver.defaultLE
            self.sender.pd = self.receiver.pd = PrivateData(swTradingBookId='Book1').toxml()

            """New deal to released"""
            deal = CompleteDirectDeal(self.sender, self.receiver, trade, submitOnly=True)

            """check reports"""
            self.waitForReportInfoNotification(self.sender, {'dealId': deal['dealId']}, (ESMA), 'STATE:PTC', reportStatus='Requested')
            self.assertESMAReports(self.sender, deal['dealId'], ['NTR'], 'STATE:PTC', reportStatus='Requested')
            self.assertESMAReports(self.receiver, deal['dealId'], [], 'STATE:PTC', reportStatus='Requested')

            """affirm deal"""
            deal['receiver'] = self.receiver.DealPickup(deal['receiver'], self.receiver.pd)
            deal['receiver'] = self.receiver.DealAffirm(deal['receiver'], '', self.receiver.pd, '')
            deal['sender'] = self.sender.waitFor({'dealId':deal['dealId'], 'newStateStr':'Done', 'newState':swig_pyapi.SWDS_AffirmedDeal})['dvh']
            deal['receiver'] = self.receiver.waitFor({'dealId': deal['dealId'], 'newStateStr': 'Done'})['dvh']

            """release deal"""
            deal['sender'] = self.sender.DealRelease(deal['sender'], self.sender.pd)
            deal['receiver'] = self.receiver.DealRelease(deal['receiver'], self.receiver.pd)

            """waitFor completed notifications"""
            self.waitForReportInfoNotification(self.sender, {'dealId': deal['dealId']}, (ESMA), 'STATE:PTC')

            """baseline comparisons"""
            kwargs = {'venues': [ESMA]}
            kwargs.update({'baseline': os.path.join(REP_BASELINE_FILES_PATH, r'CREDIT\pyapi\test_ESMA_DirectDeal\Sender_DirectDeal.csv')})
            self.compareESMAReportingDetails(self.sender, deal['dealId'], **kwargs)
            kwargs.update({'baseline': os.path.join(REP_BASELINE_FILES_PATH, r'CREDIT\pyapi\test_ESMA_DirectDeal\Receiver_DirectDeal.csv')})
            self.compareESMAReportingDetails(self.receiver, deal['dealId'], **kwargs)
        except RepCompException, e:
            print 'RepCompException: %s' % str(e)
            pass
        finally:
            self.outputRepCompFailures()

    #         senderLE          receiverLE          SenderRep? ReceiverRep?
    cases = ((les['senderLE'],  les['receiverLE'],  True,      True),
             (les['senderLE'],  les['receiverLE2'], True,      False),
             (les['senderLE2'], les['receiverLE'],  False,     True),
             (les['senderLE2'], les['receiverLE2'], False,     False),)
    @gen_curried_tests(trade=trades, case=cases)
    def test_ESMA_AutoMatch(self, trade, case):
        try:
            """Known Issues
            MWDEV-40235: ESMA - "Confirmation Timestamp Code" warning is thrown, only for PTC on submitting the New deal.
            MWDEV-40444: RSCC-139-ESMA: PTC report for CDS Matrix product are moving to error queue with error "Code - CD10201 : Location - TCR : Description - Missing Field: UNDERLYING ASSET"
            """
            """Setup"""
            self.senderMatcher.defaultLE, self.receiverMatcher.defaultLE, isSenderRep, isReceiverRep = case
            self.senderMatcher.bic, self.receiverMatcher.bic = self.senderMatcher.defaultLE, self.receiverMatcher.defaultLE
            self.senderMatcher.pd = self.receiverMatcher.pd = PrivateData(swTradingBookId='Book1').toxml()

            """Submit New-Match deal"""
            notional = self._generateNotional()
            deal_a = CompleteDirectDeal(self.senderMatcher, self.receiverMatcher, trade, override=lambda swdml: self._updateNotional(swdml, notional))

            """check report triggers"""
            if isSenderRep:
                self.waitForReportInfoNotification(self.senderMatcher, {'dealId': deal_a['dealId']}, (ESMA), 'STATE:PTC', reportStatus='Requested')
            expected =  ['NTR'] if isSenderRep else []
            self.assertESMAReports(self.senderMatcher, deal_a['dealId'], expected, 'STATE:PTC', reportStatus='Requested')
            #Wait for senderMatcher's STATE:PTC New:Trade to go to Completed
            if isSenderRep:
                self.waitForReportInfoNotification(self.senderMatcher, {'dealId': deal_a['dealId']}, (ESMA), 'STATE:PTC')

            """Submit second deal to match"""
            deal_b = CompleteDirectDeal(self.receiverMatcher, self.senderMatcher, trade, override=lambda swdml: self._updateNotionalAndSwitchDir(swdml, notional))

            """check report triggers"""
            if isReceiverRep:
                self.waitForReportInfoNotification(self.receiverMatcher, {'dealId': deal_b['dealId']}, (ESMA), 'STATE:PTC', reportStatus='Requested')
            expected =  ['NTR'] if isReceiverRep else []
            self.assertESMAReports(self.receiverMatcher, deal_b['dealId'], expected, 'STATE:PTC', reportStatus='Requested')

            """get surviving/withdrawn deals and check xml"""
            deal = {}
            withdrawn = {}
            deal['dealId'], withdrawn['dealId'] = self.getMatchResult((self.senderMatcher, 'sender', deal_a), (self.receiverMatcher, 'receiver', deal_b))
            self.checkMatch((self.senderMatcher,), deal, withdrawn)

            """check report triggers"""
            if isSenderRep:
                self.waitForReportInfoNotification(self.senderMatcher, {'dealId': deal['dealId']}, (ESMA), 'STATE:PTC', reportStatus='Requested')
            expected =  ['NTR', 'NTR'] if isSenderRep else []
            self.assertESMAReports(self.senderMatcher, deal['dealId'], expected, 'STATE:PTC', reportStatus='Requested')
            expected =  ['NTR'] if isReceiverRep else []
            self.assertESMAReports(self.receiverMatcher, deal['dealId'], expected, 'STATE:PTC', reportStatus='Requested')
            if isSenderRep:
                #Wait for senderMatcher's second STATE:PTC New:Trade to go to Completed
                self.waitForReportInfoNotification(self.senderMatcher, {'dealId': deal['dealId']}, (ESMA), 'STATE:PTC', assetClass='Credit', transType='Trade', transMode='New')

            if isReceiverRep:
                self.waitForReportInfoNotification(self.receiverMatcher, {'dealId': withdrawn['dealId']}, (ESMA), 'STATE:PTC', reportStatus='Requested')
            expected =  ['NTR', 'NEX'] if isReceiverRep else []
            self.assertESMAReports(self.receiverMatcher, withdrawn['dealId'], expected, 'STATE:PTC', reportStatus='Requested')
            self.assertESMAReports(self.senderMatcher, withdrawn['dealId'], [], 'STATE:PTC', reportStatus='Requested')

            if isReceiverRep:
                #Wait for receiverMatcher's STATE:PTC for New:Trade to go to Completed
                self.waitForReportInfoNotification(self.receiverMatcher, {'dealId': withdrawn['dealId']}, (ESMA), 'STATE:PTC', assetClass='Credit', transType='Trade', transMode='New')
                #Wait for receiverMatcher's STATE:PTC for New:Exit to go to Completed
                self.waitForReportInfoNotification(self.receiverMatcher, {'dealId': withdrawn['dealId']}, (ESMA), 'STATE:PTC', assetClass='Credit', transType='Exit', transMode='New')

            """baseline comparisons"""
            filename_end = '_%s_%s' % (isSenderRep, isReceiverRep)
            kwargs = {'venues': [ESMA]}
            kwargs.update({'baseline': os.path.join(REP_BASELINE_FILES_PATH, r'CREDIT\pyapi\test_ESMA_AutoMatch\ReceiverMatcher_AutoMatch%s.csv' % (filename_end))})
            self.compareESMAReportingDetails(self.sender, deal['dealId'], **kwargs)
            kwargs.update({'baseline': os.path.join(REP_BASELINE_FILES_PATH, r'CREDIT\pyapi\test_ESMA_AutoMatch\ReceiverMatcher_AutoMatch%s.csv' % (filename_end))})
            self.compareESMAReportingDetails(self.receiver, deal['dealId'], **kwargs)

            kwargs = {'venues': [ESMA]}
            kwargs.update({'baseline': os.path.join(REP_BASELINE_FILES_PATH, r'CREDIT\pyapi\test_ESMA_AutoMatch\SenderMatcher_AutoMatch_Withdrawn%s.csv' % (filename_end))})
            self.compareESMAReportingDetails(self.sender, withdrawn['dealId'], **kwargs)
            kwargs.update({'baseline': os.path.join(REP_BASELINE_FILES_PATH, r'CREDIT\pyapi\test_ESMA_AutoMatch\ReceiverMatcher_AutoMatch_Withdrawn%s.csv' % (filename_end))})
            self.compareESMAReportingDetails(self.receiver, withdrawn['dealId'], **kwargs)

        except RepCompException, e:
            print 'RepCompException: %s' % str(e)
            pass
        finally:
            self.outputRepCompFailures()

    @gen_curried_tests(trade=trades)
    def test_ESMA_AutoMatch_MJ_ESMA_CFTC(self, trade):
        try:
            """Setup"""
            self.senderMatcher.defaultLE, self.receiverMatcher.defaultLE = self.les['senderLE_MJ5'], self.les['receiverLE_MJ5']
            self.senderMatcher.bic, self.receiverMatcher.bic = self.senderMatcher.defaultLE, self.receiverMatcher.defaultLE
            self.senderMatcher.pd = self.receiverMatcher.pd = PrivateData(swTradingBookId='Book1').toxml()

            """Submit New-Match deal"""
            notional = self._generateNotional()
            deal_a = CompleteDirectDeal(self.senderMatcher, self.receiverMatcher, trade, override=lambda swdml: self._updateNotional(swdml, notional))

            """check report triggers"""
            self.waitForReportInfoNotification(self.senderMatcher, {'dealId': deal_a['dealId']}, (ESMA), 'STATE:PTC', reportStatus='Requested')
            self.assertESMAReports(self.senderMatcher, deal_a['dealId'], ['NTR'], 'STATE:PTC', reportStatus='Requested')
            self.waitForReportInfoNotification(self.senderMatcher, {'dealId': deal_a['dealId']}, (DF), 'RT', reportStatus='Requested')
            self.assertDFReports(self.senderMatcher, deal_a['dealId'], ['NTR'], 'RT', reportStatus='Requested')
            #Wait for senderMatcher's STATE:PTC New:Trade to go to Completed
            self.waitForReportInfoNotification(self.senderMatcher, {'dealId': deal_a['dealId']}, (ESMA), 'STATE:PTC')
            self.waitForReportInfoNotification(self.senderMatcher, {'dealId': deal_a['dealId']}, (DF), 'RT')

            """Submit second deal to match"""
            deal_b = CompleteDirectDeal(self.receiverMatcher, self.senderMatcher, trade, override=lambda swdml: self._updateNotionalAndSwitchDir(swdml, notional))

            """check report triggers"""
            self.waitForReportInfoNotification(self.receiverMatcher, {'dealId': deal_b['dealId']}, (ESMA), 'STATE:PTC', reportStatus='Requested')
            self.assertESMAReports(self.receiverMatcher, deal_b['dealId'], ['NTR'], 'STATE:PTC', reportStatus='Requested')
            self.assertDFReports(self.receiverMatcher, deal_b['dealId'], [], 'RT', reportStatus='Requested')

            """get surviving/withdrawn deals and check xml"""
            deal = {}
            withdrawn = {}
            deal['dealId'], withdrawn['dealId'] = self.getMatchResult((self.senderMatcher, 'sender', deal_a), (self.receiverMatcher, 'receiver', deal_b))
            self.checkMatch((self.senderMatcher,), deal, withdrawn)

            """check report triggers"""
            self.waitForReportInfoNotification(self.senderMatcher, {'dealId': deal['dealId']}, (ESMA), 'STATE:PTC', reportStatus='Requested')
            self.assertESMAReports(self.senderMatcher, deal['dealId'], ['NTR', 'NTR'], 'STATE:PTC', reportStatus='Requested')
            self.assertESMAReports(self.receiverMatcher, deal['dealId'], ['NTR'], 'STATE:PTC', reportStatus='Requested')
            #Wait for senderMatcher's second STATE:PTC New:Trade to go to Completed
            self.waitForReportInfoNotification(self.senderMatcher, {'dealId': deal['dealId']}, (ESMA), 'STATE:PTC', assetClass='Credit', transType='Trade', transMode='New')

            self.waitForReportInfoNotification(self.senderMatcher, {'dealId': deal['dealId']}, (DF), 'RT', reportStatus='Requested')
            self.assertDFReports(self.senderMatcher, deal['dealId'], ['NTR', 'NTR'], 'RT', reportStatus='Requested')
            self.assertESMAReports(self.receiverMatcher, deal['dealId'], [], 'RT', reportStatus='Requested')
            #Wait for senderMatcher's second RT New:Trade to go to Completed
            self.waitForReportInfoNotification(self.senderMatcher, {'dealId': deal['dealId']}, (DF), 'RT', assetClass='Credit', transType='Trade', transMode='New')

            self.waitForReportInfoNotification(self.senderMatcher, {'dealId': deal['dealId']}, (DF), 'PET', reportStatus='Requested')
            self.assertDFReports(self.senderMatcher, deal['dealId'], ['NTR'], 'PET', reportStatus='Requested')
            self.assertESMAReports(self.receiverMatcher, deal['dealId'], [], 'PET', reportStatus='Requested')
            #Wait for senderMatcher's second RT New:Trade to go to Completed
            self.waitForReportInfoNotification(self.senderMatcher, {'dealId': deal['dealId']}, (DF), 'PET', assetClass='Credit', transType='Trade', transMode='New')

            self.waitForReportInfoNotification(self.receiverMatcher, {'dealId': withdrawn['dealId']}, (ESMA), 'STATE:PTC', reportStatus='Requested')
            self.assertESMAReports(self.receiverMatcher, withdrawn['dealId'], ['NTR', 'NEX'], 'STATE:PTC', reportStatus='Requested')
            self.assertESMAReports(self.senderMatcher, withdrawn['dealId'], [], 'STATE:PTC', reportStatus='Requested')

            #Wait for receiverMatcher's STATE:PTC for New:Trade to go to Completed
            self.waitForReportInfoNotification(self.receiverMatcher, {'dealId': withdrawn['dealId']}, (ESMA), 'STATE:PTC', assetClass='Credit', transType='Trade', transMode='New')
            #Wait for receiverMatcher's STATE:PTC for New:Exit to go to Completed
            self.waitForReportInfoNotification(self.receiverMatcher, {'dealId': withdrawn['dealId']}, (ESMA), 'STATE:PTC', assetClass='Credit', transType='Exit', transMode='New')

            """baseline comparisons"""
            baselinePath = r'CREDIT\pyapi\test_ESMA_AutoMatch_MJ_ESMA_CFTC'
            kwargs = {'venues': [ESMA, DF]}
            kwargs.update({'baseline': os.path.join(REP_BASELINE_FILES_PATH, baselinePath, r'SenderMatcher_AutoMatch.csv')})
            self.compareESMAReportingDetails(self.sender, deal['dealId'], **kwargs)
            kwargs.update({'baseline': os.path.join(REP_BASELINE_FILES_PATH, baselinePath, r'ReceiverMatcher_AutoMatch.csv')})
            self.compareESMAReportingDetails(self.receiver, deal['dealId'], **kwargs)

            kwargs = {'venues': [ESMA, DF]}
            kwargs.update({'baseline': os.path.join(REP_BASELINE_FILES_PATH, baselinePath, r'SenderMatcher_AutoMatch_Withdrawn.csv')})
            self.compareESMAReportingDetails(self.sender, withdrawn['dealId'], **kwargs)
            kwargs.update({'baseline': os.path.join(REP_BASELINE_FILES_PATH, baselinePath, r'ReceiverMatcher_AutoMatch_Withdrawn.csv')})
            self.compareESMAReportingDetails(self.receiver, withdrawn['dealId'], **kwargs)

        except RepCompException, e:
            print 'RepCompException: %s' % str(e)
            pass
        finally:
            self.outputRepCompFailures()

    @gen_curried_tests(trade=cmx_trades)
    def test_ESMA_AutoMatch_ClearingAccept(self, trade):
        try:
            """Setup"""
            self.senderMatcher.defaultLE, self.receiverMatcher.defaultLE = self.les['senderLE'], self.les['receiverLE']
            self.senderMatcher.bic, self.receiverMatcher.bic = self.senderMatcher.defaultLE, self.receiverMatcher.defaultLE
            self.senderMatcher.pd = self.receiverMatcher.pd = PrivateData(swTradingBookId='Book1').toxml()

            """Submit New-Match deal"""
            notional = self._generateNotional()
            deal_a = CompleteDirectDeal(self.senderMatcher, self.receiverMatcher, trade, override=lambda swdml: self._updateNotional(swdml, notional, todayTradeDate=True))

            """check report triggers"""
            self.waitForReportInfoNotification(self.senderMatcher, {'dealId': deal_a['dealId']}, (ESMA), 'STATE:PTC', reportStatus='Requested')
            self.assertESMAReports(self.senderMatcher, deal_a['dealId'], ['NTR'], 'STATE:PTC', reportStatus='Requested')
            #Wait for senderMatcher's STATE:PTC New:Trade to go to Completed
            self.waitForReportInfoNotification(self.senderMatcher, {'dealId': deal_a['dealId']}, (ESMA), 'STATE:PTC')

            """Submit second deal to match"""
            deal_b = CompleteDirectDeal(self.receiverMatcher, self.senderMatcher, trade, override=lambda swdml: self._updateNotionalAndSwitchDir(swdml, notional, todayTradeDate=True))

            """check report triggers"""
            self.waitForReportInfoNotification(self.receiverMatcher, {'dealId': deal_b['dealId']}, (ESMA), 'STATE:PTC', reportStatus='Requested')
            self.assertESMAReports(self.receiverMatcher, deal_b['dealId'], ['NTR'], 'STATE:PTC', reportStatus='Requested')

            """get surviving/withdrawn deals and check xml"""
            deal = {}
            withdrawn = {}
            deal['dealId'], withdrawn['dealId'] = self.getMatchResult((self.senderMatcher, 'sender', deal_a), (self.receiverMatcher, 'receiver', deal_b))
            self.checkMatch((self.senderMatcher,), deal, withdrawn)

            """check report triggers"""
            self.waitForReportInfoNotification(self.senderMatcher, {'dealId': deal['dealId']}, (ESMA), 'STATE:PTC', reportStatus='Requested')
            self.assertESMAReports(self.senderMatcher, deal['dealId'], ['NTR', 'NTR'], 'STATE:PTC', reportStatus='Requested', checkMSOforErrors=False)
            self.assertESMAReports(self.receiverMatcher, deal['dealId'], ['NTR'], 'STATE:PTC', reportStatus='Requested', checkMSOforErrors=False)
            #Wait for senderMatcher's second STATE:PTC New:Trade to go to Completed
            self.waitForReportInfoNotification(self.senderMatcher, {'dealId': deal['dealId']}, (ESMA), 'STATE:PTC', assetClass='Credit', transType='Trade', transMode='New')

            self.waitForReportInfoNotification(self.receiverMatcher, {'dealId': withdrawn['dealId']}, (ESMA), 'STATE:PTC', reportStatus='Requested')
            self.assertESMAReports(self.receiverMatcher, withdrawn['dealId'], ['NTR', 'NEX'], 'STATE:PTC', reportStatus='Requested', checkMSOforErrors=False)
            self.assertESMAReports(self.senderMatcher, withdrawn['dealId'], [], 'STATE:PTC', reportStatus='Requested', checkMSOforErrors=False)

            #Wait for receiverMatcher's STATE:PTC for New:Trade to go to Completed
            self.waitForReportInfoNotification(self.receiverMatcher, {'dealId': withdrawn['dealId']}, (ESMA), 'STATE:PTC', assetClass='Credit', transType='Trade', transMode='New')
            #Wait for receiverMatcher's STATE:PTC for New:Exit to go to Completed
            self.waitForReportInfoNotification(self.receiverMatcher, {'dealId': withdrawn['dealId']}, (ESMA), 'STATE:PTC', assetClass='Credit', transType='Exit', transMode='New')

            deal['sender'] = GetLatestDVH(self.senderMatcher, deal['dealId'])
            deal['receiver'] = GetLatestDVH(self.receiverMatcher, deal['dealId'])

            """send surviving trade to clearing"""
            sinkXml = SinkUpdate(swPrivateData(swSendForClearing=True))
            chXml = SCML(Accept(ClearingServicePartyATradeReference='%s_2_2' % deal['dealId'],
                                ClearingServicePartyBTradeReference='%s_2_2' % deal['dealId'],
                                AcceptText='Accepted'
                               ),
                               MatchingService='SWIRE',
                               MatchingServiceTradeReference='%s-2' % deal['dealId'])
            deal = CompleteBilateralClearingDeal(self.senderMatcher, self.receiverMatcher, self.clearingHouseUser, deal, sinkXml, chXml)

            """check report triggers"""
            notifCrit = {'dealId':   deal['dealId'],
                         'majorVer': 2}
            self.waitForReportInfoNotification(self.senderMatcher, notifCrit, (ESMA), 'STATE:PTC', reportStatus='Requested')
            self.waitForReportInfoNotification(self.senderMatcher, notifCrit, (ESMA), 'STATE:PTC', reportStatus='Requested', assetClass='Credit', transType='Exit', transMode='New')
            self.assertESMAReports(self.senderMatcher, deal['dealId'], ['NTR', 'NTR', 'NTR', 'NEX'], 'STATE:PTC', reportStatus='Requested', checkMSOforErrors=False)

            self.waitForReportInfoNotification(self.receiverMatcher, notifCrit, (ESMA), 'STATE:PTC', reportStatus='Requested')
            self.waitForReportInfoNotification(self.receiverMatcher, notifCrit, (ESMA), 'STATE:PTC', reportStatus='Requested', assetClass='Credit', transType='Exit', transMode='New')
            self.assertESMAReports(self.receiverMatcher, deal['dealId'], ['NTR', 'NTR', 'NEX'], 'STATE:PTC', reportStatus='Requested', checkMSOforErrors=False)

            """ensure reports go to completed before checking baselines"""
            #Wait for senderMatcher's STATE:PTC for New:Trade to go to Completed
            self.waitForReportInfoNotification(self.senderMatcher, {'dealId': withdrawn['dealId']}, (ESMA), 'STATE:PTC', assetClass='Credit', transType='Trade', transMode='New')
            #Wait for senderMatcher's STATE:PTC for New:Exit to go to Completed
            self.waitForReportInfoNotification(self.senderMatcher, {'dealId': withdrawn['dealId']}, (ESMA), 'STATE:PTC', assetClass='Credit', transType='Exit', transMode='New')

            """baseline comparisons"""
            baselinePath = r'CREDIT\pyapi\test_ESMA_AutoMatch_ClearingAccept'
            kwargs = {'venues': [ESMA]}
            kwargs.update({'baseline': os.path.join(REP_BASELINE_FILES_PATH, baselinePath, r'SenderMatcher_AutoMatch.csv')})
            self.compareESMAReportingDetails(self.sender, deal['dealId'], **kwargs)
            kwargs.update({'baseline': os.path.join(REP_BASELINE_FILES_PATH, baselinePath, r'ReceiverMatcher_AutoMatch.csv')})
            self.compareESMAReportingDetails(self.receiver, deal['dealId'], **kwargs)

            kwargs = {'venues': [ESMA]}
            kwargs.update({'baseline': os.path.join(REP_BASELINE_FILES_PATH, baselinePath, r'SenderMatcher_AutoMatch_Withdrawn.csv')})
            self.compareESMAReportingDetails(self.sender, withdrawn['dealId'], **kwargs)
            kwargs.update({'baseline': os.path.join(REP_BASELINE_FILES_PATH, baselinePath, r'ReceiverMatcher_AutoMatch_Withdrawn.csv')})
            self.compareESMAReportingDetails(self.receiver, withdrawn['dealId'], **kwargs)

        except RepCompException, e:
            print 'RepCompException: %s' % str(e)
            pass
        finally:
            self.outputRepCompFailures()


if __name__ == "__main__":
    main_test()