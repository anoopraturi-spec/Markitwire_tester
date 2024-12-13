#! /usr/bin/env python

"""API tests for Unilateral Clearing House Functional Spec"""

from pyapi.util import PyAPITestCase, sessions
from pyapi.swxml import ReaddressDirectDeal, ReaddressNovationDeal, GetNovationRecipientsXml
from pyapi.deal import CompleteDirectDeal, CompleteBilateralClearingDeal
from pyapi.mwxml.mwSinkQuery import *
from pyapi.mwxml.mwSinkUpdate import *
from util import *

import datetime

class NovationState(object):
    """A novation state"""

    def __init__(self, outgoing, outgoing_dvh, incoming, remaining, deal_id, is_partial=False, outgoing_uni_ch_id=None):

        # Outgoing addresses deal and submits novation to incoming and remaining
        swdml = outgoing.DealGetSWDML(swig_pyapi.SWML_RECOMMENDED, outgoing_dvh)
        swdml = ReaddressNovationDeal(swdml, outgoing, incoming,
                                      remaining, partial=is_partial)
        recipXml = GetNovationRecipientsXml(swdml, outgoing, incoming, remaining)
        pd = PrivateData()
        if outgoing_uni_ch_id is not None:
            pd.swClearingHouseId = outgoing_uni_ch_id
        outgoing_dvh = outgoing.SubmitNovation(outgoing_dvh, swdml, pd, recipXml, '')
        self.conf_id = outgoing.DealGetIDVersionsAndSide(outgoing_dvh)[0]

        self.incoming = incoming
        self.outgoing = outgoing
        self.remaining = remaining
        self.is_partial = is_partial

    def _getNewDealId(self, dvh):
        swml = self.remaining.DealGetSWML(swig_pyapi.SWML_RECOMMENDED, dvh)
        return int(GetValue(swml, '//fpml:newTransactionReference/fpml:partyTradeIdentifier[1]/fpml:tradeId'))

    def novateDeal(self, is_client_clear=False, new_nov_ch_id=None):
        """Outgoing initiates a novation, incoming agrees, then remaining agrees"""

        # Incoming waits for notification, then picks up and affirms
        dvh3 = PickupAndAffirm(self.incoming, self.conf_id, 'New', is_client_clear, new_nov_ch_id, sender=self.remaining)

        # Remaining waits for notifications, then picks up and affirms
        self.remaining.waitFor({'dealId': self.conf_id, 'contractState': 'New',
                                'newState': swig_pyapi.SWDS_PendingDirectDealWithMe})
        dvh2 = PickupAndAffirm(self.remaining, self.conf_id, 'New', is_client_clear, new_nov_ch_id)

        # Get the new trade id
        new_deal_id = self._getNewDealId(dvh2)

        # Return confirmation and new trade deal ids
        return self.conf_id, new_deal_id


class TestUnilateralCH(PyAPITestCase):
    """Test Unilateral Clearing House Functional Spec"""

    users = {'sender':   'ONBbankAdapi15', # dvh1
             'receiver': 'ONBbankBdapi13', # dvh2
             'incoming': 'ONBbankCdapi9',  # dvh3
             'clearer':  'ONBclearinghouseAch6', # supports auto-declear
             'clearer2': 'ONBclearinghouseCch2', # doesn't support auto-declear
             'clearer3':  'ONBclearinghouseBch5', # supports auto-declear
            }

    # This covers all clearable product types:
    # IRS, FRA, CDS Index/matrix, OIS, Basis Swap
    samples = (
        'sample_trades/valid/swdml/4.2/SingleCurrencyInterestRateSwap/o_USD_CLIENTCLEAR.xml.swdml.xml',
        'sample_trades/valid/swdml/3.0/FRA/FRA_USD_VANILLA_PAY.xml.swdml.xml',
        'sample_trades/valid/swdml/3.0/OIS/OIS_USD_VANILLA_PAY.xml.swdml.xml',
        'sample_trades/valid/swdml/4.2/Single_Currency_Basis_Swap/o_BASIS_USD_LIBOR_PRIME.xml.swdml.xml',
        'sample_trades/valid/swdml/4.9/CDS_Index/SWDML_4_9_CDSIndex_Clearing_CDX_NA_IG_12_10Y_STS.xml.swdml.xml',
        'sample_trades/valid/swdml/4.9/CDS_Matrix/SWDML_4_9_CDS_Matrix_Clearing_SNAC_5Y_100bps_Spread.xml.swdml.xml',
        )

    def assertSendForClearing(self, deal, sfcs):
        """ Verify that send for clearing values are as expected """
        for who, expected in zip(('sender', 'receiver'), sfcs):
            swml = self.users[who].DealGetSWML(swig_pyapi.SWML_RECOMMENDED, deal[who])
            sfc = GetValue(swml, 'swSendForClearing', default='false')
            self.assertEqual(sfc, expected)

    def assertUnilateralCHs(self, deal, chs):
        """ Verify that the unilateral CHs are as expected """
        for who, expected in zip(('sender', 'receiver'), chs):
            ch = GetValue(self.users[who].DealGetSWML(swig_pyapi.SWML_RECOMMENDED, deal[who]), '//swml:swClearingHouse/fpml:partyId')
            self.assertEqual(ch, expected)

    def doTestDirectDealClearing(self, isAutoSend):
        """ Direct deal """
        # Sender and receiver have the same default CH, so the initial deal is clearing eligible
        initialCHs = ('ONBCHLEA1', 'ONBCHLEA1') if isAutoSend else ('ONBCHLEB1', 'ONBCHLEA1')

        values = { '//swml:swTradeHeader/swml:swAutoSendForClearing': 'true' if isAutoSend else 'false',
                   '//swml:swTradeHeader/swml:swClientClearing': 'false' }

        # Create direct deal
        self.sender.pd = PrivateData(swClearingHouseId=initialCHs[0])
        deal = CompleteDirectDeal(self.sender, self.receiver, '{{'+self.samples[0]+'}}', override=values)
        self.assertSendForClearing(deal, ('true', 'true') if isAutoSend else ('false', 'false'))
        self.assertUnilateralCHs(deal, initialCHs)
        if not isAutoSend:
            self.assertEqual(self.sender.DealCheckEligibility(deal['sender'], swig_pyapi.SWE_Clearing),
                    '<?xml version="1.0" encoding="iso-8859-1"?><ClearingResult/>')

        # Can't update CH to to an invalid legal entity
        upd_ch = SinkUpdate(swPrivateData(swClearingHouseId='NOTVALID'))
        self.assertAPIError(self.sender.DealUpdate, (deal['sender'], upd_ch), swig_pyapi.SWERR_InvalidLegalEntity)

        # Sender updates their CH to ONBCHLEB1.
        upd_ch = SinkUpdate(swPrivateData(swClearingHouseId='ONBCHLEB1'))
        deal['sender'] = self.sender.DealUpdate(deal['sender'], upd_ch)
        self.assertUnilateralCHs(deal, ('ONBCHLEB1', 'ONBCHLEA1'))
        # For the auto send case, updating the CH sets send for clearing false. Not sure if thats right.
        self.assertSendForClearing(deal, ('false', 'false') if not isAutoSend else ('false','true'))

        # Since CH's no longer match, the deal can't clear.
        # FIXME: This returns success (None) when the unilateral CH's don't match. Surely it should return ineligible?
        # self.sender.DealCheckEligibility(deal['sender'], swig_pyapi.SWE_Clearing)

        # Sender updates the deal to send for clearing.
        if not isAutoSend:
            deal['sender'] = self.sender.DealUpdate(deal['sender'], SinkUpdate(swPrivateData(swSendForClearing=True)))
            # FIXME: This still returns no error although the CH's still disagree.
            #self.sender.DealCheckEligibility(deal['sender'], swig_pyapi.SWE_Clearing)
            self.assertSendForClearing(deal, ('true', 'false'))

        if not isAutoSend:
            # Receiver updates the deal to send for clearing. This fails as CH's don't match
            self.assertAPIError(self.receiver.DealUpdate, (deal['receiver'], SinkUpdate(swPrivateData(swSendForClearing=True))),
                                swig_pyapi.SWERR_DealNotEligibleToClear)
        else:
            # In the auto send case this update suceeds but doesn't change anything since sfc is ignore for auto send
            deal['receiver'] = self.receiver.DealUpdate(deal['receiver'], SinkUpdate(swPrivateData(swSendForClearing=True)))
            self.assertSendForClearing(deal, ('false', 'true'))

        # Receiver updates the CH to match and the deal is now eligible for clearing.
        upd_ch = SinkUpdate(swPrivateData(swClearingHouseId='ONBCHLEB1'))
        deal['receiver'] = self.receiver.DealUpdate(deal['receiver'], upd_ch)
        self.assertUnilateralCHs(deal, ('ONBCHLEB1', 'ONBCHLEB1'))
        self.assertEqual(self.receiver.DealCheckEligibility(deal['receiver'], swig_pyapi.SWE_Clearing),
                    '<?xml version="1.0" encoding="iso-8859-1"?><ClearingResult/>')

        # Sender updates their CH back to to ONBCHLEA1 and the deal is once again not eligible to clear.
        upd_ch = SinkUpdate(swPrivateData(swClearingHouseId='ONBCHLEA1'))
        deal['sender'] = self.sender.DealUpdate(deal['sender'], upd_ch)
        self.assertUnilateralCHs(deal, ('ONBCHLEA1', 'ONBCHLEB1'))
        # FIXME: This still returns no error although the CH's still disagree.
        #self.sender.DealCheckEligibility(deal['sender'], swig_pyapi.SWE_Clearing)

        # Receiver updates the CH to match again and the deal is again eligible for clearing.
        upd_ch = SinkUpdate(swPrivateData(swClearingHouseId='ONBCHLEA1'))
        deal['receiver'] = self.receiver.DealUpdate(deal['receiver'], upd_ch)
        self.assertUnilateralCHs(deal, ('ONBCHLEA1', 'ONBCHLEA1'))
        self.assertEqual(self.receiver.DealCheckEligibility(deal['receiver'], swig_pyapi.SWE_Clearing),
                    '<?xml version="1.0" encoding="iso-8859-1"?><ClearingResult/>')

        # Receiver updates the deal to send for clearing and the deal clears.
        if not isAutoSend:
            sfc = SinkUpdate(swPrivateData(swSendForClearing=True))
        else:
            deal['clearer'] = self.clearer.waitFor({'dealId':deal['dealId'], 'newStateStr': 'SentForClearing'})['dvh']
            sfc = SinkUpdate()
        csXml = SCML(Accept(LchMatchedTradeReference=GenCHRef(deal['dealId'], deal['majorVer'])),
                     MatchingServiceTradeReference=GenMWRef(deal['dealId'], deal['majorVer']))
        deal = CompleteBilateralClearingDeal(self.sender, self.receiver, self.clearer, deal, ['', str(sfc)], csXml)

        # Now that the deal is cleared, the CH is not editable.
        upd_ch = SinkUpdate(swPrivateData(swClearingHouseId='ONBCHLEB1'))
        self.assertAPIError(self.sender.DealUpdate, (deal['sender'], upd_ch), swig_pyapi.SWERR_ActionUnavailable)
        self.assertAPIError(self.receiver.DealUpdate, (deal['receiver'], upd_ch), swig_pyapi.SWERR_ActionUnavailable)

        # CH declears the deal, counterparties are not notified.
        self.clearer.DealAllowDeClearingEx('<deals><dvh>%s</dvh></deals>' % deal['clearer'])
        deal['sender'] = self.assertNoInterveningNotifications(self.sender, deal['sender'])['dvh']
        deal['receiver'] = self.assertNoInterveningNotifications(self.receiver, deal['receiver'])['dvh']
        # Declear does not change the contract state, so unilateral CH cannot be changed.
        # This seems a little odd, since the parties can't then send it to clear somewhere else.
        self.assertAPIError(self.sender.DealUpdate, (deal['sender'], upd_ch), swig_pyapi.SWERR_ActionUnavailable)
        self.assertAPIError(self.receiver.DealUpdate, (deal['receiver'], upd_ch), swig_pyapi.SWERR_ActionUnavailable)

    def testDirectDealManualClearing(self):
        """ Direct deal, manual send for clearing """
        self.doTestDirectDealClearing(isAutoSend=False)

    def testDirectDealAutoClearing(self):
        """ Direct deal, auto send for clearing """
        self.doTestDirectDealClearing(isAutoSend=True)

    def createClearedDeal(self, deal_path, is_client_clear, is_auto_clear = False, ch_id = 'ONBCHLEA1'):
        """Create a cleared deal"""

        swdml = ReaddressDirectDeal(self.readSrcFile(deal_path), self.sender, self.receiver)
        swdml = AddClearingInfo(swdml, is_client_clear, is_auto_clear, ch_id if is_client_clear else None)
        # Specify clearing house as private data on inter-dealers deal
        self.sender.pd = PrivateData() if is_client_clear else PrivateData(swClearingHouseId=ch_id)
        deal = CompleteDirectDeal(self.sender, self.receiver, swdml)
        mv1_dvh = deal['sender'] # Save senders latest DVH from major 1

        if not is_auto_clear and not is_client_clear:
            deal['sender'] = SendForClearing(self.sender, deal['sender'], clearerBic = ch_id)
            deal['receiver'] = SendForClearing(self.receiver, deal['receiver'], clearerBic = ch_id)

       # Clearer clears it
        dvh_clearer = self.clearer.waitFor({'dealId': deal['dealId'], 'contractState': 'Clearing',
                                       'newStateStr': 'SentForClearing'})['dvh']
        chXml = SCML(Accept(LchMatchedTradeReference=deal['dealId']), MatchingServiceTradeReference=deal['dealId'])
        dvh_c_cleared = self.clearer.DealUpdate(dvh_clearer, chXml)

        for who in ('sender', 'receiver'):
            deal[who] = self.users[who].waitFor({'dealId': deal['dealId'], 'contractState': 'Clearing',
                                                    'newStateStr': 'RegisteredForClearing'})['dvh']
        return deal['dealId'],deal['sender'], deal['receiver'], dvh_c_cleared, mv1_dvh

    def dereclearDeal(self, session, dvh):
        id, major, private, side = session.DealGetIDVersionsAndSide(dvh)
        session.DealUpdate(dvh, SCML(AcceptDereclear(LchMatchedTradeReference=GenCHRef(id, major)),
                                     MatchingServiceTradeReference=GenMWRef(id, major)))

    def novationDereclearImpl(self, deal_path, is_client_clear, is_partial, is_ch_mismatch_case = False):
        """Unilateral CH test implementation for Novation usecase
        that results in dereclear, or declear if clearing house doesn't match previous clearer"""

        outgoing = self.sender # dvh1, ch_id1
        remaining = self.receiver # dvh2, ch_id2
        incoming = self.incoming # dvh3, ch_id3
        # Create a cleared deal.
        deal_id, dvh1, dvh2, dvh_c_cleared, _ = self.createClearedDeal(deal_path, is_client_clear, is_auto_clear=True)

        # Take a note of its clearer for checking later
        ch_id1 = GetValue(outgoing.DealGetSWML(swig_pyapi.SWML_RECOMMENDED, dvh1), '//swml:swClearingHouse/fpml:partyId')
        self.assertEqual(not is_ch_mismatch_case or ch_id1 != 'ONBCHLEB1', True)

        # The trade that gets recleared is the New-Novated on full novation,
        # and the Novated-Partial on partial novation.
        # Only the unilateral clearing house can be changed on the Novated-Partial.
        outgoing_uni_ch_id = 'ONBCHLEB1' if is_ch_mismatch_case and is_partial and not is_client_clear else None
        new_nov_ch_id = 'ONBCHLEB1' if is_ch_mismatch_case and not is_partial else ch_id1

        # Outgoing submits the novation
        novation = NovationState(outgoing, dvh1, incoming, remaining, deal_id, is_partial, outgoing_uni_ch_id)

        # Recipients pick up and affirm.
        # Pass the old clearing house, ch_id1, to preserve whatever clearing house is carried over to the novation.
        novation_id, new_deal_id = novation.novateDeal(is_client_clear, new_nov_ch_id)
        # All wait for notifications
        for i in range(3):
            dvh1 = outgoing.waitFor({'dealId': novation_id, 'contractState': 'New',
                                     'newState': swig_pyapi.SWDS_IncomingRemainingAgreementPending})['dvh']

        dvh2 = remaining.waitFor({'dealId': new_deal_id, 'contractState': 'New-Novated',
                                  'newStateStr': 'Affirm'})['dvh']

        for i in range(3):
            dvh3 = incoming.waitFor({'dealId': novation_id, 'contractState': 'New',
                                     'newStateStr': 'Pending'})['dvh']

        if not is_ch_mismatch_case:
            # Check the value of the CH is copied to the new deal
            for who,dvh in ((remaining, dvh2), (incoming, dvh3)):
                ch = GetValue(who.DealGetSWML(swig_pyapi.SWML_RECOMMENDED, dvh), '//swml:swClearingHouse/fpml:partyId')
                self.assertEqual(ch, ch_id1)

        # Clearer gets 4 notifications of DeReclear request
        for i in range(2): # get 2 notifications for old deal
            self.clearer.waitFor({'dealId': deal_id,
                                  'contractState': 'Novated-Partial' if is_partial else 'Novated',
                                  'newStateStr': 'SentForClearingUpdate'})

        if not is_partial and not is_ch_mismatch_case:
            for i in range(2): # get 2 notifications for new deal (so 4 notifications in total on full nov + reclear)
                self.clearer.waitFor({'dealId': new_deal_id,
                                      'contractState': 'New-Novated',
                                      'newStateStr': 'SentForClearingUpdate'})

        # Clearer dereclears the deal
        if not is_ch_mismatch_case:
            self.dereclearDeal(self.clearer, dvh_c_cleared)
        else:
            # We'll try 2 different workflows as follows:
            # Full Novation: clear the New-Novated into another clearing house (so declear first)
            # Partial Novation: Reclear the Novated-Partial after correction of the clearing house

            # The old trade is currently in ONBCHLEA1
            # Full novation: New-Novated is currently set to ONBCHLEB1 on both sides
            # Partial novation: Novated-Partial is currently set to ONBCHLEB1 on outgoing side and ONBCHLEA1 on remaining side
            self.assertAPIError(self.dereclearDeal, (self.clearer, dvh_c_cleared),
                                swig_pyapi.SWERR_DealNotEligibleToClear)

            if is_partial:
                # after this uniamend, both outgoing and remaining will be set to the previous clearer
                # Outgoing only gets a 'Sent' notification, but the DVH is already out of date,
                # hence we pass retryWithLatest=True below.
                dvh = outgoing.waitFor({'dealId':deal_id, 'newStateStr': 'Sent'})['dvh']
                outgoing.DealUpdate(dvh, SinkUpdate(swPrivateData(swClearingHouseId='ONBCHLEA1')), retryWithLatest=True)
                self.dereclearDeal(self.clearer, dvh_c_cleared)
            else:
                self.clearer.DealAllowDeClearingEx('<deals><dvh>%s</dvh></deals>' % dvh_c_cleared)

        # All release
        for session in (outgoing, remaining, incoming):
            WaitForDoneThenRelease(session, novation_id)

        if is_ch_mismatch_case and not is_partial:
            # new clearer clears the deal
            for i in range(2):
                dvh_c = self.clearer3.waitFor({'dealId': new_deal_id,
                                               'contractState': 'Clearing',
                                               'newStateStr': 'SentForClearing'})['dvh']
            self.clearer3.DealUpdate(dvh_c, SCML(Accept(LchMatchedTradeReference=new_deal_id),
                                                 MatchingServiceTradeReference=new_deal_id))


    def testFullNovationDereclear_InterDealers(self):
        """Inter Dealers. Unilateral CH test for Full Novation usecase with dereclear."""

        # post trade events are disabled for credit trades
        for path in self.samples[:-2]:
            self.novationDereclearImpl(path, is_client_clear=False, is_partial=False)

    def testFullNovationDereclear_ClientClearing(self):
        """Client Clearing. Bilateral CH test for Full Novation usecase with dereclear."""

        # note: although this file is about the unilateral clearing house, changes have been
        # introduced along that affect the handling and display of the bilateral clearing house.
        # Thus some tests added for Client-Clearing.

        # post trade events are disabled for credit trades
        for path in self.samples[:-2]:
            self.novationDereclearImpl(path, is_client_clear=True, is_partial=False)

    def testFullNovationDereclearFails_InterDealers(self):
        """Inter Dealers. Unilateral CH test for Full Novation usecase with failed dereclear
        (unilateral clearing house mismatch) followed by a declear + clear in the other clearing house"""

        self.novationDereclearImpl(self.samples[0], is_client_clear=False, is_partial=False, is_ch_mismatch_case=True)

    def testFullNovationDereclearFails_ClientClearing(self):
        """Client Clearing. Bilateral CH test for Full Novation usecase with failed dereclear
        (bilateral clearing house mismatch) followed by a declear + clear in the other clearing house"""

        self.novationDereclearImpl(self.samples[0], is_client_clear=True, is_partial=False, is_ch_mismatch_case=True)

    def testPartialNovationDereclear_InterDealers(self):
        """Inter Dealers. Unilateral CH test for Partial Novation usecase with dereclear."""

        # post trade events are disabled for credit trades
        for path in self.samples[:-2]:
            self.novationDereclearImpl(path, is_client_clear=False, is_partial=True)

    def testPartialNovationDereclear_ClientClearing(self):
        """Client Clearing. Bilateral CH test for Partial Novation usecase with dereclear."""

        # post trade events are disabled for credit trades
        for path in self.samples[:-2]:
            self.novationDereclearImpl(path, is_client_clear=True, is_partial=True)

    # note: it's not possible to change the bilateral clearing house on the Novated-Partial,
    # so there is no equivalent Client-Clearing scenario
    def testPartialNovationDereclearFails_InterDealers(self):
        """Inter Dealers. Unilateral CH test for Partial Novation usecase with failed dereclear
        (unilateral clearing house mismatch). Reclear after clearing house correction."""

        self.novationDereclearImpl(self.samples[0], is_client_clear=False, is_partial=True, is_ch_mismatch_case=True)

    def biamendDereclearImpl(self, deal_path, is_client_clear, is_ch_mismatch_case = False):
        """Bilateral amend a deal in clearing and dereclear/declear as applicable"""

        # Create a cleared deal.
        deal_id, dvh1, dvh2, dvh_c_cleared, mv1_dvh = self.createClearedDeal(deal_path, is_client_clear=False, is_auto_clear=True)

        # Sender initiates biamend
        swdml = self.sender.DealGetSWDML(swig_pyapi.SWML_RECOMMENDED, mv1_dvh)
        dvh1 = self.sender.SubmitAmendment(mv1_dvh, swdml, PrivateData(), self.receiver, '')

        # Receiver affirms (with or without a different clearing house)
        dvh2 = PickupAndAffirm(self.receiver, deal_id, 'Amended', is_client_clear, 'ONBCHLEB1' if is_ch_mismatch_case else 'ONBCHLEA1')

        if is_ch_mismatch_case and is_client_clear:
            # Sender affirms receiver's bilateral change
            dvh1 = self.sender.waitFor({'dealId':deal_id,
                                        'contractState':'Amended',
                                        'newState':swig_pyapi.SWDS_AwaitingMyAction})['dvh']
            self.sender.DealAffirm(dvh1, '', PrivateData(), '')
        else:
            # Sender gets two notifications
            for i in range(2):
                dvh1 = self.sender.waitFor({'dealId':deal_id,
                                            'contractState':'Amended',
                                            'newStateStr':'Pending'})['dvh']

        # Clearer gets a notification and declear it
        dvh_c = self.clearer.waitFor({'dealId':deal_id,
                                      'contractState':'Amended',
                                      'newStateStr':'SentForClearingUpdate'})['dvh']

        # Clearer dereclears the deal
        if not is_ch_mismatch_case:
            self.dereclearDeal(self.clearer, dvh_c_cleared)
        else:
            self.assertAPIError(self.dereclearDeal, (self.clearer, dvh_c_cleared),
                                swig_pyapi.SWERR_DealNotEligibleToClear)

            self.clearer.DealAllowDeClearingEx('<deals><dvh>%s</dvh></deals>' % dvh_c_cleared)

        for session in (self.sender, self.receiver):
            WaitForDoneThenRelease(session, deal_id)

        if is_ch_mismatch_case:
            if not is_client_clear:
                dvh = self.sender.waitFor({'dealId':deal_id, 'contractState': 'Amended', 'newStateStr': 'Released'})['dvh']
                # after this uniamend, both sender and receiver will be set to ONBCHLEB1
                dvh = self.sender.DealUpdate(dvh, SinkUpdate(swPrivateData(swClearingHouseId='ONBCHLEB1')))
                # receiver checks clearing eligibility, this updates the clearing flags
                # and results in deal being sent to clearing
                dvh = self.receiver.waitFor({'dealId':deal_id, 'contractState': 'Amended', 'newStateStr': 'Released'})['dvh']
                self.assertEqual(self.receiver.DealCheckEligibility(dvh, swig_pyapi.SWE_Clearing),
                            '<?xml version="1.0" encoding="iso-8859-1"?><ClearingResult/>')

            # new clearer clears the deal
            for i in range(2):
                dvh_c = self.clearer3.waitFor({'dealId': deal_id, 'contractState': 'Clearing',
                                               'newStateStr': 'SentForClearing'})['dvh']
            self.clearer3.DealUpdate(dvh_c, SCML(Accept(LchMatchedTradeReference=deal_id),
                                                 MatchingServiceTradeReference=deal_id))

    def testBiamendDereclear_InterDealers(self):
        """Inter Dealers. Unilateral CH test for Biamend usecase with dereclear."""

        # post trade events are disabled for credit trades
        for path in self.samples[:-2]:
            self.biamendDereclearImpl(path, is_client_clear=False)

    def testBiamendDereclearFails_InterDealers(self):
        """Inter Dealers. Unilateral CH test for Biamend usecase with failed dereclear
        (unilateral clearing house mismatch) followed by a declear + clear in the other clearing house"""

        self.biamendDereclearImpl(self.samples[0], is_client_clear=False, is_ch_mismatch_case=True)

    # success case is covered by AmendClearedTrade.py already
    def testBiamendDereclearFails_ClientClearing(self):
        """Client Clearing. Bilateral CH test for Biamend usecase with failed dereclear
        (bilateral clearing house mismatch) followed by a declear + clear in the other clearing house"""

        self.biamendDereclearImpl(self.samples[0], is_client_clear=True, is_ch_mismatch_case=True)

    def testCancellation(self):
        """Test cancellation on a cleared deal"""

        # Create a cleared deal.
        deal_id, dvh1, dvh2, dvh_c_cleared, _ = self.createClearedDeal(self.samples[0], is_client_clear=False, is_auto_clear=True)

        # Sender cancels the deal.
        self.sender.SubmitCancellation(dvh1, '', PrivateData(),
                                       self.receiver, '')

        # Receiver affirms
        dvh2 = PickupAndAffirm(self.receiver, deal_id, 'Cancelled', sender=self.sender)

        # Sender gets notifications
        dvh1 = self.sender.waitFor({'dealId': deal_id, 'contractState': 'Cancelled',
                                    'newStateStr': 'Pending'})['dvh']

        # Check CH for sender and receiver are uneditable
        upd_ch = SinkUpdate(swPrivateData(swClearingHouseId=''))
        for who, dvh in ((self.sender, dvh1), (self.receiver, dvh2)):
            self.assertAPIError(who.DealUpdate, (dvh, upd_ch), swig_pyapi.SWERR_ActionUnavailable)

        # Clearer gets a notification and declears the deal.
        dvh_c = self.clearer.waitFor({'dealId': deal_id, 'contractState': 'Cancelled',
                                     'newStateStr': 'SentForClearingUpdate'})['dvh']
        self.clearer.DealAllowDeClearingEx('<deals><dvh>%s</dvh></deals>' % dvh_c_cleared)

    def testCIEWithCC(self):
        """ test that trying to submit clear if eligible and clientclearing together fails """
        # prerequisity: 'ONBbankAdapi15' and 'ONBbankBdapi13' don't have permission to trade on ONBCHLEF1
        swdml = ReaddressDirectDeal(self.readSrcFile(self.samples[4]), self.sender, self.receiver)
        swdml = AddClearingInfo(swdml, True, True, 'ONBCHLEF1')
        pd = PrivateData(swClearIfEligible=True)
        self.assertAPIError(self.sender.SubmitNewDirectDeal, (swdml, pd, self.receiver, ''), swig_pyapi.SWERR_InvalidDeal,
            lambda ex: 'The submitted deal requires overriding Clear If Eligible but this is not enabled for this combination of deal details' in ex.specifics)

    def testUserWithoutPermCanTradeOnCHForCCWorkflow(self):
        """ test that users without permission to 'trade on CH' can submit a deal in client clearing workflow """
        # prerequisity: 'ONBbankAdapi15' and 'ONBbankBdapi13' don't have permission to trade on ONBCHLEF1
        swdml = ReaddressDirectDeal(self.readSrcFile(self.samples[4]), self.sender, self.receiver)
        swdml = AddClearingInfo(swdml, True, True, 'ONBCHLEF1')
        self.sender.SubmitNewDirectDeal(swdml, PrivateData(), self.receiver, '')

    def testQueryDeals(self):
        """Test that QueryDeals returns the unilateral or bilateral clearing house as appropriate"""

        # create an inter-dealers deal (unilateral clearing house) then a Client-Clearing deal (bilateral clearing house)
        for i in xrange(0, len(self.samples)):
            # admin changes required
            if i != 0 and i < 4: continue
            swdml = ReaddressDirectDeal(self.readSrcFile(self.samples[i]), self.sender, self.receiver)
            for isCC in [ True, False ]:
                swdml = SetValue(swdml, '//swml:swTradeHeader/swml:swClientClearing', 'true' if isCC else 'false')
                expectedCHLE = 'ONBchlegalentityA1'
                if self.samples[i] in self.samples[4:]:
                    swdml = SetValue(swdml, '//swml:swTradeHeader/swml:swAutoSendForClearing', 'true' if isCC else 'false')
                    expectedCHLE = 'ONBchlegalentityC1'
                dvh = self.sender.SubmitNewDirectDeal(swdml, PrivateData(), self.receiver, '')
                dealId = self.sender.DealGetIDVersionsAndSide(dvh)[0]

                # sender queries with extended info to get the swTemplatedField output
                qXml = SinkQuery(sqPrivateData(swPrivateDealSinkConfirmation=0), ExtendedInfo=1, tradeId=dealId)
                xml = Parse(self.sender.QueryDeals(qXml))
                self.assertEqual(int(GetValue(xml, '/SinkQueryRes/QueryRow/tradeId')), dealId)
                self.assertEqual(GetValue(xml, '/SinkQueryRes/QueryRow/swTemplatedField[@id="Client Clearing"]'), 'true' if isCC else 'false')
                self.assertEqual(GetValue(xml, '/SinkQueryRes/QueryRow/swTemplatedField[@id="Clearing House"]'), expectedCHLE)
                # CP Clearing House empty if deal is Client-Clearing or counterparty has not picked up
                self.assertEqual(GetValue(xml, '/SinkQueryRes/QueryRow/swTemplatedField[@id="CP Clearing House"]'), '')

                # receiver picks up with a different clearing house (inter-deals deal only)
                dvh = self.receiver.waitFor({'dealId':dealId, 'newState': swig_pyapi.SWDS_PendingDirectDealWithMe})['dvh']
                self.receiver.DealPickup(dvh, PrivateData() if isCC else PrivateData(swClearingHouseId='ONBCHLEB1'))

                # sender should see the new counterparty's clearing house (inter-dealers deal only)
                xml = Parse(self.sender.QueryDeals(qXml))
                self.assertEqual(GetValue(xml, '/SinkQueryRes/QueryRow/swTemplatedField[@id="CP Clearing House"]'), '' if isCC else 'ONBchlegalentityB1')

                # check what receiver sees
                xml = Parse(self.receiver.QueryDeals(qXml))
                self.assertEqual(int(GetValue(xml, '/SinkQueryRes/QueryRow/tradeId')), dealId)
                self.assertEqual(GetValue(xml, '/SinkQueryRes/QueryRow/swTemplatedField[@id="Client Clearing"]'), 'true' if isCC else 'false')
                self.assertEqual(GetValue(xml, '/SinkQueryRes/QueryRow/swTemplatedField[@id="Clearing House"]'), expectedCHLE if isCC else 'ONBchlegalentityB1')
                self.assertEqual(GetValue(xml, '/SinkQueryRes/QueryRow/swTemplatedField[@id="CP Clearing House"]'), '' if isCC else expectedCHLE)

if __name__ == '__main__':
    PyAPITestProgram()
