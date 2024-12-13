"""API test script for MWDEV 38638 - Check SWDML validation for EIS Emerging Master between Notice Periods and OET Electing Parties"""

from pyapi.util import PyAPITestCase, PyAPITestProgram, AssertAPIErrorIf
from pyapi.swxml import SetAttribute
from pyapi.deal import CompleteDirectDeal
from test_common import make_test_cases, gen_curried_tests
from swig_pyapi import *

class TestMWDEV38638(PyAPITestCase):

    community_id = 134
    users_config = {'mcas': ['Equity Index Swap']}
    users = {'receiverA': 'bankAdapi1',
             'receiverB': 'bankBdapi1'}

    # Error Messages
    ERRINCONSISTENCY = 'noticePeriod parties are not consistent'
    ERRNOTSAMEELECTING = 'values must not be the same'
    ERRNOTSAMENOTICE = 'noticePeriod parties are not different'
    ERRINVALIDELECTING = 'is not a valid value for Electing Party'

    cases = make_test_cases(
            fields=['override', 'shouldfail', 'errorMsg'],
            cases = [('removeElectingPtyAOnly', True, ERRINCONSISTENCY),
                     ('removeElectingPtyBOnly', True, ERRINCONSISTENCY),
                     ('removeNoticePeriodPtyAOnly', True, ERRINCONSISTENCY),
                     ('removeNoticePeriodPtyBOnly', True, ERRINCONSISTENCY),
                     ('removeBothElectingPties', True, ERRINVALIDELECTING),
                     ('removeBothNoticePeriods', True, ERRINCONSISTENCY),
                     ('removeBothPtyA', False, None),
                     ('removeBothPtyB', False, None),
                     ('removeElectingAAndNoticeB', True, ERRINCONSISTENCY),
                     ('removeElectingBAndNoticeA', True, ERRINCONSISTENCY),
                     ('alterElectingPtyB', True, ERRNOTSAMEELECTING),
                     ('alterElectingPtyA', True, ERRNOTSAMEELECTING),
                     ('alterNoticePeriodA', True, ERRNOTSAMENOTICE),
                     ('alterNoticePeriodB', True, ERRNOTSAMENOTICE)])

    # Case 1: Remove Electing Party A
    removeElectingPtyAOnly = {'//fpml:swEarlyTerminationElectingParty[1]': None}

    # Case 2: Remove Electing Party B
    removeElectingPtyBOnly = {'//fpml:swEarlyTerminationElectingParty[2]': None}

    # Case 3: Remove Notice Period Party A
    removeNoticePeriodPtyAOnly = {'//fpml:noticePeriod[1]': None}

    # Case 4: Remove Notice Period Party B
    removeNoticePeriodPtyBOnly = {'//fpml:noticePeriod[2]': None}

    # Case 5: Remove both Electing Parties
    removeBothElectingPties = {'//fpml:swEarlyTerminationElectingParty[1]': None,
                               '//fpml:swEarlyTerminationElectingParty[2]': None}

    # Case 6: Remove both Notice Periods
    removeBothNoticePeriods = {'//fpml:noticePeriod[1]': None,
                               '//fpml:noticePeriod[2]': None}

    # Case 7: Remove Electing Party A and Notice Period A
    removeBothPtyA = {'//fpml:noticePeriod[1]': None,
                      '//fpml:swEarlyTerminationElectingParty[1]': None}

    # Case 8: Remove Electing Party B and Notice Period B
    removeBothPtyB = {'//fpml:noticePeriod[2]': None,
                      '//fpml:swEarlyTerminationElectingParty[2]': None}

    # Case 9: Remove Electing Party A and Notice Period B
    removeElectingAAndNoticeB = {'//fpml:noticePeriod[1]': None,
                                 '//fpml:swEarlyTerminationElectingParty[2]': None}

    # Case 10: Remove Electing Party B and Notice Period A
    removeElectingBAndNoticeA = {'//fpml:noticePeriod[2]': None,
                                 '//fpml:swEarlyTerminationElectingParty[1]': None}

    # Case 11: Alter Electing Party B @href same as Electing Party A @href
    def alterElectingPtyB(self, swdml):
        swdml = SetAttribute(swdml, '//fpml:swEarlyTerminationElectingParty[2]', 'href', 'partyA')
        return swdml

    # Case 12: Alter Electing Party A @href same as Electing Party B @href
    def alterElectingPtyA(self, swdml):
        swdml = SetAttribute(swdml, '//fpml:swEarlyTerminationElectingParty[1]', 'href', 'partyB')
        return swdml

    # Case 13: Alter Notice Period Party A @href same as Notice Period Party B @href
    def alterNoticePeriodA(self, swdml):
        swdml = SetAttribute(swdml, '//fpml:noticePeriod[1]/fpml:noticeParty', 'href', 'partyB')
        return swdml

    # Case 14: Alter Notice Period Party B @href same as Notice Period Party A @href
    def alterNoticePeriodB(self, swdml):
        swdml = SetAttribute(swdml, '//fpml:noticePeriod[2]/fpml:noticeParty', 'href', 'partyA')
        return swdml

    @gen_curried_tests(case=cases)
    def testMWDEV38638SWDML(self, case):
        path ='{{sample_trades/valid/swdml/4.9/Equity_Index_Swap/4.9_EIS_EmergingIndustry_NoticePeriodBoth.xml.swdml.xml}}'
        override, shouldfail, errorMsg = case
        override = getattr(self, override)

        with AssertAPIErrorIf(shouldfail, specifics=errorMsg):
            CompleteDirectDeal(self.receiverA, self.receiverB, path, override=override, submitOnly=True)

if __name__ == "__main__":
    PyAPITestProgram()
