#! /usr/bin/env python

"""Tests for equity option strategies
"""

from pyscal.util import *
from strategytestbase import EntityFactory
import strategytestbase
import _pyscal
import pyscal
from pyscal.test import PyscalTestProgram, PyscalTestCase

import datetime
import os
import sys

today = datetime.date.today()
today = datetime.date(today.year, today.month, today.day)

g_entityFactory = EntityFactory()
pyscal.static_data.setCurrentUser(g_entityFactory.fw)

g_entityFactory.factories.entityFactory.SetClientType("Trader")

def checkvals(expected, entity):
    errors = []
    for attrib, value in expected.iteritems():
        got_val = entity[attrib]
        if str(got_val) != value and not (got_val == None and value == ""):
            errors.append('value of {%s} incorrect. Expected "%s" got "%s"' % (attrib, value, got_val))
    assert len(errors) == 0, '\n'.join(errors)

def getBoundControl(entity, view, page, name):
    view = entity.entityType.FindViewDef(view)
    page = view.FindPage(page)
    ctrl = page.FindControl(name)
    return _pyscal.ControlDefToBoundControlDef(ctrl)

class TestControlEnablement(PyscalTestCase):

    def getControlEnabledness(self, controlName):
        boundControl = getBoundControl(self.entity, 'LFDT', 'Main', controlName)
        self.assert_(boundControl)
        env = _pyscal.ExpressionEnvironment(self.entity.entity, self.entity.sideId)
        return boundControl.IsEnabledFor(env)

    def checkEnabled(self, value, controlName):
        # Test the control is enabled/disabled
        #
        self.assertEqual(self.getControlEnabledness(controlName), value)

    def test_OptionExpirationDate_Enablement(self):

        for region in 'aej', 'japan', 'americas', 'europe':
            for type in 'index', 'share':

                self.entity = g_entityFactory.createOption(region, type)
                expected = True

                value = self.getControlEnabledness('Option Expiration Date')
                self.assertEqual(value, expected,
                    'Enableness of {Option Expiration Date} incorrect (%s instead of %s) ' % (value, expected) +
                    'entity type = "' + self.entity.compoundTypeName + '"')

    def test_IsStrategyTrade_StandardCase(self):

        self.entity = g_entityFactory.createAnAejIndexOption()

        self.checkEnabled(False, 'Is Strategy Trade')

        # Enable it
        #
        self.entity['Option Quantity'] = 15
        self.entity['Option Type'] = "Call"
        self.entity['Strike'] = 12.3
        self.entity['Premium'] = 15.2
        self.entity['Option Expiration Date'] = today + datetime.timedelta(30)

        self.checkEnabled(True, 'Is Strategy Trade')

        self.entity['Averaging Enabled'] = True
        self.checkEnabled(True, 'Is Strategy Trade')

    def test_IsStrategyTrade_ForwardStartingOptions(self):

        self.entity = g_entityFactory.createAnAejIndexOption()

        self.checkEnabled(False, 'Is Strategy Trade')

        self.entity['Docs Sub Type'] = "2007 ISDA"

        self.entity['Option Quantity'] = 150
        self.entity['Option Type'] = "C"
        self.entity['Strike Date'] = today + datetime.timedelta(2)
        self.entity['Strike %'] = 15
        self.entity['Premium'] = 12.25
        self.entity['Option Expiration Date'] = today + datetime.timedelta(30)

        self.entity['Averaging Enabled'] = True
        self.checkEnabled(False, 'Is Strategy Trade')

    def test_IsStrategyTrade_JapaneseShareOptionWithHedgeLevel(self):

        self.entity = g_entityFactory.createAJpyShareOption()

        self.checkEnabled(False, 'Is Strategy Trade')

        self.entity['Docs Sub Type'] = "2007 ISDA"

        self.entity['Option Quantity'] = 150
        self.entity['Option Type'] = "C"
        self.entity['Hedge Level'] = 23.0
        self.entity['Strike'] = 52.0
        self.entity['Premium'] = 56
        self.entity['Option Expiration Date'] = today + datetime.timedelta(30)

        self.checkEnabled(True, 'Is Strategy Trade')

class Duplicate(PyscalTestCase):

    def disabled_testResetStrategyAttributes(self):
        # The easiest (but probably not the best) way to test this is to directly
        # test the ResetStrategyAttributes pooscal function.
        # It would be better to test duplication at a higher level
        # TODO: Test duplication at a higher level

        for self.region in 'europe', 'americas', 'japan', 'aej':
            for self.type in 'index', 'share':

                self.entity = self.createOption()

                attributes = [
                    'Strategy Leg',
                    'Strategy Direction A',
                    'Strategy Direction B',
                    'Strategy Option Quantity',
                    'Strategy Option Type',
                    'Strategy Strike Date',
                    'Strategy Strike',
                    'Strategy Forward Strike %',
                    'Strategy Strike %',
                    'Strategy Premium',
                    'Strategy Premium Per Option %',
                    'Strategy Premium Payment Amt',
                    'Strategy Option Expiration',
                ]

                # Set all of the strategy attributes to something
                self.entity['Strategy Direction A'][0] = "Buy"
                self.assertEqual(self.entity['Strategy Direction A'][0], 'Buy')
                self.assertEqual(self.entity['Strategy Direction B'][0], 'Sell')

                self.entity['Strategy Option Quantity'][0] = 150
                self.entity['Strategy Option Type'][0] = "C"

                for attribute in attributes:
                    self.assert_(self.entity[attribute][0], 'attribute {%s} null' % attribute)

class ExpandContractStrategyGrid(PyscalTestCase):

    def checkAttributeSizes(self, attributes, size):
        """Iterate through attributes checking their size"""

        for attribute in attributes:
            actual_size = len(self.entity[attribute])
            self.assertEqual(actual_size, size, 'Attribute {%s} wrong size (%i instead of %i)' % (attribute, actual_size, size) )

    def doTest(self, regions, types, basic_economics, attributes):
        """Common code for tests in this class"""

        for region in regions:
            for type in types:
                self.entity = g_entityFactory.createOption(region, type)
                for attrib, value in basic_economics.iteritems():
                    self.entity[attrib] = value

                # Pretend to be a tc_client to avoid the API workaround that doesn't resize the
                # grids
                self.assertEqual(self.entity.evaluate('ClientType()'), 'Trader')

                self.entity['Strategy Complete'] = True
                self.entity['Is Strategy Trade'] = True
                self.entity['Strategy Type'] = "Custom"

                # Custom strategies start with 2 legs
                self.checkAttributeSizes(attributes, 2)

                # Add rows
                self.entity.ExpandStrategyGrid()
                self.checkAttributeSizes(attributes, 3)
                self.entity.ExpandStrategyGrid()
                self.checkAttributeSizes(attributes, 4)

                # Remove rows
                self.entity.ContractStrategyGrid()
                self.checkAttributeSizes(attributes, 3)
                self.entity.ContractStrategyGrid()
                self.checkAttributeSizes(attributes, 2)

    def testOptionQuantity(self):
        """See bug 28933."""

        quantity = 9999999999.99

        self.doTest(
            regions = ['europe'],
            types = ['index'],
            basic_economics = {
                'Option Quantity': quantity,
                'Option Type': 'C',
                'Strike': 123.45,
                'Premium': 321.54,
                'Option Expiration Date': today + datetime.timedelta(30)
                },
            attributes = [ 'Strategy Option Quantity' ]
            )

        self.assertEqual(self.entity['Strategy Option Quantity'][0], quantity)

    def testStandardGrid(self):
        # Test a 'standard' grid with no bells and whistles
        self.doTest(
                regions = ['europe', 'americas', 'japan', 'aej'],
                types = ['index', 'share'],
                basic_economics = {
                    'Option Quantity': 150,
                    'Option Type': 'C',
                    'Strike': 123.45,
                    'Premium': 321.54,
                    'Option Expiration Date': today + datetime.timedelta(30)
                },
                attributes = [
                    'Strategy Leg',
                    'Strategy Direction A',
                    'Strategy Direction B',
                    'Strategy Option Quantity',
                    'Strategy Option Type',
                    'Strategy Strike',
                    'Strategy Premium',
                    'Strategy Premium Payment Amt',
                    'Strategy Option Expiration',
                ]
        )

    def testGridWithStrikeDate(self):
        # Test a grid with a 'Strike Date' column - a european option with Docs Sub Type = ISDA 2007
        self.doTest(
                regions = ['europe', ],
                types = ['index', 'share'],
                basic_economics = {
                    'Docs Sub Type': '2007 ISDA',

                    'Option Quantity': 150,
                    'Option Type': 'C',
                    'Strike': 123.45,
                    'Premium': 321.54,
                    'Option Expiration Date': today + datetime.timedelta(30)
                },
                attributes = [
                    'Strategy Leg',
                    'Strategy Direction A',
                    'Strategy Direction B',
                    'Strategy Option Quantity',
                    'Strategy Option Type',
                    'Strategy Strike Date',
                    'Strategy Strike',
                    'Strategy Premium',
                    'Strategy Premium Payment Amt',
                    'Strategy Option Expiration',
                ]
        )

    def testGridWithForwardStrikeDate(self):
        # Test a grid with a forward strike date - and therefore a {Forward Strike %}
        self.doTest(
                regions = ['europe', ],
                types = ['index', 'share'],
                basic_economics = {
                    'Docs Sub Type': '2007 ISDA',

                    'Option Quantity': 150,
                    'Option Type': 'C',
                    'Strike Date': today + datetime.timedelta(2),
                    'Strike': 123.45,
                    'Premium': 321.54,
                    'Option Expiration Date': today + datetime.timedelta(30)
                },
                attributes = [
                    'Strategy Leg',
                    'Strategy Direction A',
                    'Strategy Direction B',
                    'Strategy Option Quantity',
                    'Strategy Option Type',
                    'Strategy Strike Date',
                    'Strategy Forward Strike %',
                    'Strategy Premium',
                    'Strategy Premium Payment Amt',
                    'Strategy Option Expiration',
                ]
        )

    def testPercentInputsGrid(self):
        # Test a grid with percentage inputs enabled
        self.doTest(
                regions = ['japan', 'aej'],
                types = ['index', 'share'],
                basic_economics = {
                    'Option Quantity': 150,
                    'Option Type': 'C',
                    'Hedge Level': 12,
                    'Strike %': 42,
                    'Premium %': 34,
                    'Option Expiration Date': today + datetime.timedelta(30)
                },
                attributes = [
                    'Strategy Leg',
                    'Strategy Direction A',
                    'Strategy Direction B',
                    'Strategy Option Quantity',
                    'Strategy Option Type',
                    'Strategy Strike',
                    'Strategy Strike %',
                    'Strategy Premium',
                    'Strategy Premium Per Option %',
                    'Strategy Premium Payment Amt',
                    'Strategy Option Expiration',
                ]
        )

    def testPercentInputsGridWithUsdNotional(self):
        # Test a grid with percentage inputs and USD Notional enabled
        self.doTest(
                regions = ['japan', 'aej'],
                types = ['index', 'share'],
                basic_economics = {
                    'Option Quantity': 150,
                    'Option Type': 'C',
                    'Hedge Level': 12,
                    'USD Notional': 2345,
                    'Strike %': 42,
                    'Premium %': 34,
                    'Option Expiration Date': today + datetime.timedelta(30)
                },
                attributes = [
                    'Strategy Leg',
                    'Strategy Direction A',
                    'Strategy Direction B',
                    'Strategy Option Quantity',
                    'Strategy Option Type',
                    'Strategy Strike',
                    'Strategy Strike %',
                    'Strategy Premium',
                    'Strategy Premium Per Option %',
                    'Strategy Premium Payment Amt',
                    'Strategy Option Expiration',
                    'Strategy USD Notional',
                ]
        )

class ForwardStartingOptions(PyscalTestCase):

    def fillInBasics(self):
        """Fill in the single legged fields needed to make it forward starting"""

        self.singleLeggedStrikeDate = today + datetime.timedelta(2)
        self.singleLeggedForwardStrikePercent = 50.999999

        self.entity['Option Quantity'] = 150
        self.entity['Option Type'] = "C"
        self.entity['Strike Date'] = self.singleLeggedStrikeDate
        self.entity['Forward Strike %'] = self.singleLeggedForwardStrikePercent
        self.entity['Premium'] = 12.2
        self.entity['Option Expiration Date'] = today + datetime.timedelta(30)

    def testBug30122(self):

        region = 'europe'
        for type in ['index', 'share']:
            self.entity = g_entityFactory.createOption(region, type)
            self.entity['Docs Sub Type'] = "2007 ISDA"
            self.fillInBasics()

            self.entity['Is Strategy Trade'] = True
            self.entity['Strategy Type'] = 'Butterfly'

            self.assertEqual(self.entity['Strategy Strike Date'][0], self.singleLeggedStrikeDate)
            self.assertEqual(self.entity['Strategy Strike Date'][1], self.singleLeggedStrikeDate)
            self.assertEqual(self.entity['Strategy Strike Date'][2], self.singleLeggedStrikeDate)

    def testStrikeDateEnabled(self):
        # StrikeDateEnabled should be true for european options when
        # {Docs Sub Type} is "2007 ISDA"

        region = 'europe'
        for type in ['index', 'share']:
            self.entity = g_entityFactory.createOption(region, type)
            self.entity['Docs Sub Type'] = "2007 ISDA"
            self.fillInBasics()

            self.assert_(self.entity.StrikeDateEnabled())

    def testIsStrategyTradeEnabledIf(self):

        region = 'europe'
        for type in ['index', 'share']:
            self.entity = g_entityFactory.createOption(region, type)
            self.entity['Docs Sub Type'] = "2007 ISDA"
            self.fillInBasics()

            self.assert_(self.entity.IsStrategyTradeEnabledIf())

    def testNonEuropean(self):
        # StrikeDateEnabled should be false for non european options

        for region in ['aej', 'americas', 'japan']:
            for type in ['index', 'share']:

                self.entity = g_entityFactory.createOption(region, type)
                self.entity['Docs Sub Type'] = "2007 ISDA"
                self.fillInBasics()

                # Check StrikeDateEnabled
                # This is really a bit too low level - I'd rather check
                # the grid itself but can't do that yet in pyscal
                self.assert_(not self.entity.StrikeDateEnabled())

    def testDocsTypeNot2007ISDA(self):
        # StrikeDateEnabled should be false if {Docs Sub Type} is not
        # 2007 ISDA

        region = 'europe'
        for type in ['index', 'share']:
            self.entity = g_entityFactory.createOption(region, type)
            self.entity['Docs Sub Type'] = "2004 ISDA"
            self.fillInBasics()

            self.assert_(not self.entity.StrikeDateEnabled())

    def testFillInStrategyGrid(self):

        region = 'europe'
        for type in ['index', 'share']:

            self.entity = g_entityFactory.createOption(region, type)
            self.entity['Docs Sub Type'] = "2007 ISDA"
            self.fillInBasics()

            self.entity['Is Strategy Trade'] = True
            self.entity['Strategy Type'] = "Straddle"

            self.entity['Strategy Direction A'][0] = "Sell"
            self.assertEqual(self.entity['Strategy Direction A'][1], 'Sell')
            self.assertEqual(self.entity['Strategy Direction B'][0], 'Buy')
            self.assertEqual(self.entity['Strategy Direction B'][1], 'Buy')

            self.entity['Strategy Option Quantity'][0] = 1234
            self.assertEqual(self.entity['Strategy Option Quantity'][1], 1234.00000)

            self.entity['Strategy Option Type'][0] = "C"
            self.assertEqual(self.entity['Strategy Option Type'][1], 'P')

            # {Strategy Strike Date} - all legs should default to single legged value
            self.assertEqual(self.entity['Strategy Strike Date'][0], self.singleLeggedStrikeDate)
            self.assertEqual(self.entity['Strategy Strike Date'][1], self.singleLeggedStrikeDate)

            t_plus_2, t_plus_3 = today + datetime.timedelta(2), today + datetime.timedelta(3)
            self.entity['Strategy Strike Date'][0] = t_plus_3
            self.assertEqual(self.entity['Strategy Strike Date'][0], t_plus_3)

            self.entity['Strategy Strike Date'][1] = t_plus_2
            self.assertEqual(self.entity['Strategy Strike Date'][1], t_plus_2)

            # {Strategy Strike %}
            self.assertEqual(self.entity['Strategy Forward Strike %'][0], round(self.singleLeggedForwardStrikePercent, 6))
            self.assertEqual(self.entity['Strategy Forward Strike %'][1], round(self.singleLeggedForwardStrikePercent, 6))

            self.entity['Strategy Forward Strike %'][0] = 32.123456
            self.assertEqual(self.entity['Strategy Forward Strike %'][0], 32.123456)
            self.assertEqual(self.entity['Strategy Forward Strike %'][1], 32.123456)

class Test_Strategies_1(PyscalTestCase):

    def fillInEqInOpBasicEconomics(self):
        """Define some example basic economics for tests where we don't
        care what they are.
        """

        eqinop_basic_economics = {
           'Option Quantity': 150,
           'Option Type': 'C',
           'Strike': 15.00,
           'Premium':  12.00,
           'Option Expiration Date': today + datetime.timedelta(30)

        }
        for attribute, value in eqinop_basic_economics.iteritems():
            self.entity[attribute] = value

    def test_bug29750(self):

        region = 'aej'
        type = 'index'

        self.entity = g_entityFactory.createOption(region, type)

        self.entity['Docs Sub Type'] = '2006 ISDA'
        self.entity['Option Quantity'] = 150
        self.entity['Hedge Level'] = 150
        self.entity['Strike'] = 12.0
        self.entity['Premium'] = 52.0
        self.entity['Option Expiration Date'] = today + datetime.timedelta(30)

        self.entity['Is Strategy Trade'] = True
        self.entity['Strategy Type'] = "Straddle"

        # Change to 2008 ISDA to bring strike date column into play
        self.entity['Docs Sub Type'] = '2008 ISDA'

        # The new strike date column should have values
        self.assertEqual(len(self.entity['Strategy Strike Date']), 2)
        for i in 0, 1:
            self.assertEqual(self.entity['Strategy Strike Date'][i], self.entity['Strike Date'])

    def test_bug29728(self):

        region = 'europe'
        type = 'index'

        self.entity = g_entityFactory.createOption(region, type)
        self.fillInEqInOpBasicEconomics()

        # Strategise
        self.entity['Is Strategy Trade'] = True
        self.entity['Strategy Type'] = "Butterfly"

        # Check that the {Strategy Option Quantity} element is valid
        # Bug 29728 manifests itself by causing {Strategy Option Quantity} to be invalid:
        # "Option quantity values not consistent with strategy type 'Butterfly'"
        result_code, messages = self.entity.validateAttribute('Strategy Option Quantity')
        self.assertEqual([], messages)
        self.assertEqual(_pyscal.ErrorSeverity.ES_NoError, result_code)

    def test_bug29746(self):

        region = 'aej'
        type = 'index'

        def standaloneTest(hedgeLevel, basis, driveFromPrice=False):

            self.entity = g_entityFactory.createOption(region, type)

            self.entity['Docs Sub Type'] = '2008 ISDA'
            self.entity['Option Quantity'] = 5656
            self.entity['Option Type'] = 'C'
            self.entity['Hedge Level'] = hedgeLevel
            self.entity['Basis'] = basis
            self.entity['FX Rate'] = 1.00
            self.entity['Strike'] = 76
            self.entity['Option Expiration Date'] = today + datetime.timedelta(30)

            self.assertEqual(self.entity['Implied Level'], hedgeLevel + basis)

            if driveFromPrice:
                self.entity['Premium'] = 79.3
            else:
                self.entity['Premium %'] = 1.3

            self.entity['Is Strategy Trade'] = True
            self.entity['Strategy Type'] = "Synthetic Underlying"

            if driveFromPrice:
                # 100% == {Implied Level}
                self.entity['Strategy Premium'][1] = self.entity['Implied Level']
            else:
                self.entity['Strategy Premium Per Option %'][1] = 100

            # 100% implies that premium is equal to implied level
            self.assertEqual(self.entity['Strategy Premium'][1], self.entity['Implied Level'])
            self.assertEqual(self.entity['Strategy Premium Per Option %'][1], 100)
            self.assertEqual(self.entity['Strategy Premium Payment Amt'][1], self.entity['Implied Level'] * self.entity['Option Quantity'])

        def modifyImpliedLevel(hedgeLevel, basis, driveFromPrice=False):

            self.entity['Is Strategy Trade'] = False
            self.entity['Hedge Level'] = hedgeLevel
            self.entity['Basis'] = basis
            self.assertEqual(self.entity['Implied Level'], hedgeLevel + basis)

            self.entity['Is Strategy Trade'] = True

            # Updates for STORM now clear several strategy attributes when
            # 'Is Strategy Trade' is set false, so they have to be set again.
            if driveFromPrice:
                # 100% == {Implied Level}
                self.entity['Strategy Premium'][1] = self.entity['Implied Level']
            else:
                self.entity['Strategy Premium Per Option %'][1] = 100

            if not driveFromPrice:
                # Premium == Impled Level (100%)
                self.assertEqual(self.entity['Strategy Premium'][1], self.entity['Implied Level'])
            else:
                # Implied Level has been changed, check that Premium % has been updated
                self.assertEqual(round(self.entity['Strategy Premium Per Option %'][1], 5), round(100 * self.entity['Strategy Premium'][1] / self.entity['Implied Level'], 5))
            self.assertEqual(self.entity['Strategy Premium Payment Amt'][1], self.entity['Strategy Premium'][1] * self.entity['Option Quantity'])

        standaloneTest(6000.00, 100.00)
        standaloneTest(4500.00, 250.00)
        modifyImpliedLevel(6000.00, 100.00)

        standaloneTest(6000.00, 100.00, True)
        modifyImpliedLevel(7000.00, 200, True)

    def test_ChildTrades_StandardCase(self):

        region = 'europe'
        type = 'index'

        self.entity = g_entityFactory.createOption(region, type)
        self.entity['Option Quantity'] = 150
        self.entity['Option Type'] = "C"
        self.entity['Strike'] = 12
        self.entity['Premium'] = 13
        self.entity['Option Expiration Date'] = today + datetime.timedelta(30)

        self.entity['Is Strategy Trade'] = True
        self.entity['Strategy Type'] = "Straddle"

        self.entity['Strategy Premium'][1] = 55

        # Now check that the entity validates
        self.entity['Party A'] = pyscal.static_data.traderA.defaultLE.bic
        self.entity['Party B'] = pyscal.static_data.traderB.defaultLE.bic
        self.entity['Book ID'] = "Book1"
        self.entity['Docs Sub Type'] = "2008 ISDA"
        self.entity['Master Confirmation Date'] = (today + datetime.timedelta(30))

        self.entity.applicationId = 1234

        err, messages = self.entity.validate()
        self.assertEqual(err, _pyscal.ErrorSeverity.ES_NoError)

        # Check that its still as we set it up
        self.assertEqual(self.entity['Premium'], 13)
        self.assertEqual(self.entity['Strategy Premium'][0], 13)
        self.assertEqual(self.entity['Strategy Premium'][1], 55)

        # Break out child trades
        factories = g_entityFactory.factories
        for releaser in [self.entity['Originator'], ]:
            children = _pyscal.CreateBrokenOutDeals(self.entity.entity, _pyscal.SideIdType(releaser), pyscal.static_data.traderA.userName)
            self.assertEqual(len(children), 2)

            children = [_pyscal.VecDereferenceEntityPtr(children, i) for i in range(len(children))]
            children = [pyscal.Entity(child, factories) for child in children]

            self.assertEqual(children[0]['Premium'], 13)
            self.assertEqual(children[1]['Premium'], 55)

            for i in range(len(children)):
                child = children[i]
                self.assertEqual(child['Option Quantity'], self.entity['Strategy Option Quantity'][i])
                self.assertEqual(child['Strike'], self.entity['Strategy Strike'][i])

                self.assertEqual((_pyscal.ErrorSeverity.ES_NoError, []), child.validate())



    def check_Percent_Inputs(self, mode, index_share_mode):

        self.entity['Option Quantity'] = 150
        self.entity['Option Type'] = "Call"
        self.entity['Hedge Level'] = 15
        self.entity['Basis'] = 0.1
        self.entity['Strike'] = 12
        self.entity['FX Rate'] = 9
        self.entity['Premium'] = 13
        self.entity['Option Expiration Date'] = today + datetime.timedelta(30)
        self.entity['Is Strategy Trade'] = True

        self.entity['Strategy Type'] = "Custom"

        if mode=='aej':
            if index_share_mode == 'index':
                # in aej index mode {Basis} affects the result
                self.assertEqual(self.entity['Strategy Premium Per Option %'][0], 774.83433)
                self.assertEqual(self.entity['Strategy Strike %'][0], 79.47020)
            else:
                self.assertEqual(self.entity['Strategy Premium Per Option %'][0], 779.99984)
                self.assertEqual(self.entity['Strategy Strike %'][0], 80.00000)
        else:
            # jpy mode
            if index_share_mode == 'index':
                self.assertEqual(self.entity['Strategy Premium Per Option %'][0], 86.09272)
                # in jpy index mode {Basis} affects the result
                self.assertEqual(self.entity['Strategy Strike %'][0], 79.47020)
            else:
                self.assertEqual(self.entity['Strategy Premium Per Option %'][0], 86.66667)
                self.assertEqual(self.entity['Strategy Strike %'][0], 80.00000)

        # Adjust values of strike in the grid
        #
        # Change {Strategy Strike}
        #
        self.entity['Strategy Strike'][0] = 0.321
        self.entity['Strategy Strike'][1] = 2.9654
        if index_share_mode == 'share':
            # Simple case: {Strike %} = {Strike} * 100 / {Hedge Level}
            #
            self.assertEqual(self.entity['Strategy Strike %'][0], 2.14000)
            self.assertEqual(self.entity['Strategy Strike %'][1], 19.76933)
        else:
            # Less simple case: {Implied Level} comes into play
            #
            self.assertEqual(self.entity['Strategy Strike %'][0], 2.12583)
            self.assertEqual(self.entity['Strategy Strike %'][1], 19.63841)

        # Change {Strategy Premium}
        #
        self.entity['Strategy Premium'][0] = 7.354
        self.entity['Strategy Premium'][1] = 26.78901
        if mode == 'aej':
            if index_share_mode == 'index':
                self.assertEqual(self.entity['Strategy Premium Per Option %'][0], 438.31782)
                self.assertEqual(self.entity['Strategy Premium Per Option %'][1], 1596.69575)
            else:
                self.assertEqual(self.entity['Strategy Premium Per Option %'][0], 441.23991)
                self.assertEqual(self.entity['Strategy Premium Per Option %'][1], 1607.34028)
        else:
            if index_share_mode == 'index':
                self.assertEqual(self.entity['Strategy Premium Per Option %'][0], 48.70199)
                self.assertEqual(self.entity['Strategy Premium Per Option %'][1], 177.41066)
            else:
                self.assertEqual(self.entity['Strategy Premium Per Option %'][0], 49.02667)
                self.assertEqual(self.entity['Strategy Premium Per Option %'][1], 178.59340)

        # Now simulate a change into modify percent input mode
        #
        self.entity['Is Strategy Trade'] = False
        self.entity['Strike'] = None
        self.entity['Premium'] = None
        self.entity['Strike %'] = 50
        self.entity['Premium %'] = 50

        self.entity['Is Strategy Trade'] = True
        self.entity['Strategy Type'] = "Custom"

        # Change {Strategy Strike %}
        #
        self.entity['Strategy Strike %'][0] = 50
        self.entity['Strategy Strike %'][1] = 25
        if index_share_mode == 'share':
            # Simple case: {Strike %} * {Hedge Level} / 100
            #
            self.assertEqual(self.entity['Strategy Strike'][0], 7.500000)
            self.assertEqual(self.entity['Strategy Strike'][1], 3.750000)
        else:
            # Less simple case: {Implied Level} comes into play
            #
            self.assertEqual(self.entity['Strategy Strike'][0], 7.550000)
            self.assertEqual(self.entity['Strategy Strike'][1], 3.775000)

        # Change {Premium %}
        #
        self.entity['Strategy Premium Per Option %'][0] = 50
        self.entity['Strategy Premium Per Option %'][1] = 25
        if mode == 'aej':
            if index_share_mode == 'index':
                # {Premium} = (({Hedge Level} + {Basis}) / {FX Rate}) * {Premium %} / 100
                #           = ((15.1 / 9) * 50) / 100
                # NOTE: Rounding incorrect!!
                self.assertEqual(self.entity['Strategy Premium'][0], 0.838889)
                self.assertEqual(self.entity['Strategy Premium'][1], 0.4194445)
            else:
                # Doesn't involve {Basis}
                self.assertEqual(self.entity['Strategy Premium'][0], 0.8333335)
                self.assertEqual(self.entity['Strategy Premium'][1], 0.41666675)
        else:
            # Japanese options don't use {FX Rate}
            if index_share_mode == 'index':
                # Japanese index options use {Basis}
                self.assertEqual(self.entity['Strategy Premium'][0], 7.55000)
                self.assertEqual(self.entity['Strategy Premium'][1], 3.77500)
            else:
                # Japanese share option don't use {Basis}
                self.assertEqual(self.entity['Strategy Premium'][0], 7.50000)
                self.assertEqual(self.entity['Strategy Premium'][1], 3.75000)

    def test_StrategyUSD_Notional(self):
        # Checks that changing the USD Notional in the strategy grid
        # updates the Premium values correctly

        for self.region in 'aej', 'jpy':
            for self.type in 'index', 'share':

                self.entity = g_entityFactory.createOption(self.region, self.type)

                self.entity['Option Quantity'] = 150
                self.entity['Option Type'] = "Call"
                self.entity['Hedge Level'] = 15
                if self.type == 'index':
                    self.entity['Basis'] = 0.1
                self.entity['Strike'] = 12
                if self.region == 'aej':
                    self.entity['FX Rate'] = 9
                self.entity['Option Expiration Date'] = today + datetime.timedelta(30)
                self.entity['USD Notional'] = 525
                self.entity['Premium %'] = 50

                self.entity['Is Strategy Trade'] = True
                self.entity['Strategy Type'] = "Custom"

                # aej => premium = usd notional * premium % / 100
                # jpy => usd notional doesn't change anything
                #
                self.entity['Strategy USD Notional'][0] = 123.2

                if self.region == 'aej':
                    self.assertEqual(self.entity['Strategy Premium Payment Amt'][0], 61.60)
                    self.assertEqual(self.entity['Strategy Premium'][0], 0.41066667)
                else:
                    if self.type == 'index':
                        self.assertEqual(self.entity['Strategy Premium Payment Amt'][0], 1132.0)
                        self.assertEqual(self.entity['Strategy Premium'][0], 7.55)
                    else:
                        self.assertEqual(self.entity['Strategy Premium Payment Amt'][0], 1125.0)
                        self.assertEqual(self.entity['Strategy Premium'][0], 7.5)

    def test_StrategyTypePersists(self):
        # If you enable {Is Strategy Trade} and select a strategy type it should
        # persist if you then switch strategy trade off then on again (it didn't originally
        # do this).
        #

        self.entity = g_entityFactory.createAnAejShareOption()
        self.fillInEqInOpBasicEconomics()
        self.entity['Is Strategy Trade'] = True
        self.entity['Strategy Type'] = "Custom"
        self.entity['Is Strategy Trade'] = False
        self.entity['Is Strategy Trade'] = True
        self.assertEqual(self.entity['Strategy Type'], "Custom")

    def test_EqShOpAEJ_PremiumPercent_Inputs(self):

        self.entity = g_entityFactory.createAnAejShareOption()
        self.check_Percent_Inputs('aej', 'share')

    def test_EqInOpAEJ_PremiumPercent_Inputs(self):

        self.entity = g_entityFactory.createAnAejIndexOption()
        self.check_Percent_Inputs('aej', 'index')

    def test_EqShOpJpy_PremiumPercent_Inputs(self):

        self.entity = g_entityFactory.createAJpyShareOption()
        self.check_Percent_Inputs('jpy', 'share')

    def test_EqInOpJpy_PremiumPercent_Inputs(self):

        self.entity = g_entityFactory.createAJpyIndexOption()
        self.check_Percent_Inputs('jpy', 'index')

    def test_AEJ_Share_Option_Strike_CalculatedValues(self):
        # Uses a table of known value to check the various things get calculated properly

        entity = g_entityFactory.createAnAejShareOption()

        test_vecs = (
                # Option Quantity | Hedge Level | Strike | FX Rate | Premium | Strike %    | Premium per Option % | Premium Total
                ('150',            '1.00',       '1.00',  '1.00',   '1.00',   '100.00000',  '100.00000',           '150.00'),
                ('150',            '12.34',      '15.00', '16.20',  '17.00',  '121.55592',  '2231.76777',          '2550.00'),
                )

        for quantity, hedgeLevel, strike, fxRate, premium, strikePercent, ppoPercent, premTotal in test_vecs:
            entity['Option Quantity'] = quantity
            entity['Option Type'] = "C"
            entity['Hedge Level'] = hedgeLevel
            entity['Strike'] = strike
            entity['FX Rate'] = fxRate
            entity['Premium'] = premium

            self.assertEqual(entity['Strike %'], float(strikePercent))
            self.assertEqual(entity['Premium %'], float(ppoPercent))
            self.assertEqual(entity['Premium Payment Amount'], float(premTotal))

    def test_Eqy_RecalcPremium(self):

        self.entity = g_entityFactory.createAnAejShareOption()

        # Any non 'new' contract state other than 'Amended' should
        # result in false
        #
        self.entity['Contract State'] = "Exit"
        self.assertEqual(self.entity.Eqy_RecalcPremium(), False)

        # All 'new' contract states result in True
        #
        for state in 'New', 'New-Novated', 'New-Novated-Allocated', 'New-Match', 'New-Allocation', 'PrimeBrokered', 'New-PrimeBrokered':
            self.entity['Contract State'] = state
            self.assertEqual(self.entity.Eqy_RecalcPremium(), True, 'Eqy_RecalcPremium() returned false with {Contract State} = %s' % state)

        # 'Amended' gets special treatment
        #
        self.entity['Contract State'] = "Amended"
        self.entity['Amendment Reason'] = "Amendment"
        self.entity['Has Had Corp Action'] = False
        self.entity['Has Had Inc/Dec'] = False
        self.entity['Has Had Exercise'] = False
        self.entity['Exercise Remaining Contracts'] = None
        self.entity['Inc/Dec Remaining Contracts'] = None
        self.assertEqual(self.entity.Eqy_RecalcPremium(), True)

    def test_AEJ_Share_Option_WalkThrough(self):
        # Checks that as you go through the main screen editing fields, other fields get calculated

        self.entity = g_entityFactory.createAnAejShareOption()

        # To begin with, everything is blank
        #
        self.expected = {
            'Option Quantity': '',
            'Option Type': '',
            'Hedge Level': '',
            'Strike': '',
            'Strike %': '',
            'FX Rate': '',
            'Premium': '',
            'Premium %': '',
            'Premium Payment Amount': ''
        }

        checkvals(self.expected, self.entity)

        self.entity['Option Quantity'] = 123
        self.expected['Option Quantity'] = '123.0'
        checkvals(self.expected, self.entity)

        self.entity['Option Type'] = "C"
        self.expected['Option Type'] = 'C'
        checkvals(self.expected, self.entity)

        self.entity['Hedge Level'] = 546
        self.expected['Hedge Level'] = '546.0'
        checkvals(self.expected, self.entity)

        self.entity['Strike'] = 21.897
        self.expected['Strike'] = '21.897'
        self.expected['Strike %'] = '4.01044'
        checkvals(self.expected, self.entity)

        self.entity['FX Rate'] = 2.345
        self.expected['FX Rate'] = '2.345'
        checkvals(self.expected, self.entity)

        self.entity['Premium'] = 852.258
        self.expected['Premium'] = '852.258'
        self.expected['Premium %'] = '366.03388'
        self.expected['Premium Payment Amount'] = '104827.73'
        checkvals(self.expected, self.entity)

    def test_StraddleThenStrangleThenChange(self):
        # Specific test for bug I've seen in the tc_client. You fill in a single
        # legged trade with {Strike %} set, then select a straddle strategy, which
        # auto-populates the strikes in leg 2 to be the same as those in leg 1,
        # then change the strategy type to strangle, then change strike % in
        # leg 2 to something else: the strike in leg 2 is not updated
        #
        self.entity = g_entityFactory.createAnAejIndexOption()

        self.entity['Option Quantity'] = 150
        self.entity['Option Type'] = "C"
        self.entity['Hedge Level'] = 10
        self.entity['Basis'] = 11
        self.assertEqual(self.entity['Implied Level'], 21.000000)
        self.entity['FX Rate'] = 5
        self.entity['Strike %'] = 10
        self.assertEqual(self.entity['Strike'], 2.100000)
        self.entity['Premium'] = 15
        self.assertEqual(self.entity['Premium %'], 357.14286)
        self.entity['Option Expiration Date'] = today + datetime.timedelta(30)

        # Turn into strategy
        #
        self.entity['Is Strategy Trade'] = True
        self.entity['Strategy Type'] = "Straddle"

        # Check that {Strategy Strike} has been set properly, leg 2 = leg 1
        #
        for i in [0, 1]:
            self.assertEqual(self.entity['Strategy Strike'][i], 2.100000)
            self.assertEqual(self.entity['Strategy Strike %'][i], 10.00000)

        # Change the strategy type to 'Strangle' and change strike % in leg 2
        #
        self.entity['Strategy Type'] = "Strangle"
        self.entity['Strategy Strike %'][1] = 12

        # The bug makes the following fail as {Strategy Strike}[1] is still 2.1
        # For the record the bug was that StrikeCalcFn was comparing check to
        # {Strategy Strike} rather than the strategy_strike it was passed as a
        # parameter.
        #
        self.assertEqual(self.entity['Strategy Strike'][1], 2.520000)

    def test_AejStrategyPercentInputsWithUsdNotional(self):
        # Bug: Fill in an AEJ index option including USD notional
        # and set a Premium per Option %. When strategy is selected the
        # value of Premium per Option % seems to get wiped and then
        # further stange behaviour ensues in the strategy grid
        #
        self.entity = g_entityFactory.createAnAejIndexOption()

        self.entity['Option Quantity'] = 150
        self.entity['Option Type'] = "C"
        self.entity['Hedge Level'] = 10
        self.entity['Basis'] = 1
        self.entity['FX Rate'] = 5
        self.entity['Strike'] = 12
        self.entity['USD Notional'] = 1225
        self.entity['Premium %'] = 25
        self.entity['Option Expiration Date'] = today + datetime.timedelta(30)

        self.entity['Is Strategy Trade'] = True
        self.entity['Strategy Type'] = "Straddle"

        self.assertEqual(self.entity['Strategy Premium Per Option %'][0], 25.00000)

        # Now test that changing the values of {Strategy Premium Per Option %} in the
        # grid affects that values of {Strategy Premium}.
        #
        self.entity['Strategy Premium Per Option %'][0] = 30
        self.assertEqual(self.entity['Strategy Premium'][0], 2.450000)

        self.entity['Strategy Premium Per Option %'][1] = 32.23
        self.assertEqual(self.entity['Strategy Premium'][1], 2.63213333)

        # Now test that changing the {USD Notional} in the grid
        # changes the other stuff
        #
        self.entity['Strategy USD Notional'][0] = 965.2
        self.assertEqual(self.entity['Strategy Premium Payment Amt'][0], 289.56)
        self.assertEqual(self.entity['Strategy Premium'][0], 1.930400)

    def test_StrategyUSDNotionalFeedback(self):
        # Checks that changes to the leg 1 value of {Strategy USD Notional}
        # feed back into the single legged trade
        #
        self.entity = g_entityFactory.createAnAejIndexOption()

        self.entity['Option Quantity'] = 150
        self.entity['Option Type'] = "C"
        self.entity['Hedge Level'] = 10
        self.entity['Basis'] = 1
        self.entity['FX Rate'] = 5
        self.entity['Strike'] = 12
        self.entity['USD Notional'] = 1225
        self.entity['Premium %'] = 25
        self.entity['Option Expiration Date'] = today + datetime.timedelta(30)

        self.entity['Is Strategy Trade'] = True
        self.entity['Strategy Type'] = "Custom"

        self.entity['Strategy USD Notional'][0] = 1010.1

        self.entity['Is Strategy Trade'] = False

        self.assertEqual(self.entity['USD Notional'], 1010.10)

    def test_StrategyUSDNotional_AEJ(self):
        # For AEJ options changing the value of {Strategy USD Notional} should
        # update the value of {Strategy Premium Payment Amt} according to the
        # formula:
        # premium payment amount = usd notional * premium % /100
        #
        self.region = 'aej'
        for self.type in 'index', 'share':
            self.entity = g_entityFactory.createOption(self.region, self.type)

            self.entity['Option Quantity'] = 150
            self.entity['Option Type'] = "C"
            self.entity['Hedge Level'] = 10
            self.entity['Basis'] = 1
            self.entity['FX Rate'] = 5
            self.entity['Strike'] = 12
            self.entity['USD Notional'] = 1225
            self.entity['Premium %'] = 25
            self.entity['Option Expiration Date'] = today + datetime.timedelta(30)

            self.entity['Is Strategy Trade'] = True
            self.entity['Strategy Type'] = "Butterfly"

            self.entity['Strategy USD Notional'][0] = 1010.1
            self.entity['Strategy Premium Per Option %'][0] = 23.4
            self.entity['Strategy USD Notional'][1] = 54212.32
            self.entity['Strategy Premium Per Option %'][1] = 99.99
            self.entity['Strategy USD Notional'][2] = 12345678
            self.entity['Strategy Premium Per Option %'][2] = 122.3

            self.assertEqual(self.entity['Strategy Premium Payment Amt'][0], 236.36)
            self.assertEqual(self.entity['Strategy Premium Payment Amt'][1], 54206.90)
            self.assertEqual(self.entity['Strategy Premium Payment Amt'][2], 15098764.19)

    def testBug25169(self):
        # Something seems to be really screwed in the japanese overlays with respect
        # to the calculation of {Premium} from {USD Notional}. For japanese options
        # these two fields should be totally indepdendant as the {USD Notional} is
        # only for show and shouldn't affect anything. Currently, this is not the case...

        entity = g_entityFactory.createAJpyIndexOption()

        self.assertEqual(entity.evaluate('ClientType()'), 'Trader')

        entity['Option Quantity'] = 150
        entity['Option Type'] = "C"
        entity['Hedge Level'] = 52.0
        entity['Strike'] = 35.0
        entity['USD Notional'] = '10000000'
        entity['Premium'] = 52.0

        # 7800 is the correct value for premium, it shouldn't change no matter
        # what we do with usd notional
        self.assertEqual(entity['Premium Payment Amount'], 7800)

        entity['USD Notional'] = None
        self.assertEqual(entity['Premium Payment Amount'], 7800)
        entity['USD Notional'] = '10000000'
        self.assertEqual(entity['Premium Payment Amount'], 7800)

        entity['Option Expiration Date'] = today + datetime.timedelta(60)
        self.assertEqual(entity['Premium Payment Amount'], 7800)

        # Strategise
        entity['Is Strategy Trade'] = True
        self.assertEqual(entity['Premium Payment Amount'], 7800)
        entity['Strategy Type'] = 'Straddle'
        self.assertEqual(entity['Premium Payment Amount'], 7800)
        self.assertEqual(entity['Strategy USD Notional'][0], 10000000)

        # Delete USD Notional in the grid
        entity['Strategy USD Notional'][0] = None
        self.assertEqual(entity['USD Notional'], None)
        self.assertEqual(entity['Premium Payment Amount'], 7800) # Bug here!!! This turns to 10000000

    def test_AEJ_Index_Option_WalkThrough(self):
        # Checks that as you go through the main screen editing fields, other fields get calculated

        self.entity = g_entityFactory.createAnAejIndexOption()

        self.assertEqual(self.entity.evaluate('ClientType()'), 'Trader')

        # To begin with, everything is blank
        #
        self.expected = {
            'Option Quantity': '',
            'Option Type': '',
            'Hedge Level': '',
            'Basis': '',
            'Implied Level': '',
            'Strike': '',
            'Strike %': '',
            'FX Rate': '',
            'Premium': '',
            'Premium %': '',
            'Premium Payment Amount': ''
        }

        checkvals(self.expected, self.entity)

        self.entity['Option Quantity'] = 123
        self.expected['Option Quantity'] = '123.0'
        checkvals(self.expected, self.entity)

        self.entity['Option Type'] = "C"
        self.expected['Option Type'] = 'C'
        checkvals(self.expected, self.entity)

        self.entity['Hedge Level'] = 546
        self.expected['Hedge Level'] = '546.0'
        checkvals(self.expected, self.entity)

        self.entity['Basis'] = 7465.235689
        self.expected['Basis'] = '7465.235689'
        self.expected['Implied Level'] = '8011.235689'
        checkvals(self.expected, self.entity)

        self.entity['FX Rate'] = 2.345
        self.expected['FX Rate'] = '2.345'
        checkvals(self.expected, self.entity)

        self.entity['Strike'] = 21.897
        self.expected['Strike'] = '21.897'
        self.expected['Strike %'] = '0.27333'
        checkvals(self.expected, self.entity)

        self.entity['Premium'] = 852.258
        self.expected['Premium'] = '852.258'
        self.expected['Premium %'] = '24.94678'
        self.expected['Premium Payment Amount'] = '104827.73'
        checkvals(self.expected, self.entity)

        # Add an index multiplier
        self.entity['Index Multiplier'] = 10
        self.expected['Premium Payment Amount'] = '1048277.34'
        checkvals(self.expected, self.entity)

        # Now play about with the strategies grid
        self.entity['Is Strategy Trade'] = True
        self.entity['Strategy Type'] = "Butterfly"
        self.assertEqual(self.entity['Strategy Premium Payment Amt'][0], 1048277.34)
        self.assertEqual(self.entity['Strategy Premium'][0], 852.258000)

        self.entity['Strategy Premium'][1] = 754.782
        self.entity['Strategy Premium'][2] = 683.347

        self.assertEqual(self.entity['Strategy Premium Payment Amt'][0], 1048277.34)
        self.assertEqual(self.entity['Strategy Premium Payment Amt'][1], 1856763.72) # butterfly => twice as many of these
        self.assertEqual(self.entity['Strategy Premium Payment Amt'][2], 840516.81)

        # Updating total updates price-per-option (ie. reverse calc)
        self.entity['Strategy Premium Payment Amt'][2] = 964354.85
        self.assertEqual(self.entity['Strategy Premium'][2], 784.02833333)

    def testBug27492(self):

        self.entity = g_entityFactory.createAnAejShareOption()

        self.assertEqual(self.entity.evaluate('ClientType()'), 'Trader')

        self.entity['Option Quantity'] = 12000000
        self.entity['Option Type'] = 'Put'
        self.entity['Hedge Level'] = 1.23
        self.entity['Strike'] = 3.00
        self.entity['FX Rate'] = 0.0096
        self.entity['Premium %'] = 50
        self.entity['USD Notional'] = 200.00
        self.entity['Option Expiration Date'] = (today + datetime.timedelta(2))

        self.assertEqual(self.entity['Strike %'], 243.90244)
        self.assertEqual(self.entity['Premium'], 0.00000833)
        self.assertEqual(self.entity['Premium Payment Amount'], 100.00)

        # Now strategise
        self.entity['Is Strategy Trade'] = True
        self.entity['Strategy Type'] = 'Ratio Spread'

        self.assertEqual(self.entity['Strategy Premium'][0], 0.00000833)
        self.assertEqual(self.entity['Strategy Premium Payment Amt'][0], 100.00) # bug causes this to be 96.00

        for premium_percent in [0, 1, 49, 50, 51, 55, 99, 100]:
            expected_premium = (premium_percent/100.0) * 200 # 200 = USD Notional
            premium_percent = round(premium_percent, 2)
            expected_premium = round(expected_premium, 2)
            self.entity['Strategy Premium Per Option %'][0] = str(premium_percent)
            self.assertEqual(self.entity['Strategy Premium Payment Amt'][0], expected_premium)
    def fillMaxStrategy(self):
        self.entity['Option Quantity'] = 12000000
        self.entity['Option Type'] = 'Put'
        self.entity['Hedge Level'] = 1.23
        self.entity['FX Rate'] = 0.0096
        self.entity['Premium %'] = 50
        self.entity['USD Notional'] = 200.00
        self.entity['Option Expiration Date'] = (today + datetime.timedelta(2))
        self.entity['Is Strategy Trade'] = True
        self.entity['Strategy Type'] = 'Ratio Spread'

    def testMaxStrategyStrike(self):
        # see bug 27540 , first try Forward Strike
        self.entity = g_entityFactory.createAEuropeanShareOption()
        self.fillMaxStrategy()
        self.assertEqual(self.entity.evaluate('ClientType()'), 'Trader')
        self.entity['Docs Sub Type'] = '2007 ISDA'
        self.entity['Strike Date'] = today + datetime.timedelta(50)
        self.entity['Forward Strike %'] = '9999.999999'
        self.entity['Strategy Forward Strike %'][0] = '9991.999999'
        self.entity['Strategy Forward Strike %'][1] = '9991.999999'

        self.assertEqual(self.entity['Forward Strike %'], self.entity['Strategy Forward Strike %'][0])
        error , dummy = self.entity.validateAttribute('Strategy Forward Strike %')
        self.assertEqual(error, _pyscal.ErrorSeverity.ES_Error)
        error , dummy = self.entity.validateAttribute('Forward Strike %')
        self.assertEqual(error, _pyscal.ErrorSeverity.ES_Error)

        # now try non forward Strike
        self.entity = g_entityFactory.createAnAejShareOption()
        self.fillMaxStrategy()
        self.assertEqual(self.entity.evaluate('ClientType()'), 'Trader')

        self.entity['Strike %'] = '99991.99999'
        self.entity['Strategy Strike %'][0] = '99991.99999'
        self.entity['Strategy Strike %'][1] = '99991.99999'

        self.assertEqual(self.entity['Strike %'], self.entity['Strategy Strike %'][0])
        error , dummy = self.entity.validateAttribute('Strike %')
        self.assertEqual(error, _pyscal.ErrorSeverity.ES_Error)
        error , dummy = self.entity.validateAttribute('Strategy Strike %')
        self.assertEqual(error, _pyscal.ErrorSeverity.ES_Error)

if __name__ == "__main__":
    PyscalTestProgram()
