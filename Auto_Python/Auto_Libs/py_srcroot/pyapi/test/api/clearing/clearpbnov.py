from pyapi.util import *
from pyapi.deal import CompletePrimeBrokeredDeal, CompleteNovationDeal
from pyapi.swxml import PrivateData, GetValue, SetValue, ImportFragmentAfter, GetValues
from pyapi.mwxml.mwswbTradeHeader import *
from pyapi.mwxml.mwSinkUpdate import *
from pyapi.mwxml.mwSCML import *
from pyapi.mwxml.mwswTradeHeader import swClearingHouse
from threading import Thread
from util import GenCHRef

class TestClearPbNov(PyAPITestCase):
    # the int_rp and ee MUST be running on seperate servers for the failure to occur
    users = {'pb_or': 'pb_nov_a',
             'int_rp': 'pb_nov_b',
             'ee': 'pb_nov_d',
             'eu': 'pb_nov_c',
             'cha': 'pb_nov_cha'}

    path = '{{sample_trades/valid/swdml/3.0/SingleCurrencyInterestRateSwap/12_IRS019.xml.swdml.xml}}'

    def manualTestLoop(self):
        while True:
            self.singleTest()

    def testSingle(self):
        self.singleTest()

    def singleTest(self):
        """ This test will only fail in multi-server mode """
        # do a cleared PB A-B-C
        def overridePb(swdml):
            swdml = SetValue(swdml, '//swml:swTradeHeader/swml:swAutoSendForClearing', 'true')
            return ImportFragmentAfter(swdml, 'swClientClearing', swClearingHouse('ONBCHLEA1'), namespace='swml')

        deal = CompletePrimeBrokeredDeal(self.pb_or, self.eu, self.int_rp, self.path, override=overridePb)

        # clear the deal
        clear_deal_id = deal['ebchild']['dealId']
        dvh = self.cha.waitFor({'dealId':clear_deal_id, 'majorVer':2, 'newStateStr':'SentForClearing'})['dvh']
        clearing_xml = SCML(Accept(LchMatchedTradeReference=GenCHRef(clear_deal_id, 2)),
            MatchingServiceTradeReference=clear_deal_id)
        self.cha.DealUpdateClearing(dvh, clearing_xml)
        dvh = self.pb_or.waitFor({'dealId':clear_deal_id, 'majorVer':2, 'newStateStr':'RegisteredForClearing'})['dvh']

        # novate the A-B with A as outgoing and D as incoming (Turn off clearing)
        deal = CompleteNovationDeal(self.pb_or, self.ee, self.int_rp, (deal['ebchild']['execBroker'], ''), submitOnly=True)
        # EE affirms, turning off clearing
        ee_dvh = self.ee.DealPickup(deal['confirmation']['incoming'], PrivateData())
        swdml = self.ee.DealGetSWDML(swig_pyapi.SWML_RECOMMENDED, ee_dvh)
        if GetValues(swdml, '//swml:swTradeHeader/swml:swAutoSendForClearing'):
            swdml = SetValue(swdml, '//swml:swTradeHeader/swml:swAutoSendForClearing', 'false')
        ee_dvh = self.ee.DealAffirm(ee_dvh, swdml, PrivateData(), '')
        # RP picks up the new deal
        conf_deal_id = deal['confirmation']['dealId']
        new_deal_id = deal['newdeal']['dealId']
        old_deal_id = deal['olddeal']['dealId']
        # there is an event left over from earlier
        rp_dvh = self.int_rp.waitFor({'dealId':conf_deal_id, 'newState': swig_pyapi.SWDS_PendingDirectDealWithMe, 'contractState':'New'})['dvh']
        rp_dvh = self.int_rp.waitFor({'dealId':conf_deal_id, 'newState': swig_pyapi.SWDS_PendingDirectDealWithMe, 'contractState':'New'})['dvh']
        rp_dvh = self.int_rp.DealPickup(rp_dvh, PrivateData())

        # separately wait for EE new deal
        ee_dvh = self.ee.waitFor({'dealId':new_deal_id, 'newStateStr': 'Affirm', 'contractState':'New-Novated'})['dvh']

        ###### a unilateral update on one server concurrent with an affirm of the novation on the other causes the issue
        def subThread(sub_dvh):
            upd_ch = SinkUpdate(swPrivateData(swSalesCredit='124'))
            sub_dvh = self.ee.DealUpdate(sub_dvh, upd_ch)
            upd_ch = SinkUpdate(swPrivateData(swSalesCredit='123'))
            sub_dvh = self.ee.DealUpdate(sub_dvh, upd_ch)
            return
        # create and start the subthread
        sub_thread = Thread(target = lambda : subThread(ee_dvh))
        sub_thread.start()
        # affirm on the main thread
        rp_dvh = self.int_rp.DealAffirm(rp_dvh, '', PrivateData(), '')
        # wait until the sub thread has completed
        sub_thread.join()
        ###### end of race condition test

        ## declear the deal
        dvh = self.cha.waitFor({'dealId':clear_deal_id, 'majorVer':3, 'newStateStr':'SentForClearingUpdate'})['dvh']
        dvh = self.cha.DealGetVersionHandle(clear_deal_id, 2, swig_pyapi.SWS_LATESTVERSION, swig_pyapi.SWS_MYSIDE)
        trade = str(clear_deal_id)+"-2"
        dvh = self.cha.DealUpdateClearing(dvh, SCML(AcceptDeclear='', MatchingServiceTradeReference=trade))

        # check the state
        dvh = self.int_rp.waitFor({'dealId':new_deal_id, 'newStateStr':'Affirm'})['dvh']
        swml = self.int_rp.DealGetSWML(swig_pyapi.SWML_RECOMMENDED, dvh)
        msgs = GetValues(swml, 'swMessageStatus')
        self.assertEqual(len(msgs), 7)
        self.assertEqual(msgs[6], 'Live')

        # check the private data
        dvh = self.ee.waitFor({'dealId':new_deal_id, 'newStateStr':'Done'})['dvh'] # the failure line for race condition MWDEV-36251
        swml = self.ee.DealGetSWML(swig_pyapi.SWML_RECOMMENDED, dvh)
        self.assertEqual(GetValue(swml, 'swProductType'), 'SingleCurrencyInterestRateSwap')
        self.assertEqual(GetValue(swml, 'swSalesCredit'), '123')

        # release - doesn't work
        #dvh = self.ee.DealRelease(dvh, PrivateData())
        #dvh = self.pb_or.waitFor({'dealId':conf_deal_id, 'newStateStr':'Done'})['dvh']
        #dvh = self.pb_or.DealRelease(dvh, PrivateData())
        #dvh = self.int_rp.waitFor({'dealId':conf_deal_id, 'newStateStr':'Done'})['dvh']
        #dvh = self.int_rp.DealRelease(dvh, PrivateData())

if __name__ == "__main__":
    PyAPITestProgram()
