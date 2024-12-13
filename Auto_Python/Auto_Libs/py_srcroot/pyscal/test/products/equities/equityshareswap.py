#!/usr/bin/env python

"""Test script for the Equity Share Swaps template.
"""

import _pyscal
import pyscal
import pyscal.factoryplus
import equityswap
import pyscal.util
import calendar
import datetime
from pyscal.test import PyscalTestProgram, PyscalTestCase

fw = pyscal.factoryplus.FactoriesWrapper()

class EquityShareSwaps(equityswap.EquitySwaps):

    def __init__(self, secondParam):
        equityswap.EquitySwaps.__init__(self, secondParam, 'Equity Share Swap')

    def createEntity(self, equityName = 'BMW ORD', equityRIC = 'BMWG.DE', tenor = '1y', bulletEquity = False, docsType = 'European'):

        entity = pyscal.Entity('Equity Share Swap;1', fw.factories)

        entity['Equity Name'] = equityName
        entity['Equity RIC'] = equityRIC
        entity['Tenor'] = tenor
        entity['Bullet Equity'] = bulletEquity
        entity['Docs Type'] = docsType +' Master'
        entity.nextButton()

        self.entity = entity

        return self.entity


class Main(EquityShareSwaps):

    """ Test for the main tab of Equity Share Swaps
    """

    # Test for bug 29602
    def testAmerican2004InterndealerReturnType(self):
        """Check that return type is "Total Return" for American Master Trades with a Docs Sub-Type of "2004 Interdealer".
        """

        entity = self.createEntity(equityName = 'PEPSIAMERICAS ORD', equityRIC = 'PAS.N', docsType = 'Americas')

        # Set it to an initially incorrect test
        entity['Return Type'] = 'Price'
        entity['Docs Sub Type'] = '2004 Interdealer' # This line should cause Return Type to be set to "Total Return"

        # Now affirm our condition was met and we have Total Return.
        self.check('Return Type', 'Total')
        self.checkNotEnabled('Return Type') # This should be locked for this docs sub type

    # Test for the reopening issue of bug 29602.
    def testAppropriateEnablingOfAmericanReturnType(self):
        """Check that return type is enabled and disables at the appropriate times for American Master Trades".
        """

        entity = self.createEntity(equityName = 'PEPSIAMERICAS ORD', equityRIC = 'PAS.N', docsType = 'Americas')

        # Return Type shouuld be enable when private
        entity['Docs Sub Type'] = 'Private'
        self.checkEnabled('Return Type')

        # Return Type shouuld be disnable when 2004 Interdealer
        entity['Docs Sub Type'] = '2004 Interdealer'
        self.checkNotEnabled('Return Type')

        # Return Type shouuld be enable when 2009 ISDA
        entity['Docs Sub Type'] = '2009 ISDA'
        self.checkEnabled('Return Type')


    # Test for bug 29667
    def testSingleSidedDocsValues(self):
        """Check that return type is "Total Return" for American Master Trades with a Docs Sub-Type of "2004 Interdealer".
        """

        entity = self.createEntity(equityName = 'PEPSIAMERICAS ORD', equityRIC = 'PAS.N', docsType = 'Americas')

        # Set it to an initially incorrect test
        entity['Manual Confirm'] = True
        entity['Single Sided Docs Sub Type'] = 'Private'
        entity['Single Sided Docs Selection'] = 'Annex 2'

        # Now affirm our condition was met and we have Total Return.
        self.check('Docs Sub Type', 'Private')
        self.check('Docs Selection', 'Annex 2')

    # Test for bug 27677
    def testMutualExclusivityOfFixedRatePercentToFloatRateIndex(self):
        """Check that return type is "Total Return" for American Master Trades with a Docs Sub-Type of "2004 Interdealer".
        """

        entity = self.createEntity(equityName = 'PEPSIAMERICAS ORD', equityRIC = 'PAS.N', docsType = 'Americas')

        # Set it to an initially incorrect test, docsType = 'Americas'
        entity['Docs Sub Type'] = 'Private'
        entity['Docs Selection'] = 'Annex 1'
        entity['Notional Currency'] = 'USD'
        entity['Fixed Rate Indicator'] = True
        entity['Fixed Interest Rate'] = 5.0

        # Now test if fixed values are set then float are empty
        self.check('Floating Rate Index', None)
        self.check('Fixed Interest Rate', 5.0)

        entity['Fixed Rate Indicator'] = False

        # Now test if float values are set then fixed are empty
        self.check('Floating Rate Index', "USD-LIBOR-BBA")
        self.check('Fixed Interest Rate', None)

    # Test for bug 30032
    def testDocsSelectionRelevancyIsAppropriate(self):
        """Check that the docs seletions field's relevancy appropriate for the selected docs sub type".
        """

        entity = self.createEntity(equityName = 'PEPSIAMERICAS ORD', equityRIC = 'PAS.N', docsType = 'Americas')

        # Set it to an initially incorrect test
        entity['Docs Sub Type'] = 'Private'
        entity['Private Confirm AB'] = '20 May 2008; Annex 1; 20 May 2009; Annex 2; 20 May 2008; Annex 3' #emulate values that would be retrieved from the database
        entity['Docs Selection'] = 'Annex 1'

        # Now test Docs Selection is relevant for private docs types
        self.checkRelevant('Docs Selection')

        entity['Docs Sub Type'] = '2009 ISDA'

        # Now test Docs Selection is not relevant for other docs types which have a manual confirm
        self.checkNotRelevant('Docs Selection')

    # Test for bug 30032
    def testAmericanPrivateReturnType(self):
        """Check that return type defaults to its correct value for private docs sub types.
        """

        entity = self.createEntity(equityName = 'PEPSIAMERICAS ORD', equityRIC = 'PAS.N', docsType = 'Americas')

        # Set it to an initially incorrect test
        entity['Docs Sub Type'] = 'Private'
        entity['Private Confirm AB'] = '20 May 2008; Annex 1; 20 May 2009; Annex 2; 20 May 2008; Annex 3' #emulate values that would be retrieved from the database
        entity['Docs Selection'] = 'Annex 1'

        # Now affirm our condition was met and we have Total Return.
        self.check('Return Type', 'Total')
        self.checkEnabled('Return Type') # This should be locked for this docs sub type

    def testDepositoryReceiptAvailibleForAllRegions(self):
        pass

class FxRate( EquityShareSwaps, equityswap.FxRateMixin):

    """Tests for the FX Rate Functionality of Equity Share Swaps.  This work relates to bug 29775"""

    pass

class PositionChangeRevisionMixin( EquityShareSwaps, equityswap.PositionChangeRevisionMixin):
    pass


class EqShSwFloatDayBasis(EquityShareSwaps):

    """ This class is responsible for testing the default Float Day Basis in relation to Floating Rate Index."""

    def createEntity(self):
        self.entity = EquityShareSwaps.createEntity(self, 'BOMBAY SE SENSEX INDEX', '.BSESN', '1y', False, 'Global')
        self.entity['Docs Sub Type'] = "Private"
        return self.entity

    def testFloatDayBasis(self):
        self.createEntity()

        self.entity['Notional Currency'] = 'AUD'
        self.check('Floating Rate Index', 'AUD-BBR-BBSW')
        self.check('Float Day Basis', 'ACT/365.FIXED')
        self.entity['Floating Rate Index'] = 'AUD-LIBOR-BBA'
        self.check('Float Day Basis', 'ACT/360')

        self.entity['Notional Currency'] = 'CAD'
        self.check('Floating Rate Index', 'CAD-BA-CDOR')
        self.check('Float Day Basis', 'ACT/365.FIXED')

        self.entity['Notional Currency'] = 'CHF'
        self.check('Floating Rate Index', 'CHF-LIBOR-BBA')
        self.check('Float Day Basis', 'ACT/360')

        self.entity['Notional Currency'] = 'DKK'
        self.check('Floating Rate Index', 'DKK-CIBOR-DKNA13')
        self.check('Float Day Basis', 'ACT/360')
        self.entity['Floating Rate Index'] = 'DKK-CIBOR2-DKNA13'
        self.check('Float Day Basis', 'ACT/360')

        self.entity['Notional Currency'] = 'EUR'
        self.check('Floating Rate Index', 'EUR-EURIBOR-Reuters')
        self.check('Float Day Basis', 'ACT/360')
        self.entity['Floating Rate Index'] = 'EUR-LIBOR-BBA'
        self.check('Float Day Basis', 'ACT/360')
        self.entity['Floating Rate Index'] = 'EUR-EURIBOR-Telerate'
        self.check('Float Day Basis', 'ACT/360')

        self.entity['Notional Currency'] = 'GBP'
        self.check('Floating Rate Index', 'GBP-LIBOR-BBA')
        self.check('Float Day Basis', 'ACT/365.FIXED')

        self.entity['Notional Currency'] = 'HKD'
        self.check('Floating Rate Index', 'HKD-HIBOR-HKAB')
        self.check('Float Day Basis', 'ACT/365.FIXED')
        self.entity['Floating Rate Index'] = 'HKD-HIBOR-ISDC'
        self.check('Float Day Basis', 'ACT/360')

        self.entity['Notional Currency'] = 'IDR'
        self.check('Floating Rate Index', 'IDR-SOR-Reuters')
        self.check('Float Day Basis', 'ACT/360')
        self.entity['Floating Rate Index'] = 'IDR-SOR-Telerate'
        self.check('Float Day Basis', 'ACT/360')

        self.entity['Notional Currency'] = 'JPY'
        self.check('Floating Rate Index', 'JPY-LIBOR-BBA')
        self.check('Float Day Basis', 'ACT/360')

        self.entity['Notional Currency'] = 'KRW'
        self.check('Floating Rate Index', 'KRW-CD-KSDA-Bloomberg')
        self.check('Float Day Basis', 'ACT/365.FIXED')
        self.entity['Floating Rate Index'] = 'KRW-CD-3220'
        self.check('Float Day Basis', 'ACT/365.FIXED')

        self.entity['Notional Currency'] = 'MYR'
        self.check('Floating Rate Index', 'MYR-KLIBOR-BNM')
        self.check('Float Day Basis', 'ACT/365.FIXED')

        self.entity['Notional Currency'] = 'NOK'
        self.check('Floating Rate Index', 'NOK-NIBOR-NIBR')
        self.check('Float Day Basis', 'ACT/360')

        self.entity['Notional Currency'] = 'NZD'
        self.check('Floating Rate Index', 'NZD-BBR-FRA')
        self.check('Float Day Basis', 'ACT/360')
        self.entity['Floating Rate Index'] = 'NZD-BBR-Telerate'
        self.check('Float Day Basis', 'ACT/360')

        self.entity['Notional Currency'] = 'PLN'
        self.check('Floating Rate Index', 'PLN-WIBOR-WIBO')
        self.check('Float Day Basis', 'ACT/365.FIXED')

        self.entity['Notional Currency'] = 'SEK'
        self.check('Floating Rate Index', 'SEK-STIBOR-Bloomberg')
        self.check('Float Day Basis', 'ACT/360')
        self.entity['Floating Rate Index'] = 'SEK-STIBOR-SIDE'
        self.check('Float Day Basis', 'ACT/360')

        self.entity['Notional Currency'] = 'SGD'
        self.check('Floating Rate Index', 'SGD-SOR-Reuters')
        self.check('Float Day Basis', 'ACT/365.FIXED')
        self.entity['Floating Rate Index'] = 'SGD-SOR-Telerate'
        self.check('Float Day Basis', 'ACT/360')

        self.entity['Notional Currency'] = 'THB'
        self.check('Floating Rate Index', 'THB-THBFIX-Reuters')
        self.check('Float Day Basis', 'ACT/365.FIXED')
        self.entity['Floating Rate Index'] = 'THB-SOR-Reuters'
        self.check('Float Day Basis', 'ACT/365.FIXED')
        self.entity['Floating Rate Index'] = 'THB-SOR-Telerate'
        self.check('Float Day Basis', 'ACT/360')

        self.entity['Notional Currency'] = 'TRY'
        self.check('Floating Rate Index', 'TRY-TRYIBOR-Reuters')
        self.check('Float Day Basis', 'ACT/360')

        self.entity['Notional Currency'] = 'USD'
        self.check('Floating Rate Index', 'USD-LIBOR-BBA')
        self.check('Float Day Basis', 'ACT/360')
        self.entity['Floating Rate Index'] = 'USD-LIBOR-BBA-ON'
        self.check('Float Day Basis', 'ACT/360')

        self.entity['Notional Currency'] = 'ZAR'
        self.check('Floating Rate Index', 'ZAR-JIBAR-SAFEX')
        self.check('Float Day Basis', 'ACT/365.FIXED')
        self.entity['Floating Rate Index'] = 'ZAR-DEPOSIT-SAFEX'
        self.check('Float Day Basis', 'ACT/365.FIXED')




class EqShSwEuropeanPrivate(EquityShareSwaps):

    """ This class is responsible for testing the known conditions of the european private MCA."""

    def createEntity(self):
        self.entity = EquityShareSwaps.createEntity(self)
        self.entity['Docs Sub Type'] = "Private"
        self.entity['Docs Selection'] = "Annex 1"
        return self.entity

    def testRelevantFields(self):
        self.createEntity()
        self.checkNotRelevant('Break Indicator')
        self.checkNotRelevant('Dividend Settlement Currency')



class EqShSwEuropean2009ISDA(EquityShareSwaps):

    """ This class is responsible for testing the conditions layer out in the specs of bug 31294 for the implementation of
        the European 2009 ISDA Masters Confirmation Agreement for Equity Share Swaps. """

    def createEntity(self):
        self.entity = EquityShareSwaps.createEntity(self)
        self.entity['Docs Sub Type'] = "2009 ISDA"
        return self.entity

    def testRelevantFields(self):
        self.createEntity()
        self.checkRelevant('Linear Interpolation Type')
        self.checkRelevant('Opt Early Term Applicability')
        self.checkNotRelevant('Optional Early Termination')
        self.checkRelevant('Break Fee Election')
        self.checkRelevant('Default Break Fee Rate')
        self.checkRelevant('Break Fee Rate')
        self.checkRelevant('Hedging Party A')
        self.checkRelevant('Hedging Party B')
        self.checkRelevant('Declared Cash Is Linked')
        self.checkRelevant('Dividend Payment Dates')
        self.checkRelevant('Dividend Settlement Currency')
        self.checkRelevant('Declared Cash %')
        self.checkRelevant('Declared Cash Equiv %')
        self.checkRelevant('Treatment of Dividends')
        self.checkRelevant('Composition of Dividends')

    def testBug33553(self):
        self.createEntity()
        self.check('Declared Cash Equiv %', None)
        self.checkNotEnabled('Declared Cash Equiv %')

        # When we set T.O.D ro Cash equivalent then Declated Cash Equiv % should be enable, mandatory but initially blank.
        self.entity['Treatment of Dividends'] = 'CashEquivalent'
        self.check('Declared Cash Equiv %', None, ignoreErrors = True)
        self.checkEnabled('Declared Cash Equiv %')
        self.checkMandatory('Declared Cash Equiv %')

        # Test setting Declared Cash % causes the value to carry over to Declared Cash Equiv %
        self.entity['Declared Cash %'] = 75
        self.check('Declared Cash Equiv %', 75)

        # However test that setting Declared Cash Equiv % causes Declared Cash Equiv % to set independently of Declared Cash %
        self.entity['Declared Cash Equiv %'] = 50
        self.check('Declared Cash %', 75)
        self.check('Declared Cash Equiv %', 50)

        # Finally ensure setting T.O.D to Potential Adjustment Event clears Declared Cash Equiv %
        self.entity['Treatment of Dividends'] = 'PotentialAdjustmentEvent'
        self.check('Declared Cash Equiv %', None)

    def testControls(self):

        """ Test that the controls for this MCA as as specified in the specifications. """

        self.createEntity()
        view =  self.entity.entityType.FindViewDef("LFDT")
        env =  _pyscal.ExpressionEnvironment(self.entity.entity, self.entity.sideId)

        def checkMain():
            """ Check the main tabs against the specs. """
            mainPage = view.FindPage("Main")
            self.assertEqual( mainPage.FindControl("Effective Date 2").GetPrompt(env), "Effective")
            self.assert_( mainPage.FindControl("Effective Date 2").IsShownFor(env) )
            self.assert_( not mainPage.FindControl("Effective Date").IsShownFor(env) )

            self.assertEqual( mainPage.FindControl("Termination Date 2").GetPrompt(env), "Termination")
            self.assert_( mainPage.FindControl("Termination Date 2").IsShownFor(env) )
            self.assert_( not mainPage.FindControl("Termination Date").IsShownFor(env) )

            #self.assertEqual( mainPage.FindControl("Termination Date").GetPrompt(env), "Termination")
            #self.assert_( checkComboboxEntryExists(mainPage, "Related Exchange", "All Exchange"))

        def checkIndexSettlement():
            page = view.FindPage("Index/Settlement")
            #self.assertEqual( page.FindControl("Effective Date").GetPrompt(env), "Effective")
            #self.assert_( checkComboboxEntryExists(page, "Linear Interpolation Type", "All Exchange"))

            # Check defualt values
            self.check('Linear Interpolation Type', 'As Specified in Master Confirmation')
            self.check('Final Price Default Election', 'Close')
            self.assertEqual( page.FindControl("Final Price Default Election").GetPrompt(env), "Final Price Election")

        def checkAdditionalDetails():
            page = view.FindPage('Add\'l Details')

            # Check defualt values
            self.check('Opt Early Term Applicability', 'true')
            self.check('Break Fee Election', 'NotApplicable')
            self.check('Break Fee Rate', None)
            self.check('Hedging Party A', True)
            self.check('Hedging Party B', True)

            # Check Break Fee Election is enable dependent on Optional Early Termination
            self.entity['Optional Early Termination'] = False
            self.checkNotEnabled('Break Fee Election')

            for value in ['FlatFee', 'AmortizedFee', 'FlatFeeAndFundingFee', 'AmortizedFeeAandFundingFee']:
                self.entity['Break Fee Election'] = value
                self.checkEnabled('Break Fee Rate')
            for value in ['NotApplicable', 'FundingFee']:
                self.entity['Break Fee Election'] = value
                self.checkNotEnabled('Break Fee Rate')

            # Check precision on Break Fee Rate is 5dp.
            self.assertEqual(self.entity.getAttributeDataType('Break Fee Rate').GetDecimalPlaces(), 6)

        def checkDividends():
            page = view.FindPage('Dividends')

            # Check defualt values
            self.check('Dividend Payment Dates', 'Cash Settlement Payment Date')
            self.check('Dividend Settlement Currency', 'Settlement Currency')
            self.check('Declared Cash %', 100)
            self.check('Declared Cash Equiv %', None)
            self.check('Treatment of Dividends', 'PotentialAdjustmentEvent')
            self.check('Composition of Dividends', 'As Specified in Master Confirmation')

            self.assertEqual( page.FindControl("Treatment of Dividends").GetPrompt(env), "Treatment of Non-Cash Dividends")

            self.entity['Return Type'] = 'Total'
            self.entity['Dividend Payment Dates'] = 'Ex Payment Date'
            self.assert_( page.FindControl("Dividend Payment Offset").IsShownFor(env) )

        checkMain()
        checkIndexSettlement()
        checkAdditionalDetails()
        checkDividends()

class EqShSwapPanAsian2009ISDA(EquityShareSwaps):

    """ This class is responsible for testing the conditions layer out in the specs of bug 31294 for the implementation of
        the PanAsian 2009 ISDA Masters Confirmation Agreement for Equity Share Swaps. """

    def createEntity(self):
        self.entity = EquityShareSwaps.createEntity(self, equityName='HONG LOND HLDGS ORD', equityRIC='KYG459J1058', docsType='PanAsia')
        self.entity['Docs Sub Type'] = "2009 ISDA"
        return self.entity

    def testRelevantFields(self):
        self.createEntity()
        self.checkRelevant('Final Price Indicator')
        self.checkRelevant('Non Deliverable Flag')
        self.checkRelevant('Default Final Price')
        self.checkRelevant('Local Jurisdiction')
        self.checkRelevant('Linear Interpolation')
        self.checkRelevant('FX Indicator')
        self.checkRelevant('Hedging Party A')
        self.checkRelevant('Hedging Party B')
        self.checkRelevant('Determining Party A')
        self.checkRelevant('Determining Party B')
        self.checkRelevant('Calculation Agent Party A')
        self.checkRelevant('Calculation Agent Party B')
        self.checkRelevant('Opt Early Term Applicability')
        self.checkNotRelevant('Optional Early Termination')
        self.checkRelevant('Break Fee Election')
        self.checkRelevant('Default Break Fee Rate')
        self.checkRelevant('Break Fee Rate')


    def testControls(self):

        """ Test that the controls for this MCA as as specified in the specifications. """

        self.createEntity()
        view =  self.entity.entityType.FindViewDef("LFDT")
        env =  _pyscal.ExpressionEnvironment(self.entity.entity, self.entity.sideId)

        def checkMain():

            """ Check the main tabs against the specs. """
            mainPage = view.FindPage("Main")

            self.check('Parent Template', 'Pan Asia Master EQ SH SW')
            self.check('Related Exchange', 'All Exchanges')
            self.assertEqual( mainPage.FindControl("Non Deliverable Flag").GetPrompt(env), "Non Deliverable Settlement")

        def checkIndexSettlement():
            page = view.FindPage("Index/Settlement")

            # Check defualt values
            self.check('Local Jurisdiction', 'Applicable')
            self.check('Linear Interpolation', False)
            self.check('Final Price Default Election', 'Close')
            self.assertEqual( page.FindControl("Final Price Default Election").GetPrompt(env), "Final Price Election")

        def checkAdditionalDetails():
            page = view.FindPage('Add\'l Details')

            # Check defualt values
            self.check('Opt Early Term Applicability', 'true')
            self.check('Break Fee Election', 'NotApplicable')
            self.check('Break Fee Rate', None)
            self.check('Hedging Party A', True)
            self.check('Hedging Party B', True)
            self.check('Determining Party A', True)
            self.check('Determining Party B', True)
            self.check('Calculation Agent Party A', True)
            self.check('Calculation Agent Party B', True)

            # Check Break Fee Election is enable dependent on Optional Early Termination
            self.entity['Optional Early Termination'] = False
            self.checkNotEnabled('Break Fee Election')

            for value in ['FlatFee', 'AmortizedFee', 'FlatFeeAndFundingFee', 'AmortizedFeeAandFundingFee']:
                self.entity['Break Fee Election'] = value
                self.checkEnabled('Break Fee Rate')
            for value in ['NotApplicable', 'FundingFee']:
                self.entity['Break Fee Election'] = value
                self.checkNotEnabled('Break Fee Rate')

            # Check precision on Break Fee Rate is 5dp.
            self.assertEqual(self.entity.getAttributeDataType('Break Fee Rate').GetDecimalPlaces(), 5)

        def checkDividends():
            page = view.FindPage('Dividends')

            # Check defualt values
            self.check('Dividend Payment Dates', 'Share Payment')
            self.check('Dividend Percentage', None)

        checkMain()
        checkIndexSettlement()
        checkAdditionalDetails()
        checkDividends()

    def testFinalPriceElection(self):
        self.createEntity()
        self.entity['Hedging Party A'] = True
        self.entity['Hedging Party B'] = True
        self.check('Final Price Default Election', 'Close')
        self.checkNotEnabled('Final Price Default Election')

        self.entity['Hedging Party A'] = False
        self.entity['Hedging Party B'] = True
        self.checkEnabled('Final Price Default Election')
        self.entity['Final Price Default Election'] = 'Hedge Execution'
        self.check('Final Price Default Election', 'Hedge Execution')

    def testDualCheckboxes(self):

        """ Test the calculation function lock of pairs party checkboxes. """
        self.createEntity()

        def testPartyCheckboxPairs(checkboxName):

            partyA = checkboxName + " Party A"
            partyB = checkboxName + " Party B"

            self.entity[partyA] = True
            self.entity[partyB] = True
            self.check(partyA, True)
            self.check(partyB, True)

            self.entity[partyA] = False
            self.check(partyA, False)
            self.check(partyB, True)

            self.entity[partyB] = False
            self.check(partyA, True)
            self.check(partyB, False)

            self.entity[partyA] = False
            self.check(partyA, False)
            self.check(partyB, True)

        testPartyCheckboxPairs("Hedging")
        testPartyCheckboxPairs("Determining")
        testPartyCheckboxPairs("Calculation Agent")

    def testNonDeliverableCurrency(self):
        """ Test we have the correct behavour for a trade with a non deliverable currency. """
        self.createEntity()
        self.entity['Currency'] = 'KRW'
        self.entity['Notional Currency'] = 'KRW'
        self.check('Non Deliverable Flag',True)
        self.check('FX Indicator', True)

    def testDeliverableNonJapaneseCurrency(self):
        """ Test we have the correct behavour for a deliverable trade with a non-japanese currency. """
        self.createEntity()
        self.entity['Final Price Default Election'] = 'Close'
        self.entity['Currency'] = 'HKD'
        self.entity['Notional Currency'] = 'HKD'
        self.entity['Settlement Currency'] = 'USD'
        self.check('Non Deliverable Flag',False)
        self.check('FX Indicator', True)

    def testDeliverableJapaneseCurrency(self):
        """ Test we have the correct behavour for a deliverable trade with a japanese currency. """
        # Bug#36733 changes this behaviour to allow settlement currency to be selected for a PanAsia JPY trade
        self.createEntity()
        self.entity['Currency'] = 'JPY'
        self.entity['Notional Currency'] = 'JPY'
        self.check('Non Deliverable Flag',False)
        self.check('FX Indicator', False)
        self.check('Settlement Currency', 'JPY')
        self.checkEnabled('Settlement Currency')







class TestBug31449(PyscalTestCase):

    def testBug31449(self):
        # Test how the various permutations of equity share swaps and {DR Annex Type} affect the
        # Add'l Details page

        # There are 3 different sets of default values for Optional Early Termination fields - Applicability, Date
        # and Electing Party. Each MCA uses a different default values set and there is no logic why particular MCA
        # uses a particular default value set.
        def checkOptionalEarlyTerminationDefaults(entity, option):

            if (option == 'defaults1'):
                self.assertEqual(entity['Opt Early Term Applicability'], 'true')
                self.assertEqual(entity['Opt Early Term Date'], 'NotSpecified')
                self.assertEqual(entity['Opt Early Term Electing Pty A'], 'Both')
            else:
                self.assertEqual(entity['Opt Early Term Applicability'], 'AsSpecifiedInMasterConfirmation')
                self.assertEqual(entity['Opt Early Term Date'], None)
                self.assertEqual(entity['Opt Early Term Electing Pty A'], None)

        for entity in pyscal.util.generateEntities(fw, "Equity Share Swap", ('*Docs Type', '*'), ('Docs Sub Type', '*')):
#            self.assert_(entity.compoundTypeName.find('+') > -1) # Overlays applied?
            self.assert_(entity['Docs Sub Type'])
            env = _pyscal.ExpressionEnvironment(entity.entity, entity.sideId)
            view = entity.entityType.FindViewDef("LFDT")

            # There's an 'extended' page and a 'standard' page, and in some cases, a 'private' page
            privatePage = view.FindPage('Add\'l Details Private')
            extendedPage = view.FindPage('Add\'l Details Extended')
            standardPage = view.FindPage('Add\'l Details')

            # They both have the same label
            self.assertEqual(extendedPage.GetLabel(), 'Add\'l Details')
            self.assertEqual(standardPage.GetLabel(), 'Add\'l Details')

            # But only one of them should ever be shown
            self.assert_((not standardPage.IsShownFor(env)) or (not extendedPage.IsShownFor(env)))

            # This test iterates through each Docs Sub Type for each Docs Type - however, not all Sub Types
            # are valid for each Docs Type - the test was becoming very messy with various combinations falling
            # into the 'elif' bucket and working by chance.
            # Now, for each Docs Type, various checks are performed (in relation to the Add'l Details tab) that
            # are common to all relevant Sub Types, and there are specific Sub Type tests where relevant
            #
            page = None
            if entity['Docs Type'] == 'Americas Master':

                if entity['Docs Sub Type'] == '2004 Interdealer':
                    page = standardPage
                    checkOptionalEarlyTerminationDefaults(entity, 'defaults1')
                    self.assert_(not extendedPage.IsShownFor(env))
                    self.assert_(not privatePage.IsShownFor(env))
                    self.assert_(not standardPage.FindControl('ADTV Indicator'))
                    self.assert_(not standardPage.FindControl('Stock Loan Rate Indicator'))

                elif entity['Docs Sub Type'] == 'Private' or entity['Docs Sub Type'] == '2009 ISDA':
                    page = extendedPage
                    checkOptionalEarlyTerminationDefaults(entity, 'defaults2')

                    self.assert_(not standardPage.IsShownFor(env))
                    self.assert_(not privatePage.IsShownFor(env))
                    self.assert_(extendedPage.FindControl('ADTV Indicator'))
                    self.assert_(extendedPage.FindControl('Stock Loan Rate Indicator'))

            elif entity['Docs Type'] == 'European Master':

                if entity['Docs Sub Type'] == '2007 ISDA' or entity['Docs Sub Type'] == 'Private':
                    page = privatePage
                    checkOptionalEarlyTerminationDefaults(entity, 'defaults2')
                    self.assert_(not standardPage.IsShownFor(env))
                    self.assert_(not extendedPage.IsShownFor(env))
                elif entity['Docs Sub Type'] == '2009 ISDA':
                    page = standardPage
                    checkOptionalEarlyTerminationDefaults(entity, 'defaults1')
                    self.assert_(not privatePage.IsShownFor(env))
                    self.assert_(not extendedPage.IsShownFor(env))
                    self.assert_(standardPage.FindControl('Break Fee Election'))
                    self.assert_(standardPage.FindControl('Break Fee Rate'))
                    self.assert_(standardPage.FindControl('Hedging Party A'))
                    self.assert_(standardPage.FindControl('Hedging Party B'))

            elif entity['Docs Type'] == 'AEJ Master':

                if entity['Docs Sub Type'] == '2005 ISDA':
                    page = standardPage
                    checkOptionalEarlyTerminationDefaults(entity, 'defaults1')
                elif entity['Docs Sub Type'] == '2008 ISDA' or entity['Docs Sub Type'] == 'Private':
                    page = standardPage
                    checkOptionalEarlyTerminationDefaults(entity, 'defaults2')
                self.assert_(not extendedPage.IsShownFor(env))
                self.assert_(not privatePage.IsShownFor(env))

            elif entity['Docs Type'] == 'PanAsia Master':

                if entity['Docs Sub Type'] == '2009 ISDA':
                    page = standardPage
                    checkOptionalEarlyTerminationDefaults(entity, 'defaults1')
                    self.assert_(not extendedPage.IsShownFor(env))
                    self.assert_(not privatePage.IsShownFor(env))
                elif entity['Docs Sub Type'] == 'Private':
                    page = standardPage
                    checkOptionalEarlyTerminationDefaults(entity, 'defaults2')
                    self.assert_(not privatePage.IsShownFor(env))
                    self.assert_(not extendedPage.IsShownFor(env))

            elif entity['Docs Type'] == 'Global Master':
                # only Private
                if entity['Docs Sub Type'] == 'Private':
                    page = standardPage
                    checkOptionalEarlyTerminationDefaults(entity, 'defaults2')
                    self.assert_(not extendedPage.IsShownFor(env))
                    self.assert_(not privatePage.IsShownFor(env))

            if page is not None:
                self.assert_(page.IsShownFor(env))
                #
                # Switching {DR Annex Type} on and off should show/hide the Depository Receipt Box
                # controls
                entity['DR Annex Type'] = None
                self.assert_(not page.FindControl('Contractual Supplements Box').IsShownFor(env))
                entity['DR Annex Type'] = 'Full'
                self.assert_(page.FindControl('Contractual Supplements Box').IsShownFor(env))


def Debug():
    import sys
    print 'Attach debugger then press enter!'
    sys.stdin.readline()

if __name__ == '__main__':
    PyscalTestProgram()
