from pyapi.util import *
from pyapi.deal import *
from pyapi.swxml import Parse
from test_common import *

sender_only = ':SENDER:'
receiver_only = ':RECEIVER:'

# Selection of products is based on current revision of
# docs/specification/Cross Asset/NonStandardDefaultApi/NonStandardDefaults.doc
# Equity ones commented out until I sort out the agreements etc (and they migrate to the various copies
# of dev).

# entries that start with "sender_only +" or "receiver_only +" are specific to that side.
tradesAndExpectedResults = {
    '4.2/SingleCurrencyInterestRateSwap/42fixedNotional_fixedRate_floatNotional': {'Amortising': 'true'},
    '4.2/Swaption/SWAPTION_INR_CASH_NONDELIV_4.2':                                {'Premium Payment Holidays': 'GBLO; USNY'},
    '4.9/Equity_Share_Option/4.9_ESO_TKY_WithIndependentAmount':                  {'DC Required': 'true',
                                                                                   'DC Offshore Cross': 'false',
                                                                                   'Independent Amount Reason': 'Independent Amount',
                                                                                   'Independent Amount Required': 'true'},
    '4.9/Equity_Index_Option/4.9_EIO_EUR':                                        {'Basis': '45.00',
                                                                                   'Averaging Enabled': 'true',
                                                                                   'Averaging End Date': '08 Feb 2013',
                                                                                   'Averaging Start Date': '21 Dec 2009',
                                                                                   'Implied Level': '4590.00',
                                                                                   'Hedge Level': '4545.00',
                                                                                   'Valuation Date Convention': 'FOLL'},
    '4.9/Share_Variance_Swap/4.9_SVS_AEJ':                                        {},
    '4.9/Index_Variance_Swap/4.9_IVS_GBP_VarCap':                                 {'Futures Price Valuation': 'true',
                                                                                   'Variance Cap': 'true',
                                                                                   'Total Volatility Cap': '30.00',
                                                                                   'Total Variance Cap': '900.00'},
    '4.2/FRA/o_FRA_AUD_VANILLA_PAY':                                              {},
    '4.2/CapFloor/o_FLOOR_CAD_SELL':                                              {'Adjust Float Start Date': 'false'},
    '4.2/ZC_Inflation_Swap/4_ZCIS023':                                            {'Adjust Fixed Final Roll End': 'true',
                                                                                   'Adjust Final Roll End': 'true',
                                                                                   'Have Break': 'true',
                                                                                   receiver_only + 'Break Calc Agent B': 'As Specified in Master Agreement',
                                                                                   sender_only + 'Break Calc Agent A': 'As Specified in Master Agreement',
                                                                                   'Break Expiry Time': '12noon',
                                                                                   'Break Location': 'BEBR',
                                                                                   'Break Offset From Swap': 'false',
                                                                                   receiver_only + 'Break Option B': 'OM',
                                                                                   sender_only + 'Break Option A': 'OM',
                                                                                   'Break Quotation': 'Mid',
                                                                                   'Break Settlement': 'Cash Price',
                                                                                   'Break Source': 'Reference Banks',
                                                                                   'Break Style': 'Standard',
                                                                                   'Break Expiration Date': '-8',
                                                                                   'Break Valuation Date': '-1',
                                                                                   'Break Earliest Time': '8am',
                                                                                   'Break Valuation Time': '9am'},
    '3.0/FRA/FRA_Alloc_IANonProrate_NoZeroes':                                    {'Allocated': 'true',
                                                                                   'Alloc Indep Amount Prorate': 'false',
                                                                                   'Independent Amount Percentage': '0.0009',
                                                                                   receiver_only + 'Independent Amount Direction B': 'Pay'},
    '3.0/CapFloor/CAPFLOOR_Alloc_IANonProrate_NoZeroes':                          {'Float Day Basis': 'ACT/360',
                                                                                   'Allocated': 'true',
                                                                                   'Alloc Indep Amount Prorate': 'false',
                                                                                   'Independent Amount Percentage': '0.0080',
                                                                                   receiver_only + 'Independent Amount Direction B': 'Pay'}, # receiver only
    '4.2/ZC_Inflation_Swap/3_ZCIS006':                                            {'Interpolation Method': 'Linear',
                                                                                   'Adjust Fixed Final Roll End': 'true',
                                                                                   'Fixed Convention': 'FOLL',
                                                                                   'Adjust Final Roll End': 'true',
                                                                                   'Float Term Convention': 'PREC',
                                                                                   'Fixed Term Convention': 'FOLL',
                                                                                   'Inflation Lag': '6m',
                                                                                   'Additional Payment 1': 'true',
                                                                                   'Independent Amount Currency': 'USD',
                                                                                   receiver_only + 'Independent Amount Direction B': 'Pay', # reveiver only
                                                                                   'Index Final': 'Apr 2012',
                                                                                   'Index Initial': 'Apr 2009',
                                                                                   'Independent Amount Percentage': '',
                                                                                   'Float Convention': 'PREC',
                                                                                   'Initial Index Level': '2.555555',
                                                                                   'Indep Amount Date Required': 'true',
                                                                                   'Have Break': 'true',
                                                                                   'Related Bond': 'TEMP_ISIN',
                                                                                   'Break Expiry Time': '9pm',
                                                                                   'Break Valuation Date': '-3',
                                                                                   'Break Earliest Time': '11am',
                                                                                   'Break Settlement': 'Zero Coupon Yield - Adjusted',
                                                                                   'Break Expiration Date': '-2',
                                                                                   'Break Source': 'ISDA Source',
                                                                                   sender_only + 'Break Calc Agent A': 'Non-Exercising Party', # sender only
                                                                                   receiver_only + 'Break Calc Agent B': 'Non-Exercising Party', # receiver only
                                                                                   'Break Location': 'RUMO',
                                                                                   'Break Offset From Swap': 'false',
                                                                                   'Break Style': 'Standard',
                                                                                   sender_only + 'Break Option A': 'OUO', # sender only
                                                                                   receiver_only + 'Break Option B': 'OUM', # receiver only
                                                                                   'Break Quotation': 'Ask',
                                                                                   'Break Valuation Time': '10pm'},
    '4.9/Index_Variance_Swap/4.9_IVS_EUR1':                                       {'Expected N Holidays': '165',
                                                                                   'Exchange Holidays': '27 Aug 2007; 24 Dec 2007; 25 Dec 2007; 26 Dec 2007; 01 Jan 2008; 21 Mar 2008; 24 Mar 2008; 01 May 2008; 05 May 2008; 26 May 2008; 25 Aug 2008',
                                                                                   'Futures Price Valuation': 'false',
                                                                                   'Related Exchange': 'LIF',
                                                                                   'Initial Is Closing': '4750.00',
                                                                                   'Related Holiday Centre Desc': 'LIF',
                                                                                   'Independent Amount Required': 'true',
                                                                                   'Independent Amount Reason': 'Independent Amount',
                                                                                   'Initial Closing Or Currency': '-',
                                                                                   'Expected N': '378'},
    '3.0/OIS/OIS_Alloc_IAProrate':                                                {'Allocated': 'true',
                                                                                   'Alloc Indep Amount Prorate': 'false',
                                                                                   'Independent Amount Percentage': '0.0010',
                                                                                   receiver_only + 'Independent Amount Direction B': 'Pay'},  # OIS now have breaks.
    '4.2/OIS/o_OIS_GBP_VANILLA_PAY':                                              {},
    '4.2/Cross_Currency_Basis_Swap/4_XBS_004' :                                   {'Additional Payment 1': 'true',
                                                                                   'Additional Payment 2': 'true',
                                                                                   'Additional Payment 3': 'true',
                                                                                   'Additional Payment 4': 'true',
                                                                                   'Additional Payment 5': 'true',
                                                                                   'Additional Payment 6': 'true',
                                                                                   'Adjust Final Roll End': 'false',
                                                                                   'Adjust Final Roll End 2': 'false',
                                                                                   'Compounding Method 2': 'S',
                                                                                   'Final Exchange': 'false',
                                                                                   'Final Exchange Currency 1': '',
                                                                                   'Final Exchange Currency 2': '',
                                                                                   'Final Exchange Date': '',
                                                                                   'Final Exchange Notional 1': '',
                                                                                   'Final Exchange Notional 2': '',
                                                                                   'Fixing Days Offset': '-4',
                                                                                   'Fixing Days Offset 2': '-4',
                                                                                   'Fixing Holiday Centres': 'BRBD; CZPR',
                                                                                   'Fixing Holiday Centres 2': 'DKCO; ITRO',
                                                                                   'Float Convention': 'PREC',
                                                                                   'Float Convention 2': 'FOLL',
                                                                                   'Float Term Convention': 'PREC',
                                                                                   'Float Term Convention 2': 'FOLL',
                                                                                   'Have Break': 'true',
                                                                                   'Indep Amount Date Required': 'true',
                                                                                   'Independent Amount Amount': '2750424.88',
                                                                                   'Independent Amount Currency': 'EUR',
                                                                                   'Initial Exchange': 'false',
                                                                                   'Initial Exchange Currency 1': '',
                                                                                   'Initial Exchange Currency 2': '',
                                                                                   'Initial Exchange Date': '',
                                                                                   'Initial Exchange Notional 1': '',
                                                                                   'Initial Exchange Notional 2': '',
                                                                                   'Payment Lag': '5',
                                                                                   'Payment Lag 2': '2',
                                                                                   'Reset In Arrears': 'true',
                                                                                   'Reset In Arrears 2': 'true',
                                                                                   'Adjust Float Start Date': 'true',
                                                                                   'Adjust Float Start Date 2': 'true',
                                                                                   'Break Expiry Time': '9pm',
                                                                                   'Break Style': 'Unadjusted',
                                                                                   'Break Earliest Time': '1pm',
                                                                                   'Break Settlement': 'Cash Price - Alternate Method',
                                                                                   'Break Expiration Date': '-2',
                                                                                   'Break Valuation Date': '-1',
                                                                                   'Break Offset From Swap': 'true',
                                                                                   'Break Override': 'false',
                                                                                   'Break Source': 'Reference Banks',
                                                                                   sender_only + 'Break Calc Agent A': 'Joint',
                                                                                   receiver_only + 'Break Calc Agent B': 'Joint',
                                                                                   'Break Cash Settle Ccy': 'CZK',
                                                                                   'Break Location': 'ITMI',
                                                                                   sender_only + 'Break Option A': 'OUM',
                                                                                   receiver_only + 'Break Option B': 'OUO',
                                                                                   'Break Quotation': 'Bid',
                                                                                   'Break Valuation Time': '12noon'},
    '4.2/Single_Currency_Basis_Swap/06_42_Regression_23150' :                     {},
    '4.2/Cross_Currency_IRS/XCCY_IRS_PLN_USD' :                                   {'Additional Payment 1': 'true',
                                                                                   'Additional Payment 2': 'true',
                                                                                   'Additional Payment 3': 'true',
                                                                                   'Break 1st Date Tenor': '7y',
                                                                                   'Break Frequency': '1y',
                                                                                   'First Fixing Days Offset 2': '-2',
                                                                                   'First Fixing Holiday Centres 2': 'GBLO; USNY',
                                                                                   'First Fixing Different 2': 'true'},
    '4.2/Cross_Currency_Basis_Swap/o_XCCY_BASIS_DKK_VS_IDR_NONMTM_SWDML' :        {'Settlement Rate Option 2': '',
                                                                                   'Valuation Date Hol Centres 2': 'IDJA; SGSI',
                                                                                   'Valuation Days Offset 2': '-2',
                                                                                   'Settlement Currency 2': '',
                                                                                   'Non Deliverable 2': 'false',
                                                                                   'Float Day Basis 2': 'ACT/360'},
    '4.2/Cross_Currency_IRS/XCCYIRS_Non_MTM_HKD_JPY_vanilla' :                    {}
    # IA summation problem        ['3.0/SingleCurrencyInterestRateSwap/IRS_Alloc_IANonProrate_NoZeroes', {}],
    # IA summation problem        ['3.0/Swaption/SWAPTION_Alloc_IANonProrate_NoZeroes', {}],
    # No docs sub type is configured for LE pair 'ONBBKLEA1,ONBEULEA1' for docs type 'AEJ Master'     ['4.9/Equity_Index_Swap/4.9_EIS_HKD_SyntheticCrossCCY', {}],
    #  [The calculated Equity Holiday Centres: NYSE does not match submitted Equity Holiday Centres: NMS; NYSE]"  ['4.6/Equity_Share_Swap/4.6_US2009ESWwithadditionaldetailsDCAvg', {}],
    #Invalid DocsSubType. Submitted value: 2006 ISDA. The supplied master confirmation type does not exist between the two parties.]"       ['4.7/Equity_Index_Option/4.7_EIO_AUS_cashsettledcrossccyequity1', {}]
    }

class TestBug40942(PyAPITestCase):

    community_id = 83
    users_config = {
        'attributes': {'IndependentAmount': 'T'},
        'participant_attributes': {'Amortising': 'T'},
        'mcas': ['All'],
        'skip_mca_docs': ['Japanese Master.2008 ISDA'],
        'permissions': ['BreakOverride.Enter', 'NonDeliverable']
    }
    users = {'sender': 'bankAdapi1', # ONBBankA
             'receiver': 'enduserAeut1'} # ONBenduserA

    def _checkResult(self, mismatchXml, fileName, expected, user):
        # Build a dict of the returned mismatch items from the XML
        actual = {}
        xml = Parse(mismatchXml)
        for row in xml.xpath("misMatchRow"):
            name = row.xpath("string(swTemplateFieldName)")
            value = row.xpath("string(swTemplateFieldSubmission)")
            actual[name] = value

        # Make a copy of the expected set, adding only those fields relevant to that side
        check_expected = {}
        for field, expected_value in expected.items():
            if user == self.sender and field.startswith(sender_only):
                check_expected[field[len(sender_only):]] = expected_value
            elif user == self.receiver and field.startswith(receiver_only):
                check_expected[field[len(receiver_only):]] = expected_value
            elif not (field.startswith(sender_only) or field.startswith(receiver_only)):
                check_expected[field] = expected_value

        self.assertEqual(actual, check_expected)

    @gen_curried_tests(fileName=tradesAndExpectedResults)
    def testCheckMismatches(self, fileName):
        self.maxDiff = None
        expected = tradesAndExpectedResults[fileName]
        swdml = '{{sample_trades/valid/swdml/' + fileName + '.xml.swdml.xml}}'
        deal = CompleteDirectDeal(self.sender, self.receiver, swdml, submitOnly=True)
        # Find values different from default (sender)
        self._checkResult(self.sender.QueryDefaultMisMatch(deal['sender']), fileName, expected, self.sender)
        # receiver picks up and affirms (auto-released)
        # Bug 41052 - also check that the receiver sees the same mismatches
        self._checkResult(self.receiver.QueryDefaultMisMatch(deal['receiver']), fileName, expected, self.receiver)

if __name__ == "__main__":
    PyAPITestProgram()
