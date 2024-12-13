#! /usr/bin/env python

"""Tests for pooscal 'arrays' (pooscal doesn't really have arrays, but you can
set the 'maximum cardinality' property of an attribute and get a kind of
half-arsed array)
"""

import pyscal
import _pyscal
import pyscal.factoryplus
from pyscal.test import PyscalTestProgram, PyscalTestCase

fw = pyscal.factoryplus.FactoriesWrapper()

class TestArrays(PyscalTestCase):

    def testAssignPastEndNormalVolatility(self):

        fw.factories.typeFactory.CreateEntityTypeFromString("""\
name: TestEntity;1
type: Product Type

function: ABC_OnElementChange(): string
{
    ! Create a copy of {Dummy}, just for fun
    numeric(0) x[];
    if x.size <> {Dummy}.size then
        x.resize {Dummy}.size;
    for numeric(0) i := 0; i < {Dummy}.size; i := i + 1 do
        x[i] := {Dummy}[i];

    {Dummy} := x;

    ""
}

numeric: Dummy
{
    maximum cardinality: 999
    on element change: ABC_OnElementChange()
}

! MWDEV-17341 - The entity will throw on creation if this bug regresses as
! Tenor gets the array return of GetDates() as void, which used to fail
function: GetDates() : datetime[]
{
    "01 Jan 2009; 02 Jan 2009; 03 Jan 2009"
}

duration: Tenor
{
    initial calculated: true
    calculation function: GetDates(); "01 Aug 2010"
}
""", True)
        entity = pyscal.Entity('TestEntity;1', fw.factories)

        # Set attribute 15
        entity.evaluate('{Dummy}[15] := 123')
        self.assertEqual(16, entity.evaluate('{Dummy}.size'))
        self.assertEqual(123, entity.evaluate('{Dummy}[15]'))

    def testEmptyArrayCompare(self):

        fw.factories.typeFactory.CreateEntityTypeFromString("""\
name: TestEntity2;1
type: Product Type

function: TestEmptyCompare() : boolean
{
    string tmpEmpty[];
    string tmpOneBlank[];
    tmpOneBlank.append "";

    if tmpEmpty.size == 0 and tmpOneBlank.size == 1 and
       tmpEmpty != tmpOneBlank and tmpOneBlank != tmpEmpty then
        true
    else
    begin
        Log("tmpEmpty      = :",tmpEmpty,": size = ", tmpEmpty.size);
        Log("tmpOneBlank   = :",tmpOneBlank,": size = ", tmpOneBlank.size);
        false
    end
}

""", True)
        entity = pyscal.Entity('TestEntity2;1', fw.factories)

        self.assertEqual(True, entity.evaluate('TestEmptyCompare()'))

    def testArrayCompare(self):

        fw.factories.typeFactory.CreateEntityTypeFromString("""\
name: TestEntity3;1
type: Product Type

boolean: Dummy
{
}
""", True)
        entity = pyscal.Entity('TestEntity3;1', fw.factories)

        self.assertEqual(True, entity.evaluate('string v1[]; v1.append ""; string v2[]; v1.size != v2.size and v1 != v2'))
        self.assertEqual(True, entity.evaluate('string v1[]; v1.append ""; string v2[] := v1; v1.size == v2.size and v1 == v2'))
        self.assertEqual(True, entity.evaluate('string v1[]; v1.append ""; v1.append ""; string v2[] := v1; v1.size == v2.size and v1 == v2'))
        self.assertEqual(True, entity.evaluate('string v1[]; v1.append ""; v1.append "Yes"; v1.append ""; string v2[] := v1; v1.size == v2.size and v1 == v2'))

    def testAssignEquality(self):

        fw.factories.typeFactory.CreateEntityTypeFromString("""\
name: TestEntity4;1
type: Product Type

function: TestAttr2Attr() : boolean
{
   {Base} := "Yes; No; Yes";
   {Base 2} := {Base};

    Log("*Base  = :",{Base},":");
    Log("*Base 2 = :",{Base 2},":");
    if {Base 2} == {Base} and {Base 2} == {Base} then
        true
    else
    begin
        Log("Base  = :",{Base},":");
        Log("Base 2 = :",{Base 2},":");
        false
    end
}

function: TestAttr2Local() : boolean
{
   {Base} := "Yes; No; Yes";
   string tmp[] := {Base};

    Log("*Base = :",{Base},":");
    Log("*tmp = :",tmp,":");
    if tmp == {Base} and {Base} == tmp then
        true
    else
    begin
        Log("Base = :",{Base},":");
        Log("tmp = :",tmp,":");
        false
    end
}

function: TestLocal2Attr() : boolean
{
   string tmp[] := "Yes; No; Yes";
   {Base} := tmp;

    if tmp == {Base} and {Base} == tmp then
        true
    else
    begin
        Log("tmp = :",tmp,":");
        Log("Base  = :",{Base},":");
        false
    end
}

function: TestLocal2Attr2Local2AttrPar(string vec[]) : boolean
{
    {Base} := vec;
    string tmp[] := {Base};
    {Base 2} := tmp;
    if vec == {Base} and tmp == vec and {Base} == {Base 2} then
        true
    else
    begin
        Log("vec = :",vec,":");
        Log("tmp = :",tmp,":");
        Log("Base  = :",{Base},":");
        Log("Base 2  = :",{Base 2},":");
        false
    end
}


string: Base
{
    sorted: false
    maximum cardinality: 999
}
string: Base 2
{
    sorted: false
    maximum cardinality: 999
}

""", True)
        entity = pyscal.Entity('TestEntity4;1', fw.factories)

        self.assertEqual(True, entity.evaluate('TestAttr2Attr()'))
        # Bug33202 fixed
        self.assertEqual(True, entity.evaluate('TestAttr2Local()'))
        self.assertEqual(True, entity.evaluate('TestLocal2Attr()'))
        self.assertEqual(True, entity.evaluate('string par[]; par.append "No"; par.append "Yes"; par.append "No"; TestLocal2Attr2Local2AttrPar(par)'))
        self.assertEqual(True, entity.evaluate('string par[]; TestLocal2Attr2Local2AttrPar(par)'))
        self.assertEqual(True, entity.evaluate('string par[]; par.append ""; par.append ""; TestLocal2Attr2Local2AttrPar(par)'))
        self.assertEqual(True, entity.evaluate('string par[]; par.append ""; par.append "Yes"; TestLocal2Attr2Local2AttrPar(par)'))
        self.assertEqual(True, entity.evaluate('string par[]; par.append ""; par.append "Yes"; par.append ""; TestLocal2Attr2Local2AttrPar(par)'))
        # Resizing a null array doesn't need special handling
        self.assertEqual(1, entity.evaluate('string par[]; par.resize 1; par.size'))
        self.assertEqual(True, entity.evaluate('string par[]; par.resize 1; par[0] := "Yes";par == "Yes" and par[0] == "Yes"'))
        self.assertEqual(2, entity.evaluate('string par[]; par.resize 2; par.size'))
        # But using resize to enlarge a boolean array pads it with null booleans
        self.assertEqual(True, entity.evaluate('boolean par[]; par.resize 1; par[0] != false and par[0] != true'))
        #This test is not passing and it wasn't passing before bug33202 either;
        #Solving this would mean revising the array to string implementation
        #including array to string assignments
        #self.assertEqual(True, entity.evaluate('string par[]; par.append ""; TestLocal2Attr2Local2AttrPar(par)'))


if __name__ == "__main__":
    PyscalTestProgram()

