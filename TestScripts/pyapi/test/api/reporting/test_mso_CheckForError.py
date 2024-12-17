__author__ = 'rachel.beth'

from auto_reporting_base import *
from Trades import *
from pyapi.util import *
from pyapi.deal import CompleteDirectDeal
from pyapi.swxml import  GetValue
from pyapi.mwxml.mwSinkUpdate import *



class MSOCheckForErrorUnit(AutoReportingBase):
    #MSO query to check for errors is called within assert reports, it can also be called on its own as seen below.

    trades = getattr(TradeFiles, 'irs_swdml')

    users = { 'sender'          : 'SRTbankAdapi3_ES1',
              'receiver'        : 'SRTbankBdapi3_ES1'}


    @gen_curried_tests(trade=trades)
    def test_msoerror(self,trade):
        """Test msoerror check"""
        try:

            #T&H RIG4
            #ERROR
            self.db.MSOQueryForError('3395002')


            #WARNING
            self.db.MSOQueryForError('3394936')

            #T&H RIG4
            #ERROR
            self.db.MSOQueryForError('3395002')

            kwargs = ({'baseline': os.path.join(REP_BASELINE_FILES_PATH, r'RATES\pyapi\test_ESMA_Uniamend\Sender_Uniamend.csv')})
            self.compareESMAReportingDetails(self.sender, '3395002', **kwargs)

            kwargs = ({'baseline': os.path.join(REP_BASELINE_FILES_PATH, r'RATES\pyapi\test_ESMA_Uniamend\Receiver_Uniamend.csv')})
            self.compareESMAReportingDetails(self.receiver, '3394936', **kwargs)

        except RepCompException, e:
            print 'RepCompException: %s' % str(e)
            pass
        finally:
            self.outputRepCompFailures()


    @gen_curried_tests(trade=trades)
    def test_ExampleCheckMSOError(self,trade):
        """TSF-6348: ESMA: Rates - Uniamend test in pyapi"""
        try:

            #WARNING
            self.db.MSOQueryForError('3394936')

            #T&H RIG4
            #ERROR
            self.db.MSOQueryForError('3394601')

            #T&H RIG4
            #ERROR
            self.db.MSOQueryForError('3395002')




            """Setup reporting"""
            self.sender.defaultLE, self.receiver.defaultLE = 'SRTBKLEA3_ES1', 'SRTBKLEB3_ES1'
            self.sender.bic, self.receiver.bic = self.sender.defaultLE, self.receiver.defaultLE
            self.sender.pd = self.receiver.pd = '<PrivateData/>'

            def doAndCheckDealUpdate(who, whoText, deal, newStateStr, salesCredit, privTradeId):
                """do and check uniamend"""
                deal[whoText] = who.DealGetVersionHandle(deal['dealId'], swig_pyapi.SWS_LATESTVERSION, swig_pyapi.SWS_LATESTVERSION, swig_pyapi.SWS_MYSIDE)
                deal[whoText] = who.DealUpdate(deal[whoText], SinkUpdate(swPrivateData(swSalesCredit=salesCredit, swPrivateTradeId=privTradeId)))
                who.waitFor({'dealId': deal['dealId'], 'newStateStr': newStateStr, 'newState': swig_pyapi.SWDS_DealUpdated})

                deal[whoText] = who.DealGetVersionHandle(deal['dealId'], swig_pyapi.SWS_LATESTVERSION, swig_pyapi.SWS_LATESTVERSION, swig_pyapi.SWS_MYSIDE)
                swml = who.DealGetSWML(swig_pyapi.SWML_RECOMMENDED, deal[whoText])
                self.assertEqual(GetValue(swml, '//swml:swPrivateData/swml:swSalesCredit'), salesCredit)
                self.assertEqual(GetValue(swml, '//swml:swPrivateData/swml:swPrivateTradeId'), privTradeId)

            """New deal to released"""
            deal = CompleteDirectDeal(self.sender, self.receiver, trade, submitOnly=True)

            """check reports"""
            notifCrit = {'dealId': deal['dealId'],
                         'majorVer': 1}
            self.waitForReportInfoNotification(self.sender, notifCrit, (ESMA), 'STATE:PTC', reportStatus='Requested')

            """MSO Check for errors will be called from within assert reports"""
            self.assertESMAReports(self.sender, deal['dealId'], ['NTR'], 'STATE:PTC', reportChecks={'MajorVersion': ['1']}, reportStatus='Requested')
            self.assertESMAReports(self.receiver, deal['dealId'], [], 'STATE:PTC', reportStatus='Requested')

            """do and check uniamend"""
            doAndCheckDealUpdate(self.sender, 'sender', deal, 'Pending', '11', 'Uniamend_A1')

            """ receiver picksup """
            deal['receiver'] = self.receiver.DealPickup(deal['receiver'], self.receiver.pd)
            self.receiver.waitFor({'dealId': deal['dealId'], 'contractState': 'New', 'newStateStr': 'PickedUp'})

            """do and check uniamend"""
            doAndCheckDealUpdate(self.receiver, 'receiver', deal, 'Pending', '21', 'Uniamend_B1')

            """ receiver affirms """
            deal['receiver'] = self.receiver.DealAffirm(deal['receiver'], '', self.receiver.pd, '')
            self.receiver.waitFor({'dealId': deal['dealId'], 'contractState': 'New', 'newStateStr': 'Done'})

            """do and check uniamend"""
            doAndCheckDealUpdate(self.receiver, 'receiver', deal, 'Done', '22', 'Uniamend_B2')

            """ sender done """
            self.sender.waitFor({'dealId': deal['dealId'], 'contractState': 'New', 'newStateStr': 'Done'})

            """do and check uniamend"""
            doAndCheckDealUpdate(self.sender, 'sender', deal, 'Done', '12', 'Uniamend_A2')

            'CHECK FOR MSO ERRORS'
            self.db.MSOQueryForError(deal['dealId'])

            """baseline comparisons"""


            notifCrit = {'dealId': deal['dealId'],
                         'majorVer': 1}
            #self.waitForReportInfoNotification(self.sender, notifCrit, (ESMA), 'STATE:PTC')
            #self.waitForReportInfoNotification(self.sender, notifCrit, (ESMA), 'STATE:CONF')



            kwargs = {'venues': [ESMA]}
            kwargs.update({'baseline': os.path.join(REP_BASELINE_FILES_PATH, r'RATES\pyapi\test_ESMA_Uniamend\Sender_Uniamend.csv')})
            self.compareESMAReportingDetails(self.sender, deal['dealId'], **kwargs)
            kwargs.update({'baseline': os.path.join(REP_BASELINE_FILES_PATH, r'RATES\pyapi\test_ESMA_Uniamend\Receiver_Uniamend.csv')})
            self.compareESMAReportingDetails(self.receiver, deal['dealId'], **kwargs)
        except RepCompException, e:
            print 'RepCompException: %s' % str(e)
            pass
        finally:
            self.outputRepCompFailures()




if __name__ == "__main__":
    main_test()
