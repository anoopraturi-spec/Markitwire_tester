#Written by hraza to cover HL MWDEV-26221.

import swig_pyapi

from datetime import date, timedelta
from pyapi.util import *
from pyapi.swxml import Parse, SetValue,GetValue, RemoveNode, GetNodes, Print, ImportFragmentAfter, ImportFragmentUnder, HasNode
from pyapi.deal import CompleteDirectDeal, CompleteAmendment

class TestMwdev26221(PyAPITestCase):
    #Forward Starting Swaps PyAPI Test Case

    community_id = 103
    users_config = {'mcas': ['Equity Index Swap']}
    users = {'sender': 'bankAdapi1',
             'receiver': 'bankBdapi1'}
    todayDate = date.today()

    def setDates(self,swdml):
        today = self.todayDate
        swdml = SetValue(swdml, 'tradeDate', today - timedelta(10))
        for prefix, value in [
                ('//fpml:returnLeg//fpml:terminationDate/', today + timedelta(10)),
                ('//fpml:interestLeg//fpml:terminationDate/', today + timedelta(15)),
                ('//fpml:returnLeg//fpml:effectiveDate/', today - timedelta(4)),
                ('//fpml:interestLeg//fpml:effectiveDate/', today - timedelta(4))]:
            swdml = SetValue(swdml, prefix+'fpml:adjustableDate/fpml:unadjustedDate', value)

        swdml = SetValue(swdml, '//fpml:valuationPriceFinal//fpml:unadjustedDate', today + timedelta(10))
        strikeDateVal = today + timedelta(5)
        swdml = ImportFragmentAfter(swdml, '//fpml:equitySwapTransactionSupplement/fpml:returnLeg/fpml:terminationDate', '''
            <strikeDate>
            <adjustableDate>
                <unadjustedDate>%s</unadjustedDate>
                <dateAdjustments>
                <businessDayConvention>FOLLOWING</businessDayConvention>
                <businessCenters>
                    <businessCenter>CBT</businessCenter>
                </businessCenters>
                </dateAdjustments>
            </adjustableDate>
            </strikeDate>
            ''' % strikeDateVal, namespace='fpml')
        return swdml

    def testMwdev26221notionalOnly(self):
        # Test scenario for when only Notional is known (Units/Price not known) for a Forward Starting Swap.
        def override(swdml):
            for field in ('netPrice', 'openUnits'):
                swdml = RemoveNode(swdml, field)
            # Tags that need to be populated as per Forward Swaps requirements for this scenario.
            swdml = SetValue(swdml, '//fpml:initialPrice/fpml:determinationMethod', 'Close')

            swdml = self.setDates(swdml)
            return swdml
        def override2(swdml):
            swdml = SetValue(swdml, '//fpml:strikeDate/fpml:adjustableDate/fpml:unadjustedDate', self.todayDate - timedelta(5))
            # if we amend a trade with date in the past we have to provide initialPrice as well as openUnits and notional
            swdml = RemoveNode(swdml, '//fpml:initialPrice/fpml:determinationMethod')
            swdml = ImportFragmentUnder(swdml, '//fpml:rateOfReturn/fpml:initialPrice', '''
                <netPrice>
                    <currency>JPY</currency>
                    <amount>1.44</amount>
                    <priceExpression>AbsoluteTerms</priceExpression>
                </netPrice>''', namespace='fpml')
            swdml = ImportFragmentAfter(swdml, '//fpml:returnLeg/fpml:underlyer/fpml:singleUnderlyer/fpml:index', '<openUnits>100</openUnits>', namespace='fpml')
            return swdml
        for fileName in [
                '4.9_EIS_PanAsia_FPV_Hedge.xml.swdml.xml',
                '4.9_EIS_AmPriv_OETA_true_OETP_Both.xml.swdml.xml'
                ]:
            path = '{{sample_trades/valid/swdml/4.9/Equity_Index_Swap/' + fileName + '}}'
            deal = CompleteDirectDeal(self.sender, self.receiver, path, override=override)
            swml = Parse(self.sender.DealGetSWML(swig_pyapi.SWML_RECOMMENDED, deal['sender']))

            self.assertEqual(GetValue(swml, '//fpml:initialPrice/fpml:determinationMethod'), 'Close')
            self.assertFalse(HasNode(swml, 'openUnits'))

            deal = CompleteAmendment(self.sender, self.receiver, deal['sender'], '', override=override2)

    def testMwdev26221unitsOnly(self):
        # Test scenario for when only Units are known (Notional/Price not known) for a Forward Starting Swap.
        def override(swdml):
            for field in ('netPrice', 'notionalAmount'):
                swdml = RemoveNode(swdml, field)
            # When Notional Amount is missing, the Notional Currency has to be provided in extensions.
            swdml = ImportFragmentAfter(swdml, '//swml:swEquitySwapDetails/swml:swFixedRateIndicator', '<swNotionalCurrency>USD</swNotionalCurrency>', namespace='swml')
            # Other tags that need to be populated as per Forward Swaps requirements for this scenario.
            swdml = SetValue(swdml, '//fpml:initialPrice/fpml:determinationMethod', 'Close')
            swdml = SetValue(swdml, '//fpml:returnLeg/fpml:notional/fpml:determinationMethod', 'StrikeDateDetermination')

            swdml = self.setDates(swdml)

            return swdml

        path = '{{sample_trades/valid/swdml/4.9/Equity_Index_Swap/4.9_EIS_AmPriv_OETA_true_OETP_Both.xml.swdml.xml}}'
        deal = CompleteDirectDeal(self.sender, self.receiver, path, override=override)
        swml = Parse(self.sender.DealGetSWML(swig_pyapi.SWML_RECOMMENDED, deal['sender']))

        self.assertEqual(GetValue(swml, '//fpml:returnLeg/fpml:notional/fpml:determinationMethod'), 'StrikeDateDetermination')
        self.assertEqual(GetValue(swml, 'swNotionalCurrency'), 'USD')
        self.assertFalse(HasNode(swml, 'notionalAmount'))

if __name__ == "__main__":
    PyAPITestProgram()
