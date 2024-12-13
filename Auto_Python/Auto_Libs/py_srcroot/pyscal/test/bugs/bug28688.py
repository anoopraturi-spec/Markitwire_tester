#! /usr/bin/env python

"""Test that delta cross does not overflow.
"""

import pyscal
from pyscal.test import Checker

import datetime
import os
import sys
import math
import pyscal.factoryplus
from pyscal.test import PyscalTestProgram, PyscalTestCase

fw = pyscal.factoryplus.FactoriesWrapper()

class TestBug28688(PyscalTestCase, Checker):

    def testBug28688(self):

        quantities = [
            9999999998.5,
            9999999998.49,
            9999999998.0,
            2147483648.0,
            2147483647.0,
            2147483647.5 ]

        entity = pyscal.Entity('Equity Share Option;1', fw.factories)
        self.entity = entity

        entity['Equity Name'] = 'BOMBAY DYEING A ORD'
        entity['Equity RIC'] = 'BDYN.BO'
        entity['Equity Exchange'] = 'BSE'
        entity['Docs Type'] = 'AEJ Master'
        entity['Currency'] = 'USD'

        entity.nextButton()

        for quantity in quantities:

            entity['Option Quantity'] = quantity
            self.check('Option Quantity', quantity)

            entity['DC Required'] = True
            entity['DC Delta'] = 100.0

            self.check('DC Quantity', math.floor(quantity + 0.5))
            entity['DC Required'] = False

if __name__ == "__main__":
    PyscalTestProgram()
