## NOTE: currently (14/5/12) only D2D is clearable

from pyscal.test.clearing.product import *
from pyscal.test.clearing.check import *

d2dAttrs = {'Client Clearing Deal': False,
            'Auto Send For Clearing': False}

## class to evaluate arbitrary mark pascal code
class CheckRules(SetAndCheckEntity):

    rulebase = 'Clearing House OCC'
    chbic = 'OCCLECH'
    clearingHouseData.update({
        'Intended Clearing House': chbic,
        'Client Clearing Deal': True,
        'Auto Send For Clearing': True
    })

    def testValidProduct(self):
        """Perform the actions to test the specific product"""
        valid = {
            EIO: [('S&P 500 INDEX','.SPX','WCB','AmericasMaster','European')],
        }
        for key in valid:
            self.checkProduct(key, valid[key], self.assertTrue,
                              extraParams=d2dAttrs)

    def testInvalidProduct(self):
        """Try to submit an invalid product or template"""
        invalid = {
            CCBS: [('EUR', 'USD', '1y'), ('GBP','CAD','1y')],
        }
        for key in invalid:
            self.checkProduct(key, invalid[key], self.assertFalse,
                              extraParams=d2dAttrs)

    def testInvalidTemplateSelection(self):
        invalid = {
            BasisSwap: [('USD', '1y')],
            IRS: [('AUD', '1y'), ('CAD', '1y'), ('JPY', '1y')],
            FRA: [('AUD', '1y', '2y', 'spot'),
                  ('CAD', '1y', '2y', 'spot'),
                  ('JPY', '1y', '2y', 'spot')],
            OIS: [('AUD', '1y'), ('CAD', '1y'), ('JPY', '1y')],
            CDSIndex: [('CDX.NA.IG.13','13','1','21 Sep 2009','1','20 Dec 2019','USD','CDX'),
                       ('iTraxx Europe Crossover Series 2 Version 1','2','1','17 Sep 2004','2.95','20 Mar 2015','EUR','iTraxx-European')],
            CDSMatrix: [('VODAFONE GROUP PUBLIC LIMITED COMPANY','England and Wales','Europe','EUR','Standard European Corporate','5y','ISIN','XS0169888558'),
                        ('IBM CAPITAL INC.','Delaware (US)','North America','USD','Standard North American Corporate','5y','ISIN','XS0169888558')],
            EIO: [('FTSE 100 IDX','.FTSE','LSE','European Master','European')],
            ESO: [('IBM ORD', 'IBM.DE','GER','US4592001014','European Master','American')]
        }
        for key in invalid:
            self.checkProduct(key, invalid[key], self.assertFalse,
                              extraParams=d2dAttrs)

    def testTermDates(self):
        """Test term date rules.
        Rules tested:
            rule: Valid Tenor
        """
        term = { EIO: {'S&P 500 INDEX': 1827} }
        for termList,delta in [(term,1)]:
            self.setAndTestTerms(termList, delta,
                                 startAttrName='Trade Date',
                                 endAttrName='Option Expiration Date',
                                 **d2dAttrs)

    def _testCredit(self):
        """Test additionaly CDS Index/Matrix trade properties, this is
        an extention of the product test
        valid index
        valid multiplier
        """
        pass


if __name__ == "__main__":
    PyscalTestProgram()

