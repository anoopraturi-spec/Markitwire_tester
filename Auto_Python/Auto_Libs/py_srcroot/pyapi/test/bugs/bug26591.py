"""Unit test for bug 26591"""

from pyapi.util import *
from pyapi.swxml import PrivateData, SaveXml, GetValue
from pyapi.deal import CompleteDirectDeal, CompleteSwaptionExercise, CompleteSwaptionPhysicalExercise
from pyapi.mwxml.mwExercise import GetPhysicalExerciseXml
from test_common import *


swaption_cases = make_test_cases(
    fields=[  'sender',  'receiver', 'exerciser', 'failer' ],
    cases=[ ( 'fail',    'success',  'success',   'fail'  ),
            ( 'fail',    'success',  'fail',      'fail'  ),
            ( 'success', 'fail',     'success',   'fail'  ),
            ( 'success', 'fail',     'fail',      'fail'  ),])

allocation_cases = make_test_cases(
    fields=[  'sender',  'receiver', 'failer' ],
    cases=[ ( 'fail',    'success',  'fail'  ),
            ( 'success', 'fail',     'fail'  ),])


# MWDEV-16922 - SW_DealGetVersionHandle returns incorrect DVH for failed autorelease swaption exercise
class TestBug26591(PyAPITestCase):

    community_id = 30
    users_config = {
        'permissions': ['OneStepPhysicalExercise', 'Trade.Exercise', 'Trade.AffirmAllocations']
    }
    users = {'failAutoReleaser': 'bankAdapi1',
             'successAutoReleaser': 'bankBdapi1'}

    def _getPD(self, failer):
        def getPD(who, dvh, func):
            if who == failer and func == who.DealRelease:
                return PrivateData(swAdditionalField={'sequence': 22, 'text': 1})
            else:
                return PrivateData(who)
        return getPD

    @gen_curried_tests(case=swaption_cases)
    def testSwaptionExercise(self, case):
        sender, receiver, exerciser, failer = [getattr(self, user + 'AutoReleaser') for user in case]

        # Run a swaption to completion
        path = '{{sample_trades/valid/swdml/3.0/Swaption/SWAPTION_USD_BUY_PAYERS.xml.swdml.xml}}'

        sender.pd = receiver.pd = self._getPD(failer)
        deal = CompleteDirectDeal(sender, receiver, path)


        if exerciser is sender:
            other = receiver
            dvh = deal['sender']
        else:
            other = sender
            dvh = deal['receiver']

        pExercise = GetPhysicalExerciseXml(exerciser, oneStep=True)
        deal = CompleteSwaptionExercise(exerciser, other, dvh, pExercise)

        # Use extra criteria linkId
        failer.waitFor({'contractState' : 'New', 'linkId': deal['dealId']})


    # MWDEV-25910 - RBS Allocation Issue
    @gen_curried_tests(case=allocation_cases)
    def testAllocation(self, case):
        # Run a swaption to completion
        sender, receiver, failer = [getattr(self, user + 'AutoReleaser') for user in case]

        path = '{{sample_trades/valid/swdml/4.2/SingleCurrencyInterestRateSwap/o_USD_VANILLA_PAY.xml.swdml.xml}}'
        allocs = [{} for i in range(3)]

        sender.pd = receiver.pd = self._getPD(failer)
        deal = CompleteDirectDeal(sender, receiver, path, allocations=allocs)

        for i in allocs:
            # The Sender/Receiver of the child allocation is 'random' (based on the side order)
            n1 = receiver.waitFor({'productType': 'IRS', 'swAllocatedParentTradeId' : deal['dealId'], 'contractState' : 'New-Allocation', 'newStateStr' : {'Sent', 'PickedUp'} })
            childId = n1['dealId']
            n2 = sender.waitFor({'dealId' : childId, 'contractState' : 'New-Allocation', 'newStateStr' : {'Sent', 'PickedUp'} })
            self.assertNotEqual(n1['newStateStr'], n2['newStateStr'])
            receiver.waitFor({'dealId' : childId, 'contractState' : 'New-Allocation', 'newStateStr' : 'Done'})
            sender.waitFor({'dealId' : childId, 'contractState' : 'New-Allocation', 'newStateStr' : 'Done'})
            if sender != failer:
                sender.waitFor({'dealId' : childId, 'contractState' : 'New-Allocation', 'newStateStr' : 'Released'})
            if receiver != failer:
                receiver.waitFor({'dealId' : childId, 'contractState' : 'New-Allocation', 'newStateStr' : 'Released'})
            failer.waitFor({'dealId' : childId, 'contractState' : 'New-Allocation'})

if __name__ == "__main__":
    PyAPITestProgram()
