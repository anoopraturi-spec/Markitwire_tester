
from pyscal.test.clearing.product import *
from pyscal.test.clearing.check import *
import copy

## class to evaluate arbitrary mark pascal code
class CheckRules(SetAndCheckEntity):

    rulebase = 'Clearing House IDCG'
    chbic = 'IDCG'
    clearingHouseData.update({
        'Intended Clearing House': chbic,
        'Client Clearing Deal': True,
        'Auto Send For Clearing': True
    })

    def testValidProduct(self):
        """Perform the actions to test the specific product"""
        valid = {
            FRA: [('USD', '12m', '18m', 'spot')],
            OIS: [('USD', '1y')],
            IRS: [('USD', '1y')],
        }
        for key in valid:
            self.checkProduct(key, valid[key], self.assertTrue)

    def testInvalidProduct(self):
        """Try to submit an invalid product or template"""
        invalid = {
            CCBS: [('EUR', 'USD', '1y'), ('GBP','CAD','1y')],
            BasisSwap: [('USD', '1y')],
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
            IRS: [('AUD', '1y'), ('CAD', '1y'), ('JPY', '1y')],
            FRA: [('AUD', '1y', '2y', 'spot'),
                  ('CAD', '1y', '2y', 'spot'),
                  ('JPY', '1y', '2y', 'spot')],
            OIS: [('AUD', '1y'), ('CAD', '1y'), ('JPY', '1y')],
        }
        for key in invalid:
            self.checkProduct(key, invalid[key], self.assertFalse)

    def testHolidayCentres(self):
        """Test Index, Payment and Fixing Holiday Centres"""

        holidayCentres = {
            'USD': [
                {'Fixing Holiday Centres': 'GBLO', 'Payment Holiday Centres': 'USNY;GBLO', 'Roll Holiday Centres': 'USNY;GBLO'},
                {'Fixing Holiday Centres': 'GBLO', 'Payment Holiday Centres': 'USNY;GBLO', 'Roll Holiday Centres': 'USNY;GBLO'},
                {'Fixing Holiday Centres': 'GBLO', 'Payment Holiday Centres': 'USNY', 'Roll Holiday Centres': 'USNY'},
            ],
        }
        fraHolidayCentres = {
            'USD': [
                {'Fixing Holiday Centres': 'GBLO', 'Payment Holiday Centres': 'GBLO;USNY'},
            ],
        }
        invalidHolidayCentres = {
            'USD': [
                {'Fixing Holiday Centres': 'USNY;GBLO', 'Payment Holiday Centres': 'USNY', 'Roll Holiday Centres': 'USNY'},
                {'Fixing Holiday Centres': 'GBLO', 'Payment Holiday Centres': 'USNY;NZAU;GBLO', 'Roll Holiday Centres': 'USNY;NZAU;GBLO'},
                {'Fixing Holiday Centres': 'GBLO', 'Payment Holiday Centres': 'GBLO', 'Roll Holiday Centres': 'GBLO'},
                {'Fixing Holiday Centres': 'USNY', 'Payment Holiday Centres': 'USNY', 'Roll Holiday Centres': 'USNY'},
            ],
        }
        oisInvalidHolidayCentres = {
            'USD': [
                {'Fixing Holiday Centres': 'GBLO', 'Payment Holiday Centres': 'USNY;NZAU;GBLO', 'Roll Holiday Centres': 'USNY;NZAU;GBLO'},
            ],
        }
        diffRollPaymentCentres = {
            'USD': [
                {'Fixing Holiday Centres': 'EUTA', 'Payment Holiday Centres': 'EUTA', 'Roll Holiday Centres': 'GBLO'},
                {'Fixing Holiday Centres': 'EUTA', 'Payment Holiday Centres': 'EUTA;GBLO', 'Roll Holiday Centres': 'EUTA'},
                {'Fixing Holiday Centres': 'EUTA', 'Payment Holiday Centres': 'EUTA', 'Roll Holiday Centres': 'USNY'},
            ]
        }

        ## delete 'Roll Holiday Centres'
        fraInvalidHolidayCentres = copy.deepcopy(invalidHolidayCentres)
        for holidayCentresList in [fraInvalidHolidayCentres]:
            for k in holidayCentresList:
                for d in holidayCentresList[k]:
                    del d['Roll Holiday Centres']

        irs = IRS()
        ois = OIS()
        fra = FRA()
        products = [
            ## check valid and invalid holiday centres
            (irs, holidayCentres, self.assertTrue),
            (irs, invalidHolidayCentres, self.assertFalse),
            (ois, holidayCentres, self.assertTrue),
            (ois, oisInvalidHolidayCentres, self.assertFalse),
            (fra, fraHolidayCentres, self.assertTrue),
            (fra, fraInvalidHolidayCentres, self.assertFalse),
            ### test different roll and payment holiday centres
            (irs, diffRollPaymentCentres, self.assertFalse),
            (ois, diffRollPaymentCentres, self.assertFalse),
        ]
        for product, centres, assertType in products:
            self.setAndTestEntity(product, '', centres, assertType)

    def testDayCountFraction(self):
        """Check rules for standard and IMM rolls fixed/float day basis"""

        fixedDcfs = {
            'USD': ['ACT/ACT', '30/360', 'ACT/365.FIXED', 'ACT/360']
        }
        floatDcfs = {
            'USD': ['30/360', 'ACT/365.FIXED', 'ACT/360']
        }
        invalidDcfs = {
            'USD': ['ACT/ACT.ISDA','30E/360','30E/360.ISDA',
                    'ACT/365.ISDA','ACT/ACT.ISMA','ACT/ACT.ICMA','ACT/ACT.AFB']
        }

        irs = IRS()
        rolls = {'Rolls Type': 'Standard'}
        self.setAndTestEntity(irs, 'Fixed Day Basis', fixedDcfs, self.assertTrue,
                             extraParams=rolls)
        self.setAndTestEntity(irs, 'Fixed Day Basis', invalidDcfs, self.assertFalse,
                              extraParams=rolls)
        self.setAndTestEntity(irs, 'Float Day Basis', floatDcfs, self.assertTrue,
                              extraParams=rolls)
        self.setAndTestEntity(irs, 'Float Day Basis', invalidDcfs, self.assertFalse,
                              extraParams=rolls)

    def testTermDates(self):
        """Test term date rules.
        Rules tested:
            rule: Minimum Term
            rule: IRS Minimum Residual Term
            rule: Minimum Residual Term
            rule: Maximum Residual Term
            rule: OIS Maximum Residual Term
            rule: FRA Maturity Date
            rule: Fixing Days Offset and Fixing Financial Centres

            rule: Payment Date Business Day Convention and Adjustments
            rule: Payment Date Business Day Convention
        """

        ## lags
        shortFixingDays = {
            FRA: {-2: ['USD']},
            IRS: {-2: ['USD']}
        }
        ## terms
        ## TODO: these rules are all sorts of broken!!
        ## they contain .... {Currency} <> 'USD'.... even thought USD is the
        ## only clearable currency, some are also no in any rule set either :s
        #shortMinTerms = {
        #    IRS: {31: ['USD']},
        #    OIS: {32: ['USD']},
        #    FRA: {30: ['USD']}
        #}
        shortMinResidTerms = {
            IRS: {31: ['USD']},
            OIS: {2: ['USD']},
        }
        shortMaxResidTerms = {
            IRS: {10956: ['USD']},
            OIS: {729: ['USD']},
            FRA: {730: ['USD']},
        }

        ## invert inner map so currency is key with current key as its value
        #minTerms = invertMapList(shortMinTerms)
        minResidTerms = invertMapList(shortMinResidTerms)
        maxResidTerms = invertMapList(shortMaxResidTerms)
        fixingDays = invertMapList(shortFixingDays)

        tradeDate = addBusinessDays(today(), 0, pretty=False)

        ## test min, max, residual term dates
        for termList,delta in [#(minTerms, -1),
                               (minResidTerms, -1),
                               (maxResidTerms, 1)]:
            self.setAndTestTerms(termList, delta)

        ## test payment lag, fixing days offset
        for listType, attrName in [(fixingDays,'Fixing Days Offset')]:
            for productType in listType:
                product = productType()
                for currency,value in listType[productType].iteritems():
                    ## reset the entity
                    product.setTemplateSelection((currency,))
                    self.attrTest(product, attrName, value, self.assertTrue)
                    self.attrTest(product, attrName, value+1, self.assertFalse)

    def _testPaymentFreq(self):
        """Test payment frequencies
         rule: Fixed Payment Frequency
         etc
        """


if __name__ == "__main__":
    PyscalTestProgram()

