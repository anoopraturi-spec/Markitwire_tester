""" Verify that the SampleTradeInfo class can read data from all of our sample trades """

from pyapi.util import *
from pyapi.swxml import SampleTradeInfo
import os
import glob

class TestSampleTradeInfo(PyAPITestCase):

    def testSampleTradeInfo(self):
        """ Verify that the SampleTradeInfo can read an retrieve data for all product types. This means
            that code using this class to manipulate deals can work for new products, rather than
            having bespoke tests/test trades, and no samples in sample_trades.

            If this test fails you need to update swxml to add support for your new product.

            DO NOT add exceptions to this test for new products.  """

        # Get one sample of each product type
        samples = []
        srcroot = os.getenv('SW_UNIT_TEST_SRCROOT')

        for d in glob.glob(PyAPITestCase.srcFilePath('sample_trades/*/*/*/*')):
            f = glob.glob(os.path.join(d, '*.sw?ml.xml'))
            samples.extend([x.replace(srcroot, '') for x in f])

        for  sample in samples:
            # Verify that the SampleTradeInfo class reads the product data
            try:
                inf = SampleTradeInfo(self.readSrcFile(sample)).populate()
                if inf.isShortForm:
                    continue
                for attr in ('currency', 'amount', 'tradeDate'):
                    value = getattr(inf, attr)
                    self.assertEqual(type(value), str)
                    self.assertTrue(len(value) > 0)
            except Exception, ex:
                print 'error processing sample %s' % sample
                raise

if __name__ == "__main__":
    PyAPITestProgram()

