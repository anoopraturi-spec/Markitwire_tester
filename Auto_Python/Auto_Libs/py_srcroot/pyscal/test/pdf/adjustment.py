"""Test demonstrating the broken behaviour of the adjustment property """

import pyscal
import _pyscal
import pyscal.factoryplus
import datetime
from pyscal.test import PyscalTestProgram, PyscalTestCase

fw = pyscal.factoryplus.FactoriesWrapper()

class MyTestClass(PyscalTestCase):

    def testSomething(self):

        fw.factories.typeFactory.CreateEntityTypeFromString(r"""\
name: TestEntity;1
type: Product Type

datetime: Add'l Payment 1 Date
{
}

string: Currency
{
    enabled if: false
    default: GBP
    calculation function: "GBP"
    initial calculated: true
}

datetime: Add'l Payment 2 Date
{
    dependent on: Add'l Payment 1 Date
    calculation function: {Add'l Payment 1 Date}
    holiday currency: Currency

    ! The adjustment property is broken because it only gets applied
    ! when the attribute value is changed 'directly', rather then as
    ! a result of the evaluation of a PDF expression. The leads to
    ! interesting bugs
    adjustment: FOLL
}

function: AdjustTheDate(): boolean
{
    datetime adjusted := AdjustCentres("GBLO", "FOLL", {Add'l Payment 2 Date} );
    {Add'l Payment 2 Date} := adjusted
}
""", True)

        entity = pyscal.Entity('TestEntity;1', fw.factories)

        # If the attribute is set directly, as it would be by the tc client if the user
        # selected a date from a calendar control, the adjustment is applied
        # 29 Mar 2013 = Good Friday, bank holiday
        entity["Add'l Payment 2 Date"] = "2013-03-29"
        self.assertEqual(entity["Add'l Payment 2 Date"], datetime.date(2013, 4, 2))

        # If the date is set indirectly via its calculation function, the adjustment
        # is not applied
        entity["Add'l Payment 1 Date"] = "2013-03-29"
        self.assertEqual(entity["Add'l Payment 2 Date"], datetime.date(2013, 3, 29))

        # Manually adjusting the date works
        entity.evaluate('AdjustTheDate()')
        self.assertEqual(entity["Add'l Payment 2 Date"], datetime.date(2013, 4, 2))

        # Manually adjusting a non-holiday date does nothing
        entity.evaluate('AdjustTheDate()')
        self.assertEqual(entity["Add'l Payment 2 Date"], datetime.date(2013, 4, 2))

if __name__ == "__main__":
    PyscalTestProgram()

