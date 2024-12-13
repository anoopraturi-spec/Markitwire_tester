#! /usr/bin/env python
"""Test for MWDEV-36103 """

import _pyscal
import pyscal
import pyscal.factoryplus
from pyscal.test import PyscalTestProgram, PyscalTestCase

fw = pyscal.factoryplus.FactoriesWrapper()

class TestMWDEV_36103(PyscalTestCase):

    def testMWDEV_36103(self):

        def GetLocals(name, count):
            return '\n'.join(['string name%d := "foo";' % i for i in xrange(count)])

        def GetNestedCalls():
            def GetCall(num):
                return """
function: Call%d(string dummy): string
{
    string force_stack_use := "foo";
    Call%d(dummy)
}""" % (num + 1, num + 2)
            return '\n'.join([GetCall(i) for i in xrange(36)])

        typeStr = """\
name: TestEntity;1
type: Product Type

string: Active Side
{
    prompt: foo
}

function: Call37(string dummy): string
{
    %s
    numeric(0) n := 1;
    for numeric(0) i := 0; i < n; i := i + 1 do
    begin
        %s
    end;
    dummy
}

%s
""" % (GetLocals('a', 16), GetLocals('b', 33), GetNestedCalls())

        fw.factories.typeFactory.CreateEntityTypeFromString(typeStr, True)
        entity = pyscal.Entity('TestEntity;1', fw.factories)

        # With the assertion enabled (the default for pyscal), an exception is thrown when the bug is detected
        try:
            entity.Call1('foo')
            self.assertTrue(False)
        except Exception, ex:
            pass

        # With the assertion disable, no exception is thrown
        pyscal.setCfg('/PDF/AssertForLoops=n')
        entity.Call1('foo')

if __name__ == "__main__":
    PyscalTestProgram()

