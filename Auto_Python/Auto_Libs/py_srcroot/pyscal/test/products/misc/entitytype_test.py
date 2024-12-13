#! /usr/bin/env python

""" A unit test for the EntityType() function, to enable refactoring it"""

import pyscal
import pyscal.factoryplus

import sys
from pyscal.test import PyscalTestProgram, PyscalTestCase

fw = pyscal.factoryplus.FactoriesWrapper()

class EntityTypeTestBase(PyscalTestCase):

    def test_EntityTypeFunction(self):

        # Test cases and expected results.
        types = [
            # Note that 'Global Data' has no EntityType() function,
            # not being derived from 'Base' and all.
            # Same goes for 'Prime Broker Eligibility'
            'Basis Novation',
            'Block Cancel',
            'CCBS Novation',
            'CCIRS Novation',
            'CDS Checkout',
            'CDS Index Checkout',
            'CDS Index Novation',
            'CDS Index',
            'CDS Master',
            'CDS Matrix Novation',
            'CDS Matrix',
            'CDS Novation',
            'CDS',
            'CapFloor',
            'Cross Currency Basis Swap',
            'Cross Currency IRS',
            'EqInDiv Novation',
            'EqInOp Novation',
            'EqInSwap Novation',
            'EqInVar Novation',
            'EqShDiv Novation',
            'EqShOp Novation',
            'EqShSwap Novation',
            'EqShVar Novation',
            'Equity Index Dividend Swap',
            'Equity Index Option',
            'Equity Index Swap',
            'Equity Index Variance Swap',
            'Equity Share Dividend Swap',
            'Equity Share Option',
            'Equity Share Swap',
            'Equity Share Variance Swap',
            'FRA Novation',
            'FRA',
            'FX SpotForward',
            'IRS Novation',
            'Novation Fee',
            'OIS Novation',
            'OIS',
            'Single Currency Basis Swap',
            'Single Currency Interest Rate Swap',
            'Swaption Novation',
            'Swaption',
            'ZC Inflation Swap',
            'ZCIS Novation',
        ]

        ents = []
        for name in types:
            try:
                entity = pyscal.Entity(name, fw.factories)
                ents.append(entity)
            except:
                print 'Error creating entity of type "%s"' % name
                raise
            self.assertEqual(entity.EntityType(), name)

if __name__ == "__main__":
    PyscalTestProgram()

