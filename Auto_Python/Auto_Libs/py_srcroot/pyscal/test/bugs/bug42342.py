#!/usr/bin/env python
import _pyscal
import pyscal
import pyscal.factoryplus
from pyscal.test import PyscalTestProgram, PyscalTestCase

fw = pyscal.factoryplus.FactoriesWrapper()

class TestBug42342(PyscalTestCase):

    def createEntity(self, docsSubType):
        """createEntity"""

        entity = pyscal.Entity('Equity Index Option', fw.factories)

        ## set the attributes for the template selection
        product, equityExchange, equityName, docsType = 'Equity Index Option', 'TYO', 'NIKKEI 225 INDEX', 'Japanese Master'

        ## setup initial entity
        entity['Equity Name'] = equityName
        entity['Equity Exchange'] = equityExchange
        entity['Docs Type'] = docsType
        ## apply overlays
        entity.nextButton()
        entity['Single Sided'] = True
        entity['Single Sided Docs Sub Type'] = docsSubType
        ## set the currency since it has no default
        entity['Currency'] = 'JPY'

        return entity


    ## check currencies are always visible
    def _testCurrencyVisible(self, docsSubType):
        """testCurrencyVisible"""

        ## create an entity
        entity = self.createEntity(docsSubType)

        pageControls = [
            ('Settlement', 'Settlement Currency'),
            ('Main', 'Premium Payment Currency Combo'),
        ]

        ## find the control bound to pageControl and determine if
        ## it is visible or not
        env = _pyscal.ExpressionEnvironment(entity.entity, entity.sideId)
        for pageControl in pageControls:
            view = entity.entityType.FindViewDef("LFDT")
            page = view.FindPage(pageControl[0])
            control  = page.FindControl(pageControl[1])

            ## check Settlement Currency is editable or not
            # MWDEV-26757 - Settlement Currency now editable
            # if docsSubType == '2005 ISDA':
            #    self.assertFalse(control.IsEnabledFor(env),
            #                     pageControl[1] + 'attribute should be non-editable')
            #elif docsSubType == '2008 ISDA':
            if docsSubType == '2008 ISDA':
                self.assertTrue(control.IsEnabledFor(env),
                                 pageControl[1] + ' attribute should be editable')


    ## check premium payment currency field is not visible for non
    ## single sided deals
    def doTestPpCcyReadOnly(self):
        """testPpCcyReadOnly"""

        ## create an entity
        entity = self.createEntity(None)

        ## set non- single sided
        entity['Single Sided'] = False

        ## find the control bound to pageControl and determine if
        ## it is visible or not
        view = entity.entityType.FindViewDef("LFDT")
        page = view.FindPage('Main')
        control  = page.FindControl('Premium Payment Ccy Copy')
        env = _pyscal.ExpressionEnvironment(entity.entity, entity.sideId)

        ## check Premium Payment Ccy Copy is not editable
        ## if attribute is not editable it won't have a IsEnabledFor
        ## method but I cannot test for this so use a try statement
        try:
            control.IsEnabledFor(env)
        except AttributeError:
            self.assertFalse(0, 'Premium Payment Ccy Copy attribute should be non-editable')



    ## Check that changing the Docs Sub Type from 2008 to 2005 reverts
    ## the Settlement Currency from what ever was selected to JPY
    def doTestSettlementCurrency(self):
        """testSettlementCurrency"""

        ## create an entity
        entity = self.createEntity(None)

        ## check the Settlement Currency reverts to JPY when selecting
        ## 2008 ISDA then 2005 ISDA
        entity['Single Sided Docs Sub Type'] = '2008 ISDA'
        entity['Settlement Currency'] = 'AUD'

        ## changing Docs Sub Type should revert Settlement Currency
        entity['Single Sided Docs Sub Type'] = '2005 ISDA'
        self.assertEqual(entity['Settlement Currency'], 'JPY')


    ## check source fields are visible depending on FX Details
    def doTestPpc(self):

        ## create an entity
        entity = self.createEntity(None)

        ## check the Settlement Currency changes as Premium Payment
        ## Currency does
        entity['Single Sided Docs Sub Type'] = '2008 ISDA'
        entity['Premium Payment Currency'] = 'AUD'

        ## changing Premium Payment Currency should change Settlement
        ## Currency
        self.assertEqual(entity['Settlement Currency'], 'AUD')


    def testCurrencyVisible(self):
        for docsSubType in ['2005 ISDA', '2008 ISDA']:
            self._testCurrencyVisible(docsSubType)

    def testPpCcyReadOnly(self):
        self.doTestPpCcyReadOnly()

    def testSettlementCurrency(self):
        self.doTestSettlementCurrency()

    def _testPpc(self):
        self.doTestPpc()


if __name__ == "__main__":
    PyscalTestProgram()

