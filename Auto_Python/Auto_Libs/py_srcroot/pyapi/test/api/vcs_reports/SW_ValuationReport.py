"""Test suite for requesting a valuation report"""

from pyapi.util import *
import swig_pyapi

# Good csv stream
INPUT_CSV ="""MarkitWire Trade ID,Trade Date,Underlier RIC,Valuation Date,Settlement Date,Other Cpty LE,Our Calc Amount,Other Cpty Calc. Amount,MARKIT CALC,CP Contact
83500,09-Jul-07,VOD.L,19-Sep-08,Not Specified,SwapsWire Ltd (LE),88000000,Not Received,Pending,Not Specified
83997,25-Jul-07,.DJI,19-Sep-08,Not Specified,SwapsWire Ltd (LE),91000000,Not Received,Pending,Not Specified
84877,08-Aug-07,8262.HK,19-Sep-08,Not Specified,SwapsWire Ltd (LE),10000000,Not Received,Pending,Not Specified
84878,08-Aug-07,8262.HK,19-Sep-08,Not Specified,SwapsWire Ltd (LE),99000000,Not Received,Pending,Not Specified
86902,10-Sep-07,2388.HK,24-Sep-08,Not Specified,SwapsWire Ltd (LE),56000000,Not Received,Pending,Not Specified
151244,11-Sep-08,888.L,19-Sep-08,T+2,SwapsWire Ltd (LE),75000000,Not Received,Pending,Not Specified
152744,17-Sep-08,888.L,19-Sep-08,T+2,Rusty,85000000,Cpty Submitted,Pending,Not Specified
152762,17-Sep-08,888.L,19-Sep-08,T+2,Rusty,96000000,Cpty Submitted,Pending,Not Specified
152841,17-Sep-08,888.L,19-Sep-08,T+2,Rusty,88000000,Cpty Submitted,Pending,Not Specified"""

# Bad csv stream - Missing 'Our Calc Amount'
MISSING_VCS_HEADER ="""MarkitWire Trade ID,Trade Date,Underlier RIC,Valuation Date,Settlement Date,Other Cpty LE,Other Cpty Calc. Amount,MARKIT CALC,CP Contact
83500,09-Jul-07,VOD.L,19-Sep-08,Not Specified,SwapsWire Ltd (LE),88000000,Not Received,Pending,Not Specified
83997,25-Jul-07,.DJI,19-Sep-08,Not Specified,SwapsWire Ltd (LE),91000000,Not Received,Pending,Not Specified"""

# Bad csv stream - incomplete row on line 2
BAD_ROW_SIZE ="""MarkitWire Trade ID,Trade Date,Underlier RIC,Valuation Date,Settlement Date,Other Cpty LE,Our Calc Amount,Other Cpty Calc. Amount,MARKIT CALC,CP Contact
83500,09-Jul-07,VOD.L,19-Sep-08,Not Specified,SwapsWire Ltd (LE),Not Received,Pending,Not Specified
83997,25-Jul-07,.DJI,19-Sep-08,Not Specified,SwapsWire Ltd (LE),91000000,Not Received,Pending,Not Specified"""

# Bad csv stream - invalid money value on line 2
INVALID_MONEY ="""MarkitWire Trade ID,Trade Date,Underlier RIC,Valuation Date,Settlement Date,Other Cpty LE,Our Calc Amount,Other Cpty Calc. Amount,MARKIT CALC,CP Contact
83500,09-Jul-07,VOD.L,19-Sep-08,Not Specified,SwapsWire Ltd (LE),abcd,Not Received,Pending,Not Specified
83997,25-Jul-07,.DJI,19-Sep-08,Not Specified,SwapsWire Ltd (LE),91000000,Not Received,Pending,Not Specified
84877,08-Aug-07,8262.HK,19-Sep-08,Not Specified,SwapsWire Ltd (LE),10000000,Not Received,Pending,Not Specified"""

PAST_VALUATION_DATE="""MarkitWire Trade ID,Trade Date,Underlier RIC,Valuation Date,Settlement Date,Other Cpty LE,Our Calc Amount,Other Cpty Calc. Amount,MARKIT CALC,CP Contact
83997,25-Jul-07,.DJI,19-Sep-08,Not Specified,Deutsche Bank AG London (LE),50000,Not Received,Pending,Not Specified"""

NOT_INDEX_VARIANCE_SWAP="""MarkitWire Trade ID,Trade Date,Underlier RIC,Valuation Date,Settlement Date,Other Cpty LE,Our Calc Amount,Other Cpty Calc. Amount,MARKIT CALC,CP Contact
86902,10-Sep-07,2388.HK,24-Sep-08,Not Specified,SwapsWire Ltd (LE),56000000,Not Received,Pending,Not Specified"""

BOTH_SIDE_VALUATIONS_SUBMITTED="""MarkitWire Trade ID,Trade Date,Underlier RIC,Valuation Date,Settlement Date,Other Cpty LE,Our Calc Amount,Other Cpty Calc. Amount,MARKIT CALC,CP Contact
162180,21 Oct 2008,.HSI,30 Oct 2008,T+2,Rusty,65465.00,Cpty Submitted,Pending,Not Specified"""

INVALID_TRADE_SIDE="""MarkitWire Trade ID,Trade Date,Underlier RIC,Valuation Date,Settlement Date,Other Cpty LE,Our Calc Amount,Other Cpty Calc. Amount,MARKIT CALC,CP Contact
190531,14 Oct 2008,.KS200,16 Oct 2008,T+2,Rusty,15.21,Cpty Submitted,Pending,james.clark@markit.com"""

class MySwapSwireUserWithPermissions(PyAPITestCase):
    """Test we return the correct status codes when requesting a VCS report"""

    users = { 'session' : 'onb_vcs_perm',
              'noperm'  : 'onb_vcs_noperm' }

    def TestErrorSpecifics(self, report, strTest, funcName):
        self.session.SubmitValuationReport(report)
        str = self.session.GetLastErrorSpecificsEx()
        if str.upper().find(strTest) == -1:
            if strTest <> PAST_VALUATION_DATE and str.upper().find(PAST_VALUATION_DATE) <> -1:
                raise APIError(funcName, "", -1, "GetLastErrorSpecificsEx() returned invalid error message", str.upper())

    def testInvalidTradeSide(self):
        self.TestErrorSpecifics(INVALID_TRADE_SIDE, 'INVALID TRADE SIDE', 'testInvalidTradeSide')
        self.TestErrorSpecifics(NOT_INDEX_VARIANCE_SWAP, 'NOT AN INDEX VARIANCE SWAP', 'testNotIndexVarianceSwap')
        self.TestErrorSpecifics(PAST_VALUATION_DATE, 'PAST VALUATION DATE', 'testPastValuationDate')
        self.TestErrorSpecifics(BOTH_SIDE_VALUATIONS_SUBMITTED, 'BOTH SIDE VALUATIONS', 'testBothSideValuationsSubmitted')
        # Throw if we are not able to request a VCS report
        csv = self.session.RequestValuationReport(0)
        self.session.SubmitValuationReport(INPUT_CSV)
        # Ensure we throw when a header is missing and check the return value
        for data in [ None, '', MISSING_VCS_HEADER, BAD_ROW_SIZE, INVALID_MONEY ]:
            self.assertAPIError(self.session.SubmitValuationReport, (data,), swig_pyapi.SWERR_BadParameter)

    def testInvalidDealState(self):
        pass

    def testNoSuchTradeSide(self):
        pass

    def testNotSupportedIndex(self):
        pass

    def testRequestValuationReportNoPermissions(self):
        """Run tests using user with no vcs permissions"""
        # Ensure user does not have permission to request a VCS report and check the return value
        self.assertAPIError(self.noperm.RequestValuationReport, (0,), swig_pyapi.SWERR_NotAPIPermissioned)
        # Ensure user does not have permission to submit a VCS report and check the return value
        self.assertAPIError(self.noperm.SubmitValuationReport, (INPUT_CSV,), swig_pyapi.SWERR_NotAPIPermissioned)

if __name__ == "__main__":
    PyAPITestProgram()
