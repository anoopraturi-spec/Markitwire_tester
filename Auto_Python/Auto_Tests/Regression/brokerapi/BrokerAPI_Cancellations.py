# A pyapi implementation of QTP Process Sheet: c:\Perforce\testing\MarkitWire_QTP\TestProcesses\BAPI_API2API_Cancel_Process.xls - Done

from pyapi.util import *
from pyapi.swxml import GetValue
from pyapi.deal import CompleteBrokeredDeal, CompleteCancellation, CompleteSwaptionCashExercise
from pyapi.mwxml.mwPrivateData import *
from auto_testbase import *
from auto_tradedata import *

class Test__BrokerAPI_Cancellations(AutoTestBase):
    """ These tests correspond to ALM tests root\QTPTests\00 RegressionTestsByStream\Rates\BAPI\BAPI_Rates
    """
    auto_community_id = 'SRT'
    users = {'broker':          'brokerAbr1_bacancel',
             'receiverA':       'bankAdapi1_bacancel',
             'ds_receiverA':    'bankAds1_bacancel',
             'receiverB':       'bankBdapi1_bacancel',
             'ds_receiverB':    'bankBds1_bacancel',
             'receiverB2':      'bankBdapi2_bacancel'}
    les = {'receiverALE':       'BKLEA1',
           'receiverBLE':       'BKLEB1',}

    permissionFiles = [os.path.join(MARKITWIRE_QTP_PATH, 'TestPermissions', 'Regression', 'pyapi', 'BrokerAPI_Cancellations_PartSetup.txt'),]
    permissionDelay = 30

    rates_trades = getattr(TradeFiles, 'rates_swbml')
    swp_trades = getattr(TradeFiles, 'swp_swbml')

    amendments = {'SingleCurrencyInterestRateSwap': {'//fpml:fixedRateSchedule/fpml:initialValue': 0.0156},
                  'OIS' :                           {'//fpml:fixedRateSchedule/fpml:initialValue': 0.02262},
                  'Single Currency Basis Swap':     {'//fpml:swapStream[1]//fpml:notionalStepSchedule/fpml:initialValue': 120000001,
                                                     '//fpml:swapStream[2]//fpml:notionalStepSchedule/fpml:initialValue': 120000001},
                  'CapFloor':                       {'//fpml:notionalStepSchedule/fpml:initialValue': 120000001},
                  'Swaption':                       {'//fpml:fixedRateSchedule/fpml:initialValue': 0.0156},
                  'FRA':                            {'//fpml:notional/fpml:amount': 1999999999.99}}

    def _getCancellationXmlNoFee(self):
        return """<cancellation xmlns="http://www.fpml.org/2005/FpML-4-2" xmlns:dsig="http://www.w3.org/2000/09/xmldsig#" xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" xsi:schemaLocation=" http://www.fpml.org/2005/FpML-4-2 Cancellation.xsd">
                      <swCancellationType>BookedInError</swCancellationType>
                      <swModificationTradeDate>2012-01-24</swModificationTradeDate>
                      <swModificationEffectiveDate>2012-01-24</swModificationEffectiveDate>
                  </cancellation>"""

    @gen_curried_tests(trade=rates_trades)
    def testBrokerAPI_Cancellations_ACancels(self, trade):
        """
        MWTestName = ACancelsDiffRecipient_Released
        MWTestProcess = Exported\Migration\ACancelsDiffRecipient_Released.txt

        MWTestName = ACancels_BModifyInternal_Releas
        MWTestProcess = Exported\Migration\ACancels_BModifyInternal_Releas.txt
        """
        self.log.info(self)
        self.receiverA.defaultLE, self.receiverB.defaultLE = self.les['receiverALE'], self.les['receiverBLE']
        self.receiverA.pd = PrivateData(swTradingBookId='Book1').toxml()
        self.receiverB.pd = PrivateData(swTradingBookId='Book1').toxml()
        deal = CompleteBrokeredDeal(self.broker, self.receiverA, self.receiverB, trade)
        brokerId = deal['brokerId']
        self.ds_receiverA.waitFor({'dealId': deal['dealId'], 'newStateStr': 'Accepted'})
        self.ds_receiverA.waitFor({'dealId': deal['dealId'], 'newStateStr': 'AcceptedWithThirdParty'})
        self.ds_receiverA.waitFor({'dealId': deal['dealId'], 'newStateStr': 'Done'})
        self.ds_receiverA.waitFor({'dealId': deal['dealId'], 'newStateStr': 'Released'})
        self.ds_receiverB.waitFor({'dealId': deal['dealId'], 'newStateStr': 'Accepted'})
        self.ds_receiverB.waitFor({'dealId': deal['dealId'], 'newStateStr': 'AcceptedWithThirdParty'})
        self.ds_receiverB.waitFor({'dealId': deal['dealId'], 'newStateStr': 'Done'})
        self.ds_receiverB.waitFor({'dealId': deal['dealId'], 'newStateStr': 'Released'})

        cancelXML = self._getCancellationXmlNoFee()
        deal = CompleteCancellation(self.receiverA, self.receiverB, deal['receiverA'], cancelXML)
        self.ds_receiverA.waitFor({'dealId': deal['dealId'], 'newStateStr': 'Sent'})
        self.ds_receiverA.waitFor({'dealId': deal['dealId'], 'newStateStr': 'Done'})
        self.ds_receiverA.waitFor({'dealId': deal['dealId'], 'newStateStr': 'Released'})
        self.ds_receiverB.waitFor({'dealId': deal['dealId'], 'newStateStr': 'PickedUp'})
        self.ds_receiverB.waitFor({'dealId': deal['dealId'], 'newStateStr': 'Done'})
        self.ds_receiverB.waitFor({'dealId': deal['dealId'], 'newStateStr': 'Released'})
        swml = self.receiverA.DealGetSWML(swig_pyapi.SWML_RECOMMENDED, deal['sender'])
        self.assertEqual(GetValue(swml, '//fpml:swStructuredTradeDetails/fpml:swExtendedTradeDetails/fpml:swCancellationType'), "BookedInError")
        self.log.info('%s --> brokerId: %s dealId: %s' % (trade, brokerId, deal['dealId']))

    @gen_curried_tests(trade=rates_trades)
    def testBrokerAPI_Cancellations_BTransfer(self, trade):
        """
        MWTestName = ACancels_BTransPostPickup_Rels
        MWTestProcess = Exported\Migration\ACancels_BTransPostPickup_Rels.txt

        MWTestName = ACancels_ATransferPrePickup_Rel
        MWTestProcess = Exported\Migration\ACancels_ATransferPrePickup_Rel.txt
        """
        self.log.info(self)
        self.receiverA.defaultLE, self.receiverB.defaultLE = self.les['receiverALE'], self.les['receiverBLE']
        self.receiverA.pd = PrivateData(swTradingBookId='Book1').toxml()
        self.receiverB.pd = PrivateData(swTradingBookId='Book1').toxml()
        self.receiverB2.pd = PrivateData(swTradingBookId='Book1').toxml()
        deal = CompleteBrokeredDeal(self.broker, self.receiverA, self.receiverB, trade)
        brokerId = deal['brokerId']
        self.ds_receiverA.waitFor({'dealId': deal['dealId'], 'newStateStr': 'Accepted'})
        self.ds_receiverA.waitFor({'dealId': deal['dealId'], 'newStateStr': 'AcceptedWithThirdParty'})
        self.ds_receiverA.waitFor({'dealId': deal['dealId'], 'newStateStr': 'Done'})
        self.ds_receiverA.waitFor({'dealId': deal['dealId'], 'newStateStr': 'Released'})
        self.ds_receiverB.waitFor({'dealId': deal['dealId'], 'newStateStr': 'Accepted'})
        self.ds_receiverB.waitFor({'dealId': deal['dealId'], 'newStateStr': 'AcceptedWithThirdParty'})
        self.ds_receiverB.waitFor({'dealId': deal['dealId'], 'newStateStr': 'Done'})
        self.ds_receiverB.waitFor({'dealId': deal['dealId'], 'newStateStr': 'Released'})

        cancelXML = self._getCancellationXmlNoFee()
        deal['receiverA'] = self.receiverA.SubmitCancellation(deal['receiverA'], cancelXML, self.receiverA.pd, self.receiverB2, "")
        self.ds_receiverA.waitFor({'dealId': deal['dealId'], 'newStateStr': 'Sent'})

        deal['receiverB2'] = self.receiverB2.DealGetVersionHandle(deal['dealId'], swig_pyapi.SWS_LATESTVERSION, swig_pyapi.SWS_LATESTVERSION, swig_pyapi.SWS_MYSIDE)
        deal['receiverB2'] = self.receiverB2.DealTransfer(deal['receiverB2'], self.receiverB2.pd, self.receiverB, 'Please deal with this')
        self.ds_receiverB.waitFor({'dealId':deal['dealId'], 'contractState': 'Cancelled', 'newStateStr': 'Transferred'})
        deal['receiverB2'] = self.receiverB2.waitFor({'dealId':deal['dealId'], 'contractState': 'Cancelled', 'newStateStr': 'Transferred'})['dvh']

        deal['receiverB'] = self.receiverB.DealGetVersionHandle(deal['dealId'], swig_pyapi.SWS_LATESTVERSION, swig_pyapi.SWS_LATESTVERSION, swig_pyapi.SWS_MYSIDE)
        deal['receiverB'] = self.receiverB.DealPickup(deal['receiverB'], self.receiverB.pd)
        self.receiverB.waitFor({'dealId':deal['dealId'], 'newStateStr': 'PickedUp'})
        self.ds_receiverB.waitFor({'dealId':deal['dealId'], 'newStateStr': 'PickedUp'})

        deal['receiverB'] = self.receiverB.DealTransfer(deal['receiverB'], self.receiverB.pd, self.receiverB2, 'Please deal with this')
        self.ds_receiverB.waitFor({'dealId':deal['dealId'], 'contractState': 'Cancelled', 'newStateStr': 'Transferred'})
        deal['receiverB2'] = self.receiverB2.waitFor({'dealId':deal['dealId'], 'contractState': 'Cancelled', 'newStateStr': 'Transferred'})['dvh']

        deal['receiverB2'] = self.receiverB2.DealPickup(deal['receiverB2'], self.receiverB2.pd)
        self.ds_receiverB.waitFor({'dealId':deal['dealId'], 'contractState': 'Cancelled', 'newStateStr': 'TransferPickUp'})

        deal['receiverB2'] = self.receiverB2.DealAffirm(deal['receiverB2'], '', self.receiverB2.pd, 'pyapi affirm')
        self.ds_receiverB.waitFor({'dealId':deal['dealId'], 'contractState': 'Cancelled', 'newStateStr': 'Done'})
        self.ds_receiverA.waitFor({'dealId':deal['dealId'], 'contractState': 'Cancelled', 'newStateStr': 'Done'})

        deal['receiverB2'] = self.receiverB2.DealRelease(deal['receiverB2'], self.receiverB2.pd)
        self.receiverB2.waitFor({'dealId':deal['dealId'], 'contractState': 'Cancelled', 'newStateStr': 'Released'})
        self.receiverB.waitFor({'dealId':deal['dealId'], 'contractState': 'Cancelled', 'newStateStr': 'Released'})
        self.ds_receiverB.waitFor({'dealId':deal['dealId'], 'contractState': 'Cancelled', 'newStateStr': 'Released'})

        deal['receiverA'] = self.receiverA.waitFor({'dealId':deal['dealId'], 'contractState': 'Cancelled', 'newStateStr': 'Done'})['dvh']
        deal['receiverA'] = self.receiverA.DealRelease(deal['receiverA'], self.receiverA.pd)
        self.receiverA.waitFor({'dealId':deal['dealId'], 'contractState': 'Cancelled', 'newStateStr': 'Released'})
        self.ds_receiverA.waitFor({'dealId':deal['dealId'], 'contractState': 'Cancelled', 'newStateStr': 'Released'})

        swml = self.receiverA.DealGetSWML(swig_pyapi.SWML_RECOMMENDED, deal['receiverA'])
        self.assertEqual(GetValue(swml, '//fpml:swStructuredTradeDetails/fpml:swExtendedTradeDetails/fpml:swCancellationType'), "BookedInError")
        self.log.info('%s --> brokerId: %s dealId: %s' % (trade, brokerId, deal['dealId']))

    @gen_curried_tests(trade=swp_trades)
    def testBrokerAPI_Cancellations_CancelSwaptionExercise(self, trade):
        """
        MWTestName = SwaptionCashExercise_ACancel
        MWTestProcess = Exported\Migration\SwaptionCashExercise_ACancel.txt
        """
        self.log.info(self)
        self.receiverA.defaultLE, self.receiverB.defaultLE = self.les['receiverALE'], self.les['receiverBLE']
        self.receiverA.pd = PrivateData(swTradingBookId='Book1').toxml()
        self.receiverB.pd = PrivateData(swTradingBookId='Book1').toxml()
        deal = CompleteBrokeredDeal(self.broker, self.receiverA, self.receiverB, trade)
        brokerId = deal['brokerId']
        self.ds_receiverA.waitFor({'dealId': deal['dealId'], 'newStateStr': 'Accepted'})
        self.ds_receiverA.waitFor({'dealId': deal['dealId'], 'newStateStr': 'AcceptedWithThirdParty'})
        self.ds_receiverA.waitFor({'dealId': deal['dealId'], 'newStateStr': 'Done'})
        self.ds_receiverA.waitFor({'dealId': deal['dealId'], 'newStateStr': 'Released'})
        self.ds_receiverB.waitFor({'dealId': deal['dealId'], 'newStateStr': 'Accepted'})
        self.ds_receiverB.waitFor({'dealId': deal['dealId'], 'newStateStr': 'AcceptedWithThirdParty'})
        self.ds_receiverB.waitFor({'dealId': deal['dealId'], 'newStateStr': 'Done'})
        self.ds_receiverB.waitFor({'dealId': deal['dealId'], 'newStateStr': 'Released'})

        deal = CompleteSwaptionCashExercise(self.receiverA, self.receiverB, deal['receiverA'])
        self.ds_receiverA.waitFor({'dealId': deal['dealId'], 'contractState': 'Exercised-Cash', 'newStateStr': 'Sent'})
        self.ds_receiverA.waitFor({'dealId': deal['dealId'], 'contractState': 'Exercised-Cash', 'newStateStr': 'Done'})
        self.ds_receiverA.waitFor({'dealId': deal['dealId'], 'contractState': 'Exercised-Cash', 'newStateStr': 'Released'})
        self.ds_receiverB.waitFor({'dealId': deal['dealId'], 'contractState': 'Exercised-Cash', 'newStateStr': 'PickedUp'})
        self.ds_receiverB.waitFor({'dealId': deal['dealId'], 'contractState': 'Exercised-Cash', 'newStateStr': 'Done'})
        self.ds_receiverB.waitFor({'dealId': deal['dealId'], 'contractState': 'Exercised-Cash', 'newStateStr': 'Released'})

        cancelXML = self._getCancellationXmlNoFee()
        with AssertAPIError(swig_pyapi.SWERR_ActionUnavailable):
            deal = CompleteCancellation(self.receiverA, self.receiverB, deal['sender'], cancelXML)
        self.log.info('%s --> brokerId: %s dealId: %s' % (trade, brokerId, deal['dealId']))
            
if __name__ == "__main__":
    run_autotest()
