#! /usr/bin/env python

""" A unit test for the Tracker Query template"""

import pyscal
import pyscal.factoryplus
import _pyscal
from pyscal.test import PyscalTestProgram, PyscalTestCase

fw = pyscal.factoryplus.FactoriesWrapper()

class EntityTypeTestBase(PyscalTestCase):

    def test_Bug4301(self):
        entity = pyscal.Entity('Tracker Query;1', fw.factories)
        for case in [ '100', '100; 100', '100; 100; 1000', '2857540; 2857574; 2857620' ]:
            entity['ENT_APPLICATION_ID_LIST_IN'] = case
            result, messages = entity.validate()
            self.assertEqual(_pyscal.ES_NoError, result)
            self.assertEqual([], messages)

if __name__ == "__main__":
    PyscalTestProgram()

