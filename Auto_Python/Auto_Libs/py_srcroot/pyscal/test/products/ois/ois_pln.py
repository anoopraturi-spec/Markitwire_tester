#! /usr/bin/env python

"""Tests the behaviour of OIS LIBOR Basis Swap. It also tests that options available only for OIS Libors
        do not affect normal Basis Swaps.
"""

from _pyscal import *
from pyscal.util import *
from pyscal import *
import pyscal.factoryplus
from pyscal.test import PyscalTestProgram, PyscalTestCase

fw = pyscal.factoryplus.FactoriesWrapper()

class TestMWDEV31588(PyscalTestCase):
    #--------------------------------------------------------
    # ALL tests are called from this routine
    def testBug22511(self):
        entity = Entity('OIS;1+OIS Currency PLN;1', fw.factories)
        entity['Currency'] = 'PLN'
        entity['Tenor'] = '1y'
        entity['Start Date'] = '01 Sep 2012'
        entity['Have Break'] = True
        entity['Independent Amount Required'] = True
        entity['Indep Amount Date Required'] = True
        entity['Have Break'] = True
        #entity.dump()
        for i in xrange(1,7):
            entity['Additional Payment ' + str(i)] = True




        defaults = [\
        ('Floating Rate Index', 'PLN-POLONIA-OIS-COMPOUND'),\
        ('Fixed Day Basis', 'ACT/365.FIXED'),\
        ('Float Day Basis', 'ACT/365.FIXED'),\
        ('Rolls Type', 'Standard'),\
        ('IMM Fixed Day Basis', 'ACT/365.FIXED'),\
        ('IMM Float Day Basis', 'ACT/365.FIXED'),\
        ('Fixing Days Offset', 0.0),\
        ('Break Location', 'GBLO'),\
        ('Payment Lag', 1.0),\
        ("Add'l Payment 1 Currency", 'PLN'),\
        ("Add'l Payment 2 Currency", 'PLN'),\
        ("Add'l Payment 3 Currency", 'PLN'),\
        ("Add'l Payment 4 Currency", 'PLN'),\
        ("Add'l Payment 5 Currency", 'PLN'),\
        ("Add'l Payment 6 Currency", 'PLN'),\
        ]
        for attribute, default_value in defaults:
            self.assertEqual(entity[attribute],default_value )

        boxed_default = [\
        ('Break Holiday Centre', 'PLWA'),\
        ('Roll Holiday Centres', 'PLWA'),\
        ('Payment Holiday Centres', 'PLWA'),\
        ('Fixing Holiday Centres', 'PLWA'),\
        ('Independent Amount Holidays', 'PLWA'),\
        ("Add'l Payment 1 Holidays", 'PLWA'),\
        ("Add'l Payment 2 Holidays", 'PLWA'),\
        ("Add'l Payment 3 Holidays", 'PLWA'),\
        ("Add'l Payment 4 Holidays", 'PLWA'),\
        ("Add'l Payment 5 Holidays", 'PLWA'),\
        ("Add'l Payment 6 Holidays", 'PLWA'),\
        ]
        for attribute, default_value in boxed_default:
            self.assertEqual(list(entity[attribute])[0], default_value )

        #test additional payments
        ap_default = [\

        ]

        #test cancellation
        entity['Contract State'] = 'Cancelled'
        entity['Cancellation Fee'] = True
        self.assertEqual(entity['Cancellation Fee Currency'], 'PLN')
        self.assertEqual(list(entity["Cancellation Fee Holidays"])[0], 'PLWA' )

if __name__ == "__main__":
    PyscalTestProgram()

