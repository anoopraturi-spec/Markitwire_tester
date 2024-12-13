""" Tests for amending to PB from a direct and brokered deal, with and without withdrawing the amendment """
from pyapi.util import *
from pyapi.deal import CompleteDirectDeal, CompleteBrokeredDeal, CompleteAmendToPrimeBrokered

class TestPBAmend(PyAPITestCase):

    users = { 'sender'    : 'pbactions_eb',
              'receiver'  : 'pbactions_pb',
              'incoming'  : 'pbactions_eu',
              'broker'    : 'pbactions_broker' }

    def _amendPBImpl(self, direct, withdraw, use_withdrawn):
        # Complete a deal to amend into a PB deal
        eb, pb, eu = self.sender, self.receiver, self.incoming

        if direct:
            path = '{{sample_trades/valid/swdml/4.2/SingleCurrencyInterestRateSwap/o_STUB_FLOAT_ONLY.xml.swdml.xml}}'
            deal = CompleteDirectDeal(eb, eu, path)
            sender_key = 'sender'
        else:
            path = '{{sample_trades/valid/swbml/4.2/SingleCurrencyInterestRateSwap/o_IRS_AUD_BBR_VANILLA_PAY_SWBML_42.xml.swbml.xml}}'
            deal = CompleteBrokeredDeal(self.broker, eb, eu, path)
            sender_key = 'receiverA'

        if not withdraw:
            # Amend the resulting dealer deal to PB
            deal = CompleteAmendToPrimeBrokered(eb, eu, pb, deal[sender_key], '')['parent']
        else:
            # Submit amend to PB, withdraw and then re-submit
            pre_withdraw_dvh = deal[sender_key]
            deal = CompleteAmendToPrimeBrokered(eb, eu, pb, pre_withdraw_dvh, '', submitOnly=True)['parent']
            withdrawn_dvh = eb.DealWithdraw(deal['execBroker'])
            for who in (eb, eu):
                who.waitFor({'dealId':deal['dealId'], 'newStateStr':'Withdrawn'})
            amend_dvh = withdrawn_dvh if use_withdrawn else pre_withdraw_dvh
            deal = CompleteAmendToPrimeBrokered(eb, eu, pb, amend_dvh, '')['parent']

    def testDirectAmendToPB(self):
        self._amendPBImpl(True, False, False)
        self._amendPBImpl(True, False, True)

    def testDirectAmendToPBWithdraw(self):
        self._amendPBImpl(True, True, False)
        self.assertAPIError(self._amendPBImpl, (True, True, True), swig_pyapi.SWERR_ActionUnavailable)

    def testBrokeredAmendToPB(self):
        self._amendPBImpl(False, False, False)
        self._amendPBImpl(True, False, True)

    def testBrokeredAmendToPBWithdraw(self):
        print 'warning: testBrokeredAmendToPBWithdraw case disabled pending fix'
        #self._amendPBImpl(False, True, False)
        self.assertAPIError(self._amendPBImpl, (False, True, True), swig_pyapi.SWERR_ActionUnavailable)

if __name__ == "__main__":
    try:
        check = LoadConfigFile('pyapi.ini')['/client/checkwithdrawndvh']
    except KeyError:
        check = 'n'
    if check.lower() in ['y','yes','1','t','true']:
        PyAPITestProgram()
    else:
        print 'Skipping withdrawn dvh test as disabled in ini file'

