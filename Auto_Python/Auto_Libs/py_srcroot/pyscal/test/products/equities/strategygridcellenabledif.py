#! /usr/bin/env python

"""Tests the enabled status of the cells in the various strategy grids"""

from _pyscal import *
from pyscal.util import *
from strategytestbase import EntityFactory
from pyscal.test import PyscalTestProgram, PyscalTestCase

import datetime
import os
import sys

t_plus_2_days = datetime.date.today() + datetime.timedelta(2)
t_plus_30_days = datetime.date.today() + datetime.timedelta(30)

g_entityFactory = EntityFactory()

class StrategyGridCellEnabled(PyscalTestCase):
    """Tests that the cells in the strategy grids are enabled/disabled as necessary"""

    def checkStrategyGridCellEnablement(self):

        # First test GetStrategyGridColumnIndex
        index = 0
        column_dict = {}
        for attributeName in self.attributeNames:
            self.assertEqual(index, self.entity.GetStrategyGridColumnIndex(attributeName))
            column_dict[index] = attributeName
            index += 1

        # Get hold of the strategy grid as a PDF::GridDef
        env = ExpressionEnvironment(self.entity.entity, self.entity.sideId)
        view = self.entity.entityType.FindViewDef('LFDT')
        page = view.FindPage('Main')
        shown_controls = [ctrl for ctrl in page.Controls if ctrl.IsShownFor(env)]
        strategy_grids = [ctrl for ctrl in shown_controls if ctrl.GetName().startswith('Strategy Grid') and ctrl.GetControlType() == CT_Grid]

        # Should only ever be one visible strategy grid
        self.assertEqual(1, len(strategy_grids))
        strategy_grid = ControlDefToGridDef(strategy_grids[0])
        self.assert_(strategy_grid)

        for strategy_type, expected_ro in self.expected_ros.iteritems():
            self.entity['Strategy Type'] = strategy_type
            for row in range(len(expected_ro)):
                for col in range(len(expected_ro[row])):
                    result = strategy_grid.IsCellEnabled(env, row, col)
                    self.assertEqual(result, expected_ro[row][col], "[%s %s] %s row %i col %i (%s) expected %s" % (self.region, self.type, strategy_type, row, col, column_dict[col], str(expected_ro[row][col])) )

    def test_ForwardStarting(self):
        # Test the grid for forward starting options

        self.region = 'europe'
        for self.type in 'index', 'share':
            for forward_strike_date in True, False:

                self.entity = g_entityFactory.createOption(self.region, self.type)

                self.entity['Docs Sub Type'] = "2007 ISDA"

                self.entity['Option Quantity'] = 150
                self.entity['Option Type'] = "C"
                if forward_strike_date:
                    self.entity['Strike Date'] = t_plus_2_days
                    self.entity['Forward Strike %'] = 20.0
                else:
                    self.entity['Strike %'] = 15
                self.entity['Premium'] = 12.25
                self.entity['Option Expiration Date'] = t_plus_30_days

                self.entity['Is Strategy Trade'] = True

                if forward_strike_date:
                    self.assert_(self.entity.HaveForwardStrikeDate())
                    strike_column = 'Strategy Strike %'
                else:
                    self.assert_(not self.entity.HaveForwardStrikeDate())
                    strike_column = 'Strategy Strike'

                self.attributeNames = [
                        'Strategy Leg', 'Strategy Direction A', 'Strategy Option Quantity', 'Strategy Option Type',
                        'Strategy Strike Date', strike_column, 'Strategy Premium', 'Strategy Premium Payment Amt',
                        'Strategy Option Expiration', 'Strategy Option Exp Month', 'Strategy Option Exp Year',]

                # If the trade is non-forward starting (i.e. {Strike Date} is equal to {Trade Date}) then strike
                # date in the strategy grid must be read-only because you can't have a mixture of forward starting
                # and non-forward starting child trades.
                strike_date_enabled = forward_strike_date

                self.expected_ros = {
                    'Butterfly':
                        # 0      1           2                3      4           5        6          7        8      9      10
                        # Leg    Direction   No. of Options   Type   Strike Date Strike % P p option Premium  Expiry MM     YY
                        ([False, True,       True,            True,  strike_date_enabled,       True,    True,      False,   True,  True,  True],
                         [False, False,      False,           False, strike_date_enabled,       True,    True,      False,   False, False, False],
                         [False, False,      False,           False, strike_date_enabled,       True,    True,      False,   False, False, False],
                        ) ,

                    'Spread':
                        ([False, True,       True,            True,  strike_date_enabled,       True,   True,        False,     True,    True,  True],
                         [False, False,      False,           False, strike_date_enabled,       True,   True,        False,     False,   False, False],
                         ),

                    'Calendar Spread':
                        ([False, True,       True,            True,  strike_date_enabled,       True,   True,        False,     True,    True,  True],
                         [False, False,      False,           False, strike_date_enabled,       True,   True,        False,     True,    True,  True],
                         ),

                    'Straddle':
                        ([False, True,       True,            True,  strike_date_enabled,       True,   True,        False,     True,    True,  True],
                         [False, False,      False,           False, strike_date_enabled,       False,  True,        False,     False,   False, False],
                         ),

                    'Strangle':
                        ([False, True,       True,            True,  strike_date_enabled,       True,   True,        False,     True,    True,  True],
                         [False, False,      False,           False, strike_date_enabled,       True,   True,        False,     False,   False, False],
                         ),

                    'Synthetic Underlying':
                        ([False, True,       True,            True,  strike_date_enabled,       True,   True,        False,     True,    True,  True],
                         [False, False,      False,           False, strike_date_enabled,       False,  True,        False,     False,   False, False],
                         ),

                    'Ratio Spread':
                        ([False, True,       True,            True,  strike_date_enabled,       True,   True,        False,     True,    True,  True],
                         [False, False,      True,            False, strike_date_enabled,       True,   True,        False,     False,   False, False],
                         ),

                    'Risk Reversal':
                        ([False, True,       True,            True,  strike_date_enabled,       True,   True,        False,     True,    True,  True],
                         [False, False,      False,           False, strike_date_enabled,       True,   True,        False,     False,   False, False],
                         ),

                    'Custom':
                        ([False, True,       True,             True, strike_date_enabled,       True,   True,        False,     True,    True,  True],
                         [False, True,       True,             True, strike_date_enabled,       True,   True,        False,     True,    True,  True],
                         ),

                }

                self.checkStrategyGridCellEnablement()
                self.entity.purge()

    def test_StandardGrid_NoAej(self):
        # Everything other than AEJ is the same for a 'standard' grid

        for self.region in 'europe', 'americas', 'japan':
            for self.type in 'index', 'share':

                self.entity = g_entityFactory.createOption(self.region, self.type)

                self.entity['Option Quantity'] = 150
                self.entity['Option Type'] = "C"
                self.entity['Strike'] = 15.00
                self.entity['Premium'] = 12.00
                self.entity['Option Expiration Date'] = t_plus_30_days

                self.entity['Is Strategy Trade'] = True

                self.attributeNames = [
                        'Strategy Leg', 'Strategy Direction A', 'Strategy Option Quantity', 'Strategy Option Type',
                        'Strategy Strike', 'Strategy Premium', 'Strategy Premium Payment Amt',
                        'Strategy Option Expiration', 'Strategy Option Exp Month', 'Strategy Option Exp Year',]

                self.expected_ros = {
                    'Butterfly':
                        # 0      1           2                3      4       5            6          7        8      9
                        # Leg    Direction   No. of Options   Type   Strike  P p option   Premium    Expiry   MM     YY
                        ([False, True,       True,            True,  True,   True,        False,     True,  True,  True],
                         [False, False,      False,           False, True,   True,        False,     False,   False, False],
                         [False, False,      False,           False, True,   True,        False,     False,   False, False],
                        ) ,

                    'Spread':
                        ([False, True,       True,            True,  True,   True,        False,     True,  True,  True],
                         [False, False,      False,           False, True,   True,        False,     False,   False, False],
                         ),

                    'Calendar Spread':
                        ([False, True,       True,            True,  True,   True,        False,     True,  True,  True],
                         [False, False,      False,           False, True,   True,        False,     True,  True,  True],
                         ),

                    'Straddle':
                        ([False, True,       True,            True,  True,   True,        False,     True,  True,  True],
                         [False, False,      False,           False, False,  True,        False,     False,   False, False],
                         ),

                    'Strangle':
                        ([False, True,       True,            True,  True,   True,        False,     True,  True,  True],
                         [False, False,      False,           False, True,   True,        False,     False,   False, False],
                         ),

                    'Synthetic Underlying':
                        ([False, True,       True,            True,  True,   True,        False,     True,  True,  True],
                         [False, False,      False,           False, False,  True,        False,     False,   False, False],
                         ),

                    'Ratio Spread':
                        ([False, True,       True,            True,  True,   True,        False,     True,  True,  True],
                         [False, False,      True,            False, True,   True,        False,     False,   False, False],
                         ),

                    'Risk Reversal':
                        ([False, True,       True,            True,  True,   True,        False,     True,  True,  True],
                         [False, False,      False,           False, True,   True,        False,     False,   False, False],
                         ),

                    'Custom':
                        ([False, True,       True,             True, True,   True,        False,     True,  True,  True],
                         [False, True,       True,             True, True,   True,        False,     True,  True,  True],
                         ),

                }

                self.checkStrategyGridCellEnablement()
                self.entity.purge()

    def test_StandardGrid_Aej(self):
        # AEJ is different in that you can edit the premium

        for self.region in ['aej',]:
            for self.type in 'index', 'share':

                entityFactory = EntityFactory()
                self.entity = entityFactory.createOption(self.region, self.type)

                self.entity['Option Quantity'] = 150
                self.entity['Option Type'] = "C"
                self.entity['Strike'] = 15.00
                self.entity['Premium'] = 12.00
                self.entity['Option Expiration Date'] = t_plus_30_days

                self.entity['Is Strategy Trade'] = True

                self.attributeNames = [
                        'Strategy Leg', 'Strategy Direction A', 'Strategy Option Quantity', 'Strategy Option Type',
                        'Strategy Strike', 'Strategy Premium', 'Strategy Premium Payment Amt',
                        'Strategy Option Expiration', 'Strategy Option Exp Month', 'Strategy Option Exp Year',]

                if self.type == 'share':
                    MMYY = False
                else:
                    MMYY = True

                self.expected_ros = {

                    'Butterfly':
                        # 0      1           2                3      4       5            6          7        8      9
                        # Leg    Direction   No. of Options   Type   Strike  P p option   Premium    Expiry   MM     YY
                        ([False, True,       True,            True,  True,   True,        True,      True,    MMYY,  MMYY],
                         [False, False,      False,           False, True,   True,        True,      False,   False, False],
                         [False, False,      False,           False, True,   True,        True,      False,   False, False],
                        ) ,

                    'Spread':
                        ([False, True,       True,            True,  True,   True,        True,      True,    MMYY,  MMYY],
                         [False, False,      False,           False, True,   True,        True,      False,   False, False],
                         ),

                    'Calendar Spread':
                        ([False, True,       True,            True,  True,   True,        True,      True,    MMYY,  MMYY],
                         [False, False,      False,           False, True,   True,        True,      True,    MMYY,  MMYY],
                         ),

                    'Straddle':
                        ([False, True,       True,            True,  True,   True,        True,      True,    MMYY,  MMYY],
                         [False, False,      False,           False, False,  True,        True,      False,   False, False],
                         ),

                    'Strangle':
                        ([False, True,       True,            True,  True,   True,        True,      True,    MMYY,  MMYY],
                         [False, False,      False,           False, True,   True,        True,      False,   False, False],
                         ),

                    'Synthetic Underlying':
                        ([False, True,       True,            True,  True,   True,        True,      True,    MMYY,  MMYY],
                         [False, False,      False,           False, False,  True,        True,      False,   False, False],
                         ),

                    'Ratio Spread':
                        ([False, True,       True,            True,  True,   True,        True,      True,    MMYY,  MMYY],
                         [False, False,      True,            False, True,   True,        True,      False,   False, False],
                         ),

                    'Risk Reversal':
                        ([False, True,       True,            True,  True,   True,        True,      True,    MMYY,  MMYY],
                         [False, False,      False,           False, True,   True,        True,      False,   False, False],
                         ),

                    'Custom':
                        ([False, True,       True,             True, True,   True,        True,      True,    MMYY,  MMYY],
                         [False, True,       True,             True, True,   True,        True,      True,    MMYY,  MMYY],
                         ),
                }

                self.checkStrategyGridCellEnablement()
                self.entity.purge()

    def test_AEJShare_PercentInputs(self):

        self.region = 'aej'
        for self.type in ['share', ]:

            entityFactory = EntityFactory()
            self.entity = entityFactory.createOption(self.region, self.type)

            self.entity['Option Quantity'] = 150
            self.entity['Option Type'] = "C"
            self.entity['Strike'] = 15.00
            self.entity['Premium'] = 12.00
            self.entity['Option Expiration Date'] = t_plus_30_days

            self.entity['Hedge Level'] = 12.2

            self.entity['Is Strategy Trade'] = True

            self.attributeNames = [
                    'Strategy Leg', 'Strategy Direction A', 'Strategy Option Quantity', 'Strategy Option Type',
                    'Strategy Strike', 'Strategy Strike %', 'Strategy Premium', 'Strategy Premium Per Option %', 'Strategy Premium Payment Amt',
                    'Strategy Option Expiration', 'Strategy Option Exp Month', 'Strategy Option Exp Year',]

            self.expected_ros = {
                'Butterfly':
                    # Leg    Direction   No. of Options   Type   Strike  Strike %  P p option  Premium % Premium   Expiry   MM     YY
                    ([False, True,       True,            True,  True,   False,    True,       False,    True,     True,    False, False],
                     [False, False,      False,           False, True,   False,    True,       False,    True,     False,   False, False],
                     [False, False,      False,           False, True,   False,    True,       False,    True,     False,   False, False],
                    ) ,

                'Straddle':
                    # Leg    Direction   No. of Options   Type   Strike  Strike %  P p option  Premium % Premium   Expiry   MM     YY
                    ([False, True,       True,            True,  True,   False,    True,       False,    True,     True,    False, False],
                     [False, False,      False,           False, False,  False,    True,       False,    True,     False,   False, False],
                    ),
            }

            self.checkStrategyGridCellEnablement()
            self.entity.purge()

    def test_AEJShare_PercentInputs_2008_ISDA(self):

        self.region = 'aej'
        for self.type in ['share', ]:

            entityFactory = EntityFactory()
            entityFactory.factories.typeFactory.SetToday(2009, 4, 3)

            self.entity = entityFactory.createOption(self.region, self.type)

            # Force Today to a known business day - this test is sensitive to that

            self.entity['Docs Sub Type'] = '2008 ISDA'
            self.entity['Option Quantity'] = 150
            self.entity['Option Type'] = "C"
            self.entity['Strike'] = 15.00
            self.entity['FX Rate'] = 9.2
            self.entity['Premium'] = 12.00
            self.entity['Option Expiration Date'] = t_plus_30_days

            self.entity['Hedge Level'] = 12.2

            self.entity['Is Strategy Trade'] = True

            self.assert_(self.entity.StrikeDateEnabled())
            self.assert_(self.entity.PercentInputModeEnabled())
            self.assertEqual(12, self.entity.GetStrategyGridColumnIndex('Strategy Option Exp Year'))
            self.assertEqual(13, self.entity.GetStrategyGridColumnIndex('Strategy USD Notional'))

            self.attributeNames = [
                    'Strategy Leg', 'Strategy Direction A', 'Strategy Option Quantity', 'Strategy Option Type', 'Strategy Strike Date',
                    'Strategy Strike', 'Strategy Strike %', 'Strategy Premium', 'Strategy Premium Per Option %', 'Strategy Premium Payment Amt',
                    'Strategy Option Expiration', 'Strategy Option Exp Month', 'Strategy Option Exp Year',]

            self.expected_ros = {
                'Butterfly':
                    # Leg    Direction   No. of Options   Type   Strike Date  Strike  Strike %  P p option  Premium % Premium   Expiry   MM     YY
                    ([False, True,       True,            True,  False,       True,   True,     True,       False,    True,     True,    False, False],
                     [False, False,      False,           False, False,       True,   True,     True,       False,    True,     False,   False, False],
                     [False, False,      False,           False, False,       True,   True,     True,       False,    True,     False,   False, False],
                    ) ,

                'Straddle':
                    # Leg    Direction   No. of Options   Type   Strike Date  Strike  Strike %  P p option  Premium % Premium   Expiry   MM     YY
                    ([False, True,       True,            True,  False,       True,   True,     True,       False,    True,     True,    False, False],
                     [False, False,      False,           False, False,       False,  False,    True,       False,    True,     False,   False, False],
                    ),
            }

            self.checkStrategyGridCellEnablement()
            self.entity.purge()

    def test_AEJIndex_PercentInputs(self):

        self.region = 'aej'
        for self.type in ['index',]:

            self.entity = g_entityFactory.createOption(self.region, self.type)

            self.entity['Option Quantity'] = 150
            self.entity['Option Type'] = "C"
            self.entity['Strike'] = 15.00
            self.entity['Premium'] = 12.00
            self.entity['Option Expiration Date'] = t_plus_30_days

            self.entity['Hedge Level'] = 12.2

            self.entity['Is Strategy Trade'] = True

            self.attributeNames = [
                    'Strategy Leg', 'Strategy Direction A', 'Strategy Option Quantity', 'Strategy Option Type',
                    'Strategy Strike', 'Strategy Strike %', 'Strategy Premium', 'Strategy Premium Per Option %', 'Strategy Premium Payment Amt',
                    'Strategy Option Expiration', 'Strategy Option Exp Month', 'Strategy Option Exp Year',]

            self.expected_ros = {
                'Butterfly':
                    # Leg    Direction   No. of Options   Type   Strike  Strike %  P p option  Premium % Premium   Expiry   MM     YY
                    ([False, True,       True,            True,  True,   False,    True,       False,    True,     True,    True,  True],
                     [False, False,      False,           False, True,   False,    True,       False,    True,     False,   False, False],
                     [False, False,      False,           False, True,   False,    True,       False,    True,     False,   False, False],
                    ) ,

                'Straddle':
                    # Leg    Direction   No. of Options   Type   Strike  Strike %  P p option  Premium % Premium   Expiry   MM     YY
                    ([False, True,       True,            True,  True,   False,    True,       False,    True,     True,    True,  True],
                     [False, False,      False,           False, False,  False,    True,       False,    True,     False,   False, False],
                    ),
            }

            self.checkStrategyGridCellEnablement()
            self.entity.purge()

    def test_AEJShare_UsdNotional_irrelevant(self):

        self.region = 'aej'
        self.type = 'share'

        entityFactory = EntityFactory()
        self.entity = entityFactory.createOption(self.region, self.type)

        # Arrange things such that {Use USD Notional} is false, i.e. irrelevant
        self.entity['Currency'] = 'USD'
        self.entity['Settlement Type'] = 'Vanilla'
        self.assertEqual(self.entity['Use USD Notional'], False)

        self.entity['Option Quantity'] = 150
        self.entity['Option Type'] = "C"
        self.entity['Strike'] = 15.00
        self.entity['Premium'] = 12.00
        self.entity['Option Expiration Date'] = t_plus_30_days
        self.entity['Docs Sub Type'] = '2006 ISDA'

        self.entity['Hedge Level'] = 12.2
        self.entity['USD Notional'] = 125

        self.entity['Is Strategy Trade'] = True

        self.attributeNames = [
                'Strategy Leg', 'Strategy Direction A', 'Strategy Option Quantity', 'Strategy Option Type',
                'Strategy Strike', 'Strategy Strike %', 'Strategy Premium', 'Strategy Premium Per Option %', 'Strategy Premium Payment Amt',
                'Strategy Option Expiration', 'Strategy Option Exp Month', 'Strategy Option Exp Year', 'Strategy USD Notional']

        self.expected_ros = {
            'Butterfly':
                # Leg    Direction   No. of Options   Type   Strike  Strike %  P p option  Premium % Premium   Expiry   MM     YY     USD Notional
                ([False, True,       True,            True,  True,   False,    True,       False,    True,     True,    False, False, True],
                 [False, False,      False,           False, True,   False,    True,       False,    True,     False,   False, False, True],
                 [False, False,      False,           False, True,   False,    True,       False,    True,     False,   False, False, True],
                ) ,

            'Straddle':
                # Leg    Direction   No. of Options   Type   Strike  Strike %  P p option  Premium % Premium   Expiry   MM     YY
                ([False, True,       True,            True,  True,   False,    True,       False,    True,     True,    False, False, True],
                 [False, False,      False,           False, False,  False,    True,       False,    True,     False,   False, False, True],
                ),
        }

        self.checkStrategyGridCellEnablement()
        self.entity.purge()

    def test_AEJShare_PercentInputs_UsdNotional_irrelevant(self):

        self.region = 'aej'
        self.type = 'share'

        entityFactory = EntityFactory()
        self.entity = entityFactory.createOption(self.region, self.type)

        # Arrange things such that {Use USD Notional} is false, i.e. irrelevant
        self.entity['Currency'] = 'USD'
        self.entity['Settlement Type'] = 'Vanilla'
        self.assertEqual(self.entity['Use USD Notional'], False)

        self.entity['Option Quantity'] = 150
        self.entity['Option Type'] = "C"
        self.entity['Strike'] = 15.00
        self.entity['Premium %'] = 12.00
        self.entity['Option Expiration Date'] = t_plus_30_days
        self.entity['Docs Sub Type'] = '2006 ISDA'

        self.entity['Hedge Level'] = 12.2
        self.entity['USD Notional'] = 125

        self.entity['Is Strategy Trade'] = True

        self.attributeNames = [
                'Strategy Leg', 'Strategy Direction A', 'Strategy Option Quantity', 'Strategy Option Type',
                'Strategy Strike', 'Strategy Strike %', 'Strategy Premium', 'Strategy Premium Per Option %', 'Strategy Premium Payment Amt',
                'Strategy Option Expiration', 'Strategy Option Exp Month', 'Strategy Option Exp Year', 'Strategy USD Notional']

        self.expected_ros = {
            'Butterfly':
                # Leg    Direction   No. of Options   Type   Strike  Strike %  P p option  Premium % Premium   Expiry   MM     YY     USD Notional
                ([False, True,       True,            True,  True,   False,    False,       True,    True,     True,    False, False, True],
                 [False, False,      False,           False, True,   False,    False,       True,    True,     False,   False, False, True],
                 [False, False,      False,           False, True,   False,    False,       True,    True,     False,   False, False, True],
                ) ,

            'Straddle':
                # Leg    Direction   No. of Options   Type   Strike  Strike %  P p option  Premium % Premium   Expiry   MM     YY
                ([False, True,       True,            True,  True,   False,    False,       True,    True,     True,    False, False, True],
                 [False, False,      False,           False, False,  False,    False,       True,    True,     False,   False, False, True],
                ),
        }

        self.checkStrategyGridCellEnablement()
        self.entity.purge()

    def test_AEJShare_PercentInputs_UsdNotional_relevant(self):

        # Non-deliverable makes a difference because it brings USD Notional
        # into play

        self.region = 'aej'
        self.type = 'share'

        entityFactory = EntityFactory()
        self.entity = entityFactory.createOption(self.region, self.type)

        # Arrange things such that {Use USD Notional} is true - this is the case by default
        self.assertEqual(self.entity['Use USD Notional'], True)

        self.entity['Option Quantity'] = 150
        self.entity['Option Type'] = "C"
        self.entity['Strike'] = 15.00
        self.entity['Premium'] = 12.00
        self.entity['Option Expiration Date'] = t_plus_30_days
        self.entity['Docs Sub Type'] = '2006 ISDA'

        self.entity['Hedge Level'] = 12.2
        self.entity['USD Notional'] = 125

        self.assertEqual(self.entity['Eff USD Notional'], 125)

        self.entity['Is Strategy Trade'] = True

        self.attributeNames = [
                'Strategy Leg', 'Strategy Direction A', 'Strategy Option Quantity', 'Strategy Option Type',
                'Strategy Strike', 'Strategy Strike %', 'Strategy Premium', 'Strategy Premium Per Option %', 'Strategy Premium Payment Amt',
                'Strategy Option Expiration', 'Strategy Option Exp Month', 'Strategy Option Exp Year', 'Strategy USD Notional']

        self.expected_ros = {
            'Butterfly':
                # Leg    Direction   No. of Options   Type   Strike  Strike %  P p option  Premium % Premium   Expiry   MM     YY     USD Notional
                ([False, True,       True,            True,  True,   False,    False,      True,     False,    True,    False, False, True],
                 [False, False,      False,           False, True,   False,    False,      True,     False,    False,   False, False, True],
                 [False, False,      False,           False, True,   False,    False,      True,     False,    False,   False, False, True],
                ) ,

            'Straddle':
                # Leg    Direction   No. of Options   Type   Strike  Strike %  P p option  Premium % Premium   Expiry   MM     YY
                ([False, True,       True,            True,  True,   False,    False,      True,     False,    True,    False, False, True],
                 [False, False,      False,           False, False,  False,    False,      True,     False,    False,   False, False, True],
                ),
        }

        self.checkStrategyGridCellEnablement()
        self.entity.purge()

#   def test_AEJ_PercentInputs(self):

#       self.region = 'aej'
#       for self.type in ['index', 'share']:
#       #for self.type in ['share', ]:
#           for usdNotionalRelevant in [True, False]:

#               self.entity = g_entityFactory.createOption(self.region, self.type)

#               self.entity['Option Quantity'] = 150
#               self.entity['Option Type'] = "C"
#               self.entity['Strike'] = 15.00
#               self.entity['Premium %'] = 12.00
#               self.entity['Option Expiration Date'] = t_plus_30_days

#               if usdNotionalRelevant:
#                   # Arrange things such that {Use USD Notional} is true - this is the case by default
#                   self.assertEqual(self.entity['Use USD Notional'], True)
#               else:
#                   # Arrange things such that {Use USD Notional} is false, i.e. irrelevant
#                   self.entity['Currency'] = 'USD'
#                   self.entity['Settlement Type'] = 'Vanilla'
#                   self.assertEqual(self.entity['Use USD Notional'], False)

#               self.entity['Hedge Level'] = 12.2
#               self.entity['USD Notional'] = 125

#
#               self.entity['Is Strategy Trade'] = True

#               self.attributeNames = [
#                       'Strategy Leg', 'Strategy Direction A', 'Strategy Option Quantity', 'Strategy Option Type',
#                       'Strategy Strike', 'Strategy Strike %', 'Strategy Premium', 'Strategy Premium Per Option %', 'Strategy Premium Payment Amt',
#                       'Strategy Option Expiration', 'Strategy Option Exp Month', 'Strategy Option Exp Year', 'Strategy USD Notional']

#               self.expected_ros = {
#                   'Butterfly':
#                       # Leg    Direction   No. of Options   Type   Strike  Strike %  P p option  Premium % Premium                  Expiry   MM                     YY                     USD Notional
#                       ([False, True,       True,            True,  True,   False,    False,      True,     not usdNotionalRelevant, True,    self.type == 'index',  self.type == 'index',  True],
#                        [False, False,      False,           False, True,   False,    False,      True,     not usdNotionalRelevant, False,   False,                 False,                 True],
#                        [False, False,      False,           False, True,   False,    False,      True,     not usdNotionalRelevant, False,   False,                 False,                 True],
#                       ) ,
#
#                   'Straddle':
#                       # Leg    Direction   No. of Options   Type   Strike  Strike %  P p option  Premium % Premium                  Expiry   MM                     YY                     USD Notional
#                       ([False, True,       True,            True,  True,   False,    False,      True,     not usdNotionalRelevant, True,    self.type == 'index',  self.type == 'index',  True],
#                        [False, False,      False,           False, False,  False,    False,      True,     not usdNotionalRelevant, False,   False,                 False,                 True],
#                       ),
#               }

#               self.checkStrategyGridCellEnablement()
#               self.entity.purge()

    def test_AEJIndex_PercentInputs_UsdNotional_relevant(self):

        self.region = 'aej'
        self.type = 'index'

        self.entity = g_entityFactory.createOption(self.region, self.type)

        self.entity['Option Quantity'] = 150
        self.entity['Option Type'] = "C"
        self.entity['Strike'] = 15.00
        self.entity['Premium'] = 12.00
        self.entity['Option Expiration Date'] = t_plus_30_days

        # Arrange things such that {Use USD Notional} is true - this is the case by default
        self.assertEqual(self.entity['Use USD Notional'], True)

        self.entity['Hedge Level'] = 12.2
        self.entity['USD Notional'] = 125

        self.entity['Is Strategy Trade'] = True

        self.attributeNames = [
                'Strategy Leg', 'Strategy Direction A', 'Strategy Option Quantity', 'Strategy Option Type',
                'Strategy Strike', 'Strategy Strike %', 'Strategy Premium', 'Strategy Premium Per Option %', 'Strategy Premium Payment Amt',
                'Strategy Option Expiration', 'Strategy Option Exp Month', 'Strategy Option Exp Year', 'Strategy USD Notional']

        self.expected_ros = {
            'Butterfly':
                # Leg    Direction   No. of Options   Type   Strike  Strike %  P p option  Premium % Premium   Expiry   MM     YY     USD Notional
                ([False, True,       True,            True,  True,   False,    False,      True,     False,    True,    True,  True,  True],
                 [False, False,      False,           False, True,   False,    False,      True,     False,    False,   False, False, True],
                 [False, False,      False,           False, True,   False,    False,      True,     False,    False,   False, False, True],
                ) ,

            'Straddle':
                # Leg    Direction   No. of Options   Type   Strike  Strike %  P p option  Premium % Premium   Expiry   MM     YY
                ([False, True,       True,            True,  True,   False,    False,      True,     False,    True,    True,  True,  True],
                 [False, False,      False,           False, False,  False,    False,      True,     False,    False,   False, False, True],
                ),
        }

        self.checkStrategyGridCellEnablement()
        self.entity.purge()

if __name__ == "__main__":
    PyscalTestProgram()
