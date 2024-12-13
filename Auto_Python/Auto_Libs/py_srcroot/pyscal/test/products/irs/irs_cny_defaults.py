import pyscal
import pyscal.factoryplus
from pyscal.test import PyscalTestProgram, PyscalTestCase

fw = pyscal.factoryplus.FactoriesWrapper()

def irsCLP(tenor='1y'):
    entity = pyscal.Entity('Single Currency Interest Rate Swap', fw.factories)
    entity['Currency'] = 'CLP'
    entity['Tenor'] = tenor
    entity.nextButton()
    return entity

class TestIrsClpDefaults(PyscalTestCase):
    def testZeroCouponDefaults(self):
        """ test the default  behaviour for Zero Coupon Fixed/Float with different tenors"""
        tenorList = ['1m','6m','1y','1y6m','2y','3y','5y','10y','20y']
        for tenor in tenorList:
            irs = irsCLP(tenor)
            irs.setAttributes({'Currency' : 'CLP', 'Tenor' : tenor})
            # 'Zero Coupon Fixed' and 'Zero Coupon Float' is True only if tenor is <= 1y6m
            expected = True if tenor in ['1m','6m','1y','1y6m'] else False
            self.assertEqual(irs['Zero Coupon Fixed'], expected)
            self.assertEqual(irs['Zero Coupon Float'], expected)

    def testZCFrequencies(self):
        """ test the default for roll frequency/fixed payment frequency/float payment frequency """
        # TODO: this needs a very thorough analysis and probably needs extending to cover other cases
        irs = irsCLP()
        expected = ((True,  True,  '1t', '1t', '1t'),
                    (True,  False, '6m', '1t', '6m'),
                    (False, True,  '1t', '6m', '1t'),
                    (False, False, '6m', '6m', '6m'))

        for zcFixed, zcFloat, rollFreq, fixedFreq, floatFreq in expected:
            irs.setAttributes({'Zero Coupon Fixed':zcFixed, 'Zero Coupon Float':zcFloat})
            self.assertEqual(irs['Float Roll Freq'], rollFreq)
            self.assertEqual(irs['ZC Fixed Payment Freq'], fixedFreq)
            self.assertEqual(irs['ZC Float Payment Freq'], floatFreq)

if __name__ == "__main__":
    PyscalTestProgram()

