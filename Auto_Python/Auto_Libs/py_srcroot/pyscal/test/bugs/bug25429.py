#! /usr/bin/env python

"""Tests for brazilians (Single Currency Interest Rate Swaps wher {Currency} = BRL)
"""

import pyscal

import datetime
import os
import sys
import pyscal.factoryplus
from pyscal.test import PyscalTestProgram, PyscalTestCase

fw = pyscal.factoryplus.FactoriesWrapper()

class TestBug25429(PyscalTestCase):

    def testBug25429(self):

        entity = pyscal.Entity('Equity Share Option;1', fw.factories)

        entity['Equity Name'] = 'KOREA SE KOSPI 200 INDEX'
        entity['Equity RIC'] = '.KS200'
        entity['Equity Exchange'] = 'KSC'
        entity['Docs Type'] = 'AEJ Master'
        entity['Currency'] = 'KRW'

        entity.nextButton()

        entity['Option Quantity'] = 150
        entity['Option Type'] = 'C'
        entity['Strike'] = 123.45
        entity['Premium'] = 321.54
        entity['Option Expiration Date'] = datetime.date.today() + datetime.timedelta(1)

        # At this point {Premium Payment Amount} has a calculated value
        #
        self.assertEqual(entity['Premium Payment Amount'], 48231.0)

        # Strategise/Unstrategise the trade, bug 25429 causes
        # {Premium Payment Amount} to be cleared
        #
        entity['Is Strategy Trade'] = True
        entity['Strategy Type'] = 'Synthetic Roll'
        entity['Is Strategy Trade'] = False

        # If bug 25429 hasn't been fixed, entity['Premium Payment Amount']
        # will now be None
        self.assertEqual(entity['Premium Payment Amount'], 48231.0)

if __name__ == "__main__":
    PyscalTestProgram()
