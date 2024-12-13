"""API test script for Credit CeqC Mandatory Clearing"""
from pyapi.util import *
from pyapi.swxml import PrivateData, ImportFragmentAfter, GetValue, SetValue, HasNode, RemoveNode
from pyapi.deal import CompleteBackloadAndNovateDeal
from pyapi.mwxml.mwSinkUpdate import *

class TestMCCredit(PyAPITestCase):
    users = {'outgoing': 'credit_mc_or_1',
             'incoming': 'credit_mc_ee_1',
             'remaining': 'credit_mc_rp_1'}

    swaption_trade = '{{sample_trades/valid/swdml/4.9/Offline_Trade_Credit/NC_MW_008_Detail_OR_CDS-Index_Swaption_iTraxxEU_STS.xml.swdml.xml}}'
    cds_trade = '{{sample_trades/valid/swdml/4.9/Offline_Trade_Credit/NC_MW_016A_Detail_OR_CDS-Index_CDXNA_MCA.xml.swdml.xml}}'


    def setUpComplete(self):
        self.outgoing.bic, self.incoming.bic, self.remaining.bic = 'ONBBKLEA1', 'ONBBKLEB_CREP', 'ONBBKLEC1'
        self.outgoing.pd  = PrivateData(swOutgoingReAffirmsNovation = True)


    swaption_expected = {'swCCPforUnderlyingSwap': 'ICEClearEurope'}

    def _swaptionCheckExpected(self, who, dvh, **kwargs):
        if who == self.outgoing:
            swml = who.DealGetSWML(swig_pyapi.SWML_RECOMMENDED, dvh)
            # Validate that OR can access House set up by EE
            for tag, value in self.swaption_expected.items():
                self.assertEqual(GetValue(swml, tag), value)
        return dvh


    def _importswCCPforUnderlyingSwap(self, swdml, swCCPforUnderlyingSwap):
        fragment = '<swCCPforUnderlyingSwap>%s</swCCPforUnderlyingSwap>' % swCCPforUnderlyingSwap
        swdml = ImportFragmentAfter(swdml, '//swml:swInternalTradeDetails', fragment, namespace='swml')
        return swdml


    def testSwaptionAffirmWhenORProvidesCCPIDSuccess(self):
        ''' EE doesn't provide a CCP because the OR did supply one in the initial submission) '''
        path = self.swaption_trade

        def override(swdml):
            return self._importswCCPforUnderlyingSwap(swdml, 'ICEClearEurope')
        check = self._swaptionCheckExpected

        CompleteBackloadAndNovateDeal(self.outgoing, self.incoming, self.remaining, path,
                override=override, beforeAffirm=check, afterAffirm=check, afterRelease=check)

    def testSwaptionAffirmWhenORProvidesCCPIDEnsureEECanNotChangeFailure(self):
        ''' EE attempts to set the CCP but this SHOULD FAIL as the OR provided ccp in the initial submission '''
        path = self.swaption_trade

        def override(swdml):
            return self._importswCCPforUnderlyingSwap(swdml, 'ICEClearEurope')

        def affirmWithSwdml(who, dvh, swdml):
            if who == self.incoming:
                return self._importswCCPforUnderlyingSwap(swdml, 'ICEClearCredit')
            return ''
        check = self._swaptionCheckExpected

        with AssertAPIError(swig_pyapi.SWERR_InvalidDeal, specifics='The EE can ONLY set the Mandatory Clearing House'):
            CompleteBackloadAndNovateDeal(self.outgoing, self.incoming, self.remaining, path,
                    override=override, affirmWithSwdml=affirmWithSwdml,
                    beforeAffirm=check, afterAffirm=check, afterRelease=check)

    def testSwaptionAffirmWhenORProvidesCCPIDEnsureEECanAffirmWithChangesSuccess(self):
        ''' EE attempts to Affirm with changes. Although the OR provided a CCP this SHOULD Succeed as EE doesnt change CCP '''
        path = self.swaption_trade

        def override(swdml):
            return self._importswCCPforUnderlyingSwap(swdml, 'ICEClearEurope')

        def affirmWithSwdml(who, dvh, swdml):
            if who == self.incoming:
                return swdml
            return ''

        check = self._swaptionCheckExpected

        CompleteBackloadAndNovateDeal(self.outgoing, self.incoming, self.remaining, path,
                override=override, affirmWithSwdml=affirmWithSwdml,
                beforeAffirm=check, afterAffirm=check, afterRelease=check)


    def _getCreditScenario(self):
        status = 'Cleared'
        statusXml = swCreditNovationClearingStatus(swCCPClearingStatus=status,
                                                   swEECCPTradeId="EE123xxxxxxxxxxxxxxxxxxxx",
                                                   swRPCCPTradeId="RP321xxxxxxxxxxxxxxxxxxxx",
                                                   swEEClearedTradeUSINamespace="101ABCDEFG",
                                                   swRPClearedTradeUSINamespace="104ABCDEFG",
                                                   swEEClearedTradeUSI="EE12345xxxxxxxxxxxxxxxxxxxx",
                                                   swRPClearedTradeUSI="RP67890xxxxxxxxxxxxxxxxxxxx",
                                                   swCCPClearingTimestamp="2013-11-21T18:09:25Z")
        return (statusXml,
                {self.incoming:  {'swml:swClearingStatus': status,
                                  'swml:swCCPTradeId': statusXml.swEECCPTradeId,
                                  'swml:swUniqueTransactionId/swml:swIssuer': statusXml.swEEClearedTradeUSINamespace,
                                  'swml:swUniqueTransactionId/swml:swTradeId': statusXml.swEEClearedTradeUSI,
                                  'swml:swCCPClearingTimestamp': statusXml.swCCPClearingTimestamp,},
                 self.remaining: {'swml:swClearingStatus': status,
                                  'swml:swCCPTradeId': statusXml.swRPCCPTradeId,
                                  'swml:swUniqueTransactionId/swml:swIssuer': statusXml.swRPClearedTradeUSINamespace,
                                  'swml:swUniqueTransactionId/swml:swTradeId': statusXml.swRPClearedTradeUSI,
                                  'swml:swCCPClearingTimestamp': statusXml.swCCPClearingTimestamp,}})


    def _importswCreditNovationClearing(self, swdml, swMandatoryClearingIndicator=None, swClearingHouseId=None):
        fragment = '<swCreditNovationClearing>'
        if swMandatoryClearingIndicator:
            fragment += '<swMandatoryClearingIndicator>%s</swMandatoryClearingIndicator>' % swMandatoryClearingIndicator
        if swClearingHouseId:
            fragment += '<swClearingHouseId>%s</swClearingHouseId>' % swClearingHouseId
        fragment += '</swCreditNovationClearing>'
        swdml = ImportFragmentAfter(swdml, 'swInternalTradeDetails', fragment, namespace='swml')
        return swdml


    def _creditCheckCH(self, who, dvh):
        if who == self.outgoing:
            swml = who.DealGetSWML(swig_pyapi.SWML_RECOMMENDED, dvh)
            fields = [('swml:swClearingHouseId', 'ICEClearCredit'),
                      ('swml:swMandatoryClearingIndicator', 'true')]
            # Validate that OR can access Mandatory Clearing Indicator and House set up by EE
            for p, value in fields:
                self.assertEqual(GetValue(swml, '//swml:swCreditNovationClearing/%s' %p), value)


    def _creditCheckExpected(self, expected_values):
        def check(who, dvh, **kwargs):
            if who in [self.incoming, self.remaining]:
                swml = who.DealGetSWML(swig_pyapi.SWML_RECOMMENDED, dvh)
                # Validate that OR can access House set up by EE
                for tag, value in expected_values[who].items():
                    self.assertEqual(GetValue(swml, '//swml:swCreditNovationClearingStatus/%s' % tag), value)
            return dvh
        return check


    def _sinkUpdate(self, statusXml, who, dvh, **kwargs):
        if who == self.outgoing:
            dvh = who.DealUpdate(dvh, SinkUpdate(swPrivateData(statusXml)))
        return dvh


    def testAffirmWithChangesWhenORProvidesMCISuccess(self):
        ''' EE will only needs to provide the name of the clearing house in the Affirm with changes '''
        path = self.cds_trade
        statusXml, expected = self._getCreditScenario()

        def override(swdml):
            return self._importswCreditNovationClearing(swdml, swMandatoryClearingIndicator=True)

        def affirmWithSwdml(who, dvh, swdml):
            if who == self.incoming:
                swdml = RemoveNode(swdml, '//swml:swCreditNovationClearing/swml:swMandatoryClearingIndicator')
                swdml = SetValue(swdml, '//swml:swCreditNovationClearing/swml:swClearingHouseId', 'ICEClearCredit')
                return swdml
            return ''

        def afterAffirm(who, dvh, **kwargs):
            if who == self.outgoing:
                dvh = self._sinkUpdate(statusXml, who, dvh)
                # ensure OR can access CCP data following the OR's DealUpdate call!
                self._creditCheckCH(who, dvh)
            return dvh

        CompleteBackloadAndNovateDeal(self.outgoing, self.incoming, self.remaining, path,
                override=override, affirmWithSwdml=affirmWithSwdml, afterAffirm=afterAffirm,
                afterRelease=self._creditCheckExpected(expected))

    def testEEUniAmendBeforeAffirmMciNoCcp(self):
        """ OR submits MCI=true, CCP=blank, EE picks up, EE uniamends, EE affirms without(fails) then with(succeeds) CCP """
        path = self.cds_trade
        statusXml, expected = self._getCreditScenario()

        # turn on mandatory clearing
        def override(swdml):
            return self._importswCreditNovationClearing(swdml, swMandatoryClearingIndicator=True)

        # perform a uni amend as the EE
        def afterPickup(who, dvh, **kwargs):
            if who == self.incoming:
                dvh = who.DealUpdate(dvh, SinkUpdate(swPrivateData(swPrivateTradeId="21362")))
            return dvh

        def affirmWithSwdml(who, dvh, swdml):
            if who == self.incoming:
                # check that missing clearing house fails
                swdml = self._importswCreditNovationClearing(swdml, swMandatoryClearingIndicator=None, swClearingHouseId=None)
                with AssertAPIError(swig_pyapi.SWERR_InvalidDeal, specifics='Mandatory Clearing: Clearing House is required'):
                    who.DealAffirm(dvh, swdml, PrivateData(), '')
                # providing the clearing hosue should run to completion
                swdml = self._importswCreditNovationClearing(swdml, swMandatoryClearingIndicator=None, swClearingHouseId='ICEClearCredit')
                return swdml
            return ''

        def afterAffirm(who, dvh, **kwargs):
            if who == self.outgoing:
                dvh = self._sinkUpdate(statusXml, who, dvh)
                # ensure OR can access CCP data following the OR's DealUpdate call!
                self._creditCheckCH(who, dvh)
            return dvh

        CompleteBackloadAndNovateDeal(self.outgoing, self.incoming, self.remaining, path, override=override,
                affirmWithSwdml=affirmWithSwdml, afterAffirm=afterAffirm, afterPickup=afterPickup,
                afterRelease=self._creditCheckExpected(expected))

    def testAffirmWithChangesSuccess(self):
        path = self.cds_trade
        statusXml, expected = self._getCreditScenario()

        def affirmWithSwdml(who, dvh, swdml):
            if who == self.incoming:
                swdml = self._importswCreditNovationClearing(swdml, swMandatoryClearingIndicator=True, swClearingHouseId='ICEClearCredit')
                return swdml
            return ''

        def afterAffirm(who, dvh, **kwargs):
            if who == self.outgoing:
                dvh = self._sinkUpdate(statusXml, who, dvh)
                # ensure OR can access CCP data following the OR's DealUpdate call!
                self._creditCheckCH(who, dvh)
            return dvh

        CompleteBackloadAndNovateDeal(self.outgoing, self.incoming, self.remaining, path,
                affirmWithSwdml=affirmWithSwdml, afterAffirm=afterAffirm,
                afterRelease=self._creditCheckExpected(expected))

    def testORProvidesMCAndPullModifyWithChangesSuccess(self):

        # OR->SubmitBackLoadNovate
        # OR->Pull Deal
        # OR->Change Novation Amount
        # OR->DealAffirm

        path = self.cds_trade

        def override(swdml):
            return self._importswCreditNovationClearing(swdml, swMandatoryClearingIndicator=True)

        # called after the OR submits the initial deal (before EE or RP have picked up).
        def afterSubmit(who, dvh, swdml, **kwargs):
            if who == self.outgoing:
                dvh = who.DealPull(dvh)
                swdml = SetValue(swdml, "//swml:novatedAmount/swml:amount", 55555)
                dvh = who.DealAffirm(dvh, swdml, PrivateData(), '')
            return dvh

        def affirmWithSwdml(who, dvh, swdml):
            if who == self.incoming:
                swdml = RemoveNode(swdml, '//swml:swCreditNovationClearing/swml:swMandatoryClearingIndicator')
                swdml = SetValue(swdml, '//swml:swCreditNovationClearing/swml:swClearingHouseId', 'ICEClearCredit')
                return swdml
            return ''

        CompleteBackloadAndNovateDeal(self.outgoing, self.incoming, self.remaining, path, override=override, afterSubmit=afterSubmit, affirmWithSwdml=affirmWithSwdml)

    def testAffirmWithChangesWhenORProvidesMCIEERemovesMCISuccess(self):
        ''' EE overrides the MCI flag sent in by the OR by setting the flag to false '''
        path = self.cds_trade
        statusXml, expected = self._getCreditScenario()

        def override(swdml):
            return self._importswCreditNovationClearing(swdml, swMandatoryClearingIndicator=True)

        def beforeAffirm(who, dvh, **kwargs):
            if who == self.outgoing:
                swml = who.DealGetSWML(swig_pyapi.SWML_RECOMMENDED, dvh)
                self.assertFalse(HasNode(swml, "swCreditNovationClearing"))
            return dvh

        def affirmWithSwdml(who, dvh, swdml):
            if who == self.incoming:
                return self._importswCreditNovationClearing(swdml, swMandatoryClearingIndicator='false')
            return ''

        def afterAffirm(who, dvh, **kwargs):
            if who == self.outgoing:
                dvh = self._sinkUpdate(statusXml, who, dvh)
                # No CH check as MCI is removed.
            return dvh

        CompleteBackloadAndNovateDeal(self.outgoing, self.incoming, self.remaining, path,
                override=override, beforeAffirm=beforeAffirm,
                affirmWithSwdml=affirmWithSwdml, afterAffirm=afterAffirm,
                afterRelease=self._creditCheckExpected(expected))


    def testSinkUpdateWithFailureMessage(self):
        path = self.cds_trade

        status = 'FailedClearing'
        message = 'Error Message'
        statusXml = swCreditNovationClearingStatus(swCCPClearingStatus=status,
                                                   swCCPClearingFailureReason=message)

        expected = {who:  {'swml:swClearingStatus': status,
                           'swml:swClearingFailureReason': message,}
                    for who in [self.incoming, self.remaining]}

        def affirmWithSwdml(who, dvh, swdml):
            if who == self.incoming:
                return self._importswCreditNovationClearing(swdml, swMandatoryClearingIndicator=True, swClearingHouseId='ICEClearCredit')

        def afterAffirm(who, dvh, **kwargs):
            if who == self.outgoing:
                dvh = self._sinkUpdate(statusXml, who, dvh)
                # No CH check as clearing failed.
            return dvh

        CompleteBackloadAndNovateDeal(self.outgoing, self.incoming, self.remaining, path,
                affirmWithSwdml=affirmWithSwdml, afterAffirm=afterAffirm,
                afterRelease=self._creditCheckExpected(expected))


    def testAffirmWhenOrProvidesCCPIDFailure(self):
        ''' OR shold NOT be allowed to provide the CCP ID '''
        path = self.cds_trade

        def override(swdml):
            return self._importswCreditNovationClearing(swdml, swMandatoryClearingIndicator=True, swClearingHouseId='ICEClearCredit')

        with AssertAPIError(swig_pyapi.SWERR_InvalidDeal, specifics='OR can NOT set Mandatory Clearing House ID'):
            CompleteBackloadAndNovateDeal(self.outgoing, self.incoming, self.remaining, path, override=override)


if __name__ == "__main__":
    PyAPITestProgram()

