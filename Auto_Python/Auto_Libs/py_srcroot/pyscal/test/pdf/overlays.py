#! /usr/bin/env python

"""Demonstrates overlays including pooscal's version of virtual functions, and
tests the "Danger Will Robinson" behaviour has been fixed
"""

import _pyscal
import pyscal
import pyscal.factoryplus
from pyscal.test import PyscalTestProgram, PyscalTestCase

fw = pyscal.factoryplus.FactoriesWrapper()

# Allow creation of overflow attributes, since our example contains names not used elsewhere
pyscal.setCfg('PDF/AllowOverflowAttributes=y')

entityTypeStr = """\
name: My Entity Type;1
type: Product Type
final: true
overlay: Overlay A
overlay: Overlay B
overlays complete: true

! Used as the only template parameter to select the overlays
string: Overlay
{
    values: A; B
}

! This function is overridden in the overlays
function: GetMyType(): string
{
    "My Entity Type"
}

! Used as a trigger for calculation function of {My Type}
boolean: Trigger
{
    default: true
}

! Pulls its value from GetMyType()
string: My Type
{
    dependent on: Trigger
    calculation function: GetMyType()
}
"""

overlay_a = """\
entity type difference: Overlay A;1
type: SwapsWire Template
base: My Entity Type
description: Overlay A
applies if: {Overlay} = "A"

function: GetMyType(): string
{
    "Overlay A"
}
"""

overlay_b = """\
entity type difference: Overlay B;1
type: SwapsWire Template
base: My Entity Type
description: Overlay B
applies if: {Overlay} = "B"

function: GetMyType(): string
{
    "Overlay B"
}
"""

fw.factories.typeFactory.CreateEntityTypeFromString(entityTypeStr, True)
fw.factories.typeFactory.CreateEntityTypeDiffFromString(overlay_a, True)
fw.factories.typeFactory.CreateEntityTypeDiffFromString(overlay_b, True)

class TestList(PyscalTestCase):

    def testOverlays(self):

        entity = pyscal.Entity('My Entity Type;1', fw.factories)

        # No overlays
        self.assertEqual(entity.compoundTypeName, 'My Entity Type;1')
        self.assertEqual(entity.GetMyType(), "My Entity Type")

        entity['Overlay'] = 'A'
        entity.nextButton()
        self.assertEqual(entity.compoundTypeName, 'My Entity Type;1+Overlay A;1')
        self.assertEqual(entity.GetMyType(), "Overlay A")

        entity = pyscal.Entity('My Entity Type;1', fw.factories)
        entity['Overlay'] = 'B'
        entity.nextButton()
        self.assertEqual(entity.compoundTypeName, 'My Entity Type;1+Overlay B;1')
        self.assertEqual(entity.GetMyType(), "Overlay B")

    def testDangerWillRobinson(self):

        # Create an A
        a = pyscal.Entity('My Entity Type;1', fw.factories)
        a['Overlay'] = 'A'
        a.nextButton()

        # so far the calculation function has not run
        self.assertEqual(a['My Type'], None)

        # Create a B
        b = pyscal.Entity('My Entity Type;1', fw.factories)
        b['Overlay'] = 'B'
        b.nextButton()

        # Trigger the calculation function
        assert b['Trigger'] == True
        b['Trigger'] = False
        self.assertEqual(b['My Type'], 'Overlay B')

        # Now a
        self.assertEqual(a['My Type'], None)
        self.assertEqual(a['Trigger'], True)
        a['Trigger'] = False
        self.assertEqual(a['My Type'], 'Overlay A')

if __name__ == "__main__":
    PyscalTestProgram()
