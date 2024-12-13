"""API test script for rates DTCC GTR reporting eligibility.

We have 3 attributes affecting eligibility - participant enabled,
LE masked and LE excluded. In this test:

ONBBKA, ONBBKB, ONBBKC are participant enabled.
Within each participant:
    <LE>_REP  is enabled for reporting and not masked
    <LE>_MASK is enabled for reporting but masked
    <LE>1     is excluded from reporting

Deals should be reported where:
1. At least one of the parties is enabled and not masked, AND
2. None of the participants is excluded.

Note that since the DB returns participant disabled when LE excluded
is set, we don't need to test a prticipant that is not participant
enabled to get full coverage of the logic.
"""

# FIXME: Cases for:
# LE:
#  Single sided LE
# Workflows:
#  De-reclear
#  Trilateral PB - should just work i think.
#  Client clearing

from reporting_base import *
from pyapi.swxml import GetValue

# The Rates ODRF regime/venue
GTR = Venue('ODRF', 'Rates', 'DTCC GTR', 'ODRF')

rates_deals = (
    '{{sample_trades/valid/swdml/4.2/SingleCurrencyInterestRateSwap/o_STUB_FLOAT_ONLY.xml.swdml.xml}}',
    '{{sample_trades/valid/swdml/4.2/Swaption/o_SWAPTION_USD_BUY_PAYERS.xml.swdml.xml}}',
    '{{sample_trades/valid/swdml/4.2/CapFloor/o_CAP_JPY_BUY.xml.swdml.xml}}',
    '{{sample_trades/valid/swdml/4.2/OIS/o_OIS_JPY_VANILLA_PAY.xml.swdml.xml}}',
    '{{sample_trades/valid/swdml/4.2/ZC_Inflation_Swap/5_ZCIS024.xml.swdml.xml}}',
    '{{sample_trades/valid/swdml/4.2/FRA/o_FRA_AUD_VANILLA_PAY.xml.swdml.xml}}',
    '{{sample_trades/valid/swdml/4.2/Single_Currency_Basis_Swap/BasisSwapall.xml.swdml.xml}}',
    '{{sample_trades/valid/swdml/4.2/Cross_Currency_Basis_Swap/o_XCCY_BASIS_JPY_VS_USD_MTM_STUBS_SWDML.xml.swdml.xml}}',
    '{{sample_trades/valid/swdml/4.2/Cross_Currency_IRS/XCCY_IRS_EUR_VS_USD_VANILLA.xml.swdml.xml}}',
)

cases = make_test_cases(
    fields=[  'Out',    'Rem',   'Inc',   'NewRem', 'OldReported', 'NewReported', '4wayReported'],
    cases=[ ( 'A_REP',  'B_REP', 'C_REP', 'B1',      True,          True,          False ),
            ( 'A_REP',  'B_REP', 'C_REP', 'B_MASK',  True,          True,          True  ),
            ( 'A_REP',  'B_REP', 'C1',    'B1',      True,          False,         False ),
            ( 'A_REP',  'B_REP', 'C1',    'B_MASK',  True,          False,         False ),
            ( 'A_REP',  'B1',    'C_REP', 'B_REP',   False,         False,         True  ),
            ( 'A_REP',  'B1',    'C_REP', 'B_MASK',  False,         False,         True  ),
            ( 'A_REP',  'B1',    'C1',    'B_REP',   False,         False,         False ),
            ( 'A_REP',  'B1',    'C1',    'B_MASK',  False,         False,         False ),
            ( 'A1',     'B_REP', 'C_REP', 'B1',      False,         True,          False ),
            ( 'A1',     'B_REP', 'C_REP', 'B_MASK',  False,         True,          True  ),
            ( 'A1',     'B_REP', 'C1',    'B1',      False,         False,         False ),
            ( 'A1',     'B_REP', 'C1',    'B_MASK',  False,         False,         False ),
            ( 'A1',     'B1',    'C_REP', 'B_REP',   False,         False,         True  ),
            ( 'A1',     'B1',    'C_REP', 'B_MASK',  False,         False,         True  ),
            ( 'A1',     'B1',    'C1',    'B_REP',   False,         False,         False ),
            ( 'A1',     'B1',    'C1',    'B_MASK',  False,         False,         False ), ])

nov_deals = [ '{{sample_trades/valid/swdml/4.2/SingleCurrencyInterestRateSwap/o_IRS_EUR_2000_ISDA.xml.swdml.xml}}' ]

if not ASSUME_PRODUCT_AGNOSTIC:
    # MWDEV-29270 Ensure SCBS/CCBS report correctly following EntityType name change
    nov_deals.append('{{sample_trades/valid/swdml/4.2/Cross_Currency_Basis_Swap/try_zar_add_payment.xml.swdml.xml}}')
    nov_deals.append('{{sample_trades/valid/swdml/4.2/Single_Currency_Basis_Swap/scbs_spread_exclusive.xml.swdml.xml}}')

class RatesReportingBase(ReportingBase):

    def _makeClearingRRU(self, sender, receiver, venues, addUTI=True):
        """ Return a RegulatoryReportingUpdate for SCML with alpha/beta USIs present """
        def _mkUpdate(self, who, venues):
            addUSI = DF in venues and (getattr(who, 'reporting', False) or getattr(who, 'voluntary', False))
            usins = '109ABCDEFG' if addUSI else ''
            usi = self._generateUSI() if addUSI else ''
            if addUTI:
                utins = '109AAAAAAA'
                uti = self._generateUSI()
            else:
                # Server copies over the Cleared Trade USI if no Cleared UTI was provided and trade is within
                # DF and at least one UTI-requiring jurisdiction.
                # If there is no Cleared Trade USI, server generates a cleared UTI if trade is within at least
                # one UTI_requiring jurisdiction.
                utins = ''
                uti = ''
            return ClearingServicePartyUpdate(ClearedTradeUSI=ClearedTradeUSI(Issuer=usins, TradeID=usi),
                                              ClearedTradeUTI=ClearedTradeUSI(Issuer=utins, TradeID=uti),
                                              LegalEntityID=who.bic,
                                              ClearedTradeTimestamp=datetime.utcnow().strftime('%Y-%m-%dT%H:%M:%SZ'))
        return RegulatoryReportingUpdate(ClearingServicePartyUpdate=[_mkUpdate(self, who, venues) for who in (sender, receiver)])

    def GetDirectDealReportingSequence(self, venue):
        return ['S']

    def GetReportMapping(self):
        # Note the 2 trailing spaces are since Transaction Type and
        # Transaction Mode are empty for Rates/Credit ODRF.
        return { 'S' : 'Snapshot  ', 'E' : 'Exit  ', 'T' : 'Termination  ', 't' : 'Trade' }

    def assertClearDeclear(self, sender, receiver, clearer, deal, isReported, reportSCH, reportRCH, venues, checkSWML=False, historical=False, addUTI=False):
        """ Clear and Declear a deal between sender and receiver to CH clearer. isReported
            is True if the deal was reported, False if not, or a tuple of 2 lists of expected
            report types (sender, receiver) in the event that the deal has >1 previous major."""

        dealId = deal['dealId']

        # Each dealer side sends for clearing
        sinkXml = SinkUpdate(swPrivateData(swSendForClearing=True, swClearingHouseId=clearer.bic))
        chXml = SCML(Accept(self._makeClearingRRU(sender, receiver, venues, addUTI=addUTI), LchMatchedTradeReference=dealId),
                     MatchingServiceTradeReference=dealId)
        deal = CompleteBilateralClearingDeal(sender, receiver, clearer, deal, sinkXml, chXml)
        if historical:
            return

        # Each dealer should see a snapshot plus exit reported if visible to them
        sender_prev, receiver_prev = [], []
        sender_visible = isReported
        receiver_visible = isReported
        if type(isReported) is bool:
            # Snapshot + Exit original trade
            sender_prev = self.getReportSequence(('','SE')[isReported])
            receiver_prev = sender_prev
        else:
            # More than 1 prev. major - caller provides old expected results
            sender_prev = isReported[1]
            receiver_prev = isReported[2]
            isReported = isReported[0]

            # An Exit of the original trade should be visible if the original trade was
            sender_visible = len(sender_prev) > 0
            if sender_visible:
                sender_prev.extend(self.getReportSequence('E')) # Exit original trade
            receiver_visible = len(receiver_prev) > 0
            if receiver_visible:
                receiver_prev.extend(self.getReportSequence('E')) # Exit original trade

        # Each dealer should also see their back to back CH trade is visible to them
        send_expected = sender_prev + self.getReportSequence(('','S')[reportSCH and sender.isVisible()])
        recv_expected = receiver_prev + self.getReportSequence(('','S')[reportRCH and receiver.isVisible()])

        if checkSWML:
            # Ensure the dealers get the cleared deal USI and/or UTI details back
            for who, dvh, idx in ((self.sender, deal['sender'], 0), (self.receiver, deal['receiver'], 1)):
                swml = Parse(who.DealGetSWML(swig_pyapi.SWML_RECOMMENDED, dvh))

                ch_data = chXml.Accept.RegulatoryReportingUpdate.ClearingServicePartyUpdate[idx]
                if DF in venues:
                    for k,v in (("//swml:swRelatedTradeId[swml:swRelationshipType = 'ClearedTradeUSI']/swml:swTradeId", ch_data.ClearedTradeUSI.TradeID),
                                ("//swml:swRelatedTradeId[swml:swRelationshipType = 'ClearedTradeUSI']/swml:swIssuer", ch_data.ClearedTradeUSI.Issuer)):
                        if who.reporting or who.voluntary:
                            self.assertEqual(GetValue(swml, k), v)
                        else:
                            self.assertFalse(HasNode(swml, k))

                hasUTI = JFSA in venues and hasattr(who, 'reportingJFSA') and who.reportingJFSA == True
                hasUTI = hasUTI or (ESMA in venues and hasattr(who, 'reportingESMA') and who.reportingESMA == True)
                hasUTI = hasUTI or (HKMA in venues and hasattr(who, 'reportingHKMA') and who.reportingHKMA == True)
                if hasUTI:
                    if ch_data.ClearedTradeUTI.TradeID != '':
                        utiTradeId = ch_data.ClearedTradeUTI.TradeID
                        utiIssuer = ch_data.ClearedTradeUTI.Issuer
                    elif DF in venues and (getattr(who, 'reporting', False) or getattr(who, 'voluntary', False)):
                        utiTradeId = ch_data.ClearedTradeUSI.TradeID
                        utiIssuer = ch_data.ClearedTradeUSI.Issuer
                    else:
                        utiTradeId = 'MARKITWIRE' + str(deal['dealId']) + ('0000000A' if who is self.sender else '0000000B')
                        utiIssuer = '0000452A'
                else:
                    utiTradeId = utiIssuer = None
                for k,v in (("//swml:swPrivateTradeEventReportingDetails/swml:swClearedTradePrivateReportingDetails/swml:swPartyTradeInformation/swml:swRelatedTradeId[swml:swRelationshipType = 'ClearedTradeUTI']/swml:swTradeId", utiTradeId),
                            ("//swml:swPrivateTradeEventReportingDetails/swml:swClearedTradePrivateReportingDetails/swml:swPartyTradeInformation/swml:swRelatedTradeId[swml:swRelationshipType = 'ClearedTradeUTI']/swml:swIssuer", utiIssuer)):
                    if hasUTI:
                        self.assertEqual(GetValue(swml, k), v)
                    else:
                        self.assertFalse(HasNode(swml, k))
                self.assertEqual(GetValue(swml, '//swml:swClearedTradePrivateReportingDetails/swml:swPartyTradeInformation/swml:swTimestamps/swml:swCleared'), ch_data.ClearedTradeTimestamp)

        # The clearing house should only be able to see any reported back to back deals
        ch_expected = ('','S')[reportSCH and clearer.isVisible()]
        ch_expected += ('','S')[reportRCH and clearer.isVisible()]

        # Declearing
        # CH declears the deal. Note we send the dvh twice here to also test MWDEV-28631
        clearer.DealAllowDeClearingEx('<deals><dvh>%s</dvh><dvh>%s</dvh></deals>' % (deal['clearer'], deal['clearer']))

        # After declearing, we should exit the cleared trades if reported,
        # then re-report the bilateral deal if its reportable.
        send_expected += self.getReportSequence(('','E')[reportSCH and sender.isVisible()])
        send_expected += self.getReportSequence(('','S')[isReported and sender.isVisible()])
        recv_expected += self.getReportSequence(('','E')[reportRCH and receiver.isVisible()])
        recv_expected += self.getReportSequence(('','S')[isReported and receiver.isVisible()])

        # The clearing house should be see snapshot + exits for any reported back to back deals
        ch_expected = ('','SE')[reportSCH and clearer.isVisible()]
        ch_expected += ('','SE')[reportRCH and clearer.isVisible()]

        # Once cancelled, the termination should only be sent for the original trade (MWDEV-27916)
        dvh = sender.DealGetVersionHandle(dealId, swig_pyapi.SWS_LATESTVERSION, swig_pyapi.SWS_LATESTVERSION, swig_pyapi.SWS_MYSIDE)
        dvhs = CompleteCancellation(sender, receiver, dvh, '')
        send_expected += self.getReportSequence(('','T')[sender_visible])
        recv_expected += self.getReportSequence(('','T')[receiver_visible])
        if GTR in venues:
            self.assertReportingState(sender, dealId, send_expected, GTR)
            self.assertReportingState(receiver, dealId, recv_expected, GTR)
            # Clearing house should not see the termination message
            self.assertReportingState(clearer, dealId, self.getLEReportSequence(clearer, ch_expected), GTR)

        if DF in venues:
            # In DF for the Alpha trade: We expect RT|PET|CONF for initial submission,
            # then STATE NEW EXIT for the cleared deal, then STATE NEW TRADE for the
            # declear, then RT NEW TERMINATION|STATE NEW EXIT for the cancel.
            # For Beta/Gamma: We expect CONF NEW TRADE for whichever of Beta/Gamma the dealer
            # can see, then de-clearing results in CONF NEW EXIT for the Beta/Gamma.
            ch_expected = []
            for who, facet in ((self.sender, 'Beta'), (self.receiver, 'Gamma')):
                reporting = who.reporting or who.voluntary
                self.assertDFReportingState(who, dealId, ['NTR','NTE'] if reporting else [], 'RT')
                self.assertDFReportingState(who, dealId, ['NTR'] if reporting else [], 'PET')
                self.assertDFReportingState(who, dealId, ['NTR'] if reporting else [], 'CONF')
                self.assertDFReportingState(who, dealId, ['NTR','NEX'] if reporting else [], 'CONF', facets=[facet])
                self.assertDFReportingState(who, dealId, ['NEX','NTR','NEX'] if reporting else [], 'STATE')
                if reporting:
                    ch_expected += ['NTR', 'NEX']

            # In DF, the CH reports CONF NEW TRADE for both the Beta and Gamma trades
            # when cleared, then CONF NEW EXIT when the deal is de-cleared
            self.assertDFReportingState(clearer, dealId, [], 'RT', (self.sender.bic, self.receiver.bic, clearer.bic), facets=['Beta','Gamma'])
            self.assertDFReportingState(clearer, dealId, [], 'PTC', (self.sender.bic, self.receiver.bic, clearer.bic), facets=['Beta','Gamma'])
            self.assertDFReportingState(clearer, dealId, ch_expected, 'CONF', (self.sender.bic, self.receiver.bic, clearer.bic), facets=['Beta','Gamma'])
            self.assertDFReportingState(clearer, dealId, [], 'STATE', (self.sender.bic, self.receiver.bic, clearer.bic), facets=['Beta','Gamma'])

        if JFSA in venues:
            # In JFSA for the Alpha trade: We expect PTC|CONF for initial submission,
            # then CONF NEW EXIT for the cleared deal,
            # then CONF NEW TRADE for the declear,
            # then CONF NEW EXIT for the cancel.
            # We don't report Beta and Gamma trades for JFSA.
            ch_expected = []
            for who, facet in ((self.sender, 'Beta'), (self.receiver, 'Gamma')):
                reporting = who.reportingJFSA == True
                self.assertJFSAReportingState(who, dealId, ['NTR'] if reporting and who == self.sender else [], 'STATE:PTC')
                self.assertJFSAReportingState(who, dealId, ['NTR','NEX','NTR','NEX'] if reporting else [], 'STATE:CONF')
                self.assertJFSAReportingState(who, dealId, [], 'STATE:PTC', facets=[facet])
                self.assertJFSAReportingState(who, dealId, [], 'STATE:CONF', facets=[facet])

            # No report of Beta and Gamma trades for CH either.
            self.assertJFSAReportingState(clearer, dealId, [], 'STATE:PTC', (self.sender.bic, self.receiver.bic, clearer.bic), facets=['Beta','Gamma'])
            self.assertJFSAReportingState(clearer, dealId, [], 'STATE:CONF', (self.sender.bic, self.receiver.bic, clearer.bic), facets=['Beta','Gamma'])

        if ESMA in venues:
            # In ESMA for the Alpha trade: We expect PTC|CONF for initial submission,
            # then CONF NEW TRADE (alpha trade re-reported with Clearing Status = Yes) and STATE NEW EXIT for the cleared deal,
            # then CONF NEW TRADE for the declear,
            # then CONF NEW EXIT for the cancel.
            # For Beta/Gamma: We expect CONF NEW TRADE for whichever of Beta/Gamma the dealer can see,
            # then de-clearing results in CONF NEW EXIT for the Beta/Gamma.
            ch_expected = []
            for who, facet in ((self.sender, 'Beta'), (self.receiver, 'Gamma')):
                reporting = who.reportingESMA == True
                self.assertESMAReportingState(who, dealId, ['NTR'] if reporting and who == self.sender else [], 'STATE:PTC')
                self.assertESMAReportingState(who, dealId, [], 'STATE:PTC', facets=[facet])
                self.assertESMAReportingState(who, dealId, ['NTR','NEX'] if reporting else [], 'STATE:CONF', facets=[facet])
                self.assertESMAReportingState(who, dealId, ['NTR','NTR','NEX','NTR','NEX'] if reporting else [], 'STATE:CONF')
                if reporting:
                    ch_expected += ['NTR', 'NEX']

            # CH reports CONF NEW TRADE for both the Beta and Gamma trades when cleared,
            # then CONF NEW EXIT when the deal is de-cleared
            self.assertESMAReportingState(clearer, dealId, [], 'STATE:PTC', (self.sender.bic, self.receiver.bic, clearer.bic), facets=['Beta','Gamma'])
            self.assertESMAReportingState(clearer, dealId, ch_expected, 'STATE:CONF', (self.sender.bic, self.receiver.bic, clearer.bic), facets=['Beta','Gamma'])

        #FIXME: HKMA requires an additional trigger for Reject
        if HKMA in venues:
            # In HKMA for the Alpha trade: We expect PTC|CONF for initial submission,
            # then CONF NEW TRADE (alpha trade re-reported with Clearing Status = Yes) and STATE NEW EXIT for the cleared deal,
            # NOTE: the second report is currently disabled as per MWDEV-39544.
            # then CONF NEW TRADE for the declear,
            # then CONF NEW EXIT for the cancel.
            # For Beta/Gamma: We expect CONF NEW TRADE for whichever of Beta/Gamma the dealer can see,
            # then de-clearing results in CONF NEW EXIT for the Beta/Gamma.
            ch_expected = []
            for who, facet in ((self.sender, 'Beta'), (self.receiver, 'Gamma')):
                reporting = who.reportingHKMA == True
                self.assertHKMAReportingState(who, dealId, ['NTR'] if reporting and who == self.sender else [], 'STATE:PTC')
                self.assertHKMAReportingState(who, dealId, [], 'STATE:PTC', facets=[facet])
                self.assertHKMAReportingState(who, dealId, ['NTR','NEX'] if reporting else [], 'STATE:CONF', facets=[facet])
                self.assertHKMAReportingState(who, dealId, ['NTR','NEX','NTR','NEX'] if reporting else [], 'STATE:CONF')
                if reporting:
                    ch_expected += ['NTR', 'NEX']

            # CH reports CONF NEW TRADE for both the Beta and Gamma trades when cleared,
            # then CONF NEW EXIT when the deal is de-cleared
            self.assertHKMAReportingState(clearer, dealId, [], 'STATE:PTC', (self.sender.bic, self.receiver.bic, clearer.bic), facets=['Beta','Gamma'])
            self.assertHKMAReportingState(clearer, dealId, ch_expected, 'STATE:CONF', (self.sender.bic, self.receiver.bic, clearer.bic), facets=['Beta','Gamma'])

    def doNovationWithClearing(self, path, case, isPartial, is4way):
        """Test full/partial/4way novation scenarios for all LE combinations.
           Additionally, test clearing/declearing the old and new trades post novation."""
        self.sender.bic, self.receiver.bic, self.incoming.bic, self.receiver2.bic, oldReported, newReported, is4wayReported = case
        self.clearer.bic = 'A_REP'
        self.setNovRCP(self.sender, self.receiver)

        outgoing = self.sender
        remaining = self.receiver2 if is4way else self.receiver

        # Complete the full/partial novation between the LEs
        with SetDFData(self, every='Yes if RCP', everyESMA='Yes if ESMA', everyJFSA='Yes if JFSA'):
            initialDeal = CompleteDirectDeal(outgoing, self.receiver, path, **self.fnArgs())

        self.setIncomingRCP(self.sender, self.receiver, self.incoming, remaining if is4way else None)

        with SetDFData(self, rt='Do Not Report', pet='Yes if RCP', conf='Yes if RCP', lifecycle='Yes if RCP', fee='Yes if RCP', everyESMA='Yes if ESMA', everyJFSA='Yes if JFSA'):
            self.hackNovPD(outgoing, self.incoming, self.receiver, self.receiver2)
            if is4way:
                novData = CompleteNovationDeal(outgoing, self.incoming, self.receiver, (initialDeal['sender'], path),
                                                self.receiver2, self.receiver2.bic, partial=isPartial, **self.fnArgsNov(outgoing))
            else:
                novData = CompleteNovationDeal(outgoing, self.incoming, self.receiver, (initialDeal['sender'], path), partial=isPartial, **self.fnArgsNov(outgoing))
            for who in (outgoing, remaining, self.incoming):
                who.pd = who.oldpd

            feeUSI = self.dfinfo.swNovationFeeTradeReportingDetails.swReportingRegimeInformation.swUniqueTransactionId

        # Check the Fee reports
        # In DF, we expect RT NEW NOVATIONFEE for the fee
        for who in (outgoing, self.incoming, remaining):
            for rt in ('PET', 'CONF','STATE'):
                self.assertDFReportingState(who, novData['confirmation']['dealId'],[], rt, facets=['NovFee'])
            expected = ['NNF'] if who.reportingFee or who.voluntaryFee else []
            self.assertDFReportingState(who, novData['confirmation']['dealId'], expected, 'RT', facets=['NovFee'])
            self.assertESMAReportingState(who, novData['confirmation']['dealId'], [], 'STATE', facets=['NovFee'])
            self.assertJFSAReportingState(who, novData['confirmation']['dealId'], [], 'STATE', facets=['NovFee'])

        oldDeal = novData['olddeal']
        newDeal = novData['newdeal']

        if case == cases[0]:
            # Only check this on the first case as its expensive
            oldswml = Parse(outgoing.DealGetSWML(swig_pyapi.SWML_4_2, initialDeal['sender']))
            oldUSI = getUSI(oldswml, 'DoddFrank')

            for who, uwho in (('incoming', self.incoming), ('remaining', remaining)):
                newswml = Parse(uwho.DealGetSWML(swig_pyapi.SWML_4_2, newDeal[who]))
                if who == 'incoming':
                    self.assertEqual(getUSI(newswml, 'swNovationFeeTradeReportingDetails'), feeUSI)
                elif who == 'remaining':
                    self.assertEqual(getUSI(newswml, 'swNovationExecutionUniqueTransactionId'), feeUSI)
                    if oldReported:
                        # If the old trade has a USI, ensure it is unchanged on the remaining notation or terminated trade
                        modoldswml = Parse(remaining.DealGetSWML(swig_pyapi.SWML_4_2, oldDeal['remaining']))
                        self.assertEqual(getUSI(modoldswml, 'DoddFrank'), oldUSI)
                        # And it matches the novated trade USI
                        xpath = 'swNovatedTradeReportingDetails/swml:swReportingRegimeInformation[swml:swJurisdiction="DoddFrank"]'
                        self.assertEqual(getUSI(newswml, xpath), oldUSI)

                # If the old trade has a USI, ensure it has been copied to the new trade as Prior USI
                if oldReported:
                    self.assertEqual(getUSI(newswml, 'PriorUSI'), oldUSI)

        # In DF, we expect PET|CONF NEW NOVATION-TRADE for the new deal.
        for who in (self.incoming, self.receiver):
            skip = who == self.incoming
            les = None if who != self.receiver else (self.receiver.bic, self.receiver2.bic)
            for rt in ('RT', 'STATE'):
                self.assertDFReportingState(who, newDeal['dealId'], ['NNF'] if rt == 'RT' and who == self.incoming else [], rt, (outgoing.bic, self.incoming.bic), skipNotifications=skip, facets=['NovFee'])
            for rt in ('PET', 'CONF'):
                df_expected = ['NNT'] if who.reportingNew or getattr(who, 'voluntaryNew', False) else []
                self.assertDFReportingState(who, newDeal['dealId'], df_expected, rt, les, skipNotifications=skip)
            for rt in ('STATE:PTC', 'STATE:CONF'):
                self.assertESMAReportingState(who, newDeal['dealId'], ['NTR'] if who.isVisible() and (rt != 'STATE:PTC' or who == self.incoming) else [], rt, les, skipNotifications=skip)
                self.assertJFSAReportingState(who, newDeal['dealId'], ['NTR'] if who.isVisible() and (rt != 'STATE:PTC' or who == self.incoming) else [], rt, les, skipNotifications=skip)

        # In DF, we expect normal direct reporting then STATE NEW FULLNOVATION|PARTIALNOVATION
        # for the novation. Full novations send only on Done, partials send on submit/affirm too.
        # Note that if the outgoing is submitting a partial, they will therefore report twice.
        for who in (outgoing, self.receiver):
            reporting = who.reporting or who.voluntary
            for rt in ('RT', 'PET', 'CONF'):
                expected = ['NTR'] if reporting else []
                self.assertDFReportingState(who, oldDeal['dealId'], expected, rt, facets=[''], skipNotifications=True)
                expected = ['NNF'] if rt == 'RT' and who == outgoing else []
                self.assertDFReportingState(who, oldDeal['dealId'], expected, rt, (outgoing.bic, self.incoming.bic), facets=['NovFee'], skipNotifications=True)
            if isPartial:
                df_expected = ['NPN', 'NPN'] if reporting and who == outgoing else ['NPN'] if reporting else []
            else:
                df_expected = ['NFN'] if reporting else []
            self.assertDFReportingState(who, oldDeal['dealId'], df_expected, 'STATE')
            if isPartial:
                self.assertESMAReportingState(who, oldDeal['dealId'], ['NTR', 'NTR'] if who == outgoing and who.isVisible() else [], 'STATE:PTC')
                self.assertESMAReportingState(who, oldDeal['dealId'], ['NTR', 'NTR'] if who.isVisible() else [], 'STATE:CONF')
                self.assertJFSAReportingState(who, oldDeal['dealId'], ['NTR', 'NTR'] if who == outgoing and who.isVisible() else [], 'STATE:PTC')
                self.assertJFSAReportingState(who, oldDeal['dealId'], ['NTR', 'NTR'] if who.isVisible() else [], 'STATE:CONF')
            else:
                self.assertESMAReportingState(who, oldDeal['dealId'], ['NTR'] if who == outgoing and who.isVisible() else [], 'STATE:PTC')
                self.assertESMAReportingState(who, oldDeal['dealId'], ['NTR', 'NEX'] if who.isVisible() else [], 'STATE:CONF')
                self.assertJFSAReportingState(who, oldDeal['dealId'], ['NTR'] if who == outgoing and who.isVisible() else [], 'STATE:PTC')
                self.assertJFSAReportingState(who, oldDeal['dealId'], ['NTR', 'NEX'] if who.isVisible() else [], 'STATE:CONF')

        for who in (self.sender, self.incoming, self.receiver, self.receiver2):
            del who.pd

        # Check the old trade
        # For full novation, expect Snapshot and Exit of the same MEV,
        # For partial, expect 2 Snapshots for different MEVs.
        expected = '' if not oldReported else ('ST','SS')[isPartial]
        if isPartial:
            # For a partial novation, the old trade is still live, so it can be cleared/decleared
            results = [oldReported, self.getLEReportSequence(outgoing, expected), self.getLEReportSequence(self.receiver, expected)]
            self.assertClearDeclear(outgoing, self.receiver, self.clearer, oldDeal, results,
                                    outgoing.bic.endswith('REP') or outgoing.bic.endswith('MASK'),
                                    self.receiver.bic.endswith('REP'), (GTR,))
        else:
            self.assertReportingState(outgoing, oldDeal['dealId'], self.getLEReportSequence(outgoing, expected), GTR, skipNotifications=isPartial)
            self.assertReportingState(self.receiver, oldDeal['dealId'], self.getLEReportSequence(self.receiver, expected), GTR, skipNotifications=isPartial)

        # Clear/Declear the new trade and verify its reports
        expectNew = (not is4way and newReported) or (is4way and is4wayReported)
        expected = '' if not expectNew else 'S'
        results = [expectNew, self.getLEReportSequence(remaining, expected), self.getLEReportSequence(self.incoming, expected)]
        self.assertClearDeclear(remaining, self.incoming, self.clearer, newDeal, results,
                                remaining.bic.endswith('REP') or remaining.bic.endswith('MASK'),
                                self.incoming.bic.endswith('REP'), (GTR,))

