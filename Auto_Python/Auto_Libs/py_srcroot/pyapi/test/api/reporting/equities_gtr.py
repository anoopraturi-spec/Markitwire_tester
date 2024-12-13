"""API test script for Equities GTR"""
from pyapi.swxml import Print, Parse, GetValue, SetValue
from reporting_base import *
from pyapi.deal import CompleteDirectDeal, CompleteNovationDeal, DealProcess

GTR = Venue('ODRF', 'Equity', 'DTCC GTR', 'ODRF')

eq_deals = make_test_cases(
    fields=[ 'path',  'isReported' ],
    cases=[
        # Reportable products
        ('{{sample_trades/valid/swdml/4.9/Equity_Index_Option/4.9_EIO_Eligible_For_Reporting.xml.swdml.xml}}', True),
        ('{{sample_trades/valid/swdml/4.9/Index_Variance_Swap/4.9_IVS_Eligible_For_Reporting.xml.swdml.xml}}', True),
        # Non-reportable products
        ('{{sample_trades/valid/swdml/4.9/Equity_Index_Swap/EIS_2004_SnP500_USDSett.xml.swdml.xml}}', False)])


class TestEquitiesGTR(ReportingBase):

    community_id = 13
    users_config = {
        'mcas': ['Equity Index Swap', 'Equity Index Variance Swap', 'Equity Index Option',
                 'Equity Share Option'],
        'permissions': ['Clear'],
        'equities_reporting_les': True,
    }
    users = {'sender':     'bankAdapi1',
             'receiver':   'bankBdapi1',
             'incoming':   'bankCdapi1',
             'clearer':    'clearinghouseAch1'}


    def fnArgs(self, *args, **kwargs):
        # FIXME: No DF Testing for equities since the extracts/swdml etc have not been updated
        return {}

    def isVisible(self, le):
        return True

    def GetDirectDealReportingSequence(self, venue):
        return ['CNT']

    def GetReportMapping(self):
        return { 'CNT': 'Confirm New Trade', 'CNA': 'Confirm New Amendment', 'SNE': 'Snapshot New Exit', 'CNN': 'Confirm New Novation'}

    def assertClear(self, sender, receiver, clearer, deal, isReported, venue):
        """ Clear a deal between sender and receiver to CH clearer. isReported
            is True if the deal was reported, False if not."""

        dealId = deal['dealId']

        # Each dealer side sends for clearing
        sinkXml = SinkUpdate(swPrivateData(swSendForClearing=True, swClearingHouseId=clearer.bic))
        chXml = SCML(Accept(LchMatchedTradeReference=dealId), MatchingServiceTradeReference=dealId)
        deal = CompleteBilateralClearingDeal(sender, receiver, clearer, deal, sinkXml, chXml)

        # A Confirm New Trade was previously sent for the direct Deal
        sender_prev, receiver_prev = self.getReportSequence(['CNT']), self.getReportSequence(['CNT'])
        # Each dealer should see a snapshot plus exit reported if visible to them
        sender_visible = isReported
        receiver_visible = isReported
        if isReported:
            # Snapshot + Exit original trade
            sender_prev += self.getReportSequence(['SNE'])
            receiver_prev += self.getReportSequence(['SNE'])

        send_expected = sender_prev
        recv_expected = receiver_prev
        self.assertReportingState(sender, dealId, send_expected, venue)
        self.assertReportingState(receiver, dealId, recv_expected, venue)

    def testDouble(self):
        def fudgeDates(swdml):
            for xp, v in [('//swml:tradeDate','2012-06-28'),
                          ('//swml:expirationDate/swml:adjustableDate/swml:unadjustedDate','2012-08-13'),
                          ('//swml:equityPremium/swml:paymentDate/swml:unadjustedDate','2012-07-01')]:
                swdml = SetValue(swdml,xp, v)
            return swdml
        path = '{{sample_trades/valid/swdml/4.9/Equity_Share_Option/4.9_ESO_USD_2004Interdealer.xml.swdml.xml}}'
        prefix = self.community_prefix
        self.sender.bic, self.receiver.bic = prefix+'BKA_EQRP', prefix+'BKB_EQRP'
        args = {'submitOnly':False, 'override': fudgeDates}
        deal = CompleteDirectDeal(self.sender, self.receiver, path, **args)
        expected = self.GetDirectDealReportingSequence(GTR)
        self.assertBilateralLEReportingState(self.sender, self.receiver, deal['dealId'], expected, True, GTR)

    @gen_curried_tests(deal=eq_deals)
    def testReporting(self, deal):
        """Test basic deal actions"""
        path, reportable = deal

        prefix = self.community_prefix
        self.sender.bic, self.receiver.bic = prefix+'BKA_EQRP', prefix+'BKB_EQRP'
        self.assertDirectDeal(path, self.sender, self.receiver, reportable, GTR)
        if not reportable:
            return

        # Exit
        deal = CompleteDirectDeal(self.sender, self.receiver, path)
        deal = CompleteExit(self.sender, self.receiver, deal['sender'], 'exit reason')
        self.assertBilateralLEReportingState(self.sender, self.receiver, deal['dealId'], ['CNT', 'SNE'], True, GTR)

        # Cancel
        deal = CompleteDirectDeal(self.sender, self.receiver, path)
        deal = CompleteCancellation(self.sender, self.receiver, deal['sender'], '')
        # Note this should be Snapshot New GlobalCancel but this is not yet supported by the DTCC
        self.assertBilateralLEReportingState(self.sender, self.receiver, deal['dealId'], ['CNT', 'SNE'], True, GTR)

        # Direct deal, Biamend
        deal = CompleteDirectDeal(self.sender, self.receiver, path)
        deal = CompleteAmendment(self.sender, self.receiver, deal['sender'], path)
        self.assertBilateralLEReportingState(self.sender, self.receiver, deal['dealId'], ['CNT', 'CNA'], True, GTR)

        # Direct deal, Biamends to non-reportable and back, plus and extra Biamend
        prefix = self.community_prefix
        biamend_cases = [(prefix+'BKA1', prefix+'BKB1', ['CNT', 'SNE']),
                         (prefix+'BKA_EQRP', prefix+'BKB_EQRP',  ['CNT', 'SNE', 'CNT']),
                         (prefix+'BKA_EQRP', prefix+'BKB_EQRP', ['CNT', 'SNE', 'CNT', 'CNA'])]
        for i in (1,2,3):
            self.sender.bic, self.receiver.bic = prefix+'BKA_EQRP', prefix+'BKB_EQRP'
            deal = CompleteDirectDeal(self.sender, self.receiver, path)
            for step in xrange(i):
                self.sender.bic, self.receiver.bic =biamend_cases[step][0], biamend_cases[step][1]
                deal = CompleteAmendment(self.sender, self.receiver, deal['sender'], path)
            self.assertBilateralLEReportingState(self.sender, self.receiver, deal['dealId'],
                                                 biamend_cases[i-1][2], reportable, GTR)

    @gen_curried_tests(deal=eq_deals)
    def testNovationReporting(self, deal):
        """Test novation reporting"""
        path, reportable = deal

        prefix = self.community_prefix
        self.sender.bic, self.receiver.bic, self.incoming.bic = prefix+'BKA_EQRP', prefix+'BKB_EQRP', prefix+'BKC_EQRP'
        if reportable:
            for isPartial in (False, True):
                deal = CompleteDirectDeal(self.sender, self.receiver, path)
                novData = CompleteNovationDeal(self.sender, self.incoming, self.receiver, (deal['sender'], ''), partial=isPartial, novated_amount='1')
                # in ODRF reporting, both Full and Partial novations produce a Confirm New Novation
                self.assertBilateralLEReportingState(self.sender, self.receiver, deal['dealId'], ['CNT', 'CNN'], True, GTR)

    def testClearing(self):
        """Test clearing scenario for a single deal type and happy path combination"""
        path, isReported = eq_deals[0]

        prefix = self.community_prefix
        self.sender.bic, self.receiver.bic, self.clearer.bic, isReported = prefix+'BKA_EQRP', prefix+'BKB_EQRP', prefix+'CHLEA1', True
        deal = CompleteDirectDeal(self.sender, self.receiver, path)
        self.assertClear(self.sender, self.receiver, self.clearer, deal, isReported, GTR)

if __name__ == "__main__":
    RunTestsIfEnabled()

