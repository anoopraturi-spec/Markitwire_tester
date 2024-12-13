from pyapi.swxml import SetValue, PrivateData
from pyapi.deal import CompleteDirectDeal, CompleteBrokeredDeal, CompleteAmendment, CompleteSwaptionExercise, CompleteUnderlyingDeal, CompleteSubmittedMatchDeal
from pyapi.util import *
from pyapi.mwxml.mwExercise import GetPhysicalExerciseXml
from test_common import *

from reporting_base import SetDFData
from mandatory_clearing import *


class TestMandatoryClearing_1(MandatoryClearingBase):

    community_id = 17
    users_config = {
        'permissions': ['Trade.AffirmAllocations', 'Trade.Exercise', 'OneStepPhysicalExercise'],
        'ai_users': ['sender_ai', 'receiver_ai'],
        'mandatory_clearing_les': True,
    }

    users = {'sender': 'bankAdapi1',
             'receiver': 'bankBdapi1',
             'broker': 'brokerAbr1',
             'enduser': 'enduserAeut1',
             'sender_ai': 'bankAdapi2',
             'receiver_ai': 'bankBdapi2',}

    @gen_curried_tests(senderLE=['A_MC', 'A_NMC'], receiverLE=['B_MC'], manualFlag=[None, False, True],
        sendToEU=[False, True], path=paths)
    def testDirect(self, senderLE, receiverLE, manualFlag, sendToEU, path):
        if sendToEU:
            # B_MC is set up so that B_MC + EUA_MC = MC, B_MC + EUA_NMC = NMC.
            # A_MC is MC with anyone. Here we use bank B as the sender.
            sender, receiver = self.receiver, self.enduser
            sender.bic, receiver.bic = receiverLE, senderLE
        else:
            sender, receiver = self.sender, self.receiver
            sender.bic, receiver.bic = senderLE, receiverLE
        self.path = path

        self.setRCP(sender, receiver)
        with SetDFData(self):
            deal = CompleteDirectDeal(sender, receiver, self.path,
                    **self.extArgs({'override': self.override(manualFlag)}))
            self.assertMandatoryClearing(sender, receiver, deal['sender'], manualFlag)

    manualFlagCases = make_test_cases(
        fields=['hasInitialManualFlag', 'amendFlag'],
        cases=[
               # Set final flag = !final DCO eligibility; set initial flag = DCO so we test inverting manual flag as well.
               ( True,                  'set', ),
               # No initial flag; set final flag = !DCO.
               ( False,                 'set', ),
               # Remove flag from swdml; set initial flag = !DCO which the trade should use.
               ( True,                  'remove', ),
               # No initial flag; remove flag from swdml; trade should use DCO eligibility.
               ( False,                 'remove', ),
               ])
    @gen_curried_tests(place=['affirm', 'pullAffirm', 'biamend'],
                       manualFlagCase=manualFlagCases,
                       initialEligible=[False, True],
                       amendEligible=[False, True], path=paths)
    def testDirectAmendment(self, place, manualFlagCase, initialEligible, amendEligible, path):
        self.path = path
        if path == cds_path and place == 'biamend':
            return # CDS doesn't support post trade events

        self.sender.bic, self.receiver.bic = 'A_MC', 'B_MC'
        self.setRCP(self.sender, self.receiver)
        hasInitialManualFlag, amendFlag = manualFlagCase

        finalEligible = not initialEligible if amendEligible else initialEligible
        if amendFlag == 'set':
            finalManualFlag = not finalEligible
            if hasInitialManualFlag:
                initialManualFlag = not finalManualFlag
            else:
                initialManualFlag = None
            finalExpected = finalManualFlag
        elif amendFlag == 'remove':
            finalManualFlag = None
            if hasInitialManualFlag:
                initialManualFlag = not finalEligible
                finalExpected = initialManualFlag
            else:
                initialManualFlag = None
                finalExpected = finalEligible
        initialExpected = initialManualFlag if initialManualFlag is not None else initialEligible


        def override(swdml):
            swdml = self.override(initialManualFlag)(swdml)
            swdml = self.setEligible(swdml, initialEligible)
            return swdml

        def amendOverride(swdml):
            swdml = self.setManualFlag(swdml, finalManualFlag)
            swdml = self.setEligible(swdml, finalEligible)
            # Change notional to see if this makes MC to be calculated erroneously.
            swdml = SetValues(swdml, xpath_Notional, '7418880')
            return swdml

        def afterSubmitCheck(who, dvh, **kwargs):
            # Check MC value is correct directly after submitting
            self.assertMandatoryClearing(who, None, dvh, initialExpected)
            return dvh

        def afterSubmitPullAffirm(who, dvh, swdml, **kwargs):
            afterSubmitCheck(who, dvh)  # assert MC
            dvh = who.DealPull(dvh)
            return who.DealAffirm(dvh, amendOverride(swdml), PrivateData(), 'By pyapi')

        def affirmWithSwdml(who, dvh, swdml):
            return amendOverride(swdml)

        with SetDFData(self):
            kwargs = {'override': override, 'afterSubmit': afterSubmitCheck}
            if place == 'pullAffirm':
                kwargs['afterSubmit'] = afterSubmitPullAffirm
            if place == 'affirm':
                kwargs['affirmWithSwdml'] = affirmWithSwdml
            deal = CompleteDirectDeal(self.sender, self.receiver, self.path, **self.extArgs(kwargs))

            if place == 'biamend':
                # don't use extArgs - reporting data already added on submission
                deal = CompleteAmendment(self.sender, self.receiver, deal['sender'], '', override=amendOverride)

            self.assertMandatoryClearing(self.sender, self.receiver, deal['sender'], finalExpected)


    @gen_curried_tests(senderLE=['A_MC', 'A_NMC'], receiverLE=['B_MC'],
                       manualFlag=[None, False, True], path=paths)
    def testAllocations(self, senderLE, receiverLE, manualFlag, path):
        self.path = path
        self.sender.bic, self.receiver.bic = senderLE, receiverLE
        allocations = [{}] * 2
        self.setRCP(self.sender, self.receiver)
        with SetDFData(self):
            deal = CompleteDirectDeal(self.sender, self.receiver, self.path,
                    **self.extArgs({'override': self.override(manualFlag),
                                    'allocations': allocations}))
            # If manualFlag is None, flag on parent trade is defaulted
            # to False rather than calculated.
            self.assertMandatoryClearing(self.sender, self.receiver, deal['sender'], False if manualFlag is None else manualFlag)
            for alloc in allocations:
                dvh = self.sender.waitFor({'contractState': 'New-Allocation', 'newStateStr': 'Released',
                        'swAllocatedParentTradeId': deal['dealId']})['dvh']
                if manualFlag is not None:
                    # FIXME: Child trade is not inheriting manual flag
                    continue
                self.assertMandatoryClearing(self.sender, self.receiver, dvh, manualFlag)


    @gen_curried_tests(senderLE=['A_MC', 'A_NMC'], receiverLE=['B_MC'],
                       manualFlag=[None, False, True])
    def testBrokered(self, senderLE, receiverLE, manualFlag):
        self.path = '{{sample_trades/valid/swbml/4.2/SingleCurrencyInterestRateSwap/IRS_CFTC_POSITIVE.xml.swbml.xml}}'
        self.sender.bic, self.receiver.bic = senderLE, receiverLE
        self.setRCP(self.sender, self.receiver)
        def affirmWithSwdml(who, dvh, swdml):
            # Do manual flag setting on affirm, because:
            # "MCF_2.2.11_05 An IDB/SEF submitting a trade through the API will not be able to specify
            # the Mandatory Clearing flag"
            if manualFlag is not None:
                swdml = self.setManualFlag(swdml, manualFlag)
            return swdml
        with SetDFData(self, brokered=True):
            deal = CompleteBrokeredDeal(self.broker, self.sender, self.receiver, self.path,
                    override=self.override(), affirmWithSwdml=affirmWithSwdml)
            self.assertMandatoryClearing(self.sender, self.receiver, deal['receiverA'], manualFlag)


    @gen_curried_tests(senderLE=['A_MC', 'A_NMC'], receiverLE=['B_MC'], oneStep=[False, True],
                       manualFlag=[None, False, True])
    def testSwaptionExercise(self, senderLE, receiverLE, oneStep, manualFlag):
        self.path = '{{sample_trades/valid/swdml/4.2/Swaption/o_SWAPTION_USD_BUY_PAYERS.xml.swdml.xml}}'

        pExercise = GetPhysicalExerciseXml(self.sender, oneStep=oneStep)

        self.sender.bic, self.receiver.bic = senderLE, receiverLE
        self.setRCP(self.sender, self.receiver)
        with SetDFData(self):
            deal = CompleteDirectDeal(self.sender, self.receiver, self.path,
                **self.extArgs({'override': self.override(manualFlag)}))
            deal = CompleteSwaptionExercise(self.sender, self.receiver, deal['sender'], pExercise)
            if oneStep:
                n = self.sender.waitFor({'productType': 'IRS', 'majorVer': 1,
                                         'contractState': 'New', 'newStateStr': 'Released',
                                         'linkId': deal['dealId']})
            else:
                swdml = self.sender.DealGetUnderlyingDealSWDML(self.swdmlVersion, deal['sender'])
                self.sender.pd.swTradingBookId = self.sender.books[0]
                n = CompleteUnderlyingDeal(self.sender, self.receiver, deal['sender'], swdml)
                n['dvh'] = n['sender']
            self.assertMandatoryClearing(self.sender, self.receiver, n['dvh'])


    @gen_curried_tests(senderLE=['A_MC', 'A_NMC'], receiverLE=['B_MC'], manualFlag=[None, False, True])
    @disabled('Mandatory clearing - CDS disabled pending mock CH setup')
    def testMatching(self, senderLE, receiverLE, manualFlag):
        sender, receiver = self.sender_ai, self.receiver_ai
        sender.bic, receiver.bic = senderLE, receiverLE
        self.path = cds_path

        self.setRCP(sender, receiver)
        with SetDFData(self):
            notional = self._generateNotional()
            def overrideA(swdml):
                swdml = self.override(manualFlag)(swdml)
                swdml = self._mungeNotional(swdml, notional)
                return swdml
            kwargs = self.extArgs({'override': overrideA})
            deal_a = CompleteDirectDeal(sender, receiver, self.path, **kwargs)
            def overrideB(swdml):
                swdml = self.override(manualFlag)(swdml)
                swdml = self._mungeFn(swdml, notional)
                return swdml
            kwargs = self.extArgs({'override': overrideB}, makeId=False)
            deal_b = CompleteDirectDeal(receiver, sender, self.path, **kwargs)
            deal = CompleteSubmittedMatchDeal(sender, receiver, deal_a, deal_b)

            if manualFlag is None and sender.bic.endswith('_MC') and receiver.bic.endswith('_MC'):
                # FIXME: MC flag isn't calculated for this case.
                return
            self.assertMandatoryClearing(sender, receiver, deal['sender'], manualFlag)


if __name__ == "__main__":
    PyAPITestProgram()
