
from pyscal.test.clearing.product import *
from pyscal.test.clearing.check import *

## class to evaluate arbitrary mark pascal code
class CheckRules(SetAndCheckEntity):

    rulebase = 'Clearing House KRX'
    chbic = 'KRXXCHLE'
    clearingHouseData.update({
        'Intended Clearing House': chbic,
        'Client Clearing Deal': True,
        'Auto Send For Clearing': True
    })

    def testValidProduct(self):
        """Perform the actions to test the specific product"""
        valid = {
            IRS: [('KRW', '1y')]
        }
        for key in valid:
            self.checkProduct(key, valid[key], self.assertTrue)

    def testInvalidProduct(self):
        """Try to submit an invalid product or template"""
        invalid = {
            CCBS: [('EUR', 'USD', '1y'), ('GBP','CAD','1y')],
            BasisSwap: [('CHF', '1y'), ('EUR', '1y'), ('GBP', '1y'), ('USD', '1y')],
            FRA: [('EUR', '1y', '2y', 'spot')],
            OIS: [('CHF', '1y'), ('EUR', '1y'), ('GBP', '1y'), ('USD', '1y')],
            CDSIndex: [('CDX.NA.IG.13','13','1','21 Sep 2009','1','20 Dec 2019','USD','CDX'),
                       ('iTraxx Europe Crossover Series 10 Version 1','10','1','12 Aug 2009','5.40','20 Dec 2018','EUR','ITRAXX-European')],
            CDSMatrix: [('VODAFONE GROUP PUBLIC LIMITED COMPANY','England and Wales','Europe','EUR','Standard European Corporate','5y','ISIN','XS0169888558'),
                        ('IBM CAPITAL INC.','Delaware (US)','North America','USD','Standard North American Corporate','5y','ISIN','XS0169888558')],
            EIO: [('S&P500INDEX','.SPX','WCB','AmericasMaster','European'),
                  ('FTSE 100 IDX','.FTSE','LSE','European Master','European')],
            ESO: [('IBM ORD', 'IBM.DE','GER','US4592001014','European Master','American')]
        }
        for key in invalid:
            self.checkProduct(key, invalid[key], self.assertFalse)

    def testInvalidTemplateSelection(self):
        invalid = {
            IRS: [('AUD', '1y'), ('CAD', '1y'), ('USD', '1y')],
        }
        for key in invalid:
            self.checkProduct(key, invalid[key], self.assertFalse)

    def testFixedRate5dp(self):
        """VCON only allows 5dp for Fixed Rate"""

        rule = 'Maximum Fixed Rate'
        irs = IRS()
        for rate,assertType in [(1.1234,self.assertTrue),
                               (1.12345,self.assertFalse)]:
            irs['Fixed Rate'] = rate

            ## check all rules
            result, message = irs.evaluateRule(self.rulebase, rule)
            self.doAssert(irs, result, message, assertType,
                          context='Fixed Rate = '+str(rate))


if __name__ == "__main__":
    PyscalTestProgram()

