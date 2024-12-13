from pyapi.util import *
from pyapi.swxml import PrivateData
from pyapi.deal import CompleteBrokeredDeal
from test_common import *

class TestCreditBrokerage(PyAPITestCase):

    users = { 'broker'    : 'bug45717_broker',
              'receiverA' : 'bug45717_party_A',
              'receiverB' : 'bug45717_party_B' }

    # Test data, left to right:
    # cieA:         Set ClearIfEligible flag for party A on Affirm
    # cieB:         Set ClearIfEligible flag for party B on Affirm
    # clears:       Whether the deal clears
    # cieA_release: Set ClearIfEligible flag for party A on Release
    # cieB_release: Set ClearIfEligible flag for party B on Release
    cases = make_test_cases(
        fields=['cieA', 'cieB', 'clears', 'cieA_release', 'cieB_release'],
        cases=[### All clearing cases ###
               # D2D affirmation credit trades no longer clear
               (True,  True,  False,  None,  None),
               (True,  True,  False,  True,  True),
               (False, True,  False,  True,  None),
               (True,  False, False,  None,  True),

               ### All non clearing cases ###
               (False, False, False, None,  None),
               (True,  False, False, None,  None),
               (False, True,  False, None,  None),
               (True,  True,  False, None,  False),
               (True,  True,  False, False, None)])

    @gen_curried_tests(case=cases)
    def testCreditBrokerage(self, case):
        cieA, cieB, clears, cieA_release, cieB_release = case
        def my_pd(who, dvh, func, on_affirm, on_release):
            # Pickup/Affirm with ClearIfEligible set as per the test case
            if on_affirm is not None and func == who.DealAffirm:
                return PrivateData(swClearIfEligible=on_affirm)
            if on_release is not None and func == who.DealRelease:
                return PrivateData(swClearIfEligible=on_release)
            return PrivateData()

        self.receiverA.pd = lambda who, dvh, func: my_pd(who, dvh, func, cieA, cieA_release)
        self.receiverB.pd = lambda who, dvh, func: my_pd(who, dvh, func, cieB, cieB_release)

        path = '{{sample_trades/valid/swbml/4.6/CDS_Index/SwBML4-6_CDSIndex_CreditBrokerageTestDeal.xml.swbml.xml}}'
        deal = CompleteBrokeredDeal(self.broker, self.receiverA, self.receiverB, path)
        if clears:
            for who in self.receiverA, self.receiverB:
                who.waitFor({'dealId':deal['dealId'], 'newStateStr':'SentForClearing'})


if __name__ == "__main__":
    PyAPITestProgram()
