from pyapi.util import *
from swig_pyapi import *
from pyapi.swxml import *
from pyapi.deal import CompleteDirectDeal, CompleteMatchDeal
from pyapi.mwxml.mwSinkQuery import *
from time import sleep

# MWDEV-21542 - API errors in private matching when chat is sent
class TestMWDEV_21542(PyAPITestCase):

    community_id = 67
    users_config = {
        'ai_users': ['matcher']
    }
    users = {'matcher': 'bankAdapi1',
             'affirmer': 'bankBdapi1'}

    def _generateNotional(self):
        return str(int(time.strftime('%Y%j%H%M%S')) - 2010000000000) + '.' + str(int(time.time() * 100) % 100)

    def _mungeNotional(self, swdml, notional):
        return SetValues(swdml, '//fpml:notionalStepSchedule/fpml:initialValue', notional)

    def _mungeFn(self, swdml, notional):
        return ReverseDeal(self._mungeNotional(swdml, notional), (('receiverPartyReference','payerPartyReference'),('swReportingCounterpartyReference',None)))

    def testMWDEV_21542(self):
        # Affirmer submits a deal to Matcher
        notional = self._generateNotional()
        path = '{{sample_trades/valid/swdml/4.2/SingleCurrencyInterestRateSwap/o_STUB_FLOAT_ONLY.xml.swdml.xml}}'
        override=lambda swdml: self._mungeNotional(swdml, notional)
        deal = CompleteDirectDeal(self.affirmer, self.matcher, path, override=override, submitOnly=True)
        # Matcher doesn't get a notification, and can't query the deal
        self.assertIn('<SinkQueryRes/>', self.matcher.QueryDeals(SinkQuery(tradeId=deal['dealId'])))
        # But lets pretend they can get the trade id somehow and therefore the DVH
        deal['receiver'] = self.matcher.DealGetVersionHandle(deal['dealId'], 1, SWS_LATESTVERSION, SWS_MYSIDE)

        # Matcher can chat on the deal which notifies Affirmer
        deal['receiver'] = self.matcher.DealSendChatMessage(deal['receiver'], 'Matcher 1st message')
        deal['sender'] = self.affirmer.waitFor({'dealId':deal['dealId'], 'newStateStr': 'CptyChat'})['dvh']

        # Affirmer can chat on the submitted deal, but Matcher doesn't get a notification
        deal['sender'] = self.affirmer.DealSendChatMessage(deal['sender'], 'Affirmer 1st message')
        # tc_lib is updated though - the latest DVH does change
        while True:
            time.sleep(1)
            dvh = self.matcher.DealGetVersionHandle(deal['dealId'], SWS_LATESTVERSION, SWS_LATESTVERSION, SWS_MYSIDE)
            if dvh != deal['receiver']:
                deal['receiver'] = dvh
                break

        # Matcher submits the mirror deal. Attempting to chat on it is racy as it gets withdrawn
        override = lambda swdml: self._mungeFn(swdml, notional)
        match_deal = CompleteDirectDeal(self.matcher, self.affirmer, path, override=override, submitOnly=True)
        # Attempting to chat on the match deal is racy as it gets withdrawn async by the server
        match_deal['sender'] = self.matcher.waitFor({'dealId': match_deal['dealId'], 'newStateStr':'WithdrawnByMatch'})['dvh']
        # Once withdrawn the deal can't be chatted on
        self.assertAPIError(self.matcher.DealSendChatMessage, (match_deal['sender'], "Thanks, all done."), SWERR_ActionUnavailable)

        # Deal matches, Affirmer's deal is the surviving trade
        # Matcher is finally notified of the survivor (auto-released)
        deal['receiver'] = self.matcher.waitFor({'dealId':deal['dealId'], 'newStateStr':'Released'})['dvh']
        # Matcher can't chat on the released deal
        self.assertAPIError(self.matcher.DealSendChatMessage, (deal['receiver'], "done"), SWERR_ActionUnavailable)
        # Affirmer does not auto-release and can chat on the Done deal
        deal['sender'] = self.affirmer.waitFor({'dealId':deal['dealId'], 'newStateStr':'Done'})['dvh']
        deal['sender'] = self.affirmer.DealSendChatMessage(deal['sender'], "Thanks, all done.")
        # Once Affirmer releases they can no longer chat
        deal['sender'] = self.affirmer.DealRelease(deal['sender'], PrivateData())
        self.assertAPIError(self.affirmer.DealSendChatMessage, (deal['sender'], "Thanks, all done."), SWERR_ActionUnavailable)

if __name__ == "__main__":
    PyAPITestProgram()
