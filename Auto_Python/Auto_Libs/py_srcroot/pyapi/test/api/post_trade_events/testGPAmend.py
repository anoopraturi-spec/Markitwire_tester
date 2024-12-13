#API test script for Generic Product Amendments
import itertools

from pyapi.util import *
from pyapi.swxml import *
from pyapi.deal import CompleteDirectDeal, CompleteAmendment
from test_common import *

xpath_amendmentType = '//swml:swStructuredTradeDetails/swml:swExtendedTradeDetails/swml:swAmendmentType'
def xpath_notional(notionalIndex):
    return "//fpml:notional[{}]/fpml:amount".format(notionalIndex)
def xpath_paymentType(paymentNumber):
    return "//swml:swAdditionalPayment[{}]/fpml:paymentType".format(paymentNumber)

class TestGPAmendment(PyAPITestCase):

    users = {'sender': 'mwdev31568_partyA',
             'receiver': 'mwdev31568_partyB'}

    def testAddlPayments(self):
        '''Tests various addl payments types during different amendments'''
        path = '{{sample_trades/valid/swdml/5.3/Generic_Product/SWDML_5_3_AddPayments.xml.swdml.xml}}'
        origNotional = float(GetValue(self.readSrcFile(path.strip('{}')), xpath_notional(1)))

        for amendmentType, notional in [
                (None, None), # Simple amendment, don't change anything
                ('Increase', origNotional + 100),
                ('PartialTermination', origNotional - 100),
                ]:
            override = {xpath_notional(1): notional,
                        xpath_amendmentType: amendmentType,}
            override = {k: v for k, v in override.items() if v is not None}
            deal = CompleteDirectDeal(self.sender, self.receiver, path)
            CompleteAmendment(self.sender, self.receiver, deal['sender'], path, override=override)

            override[xpath_paymentType(1)] = 'AmendmentFee'
            with AssertAPIError(swig_pyapi.SWERR_InvalidDeal,
                                specifics="The submitted deal requires overriding Add'l Payment 1 Reason"):
                CompleteAmendment(self.sender, self.receiver, deal['sender'], path, override=override)

        # Error Correction
        # Should be ok with 'UpfrontFee'
        override = {xpath_notional(1): origNotional + 1,
                    xpath_amendmentType: 'ErrorCorrection',}
        deal = CompleteDirectDeal(self.sender, self.receiver, path)
        CompleteAmendment(self.sender, self.receiver, deal['sender'], path, override=override)

        # But should fail if more than 1 UpfrontFee'
        override[xpath_paymentType(3)] = 'UpfrontFee'
        deal = CompleteDirectDeal(self.sender, self.receiver, path)
        with AssertAPIError(swig_pyapi.SWERR_InvalidDeal, specifics='UpfrontFee is not a valid value'):
            CompleteAmendment(self.sender, self.receiver, deal['sender'], path, override=override)


    def _testIncPartTerm(self, amendmentType, shouldFail, notionalChanges, specifics, newNotional=0):
        '''Helper: submits inc/partterm amendments
        notionalChanges - changes to original notionals,
        i.e. _testIncPartTerm([1,0,-2]) means amendment with origNotional1 += 1, origNotional2 unchanged, origNotional3 -= 2'''
        deal = CompleteDirectDeal(self.sender, self.receiver, self.path)

        def override(swdml):
            swdml = SetValue(swdml, xpath_amendmentType, amendmentType)
            for index, change in enumerate(notionalChanges, 1):
                if change:
                    orig = float(GetValue(swdml, xpath_notional(index)))
                    swdml = SetValue(swdml, xpath_notional(index), orig + change)
            if newNotional:
                # Additional notional node
                node = '<notional id="NotionalID_4"><units>555</units><amount>{}</amount></notional>'.format(newNotional)
                swdml = ImportFragmentAfter(swdml, 'notional', node, namespace='fpml')
            return swdml

        with AssertAPIErrorIf(shouldFail, swig_pyapi.SWERR_InvalidDeal, specifics=specifics):
            CompleteAmendment(self.sender, self.receiver, deal['sender'], self.path, override=override)


    def testIncPartTerm(self):
        '''Tests Inc/PartTerm'''
        # Use a deal with 3 notionals
        self.path = '{{sample_trades/valid/swdml/5.3/Generic_Product/SWDML_5_3_MultNotionals.xml.swdml.xml}}'

        for amendmentType in ["Increase", "PartialTermination"]:
            p = 1 if amendmentType == "Increase" else -1
            n = -p
            specifics = 'must be greater' if amendmentType == "Increase" else 'must be less'
            # should fail, because nothing changed
            self._testIncPartTerm(amendmentType, True,  [0, 0, 0], specifics)
            # should be ok, one of the notionals has changed
            self._testIncPartTerm(amendmentType, False, [0, 0, p], specifics)
            self._testIncPartTerm(amendmentType, False, [0, p, 0], specifics)
            self._testIncPartTerm(amendmentType, False, [p, p, p], specifics)
            # should Fail, because one of notionals got changed in the wrong direction
            self._testIncPartTerm(amendmentType, True,  [p, p, n], specifics)
            self._testIncPartTerm(amendmentType, True,  [p, n, p], specifics)
            self._testIncPartTerm(amendmentType, True,  [n, p, p], specifics)

            # should Fail because changed is done in additional notional which should be ignored
            # FIXME: Wrong error specifics? Currently
            # "Something was wrong with the deal submitted [Sum of Notionals for 'Partial Termination' amendment type 56044.00 must be less than original 56044.00]
            self._testIncPartTerm(amendmentType, True,  [0, 0, 0], specifics, newNotional=p)


    def testIncPartTermTradeStruct(self):
        '''Tests amendments for fields that should not change'''
        # FIXME: Why is asset class change ignored rather than returning an InvalidDeal?

        path = '{{sample_trades/valid/swdml/5.3/Generic_Product/SWDML_5_3_AddPayments.xml.swdml.xml}}'
        original = self.parseSampleTrade(path)
        deal = CompleteDirectDeal(self.sender, self.receiver, path)

        def override(swdml):
            # Make an increase amend
            origNotional = float(GetValue(original, xpath_notional(1)))
            swdml = SetValue(swdml, xpath_notional(1), origNotional + 1)
            swdml = SetValue(swdml, xpath_amendmentType, "Increase")
            newAC = "Commodity"
            # Change Primary Asset Class
            for xpath in ["primaryAssetClass", "//fpml:secondaryAssetClass[1]"]:
                self.assertNotEqual(GetValue(swdml, xpath), newAC,
                                    msg="Invalid test inputs: asset class must not be Commodity")
                swdml = SetValue(swdml, xpath, newAC)
            return swdml

        # Make sure these fields have not changed
        deal = CompleteAmendment(self.sender, self.receiver, deal['sender'], path, override=override)
        path = self.sender.DealGetSWDML(swig_pyapi.SWML_RECOMMENDED, deal['sender'])
        for xpath in ["primaryAssetClass", "//fpml:secondaryAssetClass[1]"]:
            self.assertEqual(GetValue(path, xpath), GetValue(original, xpath),
                             msg="Asset Class should not change after amendment")


    def _testCreditTradeUnderlier(self, underliersList, shouldFail, optionStrikeData):
        '''Submits a deal after adding underliers from the list'''
        generatedIndex = len(underliersList) + 2 + 1 # we have already 2 + list + the one generated
        xpath_fixedRate = '//fpml:underlyer[{}]/fpml:fixedRate/fpml:initialValue'.format(generatedIndex)

        path = '{{sample_trades/valid/swdml/5.3/Generic_Product/SWDML_5_3_Simple.xml.swdml.xml}}'

        def makeOptionStrikeType(osd):
            if osd is None:
                osd = (22.8800, 'Percentage', None)
            strike, unit , currency = osd
            if unit == 'Percentage' :
                amt = '<swStrikePercentage>' + str(strike) + '</swStrikePercentage>'
            elif unit == 'Price' :
                amt =  '<swStrikePrice>'+ str(strike) + '</swStrikePrice>'
                amt += '<swStrikeCurrency>' + str(currency) + '</swStrikeCurrency>'
            elif unit == 'Rate' :
                amt = '<swStrikeRate>' + str(strike) + '</swStrikeRate>'
            else :
                amt = '<swStrikePrice>' + str(strike) + '</swStrikePrice>'
            r = ''.join(['<swOptionStrike>',amt,
                         '<swStrikeUnits>' +str(unit) +'</swStrikeUnits>' ,
                    '</swOptionStrike>'])
            return r

        def override(swdml):
            # Change asset class to Credit
            swdml = SetValue(swdml, "primaryAssetClass", "Credit")
            # Need to add an Option Strike and Option Style as it's Credit
            swdml = ImportFragmentAfter(swdml, 'settlementCurrency',
                                        '<swOptionStyle>Asian</swOptionStyle>',
                                        namespace='swml')
            swdml = ImportFragmentAfter(swdml, 'settlementCurrency', makeOptionStrikeType(optionStrikeData),
                                        namespace='swml')
            # Set DayCountFraction now
            swdml = SetValue(swdml, '//swml:swGenericProduct/swml:swDayCountFraction/swml:dayCountFraction', '30E/360')
            # Set Option Direction
            swdml = ImportFragmentAfter(swdml, 'embeddedOptionType', '<sellerPartyReference href="partyB"/>', namespace='fpml')
            swdml = ImportFragmentAfter(swdml, 'embeddedOptionType', '<buyerPartyReference href="partyA"/>', namespace='fpml')
            # Add mandatory referenceEntity underlier
            swdml = ImportFragmentAfter(swdml, '//fpml:underlyer',
                    '<underlyer id="UnderlierID_2"><referenceEntity><entityName>Bismark</entityName></referenceEntity></underlyer>',
                    namespace='fpml')
            return swdml

        # Try the underlier node is not here yet
        self.assertFalse(HasNode(self.readSrcFile(path.strip('{}')), xpath_fixedRate))

        # Try to submit deal - should fail because day count fraction and direction are not set
        with AssertAPIError(swig_pyapi.SWERR_InvalidDeal,
                            specifics='fixed rate day count fraction field is mandatory'):
            CompleteDirectDeal(self.sender, self.receiver, path, override={"primaryAssetClass": "Credit"})

        # Try to submit deal - should fail because mandatory underliers are not here
        with AssertAPIError(swig_pyapi.SWERR_InvalidDeal,
                            specifics='asset class should be at least one underlier of type'):
            CompleteDirectDeal(self.sender, self.receiver, path, override=override)

        with AssertAPIErrorIf(shouldFail, swig_pyapi.SWERR_InvalidDeal) as cm:
            def override_add_underliers(swdml):
                swdml = override(swdml)
                # we have already 2 underliers, start from 3
                for underlier, index in zip(underliersList, itertools.count(3)):
                    und_id  = "UnderlierID_%s" % index
                    underlier = SetAttribute(underlier, 'underlyer', 'id', und_id)
                    swdml = ImportFragmentAfter(swdml, 'underlyer', underlier, namespace='fpml')
                ## add day count fractions
                for index in range(2,generatedIndex):
                    und_id  = "UnderlierID_%s" % index
                    swdml = ImportFragmentAfter(swdml, '//swml:swDayCountFraction',
                                            '<swDayCountFraction><dayCountFraction dayCountFractionScheme="http://www.markitserv.com/day-count-fraction">30E/360</dayCountFraction><underlyerReference href="{}"/></swDayCountFraction>'.format(und_id), namespace='swml')

                # Added a fixedrate underlyer so need to add a PaymentFrequency (as mandatory for Credit+FixedRate)
                swdml = ImportFragmentAfter(swdml, '//swml:swOptionStyle',
                                        '<swPaymentFrequency><underlyerReference href="UnderlierID_4"/></swPaymentFrequency>',
                                        namespace='swml')
                swdml = ImportFragmentBefore(swdml, '//swml:swPaymentFrequency/swml:underlyerReference',
                                        '<periodMultiplier>3</periodMultiplier>',
                                        namespace='fpml')
                swdml = ImportFragmentAfter(swdml, '//fpml:periodMultiplier',
                                        '<period>M</period>',
                                        namespace='fpml')
                #print etree.tostring(swdml)
                return swdml

            deal = CompleteDirectDeal(self.sender, self.receiver, path, override=override_add_underliers)
            swdml = self.sender.DealGetSWDML(swig_pyapi.SWML_RECOMMENDED, deal['sender'])

            if any([HasNode(underlier, 'fixedRate') for underlier in underliersList]):
                self.assertFalse(HasNode(swdml, xpath_fixedRate), msg="Fixed Rate underlier should not be generated: it is already present")
            else:
                val = GetValue(swdml, xpath_fixedRate)
                self.assertEqual(val, '0', msg="Generated fixed rate underlier node should have 0 initial value, but it has " + val + " instead")
        if cm:
            self.assertTrue('Underlier ID Code is mandatory' in cm.e.specifics
                            or 'For "Credit" asset class should be at least one underlier of type' in cm.e.specifics)

    def _generateUnderlier(self, underlierType, idCode="SomeCode", underlierIDType="CUSIP"):
        if underlierType == 'fixedRate':
            return '''\
<underlyer>
  <fixedRate>
    <initialValue>1</initialValue>
  </fixedRate>
</underlyer>'''
        else:
            return '''\
<underlyer>
  <{underlierType}>
    <instrumentId instrumentIdScheme="http://www.fpml.org/spec/2002/instrument-id-{underlierIDType}">{idCode}</instrumentId>
    <description>Bismark</description>
    <currency>ZMK</currency>
  </{underlierType}>
</underlyer>'''.format(underlierType=underlierType, underlierIDType=underlierIDType, idCode=idCode)

    @gen_curried_tests(underlierType=['bond', 'loan', 'index', 'mortgage'], idCode=['SomeCode', ''])
    def testGPCreditValidationsSingle(self, underlierType, idCode):
        '''Tests GP Credit validations'''
        # Should fail if mandatory ID Code is missing
        self._testCreditTradeUnderlier([self._generateUnderlier(underlierType, idCode)], shouldFail=bool(idCode == ''), optionStrikeData=None)

    @gen_curried_tests(underlierType=['bond', 'loan', 'index', 'mortgage'],
                       idCode=['SomeCode', ''],
                       optionStrikeData=[(123.45, 'Price', 'GBP'),(234.56,'Rate',None),(345.67,'Percentage',None), (666.01,'t',None)])
    def testGPCreditValidationsStrikes(self, underlierType, idCode, optionStrikeData):
        '''Tests GP Credit validations'''
        # Should fail if mandatory ID Code is missing
        self._testCreditTradeUnderlier([self._generateUnderlier(underlierType, idCode)], shouldFail=bool(idCode == ''), optionStrikeData=optionStrikeData)


    underlier_cases = make_test_cases(
        fields=['underliersList',                            'shouldFail'],
        cases=[# Test for several undeliers
               (['mortgage', 'bond', 'index'],                False),
               # Test for several undeliers
               (['mortgage', 'exchangeTradedFund', 'cash'],   False),
               # Now some tests when necessary underliers are absent: should fail
               (['exchangeTradedFund'],                       True),
               (['cash'],                                     True),
               (['equity', 'exchangeTradedFund', 'cash'],     True),
               # In this case fixedRate underlier should not be generated, because it's already here
               (['mortgage', 'fixedRate', 'index'],           False),])
    @gen_curried_tests(case=underlier_cases)
    def testGPCreditValidations(self, case):
        '''Tests GP Credit validations'''
        # (This is not post trade event test, but currently there is no place for general GP tests.
        # Possibly in the future it should be moved in another location)
        underliersList, shouldFail = case
        underliersList = [self._generateUnderlier(underlierType) for underlierType in underliersList]
        self._testCreditTradeUnderlier(underliersList, shouldFail, None)


    defaultIDTypes = ['RIC', 'ISIN', 'RED', 'CUSIP']
    equitySpecificIDTypes = ['SEDOL', 'Bloomberg', 'valoren', 'Other']
    equityIDTypes = defaultIDTypes + equitySpecificIDTypes
    badTypes = ['blabla', 'hello']
    underlier_cases = make_test_cases(
        fields=['underlierType', 'idTypes'],
        cases=[('bond',           defaultIDTypes,),
               ('cash',           defaultIDTypes,),
               ('equity',         equityIDTypes,),
               ('index',          equityIDTypes,),
               ('bond',           equitySpecificIDTypes + badTypes,),
               ('cash',           equitySpecificIDTypes + badTypes,),
               ('equity',         badTypes,),
               ('index',          badTypes,),])
    @gen_curried_tests(case=underlier_cases)
    def testUnderlierTypes(self, case):
        '''Tests valid underlier types for Equity validations'''
        # (This is not post trade event test, but currently there is no place for general GP tests.
        # Possibly in the future it should be moved in another location)
        # Note:b testing just some specific type
        underlierType, idTypes = case
        shouldFail = any([i in self.badTypes for i in idTypes])

        path = '{{sample_trades/valid/swdml/5.3/Generic_Product/SWDML_5_3_Simple.xml.swdml.xml}}'

        for idType in idTypes:
            def override(swdml):
                underlier = self._generateUnderlier(underlierType, 'some_code', idType).replace('XXX', '2')
                return ImportFragmentAfter(swdml, 'underlyer', underlier, namespace='fpml')
            # Try to submit deal - should fail because day count fraction and direction are not set
            with AssertAPIErrorIf(shouldFail, swig_pyapi.SWERR_InvalidDeal,
                                  specifics='Invalid Underlier ID Type'):
                CompleteDirectDeal(self.sender, self.receiver, path, override=override)


if __name__ == '__main__':
    PyAPITestProgram()
