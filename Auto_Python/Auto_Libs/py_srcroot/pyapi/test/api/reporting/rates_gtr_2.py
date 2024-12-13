"""API test script for rates DTCC GTR reporting eligibility."""

import functools
from rates_gtr import *
from pyapi.swxml import SetValue, GetValue, GetAttribute
from pyapi.mwxml.mwcancellation import cancellation

nov_deals = [ '{{sample_trades/valid/swdml/4.2/SingleCurrencyInterestRateSwap/o_IRS_EUR_2000_ISDA.xml.swdml.xml}}' ]

class NetTestType(object):
    ON_PICKUP = 1    # As part of the private data on pickup
    AFTER_PICKUP = 2 # Uniamend directly after pickup
    ON_AFFIRM = 3    # As part of the private data on affirm
    ON_RELEASE = 4

NET_ID = None
NET_USI = None
NET_TEST_TYPE = NetTestType.ON_PICKUP

# Override Pickup to allow 1 step (normal) or 2 step (pickup+uni-amend) to
# set the NET Id.
def Pickup(self, dvh, pd):
    if NET_TEST_TYPE == NetTestType.ON_PICKUP:
        if NET_ID is not None:
            setattr(pd, 'swNovationExecutionTradeId', NET_ID)
        return self._DealPickup(dvh, pd)
    swNovationExecutionTradeId = NET_ID if (NET_TEST_TYPE == NetTestType.ON_PICKUP or NET_TEST_TYPE == NetTestType.AFTER_PICKUP) and NET_ID is not None else ''
    return self.DealUpdate(self._DealPickup(dvh, pd), SinkUpdate(swPrivateData(swNovationExecutionTradeId=swNovationExecutionTradeId)))

def Affirm(self, dvh, swdml, pd, msg):
    if NET_TEST_TYPE == NetTestType.ON_AFFIRM and NET_ID is not None:
        setattr(pd, 'swNovationExecutionTradeId', NET_ID)
    return self._DealAffirm(dvh, swdml, pd, msg)

def Release(self, dvh, pd):
    if NET_TEST_TYPE == NetTestType.ON_RELEASE and NET_ID is not None:
        setattr(pd, 'swNovationExecutionTradeId', NET_ID)
    return self._DealRelease(dvh, pd)

class TestRatesGTR_2(RatesReportingBase):

    community_id = 21
    users_config = {
        'participant_attributes': {'GTRReportable': 'T'},
        'permissions': ['PreSendTransfer.Novate', 'SingleSidedDeal.Trade'],
        'reporting_les': True,
    }
    users = { 'sender'      : 'bankAdapi1',
              'receiver'    : 'bankBdapi1',
              'receiver2'   : 'bankBdapi2',
              'ssreceiver'  : 'singlesidedBssu1',
              'ssreceiver2' : 'singlesidedAssu1',
              'incoming'    : 'bankCdapi1',
              'clearer'     : 'clearinghouseAch1' }

    path = '{{sample_trades/valid/swdml/4.2/SingleCurrencyInterestRateSwap/o_STUB_FLOAT_ONLY.xml.swdml.xml}}'

    swdmlVersion = swig_pyapi.SWDML_4_2

    def makeNETTradeFn(self, swdml):
        swdml = ImportFragmentAfter(swdml, './/swml:swTradeHeader/swml:swManualConfirmationRequired',
                                    '<swNovationExecution>true</swNovationExecution>', namespace='swml')
        return SetValue(swdml, 'swManualConfirmationRequired', 'false')

    def updateRPUniUsi(self, who, dvh, **kwargs):
        if who == self.receiver:
            swml = Parse(who.DealGetSWML(swig_pyapi.SWML_4_2, dvh))
            dealId = int(GetValue(swml, '//fpml:newTransactionReference/fpml:partyTradeIdentifier[1]/fpml:tradeId'))
            newTradeDvh = who.DealGetVersionHandle(dealId, swig_pyapi.SWS_LATESTVERSION, swig_pyapi.SWS_LATESTVERSION, swig_pyapi.SWS_MYSIDE)
            newTradeDvh = who.DealUpdate(newTradeDvh, SinkUpdate(swPrivateData(swDFReporting(swUSINamespace='103ABCDEFG', swUSI=self._generateUSI()))))

            # Need to wait for the new dvh from the conf
            dealId = who.DealGetIDVersionsAndSide(dvh)[0]
            return who.waitFor({'dealId':dealId, 'newState':swig_pyapi.SWDS_NovationFeeAgreementPending})['dvh']
        return dvh

    def uniamendFeeTrade(self, who, dvh, feePD, **kwargs):
        if who.reportingFee:
            swml = Parse(who.DealGetSWML(swig_pyapi.SWML_4_2, dvh))
            dealId = int(GetValue(swml, '(//fpml:oldTransactionReference//fpml:tradeId|//fpml:newTransactionReference//fpml:tradeId)[1]'))
            oldTradeDvh = who.DealGetVersionHandle(dealId, swig_pyapi.SWS_LATESTVERSION, swig_pyapi.SWS_LATESTVERSION, swig_pyapi.SWS_MYSIDE)
            who.DealUpdate(oldTradeDvh, SinkUpdate(swPrivateData(feePD)))
        return dvh

    def changeTo4Way(self, who, dvh, swdml, changer):
        swdml = self.hackConfSWDML(who, dvh, swdml)
        if who == changer:
            imp = lambda xp, frag: ImportFragmentAfter(swdml, xp, frag, namespace='fpml')
            swdml = imp('//fpml:novation/fpml:remainingParty', '<otherRemainingParty href="partyD"/>')
            swdml = imp('//fpml:FpML/fpml:party[@id="partyC"]',
                        '<party id="partyD"><partyId>%sBKB_MASK</partyId><partyName>Foo</partyName></party>'%self.community_prefix)
        return swdml


    def testNovationWithEarlyAffirm(self):
        """ Test an early affirm where the remaining is RCP reports correctly """
        self.receiver.bic, self.incoming.bic, self.ssreceiver2.bic = 'B_REP', 'C_REP', 'A_REP'
        self.setNovRCP(self.receiver, self.ssreceiver2)

        with SetDFData(self, every='Yes if RCP', pfe=False):
            args = self.extArgs({'override': lambda swdml: SetValue(swdml, 'swManualConfirmationRequired', 'true')})
            self.receiver.pd.swPriceFormingEvent = True
            olddeal = CompleteDirectDeal(self.receiver, self.ssreceiver2, nov_deals[0], **args)

            self.setIncomingRCP(self.ssreceiver2, self.receiver, self.incoming, None)

            for user in self.users.values():
                if not user.singleSided and hasattr(user, 'pd'):
                    del user.pd.swDFReporting.swReportRT
            del self.receiver.pd.swPriceFormingEvent
            self.receiver.pd.swPriorDFReporting= swPriorDFReporting(swReportLIFECYCLE='Yes if RCP', swRegulatoryReportable=True)

            novData = CompleteNovationDeal(self.ssreceiver2, self.incoming, self.receiver, (olddeal['sender'], nov_deals[0]),**self.fnArgsNov(self.ssreceiver2))
            newDeal = novData['newdeal']

            # In DF, we expect PET|CONF NEW NOVATION-TRADE for the new deal.
            for who in (self.incoming, self.receiver):
                les = None if who != self.receiver else self.receiver.bic
                for rt in ('RT', 'STATE'):
                    self.assertDFReportingState(who, newDeal['dealId'], [], rt, les)
                for rt in ('PET', 'CONF'):
                    df_expected = ['NNT'] if who.reportingNew or getattr(who, 'voluntaryNew', False) else []
                    self.assertDFReportingState(who, newDeal['dealId'], df_expected, rt, les)
            self.assertDFReportingState(self.receiver, olddeal['dealId'], ['NFN'], 'STATE')


    @disabled('Disabled since p4c198119')
    def testNovationBusinessConductFields(self):
        outgoing, remaining, incoming = self.sender, self.receiver, self.incoming
        outgoing.bic, remaining.bic, incoming.bic = 'A_REP', 'B_REP', 'C_REP'
        self.setNovRCP(outgoing, remaining)

        with SetCapability([incoming, outgoing], swig_pyapi.SW_CAP_INCLUDE_BUSINESS_CONDUCT_DETAILS_SWML):
            with SetDFData(self, every='Yes if RCP'):
                oldDeal = CompleteDirectDeal(outgoing, remaining, nov_deals[0], **self.fnArgs())
            self.setIncomingRCP(outgoing, remaining, incoming, None)

            MMPData =["123.450000", "Price", "GBP"]
            with SetDFData(self, rt='Yes if RCP', pet='Yes if RCP', conf='Yes if RCP', fee='Yes if RCP'):
                delattr(remaining.pd, 'swPriceFormingEvent') # remaining cant set PFE/Fee reporting
                delattr(remaining.pd, 'swFeeDFReporting')
                for who in (outgoing, remaining, incoming):
                    who.oldpd = who.pd
                    who.pd = functools.partial(self.hackPrivateData, isFee=True)
                fnArgs = self.fnArgsNov(outgoing, addFee=True)
                oldFn = fnArgs['override']
                fnArgs['override'] = lambda swdml: self.addNovationMidMarketPrice(oldFn(swdml), MMPData)
                novData = CompleteNovationDeal(outgoing, incoming, remaining, (oldDeal['sender'], nov_deals[0]), **fnArgs)
                novConf, newDeal = novData['confirmation'], novData['newdeal']
                for agent, dvh in ((incoming, novConf['incoming']), (outgoing, novConf['outgoing'])):
                    aXML = Parse(agent.DealGetSWDML(swig_pyapi.SWML_RECOMMENDED, dvh))
                    MMP  = [ GetValue(aXML, "//swml:novation/swml:swBusinessConductDetails/swml:swMidMarketPrice/" + i)
                             for i in ("swml:swAmount", "swml:swUnit", "swml:swCurrency")]
                    self.assertEqual(MMP, MMPData)

    def testMWDEV33402(self):
        """ Incoming (NRCP) can change USI and affirm after RP (RCP) affirms and trade incorrectly goes straight to Release """
        self.receiver.bic, self.incoming.bic, self.ssreceiver2.bic = 'BZ_REP', 'C_REP', 'A_REP'
        self.setNovRCP(self.receiver, self.ssreceiver2)

        with SetDFData(self, every='Do Not Report', pfe=False):
            args = self.extArgs({'override': lambda swdml: SetValue(swdml, 'swManualConfirmationRequired', 'true')})
            olddeal = CompleteDirectDeal(self.receiver, self.ssreceiver2, nov_deals[0], **args)

            self.setIncomingRCP(self.ssreceiver2, self.receiver, self.incoming, None)

            fnArgs = self.fnArgsNov(self.ssreceiver2, submitOnly=True)
            novData = CompleteNovationDeal(self.ssreceiver2, self.incoming, self.receiver, (olddeal['sender'], nov_deals[0]), **fnArgs)
            confirmation = novData['confirmation']
            confirmation['incoming'] = self.incoming.waitFor({'dealId':confirmation['dealId'], 'newState':swig_pyapi.SWDS_PendingDirectDealWithMe})['dvh']
            confirmation['incoming'] = self.incoming.DealPickup(confirmation['incoming'], PrivateData())

            dealXML = self.incoming.DealGetSWDML(swig_pyapi.SWML_RECOMMENDED, confirmation['incoming'])

            newUSI = swUniqueTransactionId('101AARRRRR', self._generateUSI())
            dealXML = SetValue(dealXML, "//swml:swUniqueTransactionId/swml:swIssuer", newUSI.swIssuer)
            dealXML = SetValue(dealXML, "//swml:swUniqueTransactionId/swml:swTradeId", newUSI.swTradeId)

            confirmation['incoming'] = self.incoming.DealAffirm(confirmation['incoming'], dealXML, PrivateData(), '')
            confirmation['remaining'] = self.receiver.waitFor({'dealId':confirmation['dealId'], 'newState':swig_pyapi.SWDS_AwaitingMyAction})['dvh']
            confirmation['remaining'] = self.receiver.DealAffirm(confirmation['remaining'], '', PrivateData(), '')

            swml = Parse(self.receiver.DealGetSWML(swig_pyapi.SWML_RECOMMENDED, confirmation['remaining']))
            self.assertEqual(getUSI(swml, 'DoddFrank'), newUSI)
            pathPrefix = "//swml:swPrivateTradeEventReportingDetails/swml:swPartyReportingRegimeInformation/swml:swRelatedTradeId/swml:swRelationshipType[text()='PrivateUSI']/.."
            self.assertEqual(getUSI(swml, pathPrefix), newUSI)

            confirmation['incoming'] = self.incoming.waitFor({'dealId':confirmation['dealId'], 'newState':swig_pyapi.SWDS_AffirmedDeal})['dvh']
            self.incoming.DealRelease(confirmation['incoming'], PrivateData())
            self.receiver.DealRelease(confirmation['remaining'], PrivateData())

    def testRPNovationUSINotMandatoryOnPickup(self):
        """ Test RCP can pickup without USI """
        outgoing, remaining, incoming = self.ssreceiver2, self.receiver, self.incoming

        for (who, session, le) in [('incoming', incoming, 'CZ_REP'), ('remaining', remaining, 'BZ_REP')]:
            outgoing.bic, remaining.bic, incoming.bic = 'A_REP', 'B1', 'C1'
            session.bic = le
            self.setNovRCP(remaining, outgoing)

            with SetDFData(self, pet='Do Not Report'):
                args = self.extArgs({'override': lambda swdml: SetValue(swdml, 'swManualConfirmationRequired', 'true')})
                remaining.pd.swPriceFormingEvent = True
                oldDeal = CompleteDirectDeal(remaining, outgoing, nov_deals[0], **args)

            with SetDFData(self, pet='Yes if RCP'):
                del remaining.pd.swDFReporting.swReportRT

                if session == remaining:
                    with AssertAPIError(swig_pyapi.SWERR_InvalidDeal):
                        novData = CompleteNovationDeal(outgoing, incoming, remaining, (oldDeal['sender'], nov_deals[0]), submitOnly=True)
                else:
                    novData = CompleteNovationDeal(outgoing, incoming, remaining, (oldDeal['sender'], nov_deals[0]), submitOnly=True)
                    confirmation = novData['confirmation']
                    setattr(session.pd.swDFReporting, 'swReportPET', 'Yes if RCP')
                    confirmation[who] = session.waitFor({'dealId':confirmation['dealId'], 'newState':swig_pyapi.SWDS_PendingDirectDealWithMe})['dvh']
                    confirmation[who] = session.DealPickup(confirmation[who], session.pd)
                    with AssertAPIError(swig_pyapi.SWERR_InvalidDeal):
                        session.DealAffirm(confirmation[who], '', PrivateData(), '')
                    confirmation['remaining'] = remaining.waitFor({'dealId':confirmation['dealId'], 'newState':swig_pyapi.SWDS_AwaitingCptyAction})['dvh']
                    remaining.DealWithdraw(confirmation['remaining'])

    def testNovationUSINotMandatoryOnPickup(self):
        """ Test RCP can pickup without USI """
        outgoing, remaining, incoming = self.sender, self.receiver, self.incoming

        for (who, session, le) in [('incoming', incoming, 'CZ_REP'), ('remaining', remaining, 'BZ_REP')]:
            outgoing.bic, remaining.bic, incoming.bic = 'A_REP', 'BZ_REP', 'C_REP'
            session.bic = le
            self.setNovRCP(outgoing, remaining)

            with SetDFData(self, pet='Do Not Report'):
                del outgoing.pd.swDFReporting.swRegulatoryReportable
                oldDeal = CompleteDirectDeal(outgoing, remaining, nov_deals[0], **self.fnArgs())

            with SetDFData(self, pet='Yes if RCP'):
                del outgoing.pd.swDFReporting.swReportRT

                self.setIncomingRCP(outgoing, remaining, incoming, None)

                fnArgs = self.fnArgsNov(outgoing, submitOnly=True)
                novData = CompleteNovationDeal(outgoing, incoming, remaining, (oldDeal['sender'], nov_deals[0]), **fnArgs)
                confirmation = novData['confirmation']

                setattr(session.pd.swDFReporting, 'swReportPET', 'Yes if RCP')
                confirmation[who] = session.DealPickup(confirmation[who], session.pd)
                with AssertAPIError(swig_pyapi.SWERR_InvalidDeal):
                    session.DealAffirm(confirmation[who], '', PrivateData(), '')
                expectedState = swig_pyapi.SWDS_PendingDirectDealWithCpty if session == remaining else swig_pyapi.SWDS_AwaitingCptyAction
                confirmation['outgoing'] = outgoing.waitFor({'dealId':confirmation['dealId'], 'newState':expectedState})['dvh']
                outgoing.DealWithdraw(confirmation['outgoing'])

    @disabled('MWDEV-31715 - TODO Fix the "Bilateral changes cannot be made at this time" error that this produces')
    def testNovationUSIEarlyAffirm(self):
        """ Test RCP can early affirm without USI """
        outgoing, remaining, incoming = self.sender, self.receiver, self.incoming

        for (who, session, le) in [('remaining', remaining, 'BZ_REP')]:    #[('incoming', incoming, 'CZ_REP'), ('remaining', remaining, 'BZ_REP')]:
            outgoing.bic, remaining.bic, incoming.bic = 'A_REP', 'B_REP', 'C_REP'
            session.bic = le
            self.setNovRCP(outgoing, remaining)

            with SetDFData(self, pet='Do Not Report'):
                del outgoing.pd.swDFReporting.swRegulatoryReportable
                oldDeal = CompleteDirectDeal(outgoing, remaining, nov_deals[0])

            with SetDFData(self, pet='Yes if RCP'):
                del outgoing.pd.swDFReporting.swReportRT

                self.setIncomingRCP(outgoing, remaining, incoming, None)
                fnArgs = self.fnArgsNov(outgoing)
                fnArgs.update({'earlyAffirm':True, 'beforeAffirm':self.updateRPUniUsi})

                remaining.pd.swDFReporting.swUSI = self.newusi
                remaining.oldpd = remaining.pd
                remaining.pd = self.hackPrivateData

                del fnArgs['affirmWithSwdml']
                novData = CompleteNovationDeal(outgoing, incoming, remaining, (oldDeal['sender'], nov_deals[0]), **fnArgs)
                confirmation = novData['confirmation']

    def doNovationChangeFeeUSI(self, outgoingLE, hasBlockUSI = False):
        """ Test the uniamend of the Fee USI """
        outgoing, remaining, incoming = self.sender, self.receiver, self.incoming
        outgoing.bic, remaining.bic, incoming.bic = outgoingLE, 'B_REP', 'C_REP'
        self.setNovRCP(outgoing, remaining)

        with SetDFData(self, every='Yes if RCP'):
            oldDeal = CompleteDirectDeal(outgoing, remaining, nov_deals[0], **self.fnArgs())

        self.setIncomingRCP(outgoing, remaining, incoming, None)

        with SetDFData(self, rt='Yes if RCP', pet='Yes if RCP', conf='Yes if RCP', fee='Yes if RCP'):
            delattr(remaining.pd, 'swPriceFormingEvent') # remaining cant set PFE/Fee reporting
            delattr(remaining.pd, 'swFeeDFReporting')
            for who in (outgoing, remaining, incoming):
                who.oldpd = who.pd
                who.pd = functools.partial(self.hackPrivateData, isFee=True)

            reporter = outgoing if outgoing.reportingFee else incoming

            feeReporting = swFeeDFReporting(swUSI=self._generateUSI(), swUSINamespace='101MKSERV1')
            if hasBlockUSI:
                feeReporting.swBlockUSI, feeReporting.swBlockUSINamespace = self._generateUSI(), '101MKSERV2'

            when = 'afterSubmit' if reporter == outgoing else 'afterPickup'
            args = {when: lambda who, dvh, **kwargs: self.uniamendFeeTrade(who, dvh, feeReporting, **kwargs)}
            novData = CompleteNovationDeal(outgoing, incoming, remaining, (oldDeal['sender'], nov_deals[0]), **self.extArgs(args, addUSI=False))
            novConf, newDeal = novData['confirmation'], novData['newdeal']

            # Check swml has new USI values
            newSwml = Parse(incoming.DealGetSWML(swig_pyapi.SWML_4_2, newDeal['incoming']))
            feeUSI = swUniqueTransactionId(feeReporting.swUSINamespace, feeReporting.swUSI)
            self.assertEqual(getUSI(newSwml, 'swNovationFeeTradeReportingDetails'), feeUSI)

            if hasBlockUSI:
                # If there was a block USI placed on the fee then for outgoing reporting
                # we expect RT NEW NOVATIONFEE on submit then RT CANCEL NOVATIONFEE on the UniAmend.
                # For incoming reporting the block USI is set after pickup so we expect no reports.
                expected = ['NNF','CNF'] if reporter == outgoing else []
            else:
                # For outgoing as fee RCP we expect RT NEW NOVATIONFEE for the original submit,
                # Then RT CANCEL NOVATIONFEE/RT NEW NOVATIONFEE for the UniAmend.
                # For incoming as fee RCP we expect RT NEW NOVATIONFEE for the UniAmend and then
                # again for the incomings affirm.
                expected = ['NNF','CNF','NNF'] if reporter == outgoing else ['NNF','NNF']

            # FIXME: Notification doesnt arrive/match
            self.assertDFReportingState(reporter, newDeal['dealId'], expected, 'RT', (outgoing.bic, incoming.bic), skipNotifications=True, facets=['NovFee'])

            # check related id reflects uni-amended fee USI
            confSwml = Parse(reporter.DealGetSWML(swig_pyapi.SWML_4_2, novConf[('incoming','outgoing')[reporter == outgoing]]))
            path = "//swml:swNovationFeeTradePrivateReportingDetails//swml:swRelatedTradeId//swml:swTradeId[../swml:swRelationshipType='PrivateUSI']"
            self.assertEqual(getUSI(confSwml, 'swNovationFeeTradeReportingDetails'), feeUSI)

            # Verify that the final reported USI matches the UniAmend value
            if not hasBlockUSI:
                lines = self.getReportHistory(reporter, novConf['dealId'], DF, 'RT')
                self.assertEqual(len(lines), len(expected))
                self.assertEqual(lines[-1]['ID'], feeReporting.swUSI)

    def testNovationOutgoingChangeFeeUSI(self):
        self.doNovationChangeFeeUSI('A_REP')

    def testNovationIncomingChangeFeeUSI(self):
        self.doNovationChangeFeeUSI('A1')

    def testNovationOutgoingSetsBlockAndFeeUSI(self):
        self.doNovationChangeFeeUSI('A_REP', hasBlockUSI = True)

    def testNovationIncomingSetsBlockAndFeeUSI(self):
        self.doNovationChangeFeeUSI('A1', hasBlockUSI = True)

    def _doNETTrade(self, testType, setUSI, amendNET, cancelNET):
        """Test a novation execution deal reports correctly """
        # The Incoming may submit a NET trade (to a single sided cpty) once
        # they know a novation is happening,  if they think they may be the RCP.
        self.incoming.bic, self.ssreceiver.bic = 'C_REP', 'B_REP'
        self.sender.bic, self.receiver.bic = 'A_REP', 'B_REP'
        self.setNovRCP(self.incoming, self.ssreceiver)

        with SetDFData(self, every='Yes if RCP'):
            if getattr(self.incoming.pd, 'swESMAReporting', False):
                del self.incoming.pd.swESMAReporting
            if getattr(self.incoming.pd, 'swHKMAReporting', False):
                del self.incoming.pd.swHKMAReporting
            if getattr(self.incoming.pd, 'swJFSAReporting', False):
                del self.incoming.pd.swJFSAReporting

            # An old trade exists
            olddeal = CompleteDirectDeal(self.sender, self.receiver, self.path)

            # Which the incoming is told will be novated to them.
            # The outgoing may be slow to submit, so they submit a novation execution
            # to meet their RT reporting obligation.
            args = self.extArgs({'override':self.makeNETTradeFn})
            deal = CompleteDirectDeal(self.incoming, self.ssreceiver, self.path, **args)

            if amendNET:
                deal = CompleteAmendment(self.incoming, self.ssreceiver, deal['sender'], self.path)

            if cancelNET:
                del self.incoming.pd.swPriceFormingEvent
                cXml = cancellation(swCancellationType='BookedInError',
                                    swModificationTradeDate='2012-01-24', swModificationEffectiveDate='2012-01-24')
                deal = CompleteCancellation(self.incoming, self.ssreceiver, deal['sender'], cXml, **args)

        with SetDFData(self, every='Yes if RCP'):
            global NET_USI
            # Later the incoming may set the USI on the novation to be the same as the USI on the NET trade
            if setUSI:
                NET_USI=self.usi

            for user in self.users.values():
                if not user.singleSided and hasattr(user, 'pd'):
                    del user.pd.swDFReporting.swReportRT
                    del user.pd.swDFReporting.swRegulatoryReportable

            # Later, the outgoing submits the novation. Incoming links it to
            # their novation execution. The NET trade is cancelled when
            # the novation goes to done (without removing its RT report).
            global NET_TEST_TYPE, NET_ID
            NET_TEST_TYPE, NET_ID = testType, deal['dealId']
            novData = CompleteNovationDeal(self.sender, self.incoming, self.receiver, (olddeal['sender'], self.path))

            # The NET Trade should now be cancelled:
            for state in ('Sent', 'Done', 'Released'):
                self.incoming.waitFor({'dealId':NET_ID, 'contractState':'Cancelled', 'newStateStr':state})

            # We should not have cancelled the RT on the NET trade, so we expect RT NEW NOVATION-TRADE (only) on it,
            # unless it was cancelled "booked in error"
            c = 2 if amendNET else 1
            self.assertDFReportingState(self.incoming, deal['dealId'], ['NNF', 'CNF'] if cancelNET else ['NNF']*c, 'RT')

            # There should be no PET/CONF or STATE on the NET trade
            for rt in ('PET', 'CONF','STATE'):
                self.assertDFReportingState(self.incoming, deal['dealId'], [], rt)

            newswml = Parse(self.incoming.DealGetSWML(swig_pyapi.SWML_4_2, novData['newdeal']['incoming']))
            self.assertEqual(GetValue(newswml, "//swml:swNovationExecutionTradeId"), str(NET_ID))

            # MWDEV-34492 - it should still be possible for the incomming to uniamend
            self.incoming.DealUpdate(novData['newdeal']['incoming'], SinkUpdate(swPrivateData(swAdditionalField={'sequence':5, 'text':'value'})))

            # FIXME: Verify the reports are as they should be for the novation
            # The reports for the Fee from the nov conf trade take over from the NET trade
            #for rt in ('RT', 'PET', 'CONF','STATE'):
            #    self.assertDFReportingState(self.incoming, novData['olddeal']['novId'], ['NNT'] if rt == 'RT' else [], rt, facets=['NovFee'])

            #for rt in ('RT', 'PET', 'CONF','STATE'):
            #    self.assertDFReportingState(self.incoming, novData['olddeal'], ['NT'] if rt == 'RT' else [], rt, facets=['New'])

            # TODO Query report status by USI and ensure that both the NET and Conf? trades are returned

    def _execNETTrade(self, testType, setUSI=False, amendNET = False, cancelNET = False):
        # Replace incomings pickup/affirm to allow testing all cases
        import types
        self.incoming._DealPickup = self.incoming.DealPickup
        self.incoming.DealPickup = types.MethodType(Pickup, self.incoming)
        self.incoming._DealAffirm = self.incoming.DealAffirm
        self.incoming.DealAffirm = types.MethodType(Affirm, self.incoming)
        self.incoming._DealRelease = self.incoming.DealRelease
        self.incoming.DealRelease = types.MethodType(Release, self.incoming)
        try:
            self._doNETTrade(testType, setUSI, amendNET, cancelNET)
        finally:
            self.incoming.DealPickup = self.incoming._DealPickup
            self.incoming.DealAffirm = self.incoming._DealAffirm
            self.incoming.DealRelease = self.incoming._DealRelease

    def testNETTradeOnPickup(self):
        """Test a novation execution deal reports correctly when linked on pickup"""
        with AssertAPIError(swig_pyapi.SWERR_InvalidDeal):
            self._execNETTrade(NetTestType.ON_PICKUP)

    def testNETTradeAfterPickup(self):
        """Test a novation execution deal reports correctly when linked via a uniamend after pickup"""
        self._execNETTrade(NetTestType.AFTER_PICKUP)

    def testAmendedNETTradeAfterPickup(self):
        """Test a novation execution deal reports correctly when linked via a uniamend after pickup even when NET is amended"""
        self._execNETTrade(NetTestType.AFTER_PICKUP, amendNET = True)

    def testNETTradeOnAffirm(self):
        """Test a novation execution deal reports correctly when linked on affirm"""
        self._execNETTrade(NetTestType.ON_AFFIRM)

    def testNETTradeOnAffirmWithUSI(self):
        """Test a novation execution deal reports correctly when linked on affirm where the NET USI is copied onto the Novation Fee"""
        self._execNETTrade(NetTestType.ON_AFFIRM, True)

    def testNETTradeOnRelease(self):
        """Test a novation execution deal reports correctly when linked on affirm"""
        with AssertAPIError(swig_pyapi.SWERR_InvalidDeal):
            self._execNETTrade(NetTestType.ON_RELEASE)

    def testCancelNETTradeBeforeLink(self):
        """You cannot link to a net trade if the net trade has been cancelled"""
        self._execNETTrade(NetTestType.AFTER_PICKUP, cancelNET = True)

    def testNETTradeNotReleased(self):
        """ You take a novation to done (or fee agreed) if the net trade is not released"""
        self.incoming.bic, self.ssreceiver.bic = 'C_REP', 'B_REP'
        self.sender.bic, self.receiver.bic = 'A_REP', 'B_REP'
        self.setNovRCP(self.incoming, self.ssreceiver)

        with SetDFData(self, every='Yes if RCP'):
            olddeal = CompleteDirectDeal(self.sender, self.receiver, self.path, submitOnly=True)

        def updateNET(who, dvh, **kwargs):
            swml = Parse(who.DealGetSWML(swig_pyapi.SWML_4_2, dvh))
            dealId = int(GetValue(swml, '//fpml:oldTransactionReference/fpml:partyTradeIdentifier[1]/fpml:tradeId'))
            oldTradeDvh = who.DealGetVersionHandle(dealId, swig_pyapi.SWS_LATESTVERSION, swig_pyapi.SWS_LATESTVERSION, swig_pyapi.SWS_MYSIDE)
            who.DealUpdate(oldTradeDvh, SinkUpdate(swPrivateData(swNovationExecutionTradeId=olddeal['dealId'])))
            return dvh

        with AssertAPIError(swig_pyapi.SWERR_InvalidDeal):
            args = {'afterSubmit': updateNET}
            novData = self._standardNovation(('A_REP', 'B_REP', 'C_REP'), novArgs=args)

    def testNETTradeInTerminalContractState(self):
        """ You cannot link to a net trade if the net trade is in a terminal contract state (ENG-13829)"""
        def updateNET(who, dvh, **kwargs):
            swml = Parse(who.DealGetSWML(swig_pyapi.SWML_4_2, dvh))
            dealId = int(GetValue(swml, '//fpml:oldTransactionReference/fpml:partyTradeIdentifier[1]/fpml:tradeId'))
            oldTradeDvh = who.DealGetVersionHandle(dealId, swig_pyapi.SWS_LATESTVERSION, swig_pyapi.SWS_LATESTVERSION, swig_pyapi.SWS_MYSIDE)
            who.DealUpdate(oldTradeDvh, SinkUpdate(swPrivateData(swNovationExecutionTradeId=dealId)))
            return dvh

        with AssertAPIError(swig_pyapi.SWERR_InvalidDeal):
            args = {'afterSubmit': updateNET}
            novData = self._standardNovation(('A_REP', 'B_REP', 'C_REP'), novArgs=args)

    def _standardNovation(self, les, fnArgs={}, novArgs={}, preNovate=lambda:None):
        """ Perform a standard outgoing submitted novation with the given LE's and extra args """
        self.sender.bic, self.receiver.bic, self.incoming.bic = les
        self.setNovRCP(self.sender, self.receiver)

        # Complete the direct deal
        with SetDFData(self, every='Yes if RCP'):
            initialDeal = CompleteDirectDeal(self.sender, self.receiver, nov_deals[0], **self.fnArgs())

        self.setIncomingRCP(self.sender, self.receiver, self.incoming, None)
        preNovate()

        # Novate it
        with SetDFData(self, every='Yes if RCP', fee='Yes if RCP'):
            self.hackNovPD(self.sender, self.incoming, self.receiver)
            args = self.fnArgsNov(self.sender, **fnArgs)
            args.update(novArgs)
            return CompleteNovationDeal(self.sender, self.incoming, self.receiver, (initialDeal['sender'], nov_deals[0]), **args)

    def testNovateNoNewUSI(self):
        """ MWDEV-33268 System should generate a USI upon creation of New Novated Trade where no USI provided """
        def removeInitialUSI():
            self.newusi = ''
            self.setIncomingRCP(self.sender, self.receiver, self.incoming, None)
            del self.DFINFO.swNewNovatedTradeReportingDetails.swReportingRegimeInformation.swUniqueTransactionId
        args = { 'generateNewTradeUSI': False }

        newDeal = self._standardNovation(('A_REP', 'B_REP', 'C_REP'), fnArgs=args, preNovate=removeInitialUSI)['newdeal']

        # Verify that the new-novated deal has reported due to a USI being generated
        for who in (self.incoming, self.receiver):
            skip = who == self.incoming
            self.assertDFReportingState(who, newDeal['dealId'], ['NNF'] if who == self.incoming else [], 'RT', (self.sender.bic, self.receiver.bic), skipNotifications=skip, facets=['NovFee'])
            for rt in ('PET', 'CONF'):
                df_expected = ['NNT'] if who.reportingNew else []
                self.assertDFReportingState(who, newDeal['dealId'], df_expected, rt, skipNotifications=skip)
            self.assertDFReportingState(who, newDeal['dealId'], [], 'STATE')

        # MWDEV-33092: Check the RCP reference is correct
        swml = Parse(self.receiver.DealGetSWML(swig_pyapi.SWML_4_2, newDeal['remaining']))
        self.assertEqual(GetAttribute(swml, '//swml:novation/swml:transferor', 'href'),
                         GetAttribute(swml, '//swml:swNovatedTradeReportingDetails/swml:swReportingRegimeInformation/swml:swReportingCounterpartyReference', 'href'))


    def testNovateHistoric(self):
        """ MWDEV-34028 Ensure a novated historic deal is reported as PET/CONF and not STATE """
        self.sender.SetCapability('MW_CreateHistoricalTrades', 1) # Undocumented, for testing only!
        unset = lambda: self.sender.SetCapability('MW_CreateHistoricalTrades', 0)

        newDeal = self._standardNovation(('A_REP', 'B_REP', 'C_REP'), preNovate=unset)['newdeal']

        for rt in ('RT', 'PET', 'CONF', 'STATE'):
            expected = ['NNT'] if rt in ('PET', 'CONF') else []
            self.assertDFReportingState(self.receiver, newDeal['dealId'], expected, rt)

    def testNovateRemainingChangesTo4Way(self):
        """ MWDEV-34189 Test that reports are correct when the remaining affirms 3way as 4way after incoming affirms """
        args = {'affirmWithSwdml': lambda who, dvh, swdml: self.changeTo4Way(who, dvh, swdml, self.receiver),
                # Incoming must pickup and affirm before remaining
                'order': (self.incoming.DealPickup, self.incoming.DealAffirm, self.receiver.DealPickup)}

        novData = self._standardNovation(('A1', 'B1', 'C_REP'), novArgs=args)

        # We expect RT NEW NOVATIONFEE twice, once for the incomings original affirm,
        # then again for their affirm of the change to a 4 way novation.
        conf = novData['confirmation']
        self.assertDFReportingState(self.incoming, conf['dealId'], ['NNF','NNF'], 'RT', facets=['NovFee'])

    def testEarlyAffirmWithBilateralChanges(self):
        """ MWDEV-34364 Ensure we don't get SWERR_InternalError if we early affirm with bilateral changes """
        # _standardNovation makes the remaining set bilateral changes on their,
        # early affirm which now returns ActionUnavailable instead of InternalError.
        with AssertAPIError(swig_pyapi.SWERR_ActionUnavailable):
            self._standardNovation(('A1', 'B1', 'C_REP'), {'earlyAffirm': True})

    @gen_curried_tests(continueDraft=[False, True])
    def testDraftNovations(self, continueDraft):
        """ Test reports are not sent for draft novations """
        args = { 'isDraft': True }
        novData = self._standardNovation(('A_REP', 'B_REP', 'C_REP'), novArgs=args)
        deal = novData['confirmation']

        if continueDraft:
            self.setNovRCP(self.sender, self.receiver)
            self.setIncomingRCP(self.sender, self.receiver, self.incoming, None)
            with SetDFData(self, every='Do Not Report'):
                draftArgs = {'continueDraft': continueDraft}
                novData = CompleteNovationDeal(self.sender, self.incoming, self.receiver, (deal['outgoing'], ''), **draftArgs)
                deal = novData['newdeal']
        for who in (self.receiver, self.incoming):
            # Check no reports are generated
            for rt in ('RT', 'PET', 'CONF', 'STATE'):
                self.assertDFReportingState(who, deal['dealId'], [], rt)

    def testMWDEV39536(self):
        """Test <swDestination> is recalculated in its child trade due to different LE (ESMA Only)"""
        """OR Should copy "Destination TR" between parent and child trades"""
        """RP and EE should Re-Calculate "Destination TR" in child trade"""

        jurisdiction = 'ESMA'
        xpath = "//swml:swPrivateTradeEventReportingDetails/swml:swPartyReportingRegimeInformation[swml:swJurisdiction='" + jurisdiction + "']/descendant::swml:swReportTo/swml:swRoute/swml:swDestination"

        self.sender.bic, self.receiver.bic, self.incoming.bic = 'A_REP', 'B_REP', 'C_REP'
        self.setNovRCP(self.sender, self.receiver)

        # Complete the direct deal
        with SetDFData(self, every='Do Not Report', everyESMA='Yes if ESMA'):
            initialDeal = CompleteDirectDeal(self.sender, self.receiver, nov_deals[0], **self.fnArgs())
            # "Destination TR" should have values for both parties in old deal
            swml = Parse(self.sender.DealGetSWML(swig_pyapi.SWML_4_2, initialDeal['sender']))
            self.assertTrue(HasNode(swml, xpath))
            ordesTRPar = GetValue(swml, xpath)
            swml = Parse(self.receiver.DealGetSWML(swig_pyapi.SWML_4_2, initialDeal['receiver']))
            self.assertTrue(HasNode(swml, xpath))
            rpdesTRPar = GetValue(swml, xpath)

            self.setIncomingRCP(self.sender, self.receiver, self.incoming, None)

            # Remove Private Data for further submission for each party
            del self.receiver.pd
            del self.sender.pd
            del self.incoming.pd

            novData = CompleteNovationDeal(self.sender, self.incoming, self.receiver, (initialDeal['sender'], nov_deals[0]), **self.fnArgsNov(self.sender))
            novConf, newDeal = novData['confirmation'], novData['newdeal']

            # For Conf, OR should have Destination TR value copied from parent
            swml = Parse(self.sender.DealGetSWML(swig_pyapi.SWML_4_2, novConf['outgoing']))
            self.assertTrue(HasNode(swml, xpath))
            ordesTRCh = GetValue(swml, xpath)
            self.assertEqual(ordesTRPar, ordesTRCh)

            # By default (Re-Calculation) RP and EE should be empty for Destination TR
            swml = Parse(self.receiver.DealGetSWML(swig_pyapi.SWML_4_2, newDeal['remaining']))
            self.assertFalse(HasNode(swml, xpath))
            swml = Parse(self.incoming.DealGetSWML(swig_pyapi.SWML_4_2, newDeal['incoming']))
            self.assertFalse(HasNode(swml, xpath))

if __name__ == "__main__":
    RunTestsIfEnabled()

