#! /usr/bin/env python

"""Tests for Notional % input """

from strategytestbase import EntityFactory
import pyscal
import sys
from pyscal.test import PyscalTestProgram, PyscalTestCase

g_entityFactory = EntityFactory()

class TestNotionalPercent(PyscalTestCase):
    def checkRelevant(self, name, cond = True):
        self.assertEqual(self.entity.isRelevant(name), cond, '"%s" is not relevant' % name)

    def checkNotRelevant(self, name):
        self.checkRelevant(name, False)

    def checkEnabled(self, name, cond = True):
        self.assertEqual(self.entity.isEnabled(name), cond, '"%s" is not enabled' % name)

    def checkNotEnabled(self, name):
        self.checkEnabled(name, False)

    def CheckNotionalPercentFields(self, isIndex):
        ctrls = ['Hedge Level', 'Strike %', 'Premium %']
        if isIndex:
            ctrls.extend(['Basis', 'Implied Level'])

        # Initially, the % input fields are not relevant
        for ctrl in ctrls:
            self.checkNotRelevant(ctrl)

        # Enabling Allow Strike % makes them relevant
        self.entity['Allow Strike %'] = True
        for ctrl in ctrls:
            self.checkRelevant(ctrl)

        # Hedge level and Premium Per Option % start out editable
        for ctrl in ['Hedge Level', 'Premium %']:
            self.checkEnabled(ctrl)
        # Strike % isn't editable until Hedge Level is set
        self.checkNotEnabled('Strike %')
        # Neither is USD Notional (Notional Amount)
        self.checkNotEnabled('USD Notional')
        # Setting Hedge Level enables them
        self.entity['Hedge Level'] = 10
        self.checkEnabled('Strike %')
        if isIndex:
            self.checkEnabled('USD Notional')

        # Strike and Strike % are mutually exclusive
        self.entity['Strike'] = 1255
        self.checkNotEnabled('Strike %')
        self.entity['Strike'] = None
        self.checkEnabled('Strike %')
        self.entity['Strike %'] = 25
        self.checkNotEnabled('Strike')
        self.assertEqual(self.entity['Strike'], 2.50)

        # Premium/Premium % are mutually exclusive
        self.entity['Premium'] = 300
        self.checkNotEnabled('Premium %')
        self.entity['Premium'] = None
        self.checkEnabled('Premium %')
        self.entity['Premium %'] = 100
        self.checkNotEnabled('Premium')

        if isIndex:
            # Notional Amount makes options & Premium calculated
            self.entity['USD Notional'] = 100000
            self.checkNotEnabled('Option Quantity')
            self.assertEqual(self.entity['Option Quantity'], 10000)
            self.checkNotEnabled('Premium Payment Amount')
            self.assertEqual(self.entity['Premium Payment Amount'], 100000)

            # Implied level trumps hedge and syncs with Basis
            self.entity['Implied Level'] = 10
            self.assertEqual(self.entity['Basis'], 0)
            self.entity['Basis'] = 10
            self.assertEqual(self.entity['Implied Level'], 20)
            # Then recalcs the following fields
            self.assertEqual(self.entity['Option Quantity'], 5000)
            self.assertEqual(self.entity['Premium'], 20)
            self.assertEqual(self.entity['Strike'], 5)

    def testNotionalPercentShare(self):
        self.entity = g_entityFactory.createAnAmericanIndexOption()
        self.CheckNotionalPercentFields(False)

    def testNotionalPercentIndex(self):
        self.entity = g_entityFactory.createAnAmericanIndexOption()
        self.CheckNotionalPercentFields(True)


if __name__ == "__main__":
    PyscalTestProgram()
