"""API test script for MWDEV 36148 - Allow none of 2nd Leg Notional Value and swNovatedAmount being zero"""

from pyapi.util import PyAPITestCase, PyAPITestProgram, AssertAPIErrorIf
from pyapi.deal import CompleteDirectDeal, CompleteNovationDeal
from test_common import make_test_cases, gen_curried_tests
from swig_pyapi import *

class TestMWDEV36148(PyAPITestCase):

    paths =['{{sample_trades/valid/swdml/4.2/Cross_Currency_Basis_Swap/bug31622.xml.swdml.xml}}', # For XCBS
            '{{sample_trades/valid/swdml/4.2/Cross_Currency_IRS/XCCY_IRS_EUR_VS_USD_VANILLA.xml.swdml.xml}}'] # For XCIRS

    users = {'outgoing'  : 'mwdev36148A',
             'remaining': 'mwdev36148B',
             'incoming': 'mwdev36148C'}

    cases = make_test_cases(
            fields=['override', 'shouldfail', 'errorMsg'],
            cases = [('removeswNovAmount', False, None),
                     ('removeswNovAmountAndNovDate', True, 'Missing fpml:swNovatedAmount'),
                     ('alterNovAmountZero', False, None),
                     ('alterNovAmountMinus', True, 'amount is outside allowable range')])

    removeswNovAmount = {'//fpml:novation/fpml:swNovatedAmount': None}

    removeswNovAmountAndNovDate = {'//fpml:novation/fpml:swNovatedAmount': None,
                                   '//fpml:novation/fpml:novationDate': '2015-01-25'}

    alterNovAmountZero = {'//fpml:novation/fpml:swNovatedAmount/fpml:amount': '0'}

    alterNovAmountMinus = {'//fpml:novation/fpml:swNovatedAmount/fpml:amount': '-1'}

    @gen_curried_tests(path=paths, case=cases)
    def testMWDEV36148(self, path, case):
        override, shouldfail, errorMsg = case
        override = getattr(self, override)

        deal = CompleteDirectDeal(self.outgoing, self.remaining, path)

        with AssertAPIErrorIf(shouldfail, specifics=errorMsg):
            CompleteNovationDeal(self.outgoing, self.incoming, self.remaining, (deal['sender'], ''), override=override)

if __name__ == "__main__":
    PyAPITestProgram()
