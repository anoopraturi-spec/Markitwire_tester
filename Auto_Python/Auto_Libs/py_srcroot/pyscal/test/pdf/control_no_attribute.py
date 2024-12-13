#! /usr/bin/env python

"""Test showing how controls with no attribute are shown"""

import pyscal
import _pyscal
import pyscal.factoryplus
from pyscal.test import PyscalTestProgram, PyscalTestCase

fw = pyscal.factoryplus.FactoriesWrapper()

# Allow creation of overflow attributes, since our example contains names not used elsewhere
pyscal.setCfg('PDF/AllowOverflowAttributes=y')

class MyTestClass(PyscalTestCase):

    def testSomething(self):

        fw.factories.typeFactory.CreateEntityTypeFromString(r"""\
name: TestEntity;1
type: Product Type

string: Example Attribute
{
    default: foo
}

view: My View
{
    page: My Page
    {
        ! No attribute, won't be shown
        edit: No Attribute
        {
            x: 1
            y: 1
        }

        edit: Example Attribute
        {
            x: 1
            y: 2
        }

        edit: No Attribute Show Irrelevant
        {
            x: 1
            y: 3
            ! show irrelevant makes the control visible even with no control
            show irrelevant: true
        }
    }
}

""", True)

        entity = pyscal.Entity('TestEntity;1', fw.factories)
        env = _pyscal.ExpressionEnvironment(entity.entity, entity.sideId)

        # Build a dict of control names to whether it's visible
        controls = {}
        for view in entity.entityType.Views:
            for page in view.Pages:
                for control in page.Controls:
                    controls[control.GetName()] = control.IsShownFor(env)

        self.assertEqual(controls['No Attribute'], False)
        self.assertEqual(controls['Example Attribute'], True)
        self.assertEqual(controls['No Attribute Show Irrelevant'], True)

if __name__ == "__main__":
    PyscalTestProgram()

