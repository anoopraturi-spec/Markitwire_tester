"""Test various addressing scenarios"""

from swig_pyapi import *
from pyapi.deal import CompleteBrokeredDeal
from pyapi.util import *
from pyapi.swxml import *
from test_common import *
from copy import copy

class TestAddressing(PyAPITestCase):
    """Test addressing scenarios"""

    users = {'broker':  'addressing_broker',
             'dealerA': 'addressing_a',
             'dealerB': 'addressing_b'}

    def testAddressing(self):
        # Setup is:
        # 'Not Externally Visible' is a non visible IG in ONBBKA with dealerA in it.
        # 'Empty Interest Group' is externally visible but has no users.
        #
        dealerAMock = MockSession('ONBBKA', 'ONBBKLEA1')
        nonVis = MockSession('ONBBKA', None, None, 'Not Externally Visible')
        emptyGroup = MockSession('ONBBKA', None, None, 'Empty Interest Group')
        pd = '<PrivateData/>'

        def do_checks(fun):
            # Empty IG: Fails
            self.assertAPIError(fun, (emptyGroup, self.dealerB, deal), SWERR_EmptyGroup)

            # Non-externally visible IG: OK
            return fun(nonVis, self.dealerB, deal)


        ###### Brokered ######
        deal = self.readSrcFile('sample_trades/valid/swbml/4.2/SingleCurrencyInterestRateSwap/o_IRS_USD_30TH_ROLLS_SWBML_42.xml.swbml.xml')
        deal = ReaddressBrokeredDeal(deal, self.broker, dealerAMock, self.dealerB)
        deal, dealId = InstallNewBrokeredDealId(deal)

        do_checks(self.broker.SubmitNewBrokeredDeal)

        # Withdraw to check resubmitting
        self.broker.DealWithdraw(dealId)

        # Resubmit
        do_checks(self.broker.ReSubmitNewBrokeredDeal)


        ###### Trilateral Brokered ######
        deal = self.readSrcFile('sample_trades/valid/swbml/4.2/SingleCurrencyInterestRateSwap/o_IRS_USD_30TH_ROLLS_SWBML_42.xml.swbml.xml')
        deal = ReaddressBrokeredDeal(deal, self.broker, dealerAMock, self.dealerB, MockSession('ONBBKC', 'ONBBKLEC1'))
        deal = AddGiveUpXML(deal)
        deal, dealId = InstallNewBrokeredDealId(deal)

        def submitTrilateralPB(rec1, rec2, deal):
            recXml = GetRecipientsXml([rec1, rec2, GetRecipientXml('_3', 'ONBBKC', 'ONBbankCtrader11', None)])
            return self.broker.SubmitNewBrokeredDealEx(recXml, deal)
        do_checks(submitTrilateralPB)


        ###### Direct ######
        deal = self.readSrcFile('sample_trades/valid/swdml/4.2/SingleCurrencyInterestRateSwap/o_IRS_EUR_2000_ISDA.xml.swdml.xml')
        deal = ReaddressDirectDeal(deal, self.dealerB, dealerAMock)

        dvh = do_checks(lambda a, b, deal: self.dealerB.SubmitNewDirectDeal(deal, pd, a, ''))
        dealId = self.dealerB.DealGetIDVersionsAndSide(dvh)[0]

        # Release to make novation possible
        dvh = self.dealerA.waitFor({'dealId': dealId, 'newState': SWDS_PendingDirectDealWithMe})['dvh']

        dvh = self.dealerA.DealPickup(dvh, pd)
        dvh = self.dealerA.DealAffirm(dvh, '', pd, '')
        dvh = self.dealerA.DealRelease(dvh, pd)

        dvh = self.dealerB.waitFor({'dealId': dealId, 'newState': SWDS_AffirmedDeal})['dvh']
        dvh = self.dealerB.DealRelease(dvh, pd)

        # Novate
        dealerAMock.userName = ''
        deal = ReaddressNovationDeal(deal, self.dealerB, dealerAMock, dealerAMock)
        recXml = GetNovationRecipientsXml(deal, self.dealerB, dealerAMock, dealerAMock)

        def submitNovation(a, b, deal):
            rB = a.getRecipientXml("partyB")      # incoming
            rC = nonVis.getRecipientXml("partyC") # remaining
            self.dealerB.SubmitNovation(dvh, deal, pd, GetRecipientsXml([rB, rC]), '')

        do_checks(submitNovation)

        ###### Prime Brokered ######
        # read again to get rid of novation xml
        deal = self.readSrcFile('sample_trades/valid/swdml/4.2/SingleCurrencyInterestRateSwap/o_IRS_EUR_2000_ISDA.xml.swdml.xml')
        deal = AddGiveUpXML(deal)
        deal = ReaddressDirectDeal(deal, self.dealerA, dealerAMock, self.dealerB)

        def submitPB(a, b, deal):
            rB = a.getRecipientXml("partyB") # recipientA
            rC = b.getRecipientXml("partyC") # recipientB
            self.dealerA.SubmitNewPrimeBrokerDeal(deal, '<PrivateData/>', GetRecipientsXml([rB, rC]), '')
        do_checks(submitPB)

    deals = ['{{sample_trades/valid/swbml/4.2/SingleCurrencyInterestRateSwap/o_IRS_USD_IMM_SWBML_42.xml.swbml.xml}}',
             '{{sample_trades/valid/swbml/4.6/CDS_Index/SWBML4-6_CDSIndex_EUR_iTraxx_Europe.xml.swbml.xml}}']
    @gen_curried_tests(path=deals, swapSwbRecipNodes=[True, False], swapSwbRecipParties=[True, False],
                       swapParties=[True, False])
    def testSwappedSwbmlRecipsTestCase(self, path, swapSwbRecipNodes, swapSwbRecipParties, swapParties):
        """MWDEV-35222 Broker Deal submission failure due to swbRecipient sequence in SWBML"""
        if not (swapSwbRecipNodes or swapSwbRecipParties or swapParties): return  # nothing to test
        def swap_recips(swbml):
            xpath = '//swml:swbHeader/swml:swbRecipient'
            swbml = Parse(swbml)

            if swapSwbRecipNodes:
                swbml = ReplaceNodes(swbml, xpath, GetNodes(swbml, xpath)[::-1], 'swml', True)

            if swapSwbRecipParties:
                for node in GetNodes(swbml, '//swml:swbHeader/swml:swbRecipient/swml:partyReference'):
                    node.attrib['href'] = {'partyA': 'partyB', 'partyB': 'partyA'}[node.attrib['href']]

            if swapParties:
                for node in GetNodes(swbml, '//swml:party'):
                    if node.attrib['id'] == 'broker': continue
                    node.attrib['id'] = {'partyA': 'partyB', 'partyB': 'partyA'}[node.attrib['id']]

            return swbml

        # swapSwbRecipNodes shouldn't have any effect on the deal, so it's not counted here
        num_swaps = sum(1 for swap in [swapSwbRecipParties, swapParties] if swap)
        def submitDeal():
            CompleteBrokeredDeal(self.broker, self.dealerA, self.dealerB, path,
                                 override=swap_recips, submitOnly=True)
        if num_swaps == 1:
            with AssertAPIError(SWERR_InvalidLegalEntity):
                submitDeal()
        else:
            submitDeal()

if __name__ == "__main__":
    PyAPITestProgram()
