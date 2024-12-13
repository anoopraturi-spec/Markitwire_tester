
from pyscal.test.clearing.product import *
from pyscal.test.clearing.check import *

## class to evaluate arbitrary mark pascal code
class CheckRules(SetAndCheckEntity):

    rulebase = 'Clearing House LCH.SA'
    chbic = 'LCHSA'
    clearingHouseData.update({
        'Intended Clearing House': chbic,
        'Client Clearing Deal': True,
        'Auto Send For Clearing': True
    })

    def testValidProduct(self):
        """Perform the actions to test the specific product"""
        valid = {
            CDSIndex: [('iTraxx Europe Crossover Series 10 Version 1','10','1','12 Aug 2009','5.40','20 Dec 2018','EUR','ITRAXX-European'),
                       ('CDX.NA.IG.13','13','1','21 Sep 2009','1','20 Dec 2019','USD','CDX')],
            CDSMatrix: [('VODAFONE GROUP PUBLIC LIMITED COMPANY','England and Wales','Europe','EUR','Standard European Corporate','5y','ISIN','XS0169888558'),
                        ('IBM CAPITAL INC.','Delaware (US)','North America','USD','Standard North American Corporate','5y','ISIN','XS0169888558')],
        }
        for key in valid:
            self.checkProduct(key, valid[key], self.assertTrue)

    def testInvalidProduct(self):
        """Try to submit an invalid product or template"""
        invalid = {
            CCBS: [('EUR', 'USD', '1y'), ('GBP','CAD','1y')],
            BasisSwap: [('USD', '1y')],
            FRA: [('EUR', '1y', '2y', 'spot'),
                  ('CAD', '1y', '2y', 'spot')],
            OIS: [('CHF', '1y'), ('EUR', '1y'), ('GBP', '1y'), ('USD', '1y')],
            IRS: [('CHF', '1y'), ('EUR', '1y'), ('GBP', '1y'), ('USD', '1y')],
            EIO: [('S&P500INDEX','.SPX','WCB','AmericasMaster','European'),
                  ('FTSE 100 IDX','.FTSE','LSE','European Master','European')],
            ESO: [('IBM ORD', 'IBM.DE','GER','US4592001014','European Master','American')]
        }
        for key in invalid:
            self.checkProduct(key, invalid[key], self.assertFalse)

    def testInvalidTemplateSelection(self):
        invalid = {
            CDSIndex: [('iTraxx Europe Crossover Series 2 Version 1','2','1','17 Sep 2004','2.95','20 Mar 2015','EUR','iTraxx-European')],
        }
        for key in invalid:
            self.checkProduct(key, invalid[key], self.assertFalse)

    def testTermDates(self):
        """Test term date rules.
        Rules tested:
            rule: Trade At T Plus One
        """

        ## test Modification Effective Date
        p = CDSIndex(('CDX.NA.IG.13','13','1','21 Sep 2009','1','20 Dec 2019','USD','CDX'))
        validValues = { 'USD': [{'Trade Date': addBusinessDays(today(), 0)},
                                {'Trade Date': addBusinessDays(today(), 1)},
                                {'Trade Date': addBusinessDays(today(), -1)}] }
        invalidValues = { 'USD': [{'Trade Date': addBusinessDays(today(), -7)}] }
        self.setAndTestEntity(p, '', validValues, self.assertTrue)
        self.setAndTestEntity(p, '', invalidValues, self.assertFalse)

    def testNotional(self):
        cdi = CDSIndex(('CDX.NA.IG.13','13','1','21 Sep 2009','1','20 Dec 2019','USD','CDX'))

        ## make large number a string so not converted to sci notation
        valid = [1]
        invalid = [0]

        ## doesn't apply for rates :|
        #for product in [bs, irs, cdi, cdm]:
        for val in valid:
            self.attrTest(cdi, 'Notional', val, self.assertTrue)
        for val in invalid:
            self.attrTest(cdi, 'Notional', val, self.assertFalse)

    def testTIWTRI(self):

        cdi = CDSIndex(('CDX.NA.IG.13','13','1','21 Sep 2009','1','20 Dec 2019','USD','CDX'))
        ## originating event, excl from clearing, originating tiw tri, assert type
        cases = [('Trade', False, '', self.assertTrue),
                 ('Trade', False, '', self.assertTrue),
                 ('Trade', True, '', self.assertTrue),
                 ('Backload', True, '', self.assertTrue),
                 ('Backload', False, 'value', self.assertTrue),
                 ('Backload', False, '', self.assertFalse)]

        for event,excl,tiwtri,assertType in cases:
            self.attrTest(cdi, "Originating TIW TRI", tiwtri,
                          assertType,
                          reverse=True,
                          extraParams={"Originating Event": event,
                                       "Excl from Clearing": excl})


    def DISABLED_testCredit(self):
        """Test additionaly CDS Index/Matrix trade properties, this is
        an extention of the product test
        valid index/matrix source
        valid family index
        valid index
        valid reference entity
        traded rate mandatory
        index not tranche
        """
        pass


if __name__ == "__main__":
    PyscalTestProgram()

