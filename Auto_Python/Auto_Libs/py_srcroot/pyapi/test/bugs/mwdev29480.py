"""API test script for MWDEV 29480 - Check different behaviors between 'Intermediate Exchange' and 'Mark-To-Market' for XCBS in SWBML and SWDML"""

from pyapi.util import PyAPITestCase, PyAPITestProgram, AssertAPIErrorIf
from pyapi.deal import CompleteDirectDeal, CompleteBrokeredDeal
from test_common import make_test_cases, gen_curried_tests
from swig_pyapi import *

class TestMWDEV29480(PyAPITestCase):

    community_id = 133
    users = {'broker'  : 'brokerAbr1',
             'receiverA': 'bankAdapi1',
             'receiverB': 'bankBdapi1'}

    cases = make_test_cases(
            fields=['override', 'shouldfail', 'errorMsg'],
            cases = [('alterIntermediateExchangeT', False, None),
                     ('alterIntermediateExchangeF', True, 'Intermediate Exchange must have the same value as Mark-to-Market')])

    alterIntermediateExchangeT = {'//fpml:swapStream[1]//fpml:intermediateExchange': 'true',
                                  '//fpml:swapStream[2]//fpml:intermediateExchange': 'true'}

    alterIntermediateExchangeF = {'//fpml:swapStream[1]//fpml:intermediateExchange': 'false',
                                  '//fpml:swapStream[2]//fpml:intermediateExchange': 'false'}

    @gen_curried_tests(case=cases)
    def testMWDEV29480SWDML(self, case):
        path ='{{sample_trades/valid/swdml/4.2/Cross_Currency_Basis_Swap/bug31622.xml.swdml.xml}}' # SWDML for XCBS
        override, shouldfail, errorMsg = case
        override = getattr(self, override)

        with AssertAPIErrorIf(shouldfail, specifics=errorMsg):
            CompleteDirectDeal(self.receiverA, self.receiverB, path, override=override, submitOnly=True)

    @gen_curried_tests(case=cases)
    def testMWDEV29480SWBML(self, case):
        path ='{{sample_trades/valid/swbml/4.2/Cross_Currency_Basis_Swap/bug39716.xml.swbml.xml}}' # SWBML for XCBS
        override, shouldfail, errorMsg = case
        override = getattr(self, override)

        with AssertAPIErrorIf(shouldfail, specifics=errorMsg):
            CompleteBrokeredDeal(self.broker, self.receiverA, self.receiverB, path, override=override, submitOnly=True)

if __name__ == "__main__":
    PyAPITestProgram()
