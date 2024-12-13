import pyscal
import _pyscal
import pyscal.factoryplus
from pyapi.swxml import EvalXPath, Parse

from pyscal.test import PyscalTestProgram, PyscalTestCase

attrGroup1 = 'Insolvency Filing', 'Loss Of Stock Borrow', 'Increased Cost Of Stock Borrow', 'Stock Loan Rate Indicator'
attrGroup2 = 'Initial Stock Loan Rate', 'Max Stock Loan Rate'
attrGroup3 = 'Optional Early Termination', 'Break Funding Recovery'

fw = pyscal.factoryplus.FactoriesWrapper()

class TestBug29308(PyscalTestCase):

    def createEntityAndEnv(self):

        entity = pyscal.Entity("Equity Index Swap", fw.factories)
        entity['Docs Type'] = 'Americas Master'
        entity['Tenor'] = '1y'
        entity.nextButton()

        entity['Docs Sub Type'] = '2009 ISDA'
        entity['Notional Currency'] = 'USD'
        entity['Dividend Payment Dates'] = 'Share Payment'

        return entity, _pyscal.ExpressionEnvironment(entity.entity, entity.sideId)

    def testSWML(self):

        entity, env = self.createEntityAndEnv()

        def checkNodeAndAncestors(nodeName, value, ancestorNames):
            nodes = EvalXPath(dom, '//fpml:' + nodeName)
            self.assertEqual(len(nodes), 1)
            self.assertEqual(nodes[0].text, value)

            ancestor = nodes[0]
            for ancestorName in ancestorNames:
                ancestor = ancestor.getparent()
                tag = ancestor.tag
                if '}' in tag:
                    tag = tag.split('}')[1]
                self.assertEqual(tag, ancestorName)

        def checkNoNode(nodeName):
            nodes = EvalXPath(dom, '//fpml:' + nodeName)
            self.assertEqual(len(nodes), 0)

        def validateAttributes():
            for attribute in attrGroup1 + attrGroup2 + attrGroup3:
                self.assertEqual(entity.validateAttribute(attribute), (_pyscal.ErrorSeverity.ES_NoError, []))

        validateAttributes()

        # Only 4.9 and above is supported
        for unsupportedVersion in '4.4', '4.5', '4.6', '4.7':
            try:
                _pyscal.GenerateSWML(entity.entity, entity.sideId, unsupportedVersion)
                self.assert_(False)
            except Exception as e:
                self.assert_(str(e).find('Equity Index Swap not supported by this version of SWML') >= 0)

        #  4.9 and recommended version (9999.0) should be the same
        swml = _pyscal.GenerateSWML(entity.entity, entity.sideId, '9999.0')
        self.assertEqual(swml, _pyscal.GenerateSWML(entity.entity, entity.sideId, '4.9'))
        dom = Parse(swml)

        checkNodeAndAncestors('masterConfirmationType', 'ISDA2009EquitySwapAmericas', ['masterConfirmation', 'documentation'])
        checkNodeAndAncestors('futuresPriceValuation', 'false', ['valuationRules', 'valuationPriceFinal'])
        checkNodeAndAncestors('interpolationMethod', 'LinearZeroYield', ['interestCalculation',])

        # The additional disruption event elements should not be emitted unless
        # {Additional Disruption Events} is set to true
        adeNodeNames = 'insolvencyFiling', 'lossOfStockBorrow', 'increasedCostOfStockBorrow', 'swStockLoanRate', #'swStockLoanRateIndicator'
        for nodeName in adeNodeNames:
            checkNoNode(nodeName)

        # Make some changes and regenerate the swml
        entity['Futures Price Valuation'] = False
        entity['Declared Cash %'] = '12.34'
        entity['Linear Interpolation'] = False
        entity['Additional Disruption Events'] = True
        entity['Opt Early Term Applicability'] = 'true'
        entity['Break Funding Recovery'] = True
        validateAttributes()
        swml = _pyscal.GenerateSWML(entity.entity, entity.sideId, '9999.0')
        dom = Parse(swml)

        checkNodeAndAncestors('masterConfirmationType', 'ISDA2009EquitySwapAmericas', ['masterConfirmation', 'documentation'])
        checkNodeAndAncestors('futuresPriceValuation', 'false', ['valuationRules', 'valuationPriceFinal'])
        checkNodeAndAncestors('declaredCashEquivalentDividendPercentage', '0.1234', ['dividendConditions', 'return', 'returnLeg'])
        checkNodeAndAncestors('declaredCashDividendPercentage', '0.1234', ['dividendConditions', 'return', 'returnLeg'])
        checkNodeAndAncestors('interpolationMethod', 'None', ['interestCalculation',])
        checkNodeAndAncestors('optionalEarlyTermination', 'true', ['equitySwapTransactionSupplement',])
        checkNodeAndAncestors('breakFundingRecovery', 'true', ['equitySwapTransactionSupplement',])

        entity['Declared Cash Equiv %'] = '98.76'
        swml = _pyscal.GenerateSWML(entity.entity, entity.sideId, '9999.0')
        dom = Parse(swml)

        checkNodeAndAncestors('declaredCashEquivalentDividendPercentage', '0.9876', ['dividendConditions', 'return', 'returnLeg'])
        checkNodeAndAncestors('declaredCashDividendPercentage', '0.1234', ['dividendConditions', 'return', 'returnLeg'])

        # The additional disruption event elements should all be emitted with their default
        # false values
        for name in 'insolvencyFiling', 'lossOfStockBorrow', 'increasedCostOfStockBorrow':
            checkNodeAndAncestors(name, 'false', ['additionalDisruptionEvents', 'extraordinaryEvents', 'equitySwapTransactionSupplement'])

        # The stock loan indicator is false, so there is no swStockLoanRate element
        checkNodeAndAncestors('swStockLoanRateIndicator', 'false', ['swEquitySwapDetails',])

        # Switch on all of the additional disruption event elements
        entity['Insolvency Filing'] = True
        entity['Loss Of Stock Borrow'] = True
        entity['Increased Cost Of Stock Borrow'] = True
        entity['Stock Loan Rate Indicator'] = True
        entity['Initial Stock Loan Rate'] = 98.76
        entity['Max Stock Loan Rate'] = 12.34
        validateAttributes()
        swml = _pyscal.GenerateSWML(entity.entity, entity.sideId, '9999.0')
        dom = Parse(swml)

        for name in 'insolvencyFiling', 'lossOfStockBorrow', 'increasedCostOfStockBorrow':
            checkNodeAndAncestors(name, 'true', ['additionalDisruptionEvents', 'extraordinaryEvents', 'equitySwapTransactionSupplement'])

        checkNodeAndAncestors('swStockLoanRateIndicator', 'true', ['swEquitySwapDetails',])
        checkNodeAndAncestors('maximumStockLoanRate', '0.1234', ['swStockLoanRate', 'swEquitySwapDetails'])
        checkNodeAndAncestors('initialStockLoanRate', '0.9876', ['swStockLoanRate', 'swEquitySwapDetails'])

    def testLayouts(self):

        entity, env = self.createEntityAndEnv()

        # Check controls on main page
        view = entity.entityType.FindViewDef("LFDT")

        # Check for collisions
        collisions = pyscal.util.validateViews(entity, entity.sideId)
        if len(collisions) > 0:
            self.assert_(not 'collisions: ', '\n'.join([collision.description() for collision in collisions]))

        def findControlsForAttribute(page, attributeName):
            """Return a list of controls that are bound to the specified attribute"""
            controls = []
            for control in page.Controls:
                boundControl = _pyscal.ControlDefToBoundControlDef(control)
                if boundControl and boundControl.GetAttributeName().__str__() == attributeName and boundControl.IsShownFor(env):
                    controls.append(control)
            return controls

        def getSingleControl(page, attributeName):
            controls = findControlsForAttribute(page, attributeName)
            self.assertEqual(len(controls), 1)
            return controls[0]

        def checkMainPage():

            page = view.FindPage("Main")
            self.assert_(page.IsShownFor(env))

            # Related Exchange
            # Should be readable/writeable dependent on {Futures Price Valuation}
            # Should be bound to 'RelatedExchange'
            # Default for FPV is now false for ISDA 20009, to Related Exchange disabled by default
            control = getSingleControl(page, 'Related Exchange')
            self.assertEqual(control.GetPrompt(env), 'Related Exchange')
            self.assertEqual(entity['Related Exchange'], 'All Exchanges')
            self.assert_(not entity.entityType.FindAttribute('Related Exchange').IsEnabledIn(env))

            # Initial Price Currency
            # Read Only - 'USD'
            controls = findControlsForAttribute(page, 'Notional Currency')
            self.assertEqual(len(controls), 3) # There are 3 controls for Notional Currency
            self.assert_(not entity.entityType.FindAttribute('Notional Currency').IsEnabledIn(env))
            self.assertEqual(entity['Notional Currency'], 'USD')

            # Futures Price Valuation
            # Editable - default unchecked for ISDA 2009
            control = getSingleControl(page, 'Futures Price Valuation')
            self.assert_(entity.entityType.FindAttribute('Futures Price Valuation').IsEnabledIn(env))
            self.assertEqual(entity['Futures Price Valuation'], False)

            # The Break Indicator prompt is not now present at all
            control = page.FindControl('Break Indicator Prompt')
            self.assert_(control is None)

            # Equity Notional Reset should appear
            control = page.FindControl('Equity Notional Reset')
            self.assert_(control.IsShownFor(env))

            # Pull the generated exchanges list in from the generated files
            # Expect at least three (should be lots)
            exchanges = entity.getValidValuesForAttribute('Related Exchange')
            self.assert_(len(exchanges) > 2)
            self.assert_(exchanges.count('All Exchanges') > 0)
            self.assert_(exchanges.count('None') > 0)

            # Turn {Futures Price Valuation} back on, {Related Exchange} should go back to
            # "All Exchanges" and editable
            entity['Futures Price Valuation'] = True
            self.assert_(entity.entityType.FindAttribute('Related Exchange').IsEnabledIn(env))
            self.assertEqual(entity['Related Exchange'], 'All Exchanges')

            # Set the exchange to something other than 'All Exchanges'
            self.assert_(entity.entityType.FindAttribute('Related Exchange').IsEnabledIn(env))
            anExchange = exchanges[-1]
            self.assertNotEqual(anExchange, 'All Exchanges')
            entity['Related Exchange'] = anExchange
            self.assertEqual(entity['Related Exchange'], anExchange)

        checkMainPage()

        def checkIndexSettlementPage():

            page = view.FindPage("Index/Settlement")
            self.assert_(page.IsShownFor(env))

            # Settlement Currency
            # Read Only - USD
            control = getSingleControl(page, 'Settlement Currency')
            self.assertEqual(entity['Settlement Currency'], 'USD')
            self.assert_(not entity.entityType.FindAttribute('Settlement Currency').IsEnabledIn(env))

            # Payment Date Offset
            control = getSingleControl(page, 'Payment Date Offset')
            self.assertEqual(entity['Payment Date Offset'], 3)
            self.assert_(entity.entityType.FindAttribute('Payment Date Offset').IsEnabledIn(env))

            # Futures Price Valuation
            control = getSingleControl(page, 'Futures Price Valuation')

            # Linear Interpolation
            control = getSingleControl(page, 'Linear Interpolation')
            self.assertEqual(entity['Linear Interpolation'], True)
            self.assert_(entity.entityType.FindAttribute('Linear Interpolation').IsEnabledIn(env))

        checkIndexSettlementPage()

        def checkSchedulePage():

            page = view.FindPage("Schedule")
            self.assert_(page.IsShownFor(env))

            # Payment Date Offset
            control = getSingleControl(page, 'Payment Date Offset')
            self.assertEqual(entity['Payment Date Offset'], 3)
            self.assert_(entity.entityType.FindAttribute('Payment Date Offset').IsEnabledIn(env))

        checkSchedulePage()

        def checkAttr(name, editable, value):
            editability = entity.entityType.FindAttribute(name).IsEnabledIn(env)
            if editable:
                self.assert_(editability)
            else:
                self.assert_(not editability)
            if value is not None:
                self.assertEqual(entity[name], value)

        def checkDividendsPage():

            page = view.FindPage("Dividends")
            self.assert_(page.IsShownFor(env))

            # Dividend Payment Offset
            control = getSingleControl(page, 'Dividend Payment Offset')
            checkAttr('Dividend Payment Offset', True, 3)

            # Declared Cash Equiv %
            for name in 'Declared Cash Equiv %', 'Declared Cash %':
                control = getSingleControl(page, name)
                checkAttr(name, True, None)

        checkDividendsPage()

        def checkAddlDetailsPage():

            page = view.FindPage("Add'l Details")
            self.assert_(page.IsShownFor(env))

            attrGroup1 = 'Insolvency Filing', 'Loss Of Stock Borrow', 'Increased Cost Of Stock Borrow', 'Stock Loan Rate Indicator'
            attrGroup2 = 'Initial Stock Loan Rate', 'Max Stock Loan Rate'
            attrGroup3 = 'Optional Early Termination', 'Break Funding Recovery'

            control = getSingleControl(page, 'Additional Disruption Events')
            checkAttr('Additional Disruption Events', True, False)

            for name in attrGroup1:
                control = getSingleControl(page, name)
                checkAttr(name, False, None)

            for name in attrGroup2:
                control = getSingleControl(page, name)
                checkAttr(name, False, None)

            # Opt Early Term Applicability is enabled and default value is 'As Specified In Master Confirmation'
            control = getSingleControl(page, 'Opt Early Term Applicability')
            checkAttr('Opt Early Term Applicability', True, 'AsSpecifiedInMasterConfirmation')

            # Break Funding Recovery is disabled (because Optional Early Termination is ASIMC)
            # and false
            control = getSingleControl(page, 'Break Funding Recovery')
            checkAttr('Break Funding Recovery', False, False)

            # Checking 'Additional Disruption Events' enables the sub-controls
            entity['Additional Disruption Events'] = True
            checkAttr('Additional Disruption Events', True, True)
            for name in attrGroup1:
                control = getSingleControl(page, name)
                checkAttr(name, True, False)

            for name in attrGroup2:
                control = getSingleControl(page, name)
                checkAttr(name, False, None)

            # Opt Early Term Applicability is enabled and set as ASIMC
            checkAttr('Opt Early Term Applicability', True, 'AsSpecifiedInMasterConfirmation')
            # Break Funding Recovery is disabled (because Opt Early Term Applicability is ASIMC)
            # and false
            checkAttr('Break Funding Recovery', False, False)

            # Checking 'Stock Loan Rate Indicator' enables attrGroup2
            entity['Stock Loan Rate Indicator'] = True
            checkAttr('Additional Disruption Events', True, True)
            checkAttr('Stock Loan Rate Indicator', True, True)

            for name in attrGroup2:
                control = getSingleControl(page, name)
                checkAttr(name, True, None)

            # Setting Opt Early Term Applicability to 'true' should bring Break Funding Recovery
            # into play
            entity['Opt Early Term Applicability'] = 'AsSpecifiedInMasterConfirmation'
            checkAttr('Opt Early Term Applicability', True, 'AsSpecifiedInMasterConfirmation')
            checkAttr('Break Funding Recovery', False, False)
            entity['Opt Early Term Applicability'] = 'true'
            checkAttr('Opt Early Term Applicability', True, 'true')
            checkAttr('Break Funding Recovery', True, True)

            # Setting Opt Early Term Applicability to 'false' should disable and uncheck
            # Break Funding Recovery
            entity['Opt Early Term Applicability'] = 'false'
            checkAttr('Opt Early Term Applicability', True, 'false')
            checkAttr('Break Funding Recovery', False, False)

        checkAddlDetailsPage()


if __name__ == "__main__":
    PyscalTestProgram()
