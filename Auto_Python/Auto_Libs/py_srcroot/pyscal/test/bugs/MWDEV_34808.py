import pyscal
import pyscal.factoryplus
from pyscal.test import Checker
from pyscal.test import PyscalTestProgram, PyscalTestCase

fw = pyscal.factoryplus.FactoriesWrapper()

class TestIrsIMMRoll(PyscalTestCase, Checker):


    def createEntity(self, entityTypeName, currency, tenor, rollsType):
        self.entity = pyscal.Entity(entityTypeName, fw.factories)
        self.entity['Currency'] = currency
        self.entity['Tenor'] = tenor
        self.entity.nextButton()
        self.entity['Rolls Type'] = rollsType
        return self.entity

    def checkAttrsEnabled(self):
        self.checkNotEnabled('IMM Interp Index Tenor 1')
        self.checkNotEnabled('IMM Interp Index Tenor 2')
        self.checkNotEnabled('IMM Linear Interpolation')

    def checkAttrsRelevant(self):
        self.checkRelevant('IMM Start Date')
        self.checkRelevant('IMM End Date')
        self.checkRelevant('IMM Fixed Stub')
        self.checkRelevant('IMM Float Stub')
        self.checkRelevant('IMM Has Float Stub')
        self.checkRelevant('IMM Interp Index Tenor 1')
        self.checkRelevant('IMM Interp Index Tenor 2')
        self.checkRelevant('IMM Linear Interpolation')

    def testIMMAttributesAreEnabledOrRelevant(self):
        self.createEntity('Single Currency Interest Rate Swap', 'USD', '1y', 'IMM')
        self.checkAttrsEnabled()
        self.checkAttrsRelevant()

    def dont_testAIMMHasFloatStubCalculation(self):
        """Check that the attribute IMM Has Float Stub is true when tenor is not a multiple of IMM Float Payment Freq"""
        self.createEntity('Single Currency Interest Rate Swap', 'USD', '9m', 'IMM')

        self.entity['IMM Float Payment Freq'] = '6m'
        self.entity['IMM Float Roll Freq'] = '6m'
        #print self.entity['IMM Has Float Stub']
        #print self.entity['IMM End Date']
        self.assertTrue(self.entity['IMM Has Float Stub'])

        #Negative tests that checks that IMM HasFloat Stub is False when tenor is a multiple of the IMM Float Freq
        self.entity['IMM Float Payment Freq'] = '3m'
        self.entity['IMM Float Roll Freq'] = '3m'
        self.assertFalse(self.entity['IMM Has Float Stub'])


    def testIMMHasFloatRollStubCalculationAndInterp(self):
        """Check that the attribute IMM Has Float Stub is true when tenor is not a multiple of IMM Float Payment Freq"""
        self.createEntity('Single Currency Interest Rate Swap', 'USD', '1y', 'IMM')

        #IMM Float Stub should default to Short.
        self.assertEqual(self.entity['IMM Float Stub'], 'Short')

        #This scenario should result in an IMM Float Roll Stub since the IMM Start Date has been changed from 20th March 20013 to the 19th
        self.entity['IMM Start Date'] = '19 Mar 2013'
        self.entity['IMM End Date'] = '19 Mar 2014'
        self.assertTrue(self.entity['IMM Has Float Roll Stub'])

        #This scenario tests the Interpolation logic. 20th March 20013 is an IMM start day but we took it to 19th Feb 2013 creating a Float Roll
        #Stub from 19 Feb 2013 to 20 Mar 2013. This is between 1m and 2m so we should interpolate within these.
        self.entity['IMM Start Date'] = '19 Feb 2013'
        self.entity['IMM End Date'] = '19 Mar 2014'
        self.checkEnabled('IMM Interp Index Tenor 1')
        self.checkEnabled('IMM Interp Index Tenor 2')
        self.checkEnabled('IMM Linear Interpolation')

        #IMM Linear Interpolation should be True since Float Roll stub is 1m and 1 day. The tenors should be within 1m and 2m also.
        self.assertTrue(self.entity['IMM Linear Interpolation'])
        self.assertEqual(self.entity['IMM Interp Index Tenor 1'], '1m')
        self.assertEqual(self.entity['IMM Interp Index Tenor 2'], '2m')

        #Unchecking Interpolation should make tenor 2 null
        self.entity['IMM Linear Interpolation'] = False
        self.assertEqual(self.entity['IMM Interp Index Tenor 2'], None)

        #This scenario is the negative test the first asserts
        self.entity['IMM Start Date'] = '20 Mar 2013'
        self.entity['IMM End Date'] = '19 Mar 2014'
        self.assertFalse(self.entity['IMM Has Float Roll Stub'])

    def testIMMFrontBackStubCalculation(self):
        """ """
        self.createEntity('Single Currency Interest Rate Swap', 'USD', '9m', 'IMM')

        self.entity['IMM Front Back Stub'] = True
        #Test IMM Stub defaults

if __name__ == '__main__':
    PyscalTestProgram()
