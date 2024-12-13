"""Tests checking if AwaitingMyAction deal state is returned in correct cases when doing DealAffirm+exercise/position exchange"""

from operator import attrgetter

from pyapi.util import PyAPITestCase, PyAPITestProgram, AssertAPIErrorIf
from pyapi.swxml import GeneratePositionChangeXML, PrivateData, DiffXml, EvalXPath, Print
from pyapi.deal import CompleteDirectDeal, CompletePostTradeEvent
from pyapi.mwxml.mwExercise import GetCashExerciseXml
from test_common import make_test_cases, gen_curried_tests
import swig_pyapi

class TestBug40516(PyAPITestCase):

    community_id = 80
    users_config = {
        'attributes': {'IndependentAmount': 'T'},
        'mcas': ['All']
    }
    users = {'sender': 'bankAdapi1',
             'receiver': 'bankBdapi1'}

    def _testPTE(self, path, changer, pteXml, affirmXml):
        deal = CompleteDirectDeal(self.sender, self.receiver, path)
        dealId = deal['dealId']

        dvh = deal[changer]
        if changer == 'sender':
            changer, affirmer = self.sender, self.receiver
        else:
            changer, affirmer = self.receiver, self.sender

        # sender post trade event
        pteDeal = CompletePostTradeEvent(changer, affirmer, dvh, pteXml, submitOnly=True)
        dvh = pteDeal['receiver']
        pteDealId = pteDeal['dealId']

        # receiver post trade processing
        dvh = affirmer.DealPickup(dvh, PrivateData())
        swml = affirmer.DealGetSWML(swig_pyapi.SWML_RECOMMENDED, dvh)
        dvh = affirmer.DealAffirm(dvh, affirmXml, PrivateData(), '')

        if DiffXml(pteXml, affirmXml):
            # affirmed with different data - check if sender is expected to affirm
            # (MWDEV-23538 [pyapi] DealAffirm + position change with the same xml)
            dvh = changer.waitFor({'dealId': pteDealId, 'newState': swig_pyapi.SWDS_AwaitingMyAction})['dvh']

            # second affirmation, with empty string
            changer.DealAffirm(dvh, '', PrivateData(), '')

            # should be affirmed on both sides now
            affirmer.waitFor({'dealId': pteDealId, 'newState': swig_pyapi.SWDS_AffirmedDeal})
        else:
            # affirmed with the same data - swml shouldn't change and should be affirmed on both sides now
            # MWDEV-23538 ([pyapi] DealAffirm + position change with the same xml)
            # MWDEV-24561 ([pyapi] Variance Swap position change affirmation results in different SWML)
            # for equity swap, a position change in progress will show the same swml as the old structure,
            # once affirmed, the base deals's swml will contain the history of all previous position changes
            new_swml = affirmer.DealGetSWML(swig_pyapi.SWML_RECOMMENDED, dvh)
            self.assertXMLEqual(swml, new_swml, ignoreTags=['swTraderMessage', 'swPrivateProcessState',
                    'swPrivateBookingState', 'swPrivateDataVersionId', 'swClearing'])
            changerDvh = changer.waitFor({'dealId': pteDealId, 'newState': swig_pyapi.SWDS_AffirmedDeal})['dvh']
            changer.DealRelease(changerDvh, PrivateData())
            affirmer.DealRelease(dvh, PrivateData())
            productType = EvalXPath(new_swml, '//swml:swProductType/text()')[0]
            if productType == 'Equity Share Swap' or productType == 'Equity Index Swap':
                self.assertEqual(EvalXPath(swml, 'count(//swml:swEquitySwapDetails/swml:swPositionChangeHistory)'), 0)
                self.assertEqual(EvalXPath(swml, 'count(//swml:swEquitySwapDetails/swml:swEquitySwapTermination)'), 1)
                # wait for the base trade to be updated, swml should contain history
                baseDvh = affirmer.waitFor({'dealId': dealId, 'contractState':'Amended', 'newStateStr':'Released'})['dvh']
                base_swml = affirmer.DealGetSWML(swig_pyapi.SWML_RECOMMENDED, baseDvh)
                self.assertEqual(EvalXPath(base_swml, 'count(//swml:swEquitySwapDetails/swml:swPositionChangeHistory)'), 1)

    cases = make_test_cases(
        fields=['path', 'expected_error'],
        cases=[# MWDEV-24527 (Add tests for all supported product types to bug40516.py)
               ('{{sample_trades/valid/swdml/4.9/Equity_Index_Option/4.9_EIO_Spread_Call_xml.swdml.xml}}', None),
               ('{{sample_trades/valid/swdml/4.9/Equity_Index_Swap/4.9_EIS_HKD.xml.swdml.xml}}', None),
               ('{{sample_trades/valid/swdml/4.9/Equity_Share_Option/4.9_ESO_USD_WithSettlementElectionEuropeanEx.xml.swdml.xml}}', None),
               ('{{sample_trades/valid/swdml/4.9/Equity_Share_Swap/4.9_ESW_USD_DeltaCross.xml.swdml.xml}}', None),
               ('{{sample_trades/valid/swdml/4.9/Index_Variance_Swap/4.9_IVS_KRW_fxFeature.xml.swdml.xml}}', None),
               ('{{sample_trades/valid/swdml/4.9/Share_Variance_Swap/4.9_SVS_JPY.xml.swdml.xml}}', None),
               # MWDEV-24564 ([pyapi] SWERR_InternalError on position change of allocated deal)
               ('{{sample_trades/valid/swdml/4.9/Equity_Share_Option/ESO_IAAllocation.xml.swdml.xml}}', swig_pyapi.SWERR_ActionUnavailable)])
    @gen_curried_tests(case=cases, affirmWithChanges=[False, True], changer=['sender', 'receiver'])
    def testPositionChange(self, case, affirmWithChanges, changer):
        path, expected_error = case
        if affirmWithChanges and 'IAAllocation' in path:
            # tested already by affirmWithChanges=False (nothing to affirm)
            return
        swdml = self.parseSampleTrade(path)
        def getPosXml(numberOfUnits):
            return GeneratePositionChangeXML(swdml, numberOfUnits=numberOfUnits,
                    terminationType='Partial',
                    payerPartyReference=self.sender.getALegalEntity(),
                    receiverPartyReference=self.receiver.getALegalEntity())
        pteXml = getPosXml('1')
        affirmXml = getPosXml('2' if affirmWithChanges else '1')
        with AssertAPIErrorIf(expected_error is not None, expected_error):
            self._testPTE(path, changer, pteXml, affirmXml)

    # MWDEV-23540 - InternalError in DealAffirm on Cash Exercise before trade is Done
    @gen_curried_tests(affirmWithChanges=[False, True], changer=['sender', 'receiver'])
    def testExercise(self, affirmWithChanges, changer):
        path = '{{sample_trades/valid/swdml/4.2/Swaption/o_SWAPTION_EUR_MANUAL_EXERCISE.xml.swdml.xml}}'
        pteXml = GetCashExerciseXml(settlementRate='10')
        affirmXml = GetCashExerciseXml(settlementRate=('20' if affirmWithChanges else '10'))
        self._testPTE(path, changer, pteXml, affirmXml)


if __name__ == '__main__':
    PyAPITestProgram()
