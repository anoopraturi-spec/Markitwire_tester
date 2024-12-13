import pyscal
import pyscal.factoryplus
import csv
from pyscal.test import PyscalTestProgram, PyscalTestCase

fw = pyscal.factoryplus.FactoriesWrapper()

class TestIrsDefaults(PyscalTestCase):
    def testZeroCouponDefaults(self):
        """ test the default  behaviour for Zero Coupon Fixed/Float
        with different tenors"""

        ## when we start trying to find defaults for *all* currencies and *all*
        ## products we will need to move test data out of the test file and into
        ## a csv that can be exposed to the BAs

        ## path = 'py_srcroot/pyscal/test/products/irs/irs_defaults.csv'
        ## template_values = ProductDefaultCsv().Open(srcFilePath(path))
        ## for each_row in template_values:
        ##     irs = IRS(each_row['template_selection_params'])
        ##     for attribute, value in each_row['expected_attribute_values'].iteritems():
        ##         if type(value) == str and value.lower() == 'n/a':
        ##             continue
        ##         self.assertEqual(irs[attribute],
        ##                         value,
        ##                         "MW Default Value Changed: %s must be %s but is now %s [%s]" %
        ##                          (attribute,
        ##                           value,
        ##                           irs[attribute],
        ##                           each_row['template_selection_params']))

        columns = 'Zero Coupon Fixed,Zero Coupon Float,Float Roll Freq,ZC Fixed Payment Freq,Fixed Payment Freq,ZC Float Payment Freq,Float Payment Freq'.split(',')
        data = {'CLP,1m,F,F':   'F,F,6m,n/a,6m,n/a,6m',
                'CLP,2m,F,F':   'F,F,6m,n/a,6m,n/a,6m',
                'CLP,3m,F,F':   'F,F,6m,n/a,6m,n/a,6m',
                'CLP,4m,F,F':   'F,F,6m,n/a,6m,n/a,6m',
                'CLP,6m,F,F':   'F,F,6m,n/a,6m,n/a,6m',
                'CLP,1y,F,F':   'F,F,6m,n/a,6m,n/a,6m',
                'CLP,1y6m,F,F': 'F,F,6m,n/a,6m,n/a,6m'}

        for params, values in data.items():
            ccy, tenor, zcFixed, zcFloat = params.split(',')
            irs = pyscal.Entity('Single Currency Interest Rate Swap', fw.factories)
            irs['Currency'] = ccy
            irs['Tenor'] = tenor
            irs['Zero Coupon Fixed'] = zcFixed
            irs['Zero Coupon Float'] = zcFloat
            irs.nextButton()

            for attribute, value in zip(columns, values.split(',')):
                if value.lower() != 'n/a':
                    value = False if value == 'F' else value
                    self.assertEqual(irs[attribute], value)


if __name__ == "__main__":
    PyscalTestProgram()

