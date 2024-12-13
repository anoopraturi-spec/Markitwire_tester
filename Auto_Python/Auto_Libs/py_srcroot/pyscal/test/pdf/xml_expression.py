import pyscal
import _pyscal
import pyscal.factoryplus
from pyscal.test import PyscalTestProgram, PyscalTestCase

fw = pyscal.factoryplus.FactoriesWrapper()

class TestCase(PyscalTestCase):

    def testXml(self):

        fw.factories.typeFactory.CreateEntityTypeFromString("""\
name: TestEntity;1
type: Product Type

string: Foo
{
    default: ""
}

function: Populate(): string
{
    SetAttribute("Foo");
    ''
}
                """, True)

        xml = "<Trade><Foo>FooValue</Foo></Trade>"
        entity = pyscal.Entity("TestEntity", factories=fw.factories)
        entity.setXMLExpressionEnvironment(xml)
        entity.Populate()
        self.assertEqual(entity['Foo'], 'FooValue')

if __name__ == "__main__":
    PyscalTestProgram()
