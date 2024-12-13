"""API test script for generic product DTCC GTR reporting eligibility."""

from rates_gtr import *
from pyapi.swxml import Parse, GetValue, SetValue, Print
from pyapi.mwxml.mwcancellation import cancellation
from rates_gtr_1 import cases
from rates_gtr_10 import doTestESMAFields
from pyapi.mwxml.mwswBusinessConductDetails import *

class SetGTData(SetDFData):
    """ A class to set GT specific fields in the reporting data"""
    def __init__(self, test, pfe = True, sbc = 'BroadBased', pn = swPriceNotation(swAmount=88889.79,swUnit='BasisPoints')):
        super(SetGTData, self).__init__(test, rt='Yes if RCP', pet='Yes if RCP', lifecycle='Yes if RCP', voluntary='noConf', nonstandard=None, collateralized=None, pfe=pfe)
        self.test, self.sbc, self.pn = test, sbc, pn

    def __enter__(self):
        super(SetGTData, self).__enter__()
        self.test.DFINFO.swReportingRegimeInformation.swSupervisoryBodyCategory = self.sbc
        self.test.DFINFO.swPriceNotation = self.pn

    def __exit__(self, exc_type, exc_val, exc_tb):
        del self.test.DFINFO.swReportingRegimeInformation.swSupervisoryBodyCategory
        del self.test.DFINFO.swPriceNotation
        super(SetGTData, self).__exit__(exc_type, exc_val, exc_tb)


class TestGenericGTR_1(RatesReportingBase):

    community_id = 15
    users_config = {
        'attributes': {'IndependentAmount': 'T'},
        'reporting_les': True,
    }
    users = { 'sender'   : 'bankAdapi1',
              'receiver' : 'bankBdapi1' }

    path = '{{sample_trades/valid/swdml/5.3/Generic_Product/SWDML_5_3_NewSimpleDF.xml.swdml.xml}}'

    @gen_curried_tests(case=cases)
    def testCancel(self, case):
        """Test a direct deal which is then cancelled for all LE combinations (Also tests direct case)"""
        self.sender.bic, self.receiver.bic, _ = case
        self.setRCP(self.sender, self.receiver)

        with SetGTData(self):
            deal = CompleteDirectDeal(self.sender, self.receiver, self.path, **self.fnArgs())
            deal = CompleteCancellation(self.sender, self.receiver, deal['sender'], '', **self.fnArgs())
            for who in (self.sender, self.receiver):
                reporting = who.reporting or who.voluntary
                self.assertDFReportingState(who, deal['dealId'], ['NTR','NTE'] if who.reporting else [], 'RT')
                self.assertDFReportingState(who, deal['dealId'], ['NTR'] if reporting else [], 'PET')
                self.assertDFReportingState(who, deal['dealId'], [], 'CONF')
                self.assertDFReportingState(who, deal['dealId'], ['NEX'] if reporting else [], 'STATE')

    @gen_curried_tests(case=cases)
    def testCancelBookedInError(self, case):
        """Test a direct deal which is then amended and cancelled as booked in error for all and LE combinations"""
        cXml = cancellation(swCancellationType='BookedInError')

        self.sender.bic, self.receiver.bic, _ = case
        self.setRCP(self.sender, self.receiver)

        with SetGTData(self):
            deal = CompleteDirectDeal(self.sender, self.receiver, self.path, **self.fnArgs())
            deal = CompleteAmendment(self.sender, self.receiver, deal['sender'], self.path, **self.fnArgs(makeId=False))
        with SetGTData(self, pfe=None):
            deal = CompleteCancellation(self.sender, self.receiver, deal['sender'], cXml, **self.fnArgs())

        for who in (self.sender, self.receiver):
            self.assertDFReportingState(who, deal['dealId'], ['NTR','CTR','NAM','CAM'] if who.reporting else [], 'RT')
            self.assertDFReportingState(who, deal['dealId'], ['NTR'] if who.reporting or who.voluntary else [], 'PET')
            expected = ['NAM','NAM','NEX'] if who.reporting or who.voluntary else []
            if (who.voluntary or who.reporting) and who != self.sender:
                expected = expected[1:]
            self.assertDFReportingState(who, deal['dealId'], expected, 'STATE')

    @gen_curried_tests(case=cases)
    def testAmendPartialTermination(self, case):
        """Test amendment (PartialTermination) for all LE combinations."""
        def setNotionalAndPartialTermination(swdml):
            swdml = SetValue(swdml, "//fpml:notional/fpml:amount", 100000) # Less than that in the sample file
            return SetValue(swdml, "//swml:swStructuredTradeDetails/swml:swExtendedTradeDetails/swml:swAmendmentType", "PartialTermination")

        self.sender.bic, self.receiver.bic, _ = case
        self.setRCP(self.sender, self.receiver)

        # Note that LE's cannot be changed during a partial termination
        with SetGTData(self, pfe=True):
            deal = CompleteDirectDeal(self.sender, self.receiver, self.path, **self.fnArgs())
            amendArgs = self.extArgs({'override':setNotionalAndPartialTermination},makeId=False)
            deal = CompleteAmendment(self.sender, self.receiver, deal['sender'], self.path,**amendArgs)
            for who in (self.sender, self.receiver):
                self.assertDFReportingState(who, deal['dealId'], ['NTR','NTE'] if who.reporting else [], 'RT')
                self.assertDFReportingState(who, deal['dealId'], ['NTR'] if who.reporting or who.voluntary else [], 'PET')
                expected = ['NTE'] if who.reporting or who.voluntary else []
                if len(expected) and who == self.sender:
                    expected += ['NTE']
                self.assertDFReportingState(who, deal['dealId'], expected, 'STATE')

    @gen_curried_tests(case=cases)
    def testAmendInc(self, case):
        """Test amendment (Increase) for all LE combinations."""
        def setNotionalAndIncrease(swdml):
            swdml = SetValue(swdml, "//fpml:notional/fpml:amount", 13000000.00) # Greater than that in the sample file
            return SetValue(swdml, "//swml:swStructuredTradeDetails/swml:swExtendedTradeDetails/swml:swAmendmentType","Increase")

        self.sender.bic, self.receiver.bic, _ = case
        self.setRCP(self.sender, self.receiver)

        with SetGTData(self, pfe=True):
            deal = CompleteDirectDeal(self.sender, self.receiver, self.path, **self.fnArgs())
            amendArgs = self.extArgs({'override':setNotionalAndIncrease},makeId=False)
            deal = CompleteAmendment(self.sender, self.receiver, deal['sender'], self.path,**amendArgs)
            for who in (self.sender, self.receiver):
                self.assertDFReportingState(who, deal['dealId'], ['NTR','NIN'] if who.reporting else [], 'RT')
                self.assertDFReportingState(who, deal['dealId'], ['NTR'] if who.reporting or who.voluntary else [], 'PET')
                expected = ['NIN'] if who.reporting or who.voluntary else []
                if len(expected) and who == self.sender:
                    expected += ['NIN']
                self.assertDFReportingState(who, deal['dealId'], expected, 'STATE')

    @gen_curried_tests(case=cases)
    def testExit(self, case):
        """Test a direct deal which is then exited for all deal types and LE combinations"""
        self.sender.bic, self.receiver.bic, _ = case
        self.setRCP(self.sender, self.receiver)

        with SetGTData(self, pfe=True):
            deal = CompleteDirectDeal(self.sender, self.receiver, self.path, **self.fnArgs())
        with SetGTData(self, pfe=False):
            deal = CompleteExit(self.sender, self.receiver, deal['sender'], 'noreason', **self.fnArgs())
        for who in (self.sender, self.receiver):
            self.assertDFReportingState(who, deal['dealId'], ['NTR'] if who.reporting else [], 'RT')
            self.assertDFReportingState(who, deal['dealId'], ['NTR'] if who.reporting or who.voluntary else [], 'PET')
            expected =  ['NEX'] if who.reporting or who.voluntary else []
            self.assertDFReportingState(who, deal['dealId'], expected, 'STATE')

    def testMultiplePriceNotation(self):
        """ Test multiple price notation for GT trades"""
        self.sender.bic, self.receiver.bic = 'A1', 'B1'
        self.setRCP(self.sender, self.receiver)

        prices = [ swPriceNotation(swAmount=333.00, swUnit='Price'),
                   swPriceNotation(swAmount=222.00, swUnit='Percentage'),
                   swPriceNotation(swAmount=111.00, swUnit='BasisPoints'),
                   swAdditionalPriceNotation(swAmount=30000.00, swUnit='Price'),
                   swAdditionalPriceNotation(swAmount=2000.00, swUnit='Percentage'),
                   swAdditionalPriceNotation(swAmount=100.00, swUnit='BasisPoints') ]

        def addPrices(swdml):
            for price in reversed(prices):
                swdml = ImportFragmentAfter(swdml, '//swml:swReportingRegimeInformation', price, namespace='swml')
            return swdml

        with SetDFData(self, rt='Yes if RCP', pet='Yes if RCP', lifecycle='Yes if RCP', voluntary='noConf', nonstandard=None, collateralized=None, pfe=True):
            args = self.extArgs({'override':addPrices})
            deal = CompleteDirectDeal(self.sender, self.receiver, self.path, **self.extArgs({'override': addPrices}))

        def GetPriceValues(swdml, name, index):
            unit = GetValue(swdml, '//swml:%s[%d]/swml:swUnit' % (name, i+1))
            # Note: amount should be the same as in original trade if all API calculations are correct
            amount = float(GetValue(swdml, '//swml:%s[%d]/swml:swAmount' % (name, i+1)))
            return unit, amount

        swdml = Parse(self.sender.DealGetSWDML(swig_pyapi.SWML_RECOMMENDED, deal['sender']))
        for i in xrange(3):
            unit, amount = GetPriceValues(swdml, 'swPriceNotation', i+1)
            self.assertEqual(prices[i].swUnit, unit)
            self.assertEqual(round(prices[i].swAmount, 5), amount, 5)

        for i in xrange(3):
            unit, amount = GetPriceValues(swdml, 'swAdditionalPriceNotation', i+1)
            self.assertEqual(prices[i + 3].swUnit, unit)
            self.assertEqual(round(prices[i + 3].swAmount, 5), amount, 5)

    @gen_curried_tests(case=midMarketPriceCases)
    def testBusinessConduct(self, case):
        """ Test new business conduct capability (Mid Market Price)"""
        typ, ccy, price = case

        self.sender.bic, self.receiver.bic = 'A1', 'B1'
        self.setRCP(self.sender, self.receiver)

        with SetCapability(self.sender, swig_pyapi.SW_CAP_INCLUDE_BUSINESS_CONDUCT_DETAILS_SWML):
            with SetDFData(self, every='Yes if RCP', opv='Electronic'):
                # A submits as RCP with OPV set
                delPrice = lambda swdml: self.addMMPrice(swdml, swBusinessConductDetails(swMidMarketPrice()))
                addPrice = lambda swdml: self.addMMPrice(swdml, self.makeMidMarketPrice(price, typ, ccy))
                noPrice = lambda swdml : swdml
                deal = CompleteDirectDeal(self.sender, self.receiver, self.path, **self.extArgs({'override': noPrice if typ is None else addPrice}))
                swdml = self.sender.DealGetSWDML(swig_pyapi.SWML_RECOMMENDED, deal['sender'])
                self.verifyMMPrice(swdml, price, typ, ccy)
                # now do a check that changing Price to Level, get's rid of the currency
                # and vice versa
                if typ in ['Price','Level']:
                    newPrice = ('777.909090', 'Level', None) if typ == 'Price' else ('999.707070', 'Price', "USD")
                    changePrice = lambda swdml: self.addMMPrice(swdml, self.makeMidMarketPrice(*newPrice))
                    deal = CompleteAmendment(self.sender, self.receiver, deal['sender'], self.path, **self.extArgs({'override':changePrice}, makeId=False))
                    swdml = self.sender.DealGetSWDML(swig_pyapi.SWML_RECOMMENDED, deal['sender'])
                    self.verifyMMPrice(swdml, *newPrice)
                # now delete the MidMarketPrice
                if typ != 'Percentage':
                    deal = CompleteAmendment(self.sender, self.receiver, deal['sender'], self.path, **self.extArgs({'override':delPrice}, makeId=False))
                    swdml = self.sender.DealGetSWDML(swig_pyapi.SWML_RECOMMENDED, deal['sender'])
                    # should now have disappeared
                    self.assertFalse(HasNode(swdml, '//swml:swBusinessConductDetails/swml:swMidMarketPrice'))

                #cancellation

                if typ in ['Price', 'Level']: # on these values we flip them to check adding/removing currency works
                    # now change the value again, on cancellation
                    newPrice = ('777.909090', 'Price', 'GBP') if typ == 'Level' else ('123.456000', 'Level', None)
                    cXml = cancellation(self.makeMidMarketPrice(*newPrice), swCancellationType='BookedInError',
                                        swModificationTradeDate='2012-01-24', swModificationEffectiveDate='2012-01-24')
                    # Then cancelled
                    with SetDFData(self, every='Yes if RCP', pfe=None):
                        deal = CompleteCancellation(self.sender, self.receiver, deal['sender'], cXml, **self.extArgs({'submitOnly': True}))
                        swdml = self.sender.DealGetSWDML(swig_pyapi.SWML_RECOMMENDED, deal['sender'])
                        self.verifyMMPrice(swdml, *newPrice)
                elif typ in ['Percentage']: # here we delete the price
                    cXml = cancellation(swBusinessConductDetails(), swCancellationType='BookedInError',
                                        swModificationTradeDate='2012-01-24', swModificationEffectiveDate='2012-01-24')
                    # Then cancelled
                    with SetDFData(self, every='Yes if RCP', pfe=None):
                        deal = CompleteCancellation(self.sender, self.receiver, deal['sender'], cXml, **self.extArgs({'submitOnly': True}))
                        swdml = self.sender.DealGetSWDML(swig_pyapi.SWML_RECOMMENDED, deal['sender'])
                        # should now have disappeared
                        self.assertFalse(HasNode(swdml, '//swml:swBusinessConductDetails/swml:swMidMarketPrice'))
                elif typ in['BasisPoints']:
                    # use this case to test PartialTermination
                    # For part.term notionals must be less than original

                    def setNotionalAndPartialTermination(swdml):
                        swdml = SetValue(swdml, "//fpml:notional/fpml:amount", 100000) # Less than that in the sample file
                        return SetValue(swdml, "//swml:swStructuredTradeDetails/swml:swExtendedTradeDetails/swml:swAmendmentType", "PartialTermination")

                    newMM = ('777.333111', 'BasisPoints', None)
                    changePrice = lambda swdml: self.addMMPrice(swdml, self.makeMidMarketPrice(*newMM))
                    cp_and_pa = lambda swdml : setNotionalAndPartialTermination(doPA(swdml))
                    deal = CompleteAmendment(self.sender, self.receiver, deal['sender'], self.path, **self.extArgs({'override':changePrice}, makeId=False))
                    swdml = self.sender.DealGetSWDML(swig_pyapi.SWML_RECOMMENDED, deal['sender'])
                    self.verifyMMPrice(swdml, *newMM)


    def testESMAFields(self):
        """ check submission of the new cross-juridistion fields introduced as part of ESMA support """
        doTestESMAFields(self, self.path)

if __name__ == "__main__":
    RunTestsIfEnabled()

