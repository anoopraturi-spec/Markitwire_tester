"""API test script for Bug 40158"""
from pyapi.util import *
from swig_pyapi import *
from pyapi.deal import CompleteDirectDeal
from pyapi.swxml import * # ReaddressDirectDeal, PrivateData, ReaddressNovationDeal


class TestBug40158(PyAPITestCase):
    """"Ensure a 4 way novation is allowed even when new remaining LE has no trade relationship with the outgoing"""

    users = {'outgoing':  'bug40518_sender',
             'remaining': 'bug40518_rec',
             'incoming':  'bug40518_rec2'}

    def CompleteNovation(self, EE_RemainingLE, RP_NewRemainingLE=None, OR_NewRemainingLE=None):
        """Complete a novation with the EE supplying the new remaining LE. If supplied, OR can submit an intial NewRemaining,
           or the RP can correct the NewRemaining as he desires."""
        outgoing, remaining, incoming = self.outgoing, self.remaining, self.incoming

        # Submit the novation
        path = '{{sample_trades/valid/swdml/4.2/SingleCurrencyInterestRateSwap/o_IRS_EUR_2000_ISDA.xml.swdml.xml}}'
        deal = CompleteDirectDeal(outgoing, remaining, path)

        swdml = outgoing.DealGetSWDML(swig_pyapi.SWML_4_2, deal['sender'])
        swdml = ReaddressNovationDeal(swdml, outgoing, incoming, remaining, bool(OR_NewRemainingLE), OR_NewRemainingLE)
        recXml = GetNovationRecipientsXml(swdml, outgoing, incoming, remaining, OR_NewRemainingLE)

        dvh = outgoing.SubmitNovation(deal['sender'], swdml, PrivateData(outgoing), recXml, "")
        deal = {'dealId': outgoing.DealGetIDVersionsAndSide(dvh)[0], 'outgoing': dvh}
        wait = lambda who, state: who.waitFor({'dealId': deal['dealId'], 'newState': state})['dvh']

        # Incoming has to pick up first and change the LE (remaining would be
        # 'early' otherwise, and unable to change anything)
        deal['incoming'] = incoming.DealPickup(wait(incoming, SWDS_PendingDirectDealWithMe), PrivateData())
        swdml = ReaddressNovationDeal(swdml, outgoing, incoming, remaining, True, EE_RemainingLE)
        deal['incoming'] = incoming.DealAffirm(deal['incoming'], swdml, PrivateData(), '')

        # Because of the LE change, outgoing has to affirm
        deal['outgoing'] = outgoing.DealAffirm(wait(outgoing, SWDS_AwaitingMyAction), '', PrivateData(), '')

        # Now remaining can affirm, with or without a new remaining LE
        for i in xrange(4):
            deal['remaining'] = wait(remaining, SWDS_PendingDirectDealWithMe)
        deal['remaining'] = remaining.DealPickup(deal['remaining'], PrivateData())

        if (RP_NewRemainingLE):
            swdml = ReaddressNovationDeal(swdml, outgoing, incoming, remaining, True, RP_NewRemainingLE)
            deal['remaining'] = remaining.DealAffirm(deal['remaining'], swdml, PrivateData(), '')
            # Incoming has to affirm the change of LE
            deal['incoming'] = incoming.DealAffirm(wait(incoming, SWDS_AwaitingMyAction), '', PrivateData(), '')
            deal['remaining'] = wait(remaining, SWDS_AffirmedDeal)
        else:
            deal['remaining'] = remaining.DealAffirm(deal['remaining'], '', PrivateData(), '')

        # Remaining and outgoing release
        remaining.DealRelease(deal['remaining'], PrivateData())
        outgoing.DealRelease(wait(outgoing, SWDS_AffirmedDeal), PrivateData())
        # Incoming only needs to release when no new remaining LE
        if (RP_NewRemainingLE == None):
            incoming.DealRelease(wait(incoming, SWDS_AffirmedDeal), PrivateData())

    def testBug40158(self):
        # Incoming supplies valid new remaining
        self.CompleteNovation('ONBBKLEB6')
        # Incoming supplies invalid new remaining
        self.assertAPIError(self.CompleteNovation, ('ONBBKLEB5',"",""), SWERR_InvalidDeal)
        # Incoming supplies valid new remaining, which remaining then amends
        self.CompleteNovation('ONBBKLEB6', RP_NewRemainingLE='ONBBKLEB2')
        # Outgoing guesses an invalid new remaining, which incoming and remaining both correct.
        self.CompleteNovation('ONBBKLEB6', RP_NewRemainingLE='ONBBKLEB2', OR_NewRemainingLE='ONBBKLEB5')

if __name__ == "__main__":
    PyAPITestProgram()
