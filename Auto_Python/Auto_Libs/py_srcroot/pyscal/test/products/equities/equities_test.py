#! /usr/bin/env python

"""Test script for equities

Equities are kind of complicated at the moment. I'm not sure if that's
just because of the implementation or because they are just complicated.

Equities come in two main flavours, index options and share options.
They are also categorised by type: European, American, Japanese or
AEJ. This gives 8 main equity types, each with an overlay:

EqInOp Docs Type European Master
EqShOp Docs Type European Master
EqInOp Docs Type American Master
EqShOp Docs Type American Master
EqInOp Docs Type AEJ Master
EqShOp Docs Type AEJ Master
EqInOp Docs Type Japanese Master
EqShOp Docs Type Japanese Master

Equities are further complicated by strategies, implemented
mostly in a header called Equity Option Strategies;1.entity_header

Each of the 8 main equity types can have certain features which are
a bit mixed and matched with a lot of duplicated code in all of the
overlays. I present a feature matrix:

                                    {Premium} decimal places
                                    ------------------------
EqInOp Docs Type European Master
EqShOp Docs Type European Master
EqInOp Docs Type American Master
EqShOp Docs Type American Master
EqInOp Docs Type AEJ Master         6
EqShOp Docs Type AEJ Master         6
EqInOp Docs Type Japanese Master    5
EqShOp Docs Type Japanese Master    5



"""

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

def float_equal(a, b):
    return abs(a - b) < 1e-6

def checkvals(expected, entity):
    errors = []
    for attrib, value in expected.iteritems():
        got_val = entity[attrib]
        if got_val is None and value == "":
            got_val = value
        if isinstance(got_val, float):
            if value == "":
                value = "0"
            if float_equal(got_val, float(value)):
                got_val = value
        if got_val != value:
            errors.append('value of {%s} incorrect. Expected "%s" got "%s"' % (attrib, value, got_val))
    if len(errors):
        assert False, '\n'.join(errors)

class TestDefaultSettlementType(PyscalTestCase):

    def test_DefaultSettlementType(self):
        # Test that the default settlement type for aej
        # options is is "Cross-Currency", matching the
        # behaviour on the tc_client
        #
        self.region = 'aej'
        for self.type in 'index', 'share':
            self.entity = g_entityFactory.createOption(self.region, self.type)
            self.assertEqual(self.entity['Settlement Type'], 'Cross-Currency')

class AEJPremiumPaymentAmountBase(object):

    def setUp(self):
        pass

    def test_PremiumPercent_USDNotional(self):
        # Test the effect of altering premium % on USD notional
        # The formula should be:
        # {Premium Payment Amt} = {USD Notional} * {Premium %} / 100
        #
        self.entity['Option Quantity'] = 123
        self.entity['Option Type'] = "C"
        self.entity['Hedge Level'] = 546
        if self.type == 'index':
            self.entity['Basis'] = 7465.235689

        test_vecs = [
            # USD notional     Premium %    Premium Payment Amt
            ['1',               '50',        '0.50'],
            ['234.654',         '23.56789',  '55.30'],
        ]

        for usd_notional, premium_percent, premium in test_vecs:
            self.entity['USD Notional'] = usd_notional
            self.entity['Premium %'] = premium_percent
            self.assertEqual(self.entity['Premium Payment Amount'], float(premium))

class EqInOpAEJ_PremiumPaymentAmount(AEJPremiumPaymentAmountBase):

    def setUp(self):

        AEJPremiumPaymentAmountBase.setUp(self)
        self.region = 'aej'
        self.type = 'index'
        self.entity = g_entityFactory.createOption(self.region, self.type)

        self.expected = {
            'Option Quantity': '',
            'Index Multiplier': '',
            'Premium': '',
            'Premium Payment Amount': '',
        }

    def testIndexMultiplier(self):
        # For AEJ Index Options:
        # PremiumPaymentAmount = No. Options x Price Per Option x Index Multiplier
        #

        # Mostly blank, but Index Multiplier defaults to 1
        self.expected['Index Multiplier'] = '1'
        checkvals(self.expected, self.entity)

        # We can enter a couple of fields but nothing happens
        self.entity['Option Quantity'] = 1000
        self.expected['Option Quantity'] = '1000.00000'
        self.entity['Index Multiplier'] = 20
        self.expected['Index Multiplier'] = '20'
        checkvals(self.expected, self.entity)

        # Ok, if we now enter Premium (per-option) the total is calculated
        self.entity['Premium'] = 100
        self.expected['Premium'] = '100.000000'
        self.expected['Premium Payment Amount'] = '2000000.00'
        checkvals(self.expected, self.entity)

        # Should update if we update the number of options
        self.entity['Option Quantity'] = 200
        self.expected['Option Quantity'] = '200.00000'
        self.expected['Premium Payment Amount'] = '400000.00'
        checkvals(self.expected, self.entity)

        # Should update if we update the multiplier
        self.entity['Index Multiplier'] = 30
        self.expected['Index Multiplier'] = '30'
        self.expected['Premium Payment Amount'] = '600000.00'
        checkvals(self.expected, self.entity)

        # Should do a reverse calculation if we update the Premium Payment Amount
        # last, and calculate the Premium (per option) instead
        self.entity['Premium Payment Amount'] = 300000
        self.expected['Premium Payment Amount'] = '300000.00'
        self.expected['Premium'] = '50.000000'
        checkvals(self.expected, self.entity)

        # Will calculate if multiplier is zero ...
        self.entity['Index Multiplier'] = 0
        self.expected['Index Multiplier'] = '0'
        self.expected['Premium Payment Amount'] = '0.00'
        checkvals(self.expected, self.entity)

        # But won't divide-by-zero if we try to run this backwards
        # Should instead just blank the premium (null, zero, whatever)
        self.entity['Premium Payment Amount'] = 800000
        self.expected['Premium Payment Amount'] = '800000.00'
        self.expected['Premium'] = '' # null
        checkvals(self.expected, self.entity)


class EqShOpAEJ_PremiumPaymentAmount(AEJPremiumPaymentAmountBase):

    def setUp(self):

        AEJPremiumPaymentAmountBase.setUp(self)
        self.region = 'aej'
        self.type = 'share'
        self.entity = g_entityFactory.createOption(self.region, self.type)


class EqShOpAEJ_Strike_StrikePercent(PyscalTestCase):
    # Test {Strike} and {Strike %} calculation function for AEJ share options

    def setUp(self):

        self.expected = {
            'Hedge Level': '',
            'Strike': '',
            'Strike %': '',
            'FX Rate': '',
            'Basis': '',
            'Implied Level': '',
        }

        self.createEntity()

        checkvals(self.expected, self.entity)

    def createEntity(self):

        self.entity = g_entityFactory.createAnAejShareOption()
        self.mode = ['aej', 'share']

    def checkFixedStrikePercent(self):
        # Test that no matter what gets changes, the {Strike %} value is fixed

        # Set {Strike %} to something
        #
        self.entity['Strike %'] = 11.11
        self.expected['Strike %'] = '11.11000'

        # Change other attributes that might cause {Premium %} to
        # recalculate
        #
        self.entity['Hedge Level'] = 123.456
        self.expected['Hedge Level'] = '123.456000'
        self.entity['Strike'] = 43.543
        self.expected['Strike'] = '43.543000'

        checkvals(self.expected, self.entity)

    def checkFixedStrike(self):
        # Tests that no matter what, {Strike} is fixed

        # Set {Strike} to something
        #
        self.entity['Strike'] = 11.11
        self.expected['Strike'] = '11.110000'

        # Change other attributes that might cause {Premium %} to
        # recalculate
        #
        self.entity['Hedge Level'] = 123.456
        self.expected['Hedge Level'] = '123.456000'
        self.entity['Strike %'] = 43.543
        self.expected['Strike %'] = '43.54300'

        checkvals(self.expected, self.entity)

    def test_Pre501(self):
        # Test that for a trade with {Pre 501 Trade} = True {Strike %} and {Strike} are fixed

        self.entity['Pre 501 Trade'] = True

        self.checkFixedStrikePercent()
        self.checkFixedStrike()

    def testCalcStrikeWithImpliedLevel(self):

        test_vecs = [
            # {Strike %}  {Hedge Level}  {Basis}  {FX Rate}
            [ '50.0',     '1.0',         '0.1',   '2'],
        ]

        for strike_percent, hedge_level, basis, fx_rate in test_vecs:

            # Run in two modes: one with {Currency} == {Strike Currency} and
            # the other where they are different. This determines whether
            # {FX Rate} comes into play.
            #
            for enable_fx_rate in True, False:

                if enable_fx_rate:
                    self.entity['Currency'] = "USD"
                    self.entity['Strike Currency'] = "GBP"
                else:
                    self.entity['Currency'] = "USD"
                    self.entity['Strike Currency'] = "USD"

                self.entity['Strike %'] = strike_percent
                self.entity['Hedge Level'] = hedge_level
                self.entity['Basis'] = basis
                self.entity['FX Rate'] = fx_rate

                self.expected['Strike %'] = "%.5f" % float(strike_percent)
                if self.mode[1] == 'index':
                    self.expected['Basis'] = "%.6f" % float(basis)
                else:
                    self.expected['Basis'] = "%.5f" % float(basis)
                self.expected['Hedge Level'] = "%.6f" % float(hedge_level)
                self.expected['FX Rate'] = "%.6f" % float(fx_rate)

                if self.mode[1] == 'index':
                    self.expected['Implied Level'] = "%.6f" % (float(hedge_level) + float(basis))
                    if enable_fx_rate and self.mode[0] == 'aej':
                        # Intentionally introduce a rounding error. This
                        # is what the system currently does
                        #
                        level = float(self.expected['Implied Level']) / float(self.expected['FX Rate'])
                        level = round(level, 6)
                    else:
                        level = float(self.expected['Implied Level'])
                    self.expected['Strike'] = "%.6f" % (level * float(self.expected['Strike %']) / 100.0)
                else:
                    if self.mode[0] == 'aej' and enable_fx_rate:
                        # Intentionally introduce a rounding error. This
                        # is what the system currently does
                        #
                        level = float(self.expected['Hedge Level']) / float(self.expected['FX Rate'])
                        level = round(level, 6)
                    else:
                        level = float(self.expected['Hedge Level'])
                    self.expected['Strike'] = "%.6f" % (level * float(self.expected['Strike %']) / 100.0)

                checkvals(self.expected, self.entity)

    def testCalcWithImpliedLevel(self):
        #  index options have an {Implied Level} equal
        # to {Hedge Level} + {Basis} which replaces the {Hedge Level}
        #

        # {Strike %} = {Strike} * 100 / {Hedge Level} + {Basis}
        # Values should be to 5dp
        #
        test_vecs = [
            # {Strike}    {Hedge Level}    {Basis}
            [ '1.000000', '1.000000',      '0.10000', ],
            [ '1.000000', '1.000000',      '0.00000', ],
            [ '0.010000', '1.000000',      '1.00000', ],
            [ '1.000000', '10.000000',     '0.50000', ],
            [ '1.234567', '48653.200000',  '0.11100', ],
            [ '34.567910','9.998700',      '0.67553', ],
        ]

        # Test calculating {Strike %} from {Strike}
        #
        for strike, hedge_level, basis in test_vecs:

            self.entity['Strike'] = strike
            self.entity['Hedge Level'] = hedge_level
            self.entity['Basis'] = basis

            self.expected['Strike'] = strike
            self.expected['Basis'] = basis
            if self.mode[1] == 'index':
                self.expected['Basis'] = self.expected['Basis'] + '0'
            self.expected['Hedge Level'] = hedge_level

            if self.mode[1] == 'index':
                # {Implied Level} is {Hedge Level} + {Basis}
                #
                self.expected['Implied Level'] = "%.6f" % (float(hedge_level) + float(basis))

                # {Strike %} = {Strike} * 100 / {Implied Level}
                #
                self.expected['Strike %'] = "%.5f" % (float(strike) * 100 / float(self.expected['Implied Level']))
            else:
                # {Strike %} = {Strike} * 100 / {Hedge Level}
                #
                self.expected['Strike %'] = "%.5f" % (float(strike) * 100 / float(self.expected['Hedge Level']))

            checkvals(self.expected, self.entity)


    def test_CalcStrikePercent(self):
        # Test the calculation of {Strike %}

        # {Strike %} = {Strike} * 100 / {Hedge Level}
        # Values should be to 5dp
        #
        test_vecs = [
            # {Strike}    {Hedge Level}  {Strike %}
            [ '1',        '1',           '100.00000'],
            [ '0.01',     '1',           '1.00000'],
            [ '1',        '10',          '10.00000'],
            [ '1.234567', '48653.2',     '0.00254'],
        ]

        for strike, hedge_level, strike_pcent in test_vecs:
            self.entity['Strike'] = strike
            self.entity['Hedge Level'] = hedge_level
            self.assertEqual(self.entity['Strike %'], float(strike_pcent))

    def test_CalcStrike(self):
        # Test the calculation of {Strike}

        # {Strike} = {Strike %} * {Hedge Level} / 100
        # Values should be to 6dp
        #
        test_vecs = [
            # {Strike %}   {Hedge Level}  {Strike}
            [ '1',         '1',           '0.010000'],
            [ '1',         '100',         '1.000000'],
            [ '100',       '1',           '1.000000'],
            [ '123456',    '987654',      '1219318122.240000'],
            [ '0.7536475', '0.874435197', '0.006590'],
        ]

        for strike_pcent, hedge_level, strike in test_vecs:
            self.entity['Strike %'] = strike_pcent
            self.entity['Hedge Level'] = hedge_level
            self.assertEqual(self.entity['Strike'], float(strike))

    def setStrikePercentToSomething(self):
        # Set {Strike %} to some non-null value in preparation for other tests

        self.entity['Hedge Level'] = 200
        self.entity['Strike'] = 50
        self.expected['Hedge Level'] = '200.000000'
        self.expected['Strike'] = '50.000000'
        self.expected['Strike %'] = '25.00000'
        checkvals(self.expected, self.entity)

    def test_null_HedgeLevel(self):

        #Test that setting {Hedge Level} to null makes {Strike %} and {Strike} null

        self.setStrikePercentToSomething()

        self.entity['Hedge Level'] = None
        self.expected['Hedge Level'] = ''
        self.expected['Strike %'] = ''
        self.expected['Strike'] = '50.0'
        checkvals(self.expected, self.entity)

    def test_null_Strike(self):
        # Test that setting {Strike} to null makes {Strike %} null

        self.setStrikePercentToSomething()

        self.entity['Strike'] = None
        self.expected['Strike %'] = ''
        self.expected['Strike'] = ''
        checkvals(self.expected, self.entity)

    def test_null_StrikePercent(self):
        # Test that setting {Strike %} to null makes {Strike} null

        self.setStrikePercentToSomething()

        self.entity['Strike %'] = None
        self.expected['Strike %'] = ''
        self.expected['Strike'] = ''
        checkvals(self.expected, self.entity)

class EqInOpAEJ_Strike_StrikePercent(EqShOpAEJ_Strike_StrikePercent):

    def createEntity(self):
        self.entity = g_entityFactory.createAnAejIndexOption()
        self.mode = ['aej', 'index']

class EqInOpJpy_Strike_StrikePercent(EqShOpAEJ_Strike_StrikePercent):

    def createEntity(self):
        self.entity = g_entityFactory.createAJpyIndexOption()
        self.mode = ['jpy', 'index']

class EqShOpJpy_Strike_StrikePercent(EqShOpAEJ_Strike_StrikePercent):

    def createEntity(self):
        self.entity = g_entityFactory.createAJpyShareOption()
        self.mode = ['jpy', 'share']

class EqShOpAEJ_PremiumPercent(PyscalTestCase):
    # Test {Premium %} calculation function for AEJ share options

    def setUp(self):

        # Initial state
        self.expected = {
            'Contract State': 'New',
            'Pre 501 Trade': False,
            'Eff USD Notional': '',
            'Hedge Level': '',
            'FX Rate': '',
            'Premium': '',
            'Premium %': '',
            'Premium Hedge Level': '',
        }
        self.createEntity()

    def createEntity(self):

        self.entity = g_entityFactory.createAnAejShareOption()
        self.mode=['aej', 'share']

    def checkFixedPremiumPercent(self):
        # Test that no matter what gets changes, the {Premium Percent} value is fixed

        # Set {Premium %} to something
        #
        self.entity['Premium %'] = 11.11
        self.expected['Premium %'] = '11.11000'

        # Change other attributes that might cause {Premium %} to
        # recalculate
        #
        self.entity['Hedge Level'] = 123.456
        self.expected['Hedge Level'] = '123.456000'
        self.expected['Premium Hedge Level'] = '9.511248'
        self.entity['FX Rate'] = 12.98
        self.expected['FX Rate'] = '12.980000'
        self.entity['Premium'] = 43.543
        self.expected['Premium'] = '43.543000'

        checkvals(self.expected, self.entity)

    def test_Pre501(self):
        # Test that for a trade with {Pre 501 Trade} = True {Premium %} is fixed

        self.entity['Pre 501 Trade'] = True
        self.expected['Pre 501 Trade'] = True

        self.checkFixedPremiumPercent()

    def test_Eff_USD_Notional_not_null(self):
        # Test that for a trade with {Eff USD Notional} <> null {Premium %} is fixed

        self.entity['Eff USD Notional'] = "100000"
        self.expected['Eff USD Notional'] = '100000.00'

        self.checkFixedPremiumPercent()

    def test_Eqy_RecalcPremium(self):
        # Test that for a trade with Eqy_RecalcPremium = false {Premium %} is fixed

        # Eqy_RecalcPremium is false if {Contract State} is 'Exit'
        #
        self.entity['Contract State'] = "Exit"
        self.expected['Contract State'] = 'Exit'

        self.checkFixedPremiumPercent()

    def test_CalcValue_HedgeLevel(self):
        # Standard calculation: no {FX Rate} no {Basis}

        self.entity['Hedge Level'] = 12.00
        self.entity['Premium'] = 15.00
        self.expected['Hedge Level'] = '12.000000'
        self.expected['Premium Hedge Level'] = '12.000000' # = {Hedge Level}
        self.expected['Premium'] = '15.000000'

        self.expected['Premium %'] = '125.00000'

        checkvals(self.expected, self.entity)

    def test_CalcValue_FXRate(self):
        # Set {FX Rate}. With {FX Rate} set {Premium Hedge Level}
        # is set to {Hedge Level} / {FX Rate}

        self.entity['Hedge Level'] = 12.00
        self.entity['FX Rate'] = 13.00
        self.entity['Premium'] = 15.00
        self.expected['Hedge Level'] = '12.000000'
        self.expected['Premium Hedge Level'] = '0.923077' # {Hedge Level}/{FX Rate}
        self.expected['FX Rate'] = '13.000000'
        self.expected['Premium'] = '15.000000'

        self.expected['Premium %'] = '1624.99986'

        checkvals(self.expected, self.entity)

    def test_CalcValue_ImpliedLevel(self):
        # Setting {Basis} sets {Premium Hedge Level} to
        # {Hedge Level} + {Basis} ({Implied Level}, but only for AEJ index
        # options

        self.entity['Hedge Level'] = 12.00
        self.entity['Basis'] = 0.1 # affectes aej index options
        self.entity['Premium'] = 15.00
        self.expected['Hedge Level'] = '12.000000'
        if self.mode == ['aej', 'index']:
            self.expected['Premium Hedge Level'] = '12.100000' # {Implied Level} = {Hedge Level} + {Basis}
        else:
            self.expected['Premium Hedge Level'] = '12.000000'
        self.expected['Premium'] = '15.000000'

        if self.mode == ['aej', 'index']:
            self.expected['Premium %'] = '123.96694'
        else:
            self.expected['Premium %'] = '125.00000'

        checkvals(self.expected, self.entity)

    def test_CalcValue_FXRate_ImpliedLevel(self):
        # Combination of {FX Rate} and {Implied Level}

        self.entity['Hedge Level'] = 12.00
        self.entity['Basis'] = 0.1 # affectes aej index options
        self.entity['FX Rate'] = 2.234
        self.entity['Premium'] = 15.00
        self.expected['Hedge Level'] = '12.000000'
        self.expected['FX Rate'] = '2.234000'
        if self.mode == ['aej', 'index']:
            self.expected['Premium Hedge Level'] = '5.416294' # {Implied Level}/{FX Rate}
        else:
            self.expected['Premium Hedge Level'] = '5.371531'
        self.expected['Premium'] = '15.000000'

        if self.mode == ['aej', 'index']:
            self.expected['Premium %'] = '276.94213'
        else:
            self.expected['Premium %'] = '279.24999'

        checkvals(self.expected, self.entity)

    def setPremiumPercentToSomething(self):
        # Set {Premium %} to some non-null value in preparation for other tests

        self.entity['Hedge Level'] = 12.00
        self.entity['FX Rate'] = 13.00
        self.entity['Premium'] = 15.00
        self.expected['Hedge Level'] = '12.000000'
        self.expected['Premium Hedge Level'] = '0.923077'
        self.expected['FX Rate'] = '13.000000'
        self.expected['Premium'] = '15.000000'

        self.expected['Premium %'] = '1624.99986'

        self.assertEqual(self.entity['Hedge Level'], 12.000000)
        checkvals(self.expected, self.entity)

    def test_null_HedgeLevel(self):
        # Test that setting {Hedge Level} to null makes {Premium %} null

        self.setPremiumPercentToSomething()

        self.entity['Hedge Level'] = None
        self.expected['Premium %'] = ''
        self.expected['Premium Hedge Level'] = ''

    def test_null_FXRate(self):
        # Test that setting {FX Rate} to null makes {Premium %} null

        self.setPremiumPercentToSomething()

        self.entity['FX Rate'] = None
        self.expected['FX Rate'] = ''
        self.expected['Premium'] = ''
        self.expected['Premium %'] = ''

        # If {FX Rate} is null then {Premium Hedge Level} is equal to
        # {Hedge Level}
        #
        self.expected['Premium Hedge Level'] = self.expected['Hedge Level']

        checkvals(self.expected, self.entity)

    def test_null_Premium(self):
        # Test that setting {Premium} to null makes {Premium %} null

        self.setPremiumPercentToSomething()

        self.entity['Premium'] = None

        self.expected['Premium'] = ''
        self.expected['Premium %'] = ''

        checkvals(self.expected, self.entity)

    def test_ChangeDirect(self):
        # If {Premium %} is changed directly it should keep its value

        self.setPremiumPercentToSomething()

        self.entity['Premium %'] = 976.45325
        self.expected['Premium %'] = '976.45325'
        self.expected['Premium'] = '9.013415'

        checkvals(self.expected, self.entity)

class EqInOpAEJ_PremiumPercent(EqShOpAEJ_PremiumPercent):

    def createEntity(self):

        self.entity = g_entityFactory.createAnAejIndexOption()
        self.mode=['aej', 'index']

class EqShOpJpy_PremiumPercent(PyscalTestCase):
    # Test {Premium %} calculation function for Japanese share options

    def setUp(self):

        # Initial state
        self.expected = {
            'Contract State': 'New',
            'Pre 501 Trade': False,
            'Hedge Level': '',
            'Premium': '',
            'Premium %': '',
        }
        self.createEntity()

    def createEntity(self):

        self.entity = g_entityFactory.createAJpyShareOption()

    def checkFixedPremiumPercent(self):
        # Test that no matter what gets changes, the {Premium Percent} value is fixed

        # Set {Premium %} to something
        #
        self.entity['Premium %'] = 11.11
        self.expected['Premium %'] = '11.11000'

        # Change other attributes that might cause {Premium %} to
        # recalculate
        #
        self.entity['Hedge Level'] = 123.456
        self.expected['Hedge Level'] = '123.456000'
        self.entity['Premium'] = 43.543
        self.expected['Premium'] = '43.54300'

        checkvals(self.expected, self.entity)

    def test_Pre501(self):
        # Test that for a trade with {Pre 501 Trade} = True {Premium %} is fixed

        self.entity['Pre 501 Trade'] = True
        self.expected['Pre 501 Trade'] = True

        self.checkFixedPremiumPercent()

    def test_Eqy_RecalcPremium(self):
        # Test that for a trade with Eqy_RecalcPremium = false {Premium %} is fixed

        # Eqy_RecalcPremium is false if {Contract State} is 'Exit'
        #
        self.entity['Contract State'] = "Exit"
        self.expected['Contract State'] = 'Exit'

        self.checkFixedPremiumPercent()

    def test_CalcValue(self):
        # Standard calculation - no {Basis} or {Implied Level}

        self.entity['Hedge Level'] = 12.00
        self.entity['Premium'] = 15.00
        self.entity['FX Rate'] = 1.23 # FX Rate shouldn't affect anything
        self.expected['Hedge Level'] = '12.000000'
        self.expected['Premium'] = '15.00000'

        self.expected['Premium %'] = '125.00000'

        checkvals(self.expected, self.entity)

    def test_CalcValue_ImpliedLevel(self):
        # For jpy share options (unlike jpy index options) {Basis} has
        # no effect

        self.entity['Hedge Level'] = 12.00
        self.entity['Premium'] = 15.00
        self.entity['FX Rate'] = 1.23 # FX Rate shouldn't affect anything
        self.entity['Basis'] = 0.2 # Doesn't affect jpy share options
        self.expected['Hedge Level'] = '12.000000'
        self.expected['Premium'] = '15.00000'

        self.expected['Premium %'] = '125.00000'

        checkvals(self.expected, self.entity)

    def setPremiumPercentToSomething(self):
        # Set {Premium %} to some non-null value in preparation for other tests

        self.entity['Hedge Level'] = 12.00
        self.entity['Premium'] = 15.00
        self.expected['Hedge Level'] = '12.000000'
        self.expected['Premium'] = '15.00000'

        self.expected['Premium %'] = '125.00000'

        self.assertEqual(self.entity['Hedge Level'], 12.000000)
        checkvals(self.expected, self.entity)

    def test_null_HedgeLevel(self):
        # Test that setting {Hedge Level} to null makes {Premium %} null

        self.setPremiumPercentToSomething()

        self.entity['Hedge Level'] = None
        self.expected['Premium %'] = ''
        self.expected['Premium Hedge Level'] = ''

    def test_null_Premium(self):
        # Test that setting {Premium} to null makes {Premium %} null

        self.setPremiumPercentToSomething()

        self.entity['Premium'] = None

        self.expected['Premium'] = ''
        self.expected['Premium %'] = ''

        checkvals(self.expected, self.entity)

    def test_ChangeDirect(self):
        # If {Premium %} is changed directly it should keep its value

        self.setPremiumPercentToSomething()

        self.entity['Premium %'] = 976.45325
        self.expected['Premium %'] = '976.45325'
        self.expected['Premium'] = '117.17439'

        checkvals(self.expected, self.entity)

class EqShOpAEJ_Premium_Latch(PyscalTestCase):
    # Tests the {Premium Latch} for EqShOp AEJ

    def setUp(self):

        self.entity = g_entityFactory.createAnAejShareOption()

    def test_PremiumLatch(self):

        # The {Premium Latch} should change whenever either {Premium}
        # or {Premium %} change. If {Premium} was the last one to change
        # it has a value > 0, if {Premium %} was the last to change it
        # has a value < 0. Its initial value is null.
        #
        self.assertEqual(self.entity['Premium Latch'], None)

        self.entity['Premium'] = 15.2
        self.assertEqual(self.entity['Premium Latch'], 1.00)

        self.entity['Premium %'] = 10.23
        self.assertEqual(self.entity['Premium Latch'], -1.00)

        self.entity['Premium %'] = 99.9
        self.assertEqual(self.entity['Premium Latch'], -2.00)

        self.entity['Premium'] = 16
        self.entity['Premium'] = 17
        self.entity['Premium'] = 18
        self.assertEqual(self.entity['Premium Latch'], 3.00)

class EqShOpAEJ_Premium(PyscalTestCase):
    # Test the behaviour of {Premium} in an AEJ equity share option

    def setUp(self):

        self.expected = {
            'Premium': '',
            'Premium %': '',
            'Eff USD Notional': '',
            'Premium Hedge Level': '',
            'Premium Payment Amount': '',
            'Option Quantity': '',
        }

        self.createEntity()

    def createEntity(self):

        self.entity = g_entityFactory.createAnAejShareOption()

    def checkFixedPremium(self):
        # Test that the premium remains fixed no matter what

        for value, expected in [None, ''], ['0.0', '0.000000'], ['123.4563', '123.456300']:

            self.entity['Premium'] = value
            self.expected['Premium'] = expected

            self.entity['Premium %'] = 50
            self.expected['Premium %'] = '50.00000'
            checkvals(self.expected, self.entity)

            self.entity['Eff USD Notional'] = 123654
            self.expected['Eff USD Notional'] = '123654.00'
            checkvals(self.expected, self.entity)

            self.entity['Premium Hedge Level'] = 15
            self.expected['Premium Hedge Level'] = '15.000000'
            checkvals(self.expected, self.entity)

            self.entity['Premium Payment Amount'] = 32.45
            self.expected['Premium Payment Amount'] = '32.45'
            checkvals(self.expected, self.entity)

            self.entity['Option Quantity'] = 321
            self.expected['Option Quantity'] = '321.00000'
            checkvals(self.expected, self.entity)

    def test_Eqy_RecalcPremium(self):
        # If Eqy_RecalcPremium is false then {Premium} is fixed

        # Setting 'Contract State' to 'Exit' makes Eqy_RecalcPremium false
        #
        self.entity['Contract State'] = "Exit"
        self.checkFixedPremium()

    def test_Pre_501_Trade(self):
        # If {Pre 501 Trade} is true then {Premium} is fixed

        self.entity['Pre 501 Trade'] = True
        self.checkFixedPremium()

    def test_vary_Eff_USD_Notional(self):
        # Test {Premium} as {USD Notional} varies

        # First set {Eff USD Notional}. As {Premium Payment Amount} is still
        # null, {Premium} should retain its value
        #
        self.entity['Eff USD Notional'] = 23
        self.expected['Eff USD Notional'] = '23.00'
        checkvals(self.expected, self.entity)

        # Setting {Eff USD Notional} back to null now should clear
        # {Premium}
        #
        self.entity['Eff USD Notional'] = None
        self.expected['Eff USD Notional'] = ''
        checkvals(self.expected, self.entity)

        # Set {Premium Payment Amount}. As {Option Quantity} is null
        # {Premium} remains null.
        #
        self.entity['Premium Payment Amount'] = 856.2
        self.expected['Premium Payment Amount'] = '856.20'
        checkvals(self.expected, self.entity)

        # Set {Option Quantity}
        #
        self.entity['Option Quantity'] = 10
        self.expected['Option Quantity'] = '10.00000'
        checkvals(self.expected, self.entity)

        # Set {Eff USD Notional}. {Premium}
        # should get calculated according to the formala:
        #     {Premium} = {Premium Payment Amount} / {Option Quantity}
        #
        self.entity['Eff USD Notional'] = 235000
        self.expected['Eff USD Notional'] = '235000.00'
        self.expected['Premium'] = '85.620000'
        checkvals(self.expected, self.entity)

        # Setting {Eff USD Notional} back to null now should clear
        # {Premium} (and {Premium Payment Amount})
        #
        self.entity['Eff USD Notional'] = None
        self.expected['Eff USD Notional'] = ''
        self.expected['Premium'] = ''
        self.expected['Premium Payment Amount'] = ''
        checkvals(self.expected, self.entity)

    def test_vary_Premium_Hedge_Level(self):
        # Test {Premium} as {Premium Hedge Level} varies

        # Set {Premium Hedge Level}. As {Premium %} is still null
        # {Premium} will remain null.
        #
        self.entity['Premium Hedge Level'] = 4
        self.expected['Premium Hedge Level'] = '4.000000'
        checkvals(self.expected, self.entity)

        # Set {Premium Hedge Level} back to null
        #
        self.entity['Premium Hedge Level'] = None
        self.expected['Premium Hedge Level'] = ''
        checkvals(self.expected, self.entity)

        # Set {Premium %}.
        self.entity['Premium %'] = 27.333
        self.expected['Premium %'] = '27.33300'
        checkvals(self.expected, self.entity)

        # Set {Premium Hedge Level}. {Premium} should now be calculated as
        # {Premium} = {Premiun Hedge Level} * {Premium %} / 100
        #
        # Note that {Hedge Level} needs to be non-null as well because the
        # calculation fn checks it where it looks to me like it should be
        # checking {Premium Hedge Level}
        #
        self.entity['Hedge Level'] = 100
        self.entity['Premium Hedge Level'] = 100
        self.expected['Premium Hedge Level'] = '100.000000'
        self.expected['Premium'] = '27.333000'
        checkvals(self.expected, self.entity)

        # Setting {Hedge Level} back to null should nullify
        # {Premium}
        #
        self.entity['Hedge Level'] = None
        self.entity['Premium Hedge Level'] = None
        self.expected['Premium Hedge Level'] = ''
        self.expected['Premium %'] = ''
        self.expected['Premium'] = ''
        checkvals(self.expected, self.entity)

    def test_vary_Premium_Payment_Amount(self):
        # Test {Premium} as {Premium Payment Amount} varies

        # Set {Premium Payment Amount}. {Option Quantity} is null so
        # {Premium} stays null.
        #
        self.entity['Premium Payment Amount'] = 576.88
        self.expected['Premium Payment Amount'] = '576.88'
        checkvals(self.expected, self.entity)

        # Set {Option Quantity}. {Premium} stays null because
        # changing {Option Quantity} doesn't trigger a recalc.
        #
        self.entity['Option Quantity'] = 36.76
        self.expected['Option Quantity'] = '36.76000'
        checkvals(self.expected, self.entity)

        # Set {Premium Payment Amount}. The formula:
        # {Premium} = {Premium Payment Amount} / {Option Quantity}
        # is invoked.
        #
        self.entity['Premium Payment Amount'] = None
        self.entity['Premium Payment Amount'] = 576.88
        self.expected['Premium'] = '15.693145'
        checkvals(self.expected, self.entity)

        # Setting {Premium Payment Amount} back to null
        # doesn't change {Premium}
        #
        self.entity['Premium Payment Amount'] = None
        self.expected['Premium Payment Amount'] = ''
        checkvals(self.expected, self.entity)

    def test_vary_Premium_Percent(self):
        # Test {Premium} as {Premium %} varies

        # Just setting {Premium %} leaves {Premium} null because
        # {Premium Hedge Level} is still null.
        #
        self.entity['Premium %'] = 67.453
        self.expected['Premium %'] = '67.45300'
        checkvals(self.expected, self.entity)

        # Setting {Premium Hedge Level} should invoke the formula:
        # {Premium} = {Premium Hedge Level} * {Premium %} / 100
        # ({Hedge Level} needs to be non-null as well because all
        # throughout the code it tests {Hedge Level} = None instead
        # of what it assumedly means, viz. {Premium Hedge Level} = None)
        #
        self.entity['Hedge Level'] = 999.99
        self.entity['Premium Hedge Level'] = 999.99
        self.expected['Premium Hedge Level'] = '999.990000'
        self.expected['Premium'] = '674.523255'
        checkvals(self.expected, self.entity)

        # Setting {Premium %} back to null resets {Premium}
        # to null too.
        #
        self.entity['Premium %'] = None
        self.expected['Premium %'] = ''
        self.expected['Premium'] = ''
        checkvals(self.expected, self.entity)

class EqInOpAEJ_Premium(EqShOpAEJ_Premium):
    # Identical to the one for share options, with a different entity type

    def createEntity(self):

        self.entity = g_entityFactory.createAnAejIndexOption()

class EqShOpJpy_Premium(PyscalTestCase):
    # Test the behaviour of {Premium} in an Japan equity share option

    def setUp(self):

        self.expected = {
            'Premium': '',
            'Premium Hedge Level': '',
            'Premium %': '',
        }

        self.createEntity()

    def createEntity(self):

        self.entity = g_entityFactory.createAJpyShareOption()

        # extraZero workaround so that this class can be reused
        # for Japanese index options which are identical except
        # that {Premium Hedge Level} has an extra (pointless) d.p.
        # TODO: Some analysis that proves that the extra dp can be
        # removed to simplify all of the code.
        self.extraZero = ''

    def checkFixedPremium(self):
        # Test that the premium remains fixed no matter what

        for value, expected in [None, ''], ['0.0', '0.00000'], ['123.4563', '123.45630']:

            self.entity['Premium'] = value
            self.expected['Premium'] = expected

            self.entity['Premium %'] = 50
            self.expected['Premium %'] = '50.00000'
            checkvals(self.expected, self.entity)

            self.entity['Premium Hedge Level'] = 15
            self.expected['Premium Hedge Level'] = '15.00000' + self.extraZero
            checkvals(self.expected, self.entity)

    def test_Eqy_RecalcPremium(self):
        # If Eqy_RecalcPremium is false then {Premium} is fixed

        # Setting 'Contract State' to 'Exit' makes Eqy_RecalcPremium false
        #
        self.entity['Contract State'] = "Exit"
        self.checkFixedPremium()

    def test_Pre_501_Trade(self):
        # If {Pre 501 Trade} is true then {Premium} is fixed

        self.entity['Pre 501 Trade'] = True
        self.checkFixedPremium()

    def test_vary_Premium_Hedge_Level(self):
        # Test {Premium} as {Premium Hedge Level} varies

        # Set {Premium Hedge Level}. As {Premium %} is still null
        # {Premium} will remain null.
        #
        self.entity['Premium Hedge Level'] = 4
        self.expected['Premium Hedge Level'] = '4.00000' + self.extraZero
        checkvals(self.expected, self.entity)

        # Set {Premium Hedge Level} back to null
        #
        self.entity['Premium Hedge Level'] = None
        self.expected['Premium Hedge Level'] = ''
        checkvals(self.expected, self.entity)

        # Set {Premium %}.
        self.entity['Premium %'] = 27.333
        self.expected['Premium %'] = '27.33300'
        checkvals(self.expected, self.entity)

        # Set {Premium Hedge Level}. {Premium} should now be calculated as
        # {Premium} = {Premiun Hedge Level} * {Premium %} / 100
        #
        # Note that {Hedge Level} needs to be non-null as well because the
        # calculation fn checks it where it looks to me like it should be
        # checking {Premium Hedge Level}
        #
        self.entity['Hedge Level'] = 100
        self.entity['Premium Hedge Level'] = 100
        self.expected['Premium Hedge Level'] = '100.00000' + self.extraZero
        self.expected['Premium'] = '27.33300'
        checkvals(self.expected, self.entity)

        # Setting {Hedge Level} back to null should nullify
        # {Premium}
        #
        self.entity['Hedge Level'] = None
        self.entity['Premium Hedge Level'] = None
        self.expected['Premium Hedge Level'] = ''
        self.expected['Premium %'] = ''
        self.expected['Premium'] = ''
        checkvals(self.expected, self.entity)

    def test_vary_Premium_Percent(self):
        # Test {Premium} as {Premium %} varies

        # Just setting {Premium %} leaves {Premium} null because
        # {Premium Hedge Level} is still null.
        #
        self.entity['Premium %'] = 67.453
        self.expected['Premium %'] = '67.45300'
        checkvals(self.expected, self.entity)

        # Setting {Premium Hedge Level} should invoke the formula:
        # {Premium} = {Premium Hedge Level} * {Premium %} / 100
        # ({Hedge Level} needs to be non-null as well because all
        # throughout the code it tests {Hedge Level} = None instead
        # of what it assumedly means, viz. {Premium Hedge Level} = None)
        #
        self.entity['Hedge Level'] = 999.99
        self.entity['Premium Hedge Level'] = 999.99
        self.expected['Premium Hedge Level'] = '999.99000' + self.extraZero
        self.expected['Premium'] = '674.52325'
        checkvals(self.expected, self.entity)

        # Setting {Premium %} back to null resets {Premium}
        # to null too.
        #
        self.entity['Premium %'] = None
        self.expected['Premium %'] = ''
        self.expected['Premium'] = ''
        checkvals(self.expected, self.entity)

class EqInOpJpy_Premium(EqShOpJpy_Premium):

    def createEntity(self):

        self.entity = g_entityFactory.createAJpyIndexOption()
        self.extraZero = '0'

class EqInOpJpy_PremiumPercent(PyscalTestCase):
    # Test {Premium %} calculation function for Japanese index options

    def setUp(self):

        # Initial state
        self.expected = {
            'Contract State': 'New',
            'Pre 501 Trade': False,
            'Hedge Level': '',
            'Premium': '',
            'Premium %': '',
            'Premium Hedge Level': '',
        }
        self.createEntity()

    def createEntity(self):

        self.entity = g_entityFactory.createAJpyIndexOption()

    def checkFixedPremiumPercent(self):
        # Test that no matter what gets changes, the {Premium Percent} value is fixed

        # Set {Premium %} to something
        #
        self.entity['Premium %'] = 11.11
        self.expected['Premium %'] = '11.11000'

        # Change other attributes that might cause {Premium %} to
        # recalculate
        #
        self.entity['Hedge Level'] = 123.456
        self.expected['Hedge Level'] = '123.456000'
        self.expected['Premium Hedge Level'] = '123.456000'
        self.entity['Premium'] = 43.543
        self.expected['Premium'] = '43.54300'

        checkvals(self.expected, self.entity)

    def test_Pre501(self):
        # Test that for a trade with {Pre 501 Trade} = True {Premium %} is fixed

        self.entity['Pre 501 Trade'] = True
        self.expected['Pre 501 Trade'] = True

        self.checkFixedPremiumPercent()

    def test_Eqy_RecalcPremium(self):
        # Test that for a trade with Eqy_RecalcPremium = false {Premium %} is fixed

        # Eqy_RecalcPremium is false if {Contract State} is 'Exit'
        #
        self.entity['Contract State'] = "Exit"
        self.expected['Contract State'] = 'Exit'

        self.checkFixedPremiumPercent()

    def test_CalcValue(self):
        # Standard calculation - no {Basis} or {Implied Level}

        self.entity['Hedge Level'] = 12.00
        self.entity['Premium'] = 15.00
        self.entity['FX Rate'] = 1.23 # FX Rate shouldn't affect anything
        self.expected['Hedge Level'] = '12.000000'
        self.expected['Implied Level'] = ''
        self.expected['Premium Hedge Level'] = '12.000000'
        self.expected['Premium'] = '15.00000'

        self.expected['Premium %'] = '125.00000'

        checkvals(self.expected, self.entity)

    def test_CalcValue_ImpliedLevel(self):
        # Setting {Basis} sets {Implied Level} to {Hedge Level} + {Basis}
        # and sets {Premium Hedge Level} to {Implied Level}

        self.entity['Hedge Level'] = 12.00
        self.entity['Premium'] = 15.00
        self.entity['FX Rate'] = 1.23 # FX Rate shouldn't affect anything
        self.entity['Basis'] = 0.2
        self.expected['Hedge Level'] = '12.000000'
        self.expected['Premium Hedge Level'] = '12.200000' # {Hedge Level} + {Basis}
        self.expected['Premium'] = '15.00000'

        self.expected['Premium %'] = '122.95082'

        checkvals(self.expected, self.entity)

    def setPremiumPercentToSomething(self):
        #Set {Premium %} to some non-null value in preparation for other tests

        self.entity['Hedge Level'] = 12.00
        self.entity['Premium'] = 15.00
        self.expected['Hedge Level'] = '12.000000'
        self.expected['Premium Hedge Level'] = '12.000000'
        self.expected['Premium'] = '15.00000'

        self.expected['Premium %'] = '125.00000'

        checkvals(self.expected, self.entity)

    def test_null_HedgeLevel(self):
        #Test that setting {Hedge Level} to null makes {Premium %} null

        self.setPremiumPercentToSomething()

        self.entity['Hedge Level'] = None
        self.expected['Premium %'] = ''
        self.expected['Premium Hedge Level'] = ''

    def test_null_Premium(self):

        self.setPremiumPercentToSomething()

        self.entity['Premium'] = None

        self.expected['Premium'] = ''
        self.expected['Premium %'] = ''

        checkvals(self.expected, self.entity)

    def test_ChangeDirect(self):
        #If {Premium %} is changed directly it should keep its value

        self.setPremiumPercentToSomething()

        self.entity['Premium %'] = 976.45325
        self.expected['Premium %'] = '976.45325'
        self.expected['Premium'] = '117.17439'

        checkvals(self.expected, self.entity)

if __name__ == "__main__":
    PyscalTestProgram()
