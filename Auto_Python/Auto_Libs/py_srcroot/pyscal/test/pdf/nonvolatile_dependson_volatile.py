#! /usr/bin/env python

"""Tests if non-volatile fields depending on volatile fields are modified during RecalucateVolatile even if EditableAttributes==EA_None
"""

import _pyscal
import pyscal
import pyscal.factoryplus
from pyscal.test import PyscalTestProgram, PyscalTestCase

fw = pyscal.factoryplus.FactoriesWrapper()

entityTypeName = 'MockEntity;1'
entityTypeDef="""\
name: MockEntity;1
type: Product Type



numeric: PClrCounter
{
    default: 1
    volatile: total
    calculation function: {PClrCounter} + 1
}

numeric: Dummy
{
    dependent on: PClrCounter
    default: 0
    initial calculated: true
    calculation function: if EditableAttributes() == "All" then {PClrCounter} else {Dummy}
}

"""

class TestMWDEV31319(PyscalTestCase):

    def testMWDEV31319(self):
            fw.factories.typeFactory.CreateEntityTypeFromString(entityTypeDef, True)
            entity = pyscal.Entity(entityTypeName, fw.factories)
            entity.setEditableAttributes(_pyscal.EA_None)
            entity.recalculateVolatile()

if __name__ == "__main__":
    PyscalTestProgram()

