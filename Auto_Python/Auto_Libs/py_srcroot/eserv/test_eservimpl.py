import os
import unittest
import _pyscal
import pyscal
import pyscal.factoryplus
from test_common import TestProgramEx

fw = pyscal.factoryplus.FactoriesWrapper()
factories = fw.factories

# Allow creation of overflow attributes, since our example contains names not used elsewhere
_pyscal._sw_comn_Config_setConfig('/PDF/AllowOverflowAttributes', 'y', False)

exampleTemplate = open(os.path.join(os.getenv('SW_UNIT_TEST_SRCROOT'), 'py_srcroot', 'eserv', 'Example;1.entity_type')).read()
factories.typeFactory.CreateEntityTypeFromString(exampleTemplate, True)

import eservimpl

eservimpl._trace = lambda s: None

def getid(diffs, property, value):
    for id, props in diffs:
        if props[property] == value:
            return id
    return None

def getid2(diffs, property, value):
    for id, props in diffs.iteritems():
        if props[property] == value:
            return id
    return None

def getprops(diffs, property):
    return [item[1][property] for item in diffs]

def getprops2(diffs, property):
    return [val[property] for key, val in diffs.iteritems()]

class TestNewMethod(unittest.TestCase):

    def setUp(self):
        self.entityId = eservimpl.createEntity('Example', factories)

    def testInitialViewDiff(self):
        snapshot, viewdiffs = eservimpl.getViewDiffs(self.entityId, 'LFDT', '0', 0)
        self.assertNotEqual("0", snapshot)
        self.assert_(viewdiffs)
        labels = getprops2(viewdiffs, 'label')
        self.assertEqual(set(labels), set(['Page A', 'Page B', 'Multi Combo Example', 'Tab Order Example']))

    def testPageSequenceNo(self):
        snapshot, viewdiffs = eservimpl.getViewDiffs(self.entityId, 'LFDT', "0", 0)
        pageAid = getid2(viewdiffs, 'label', 'Page A')
        self.assertEqual(dict(viewdiffs)[pageAid]['seqno'], 12)

    def testFirstPageADiffs(self):
        snapshot, viewdiffs = eservimpl.getViewDiffs(self.entityId, 'LFDT', "0", 0)
        pageid = getid2(viewdiffs, 'label', 'Page A')
        prompts = getprops2(viewdiffs[pageid]['controls'], 'prompt')
        self.assertEqual(set(prompts), set(['Show Page B', 'String A', 'String A Echo', 'Option A', 'Date A', 'Option C']))

    def testNullPageDiff(self):
        snapshot, viewdiffs = eservimpl.getViewDiffs(self.entityId, 'LFDT', "0", 0)
        snapshot2, viewdiffs2 = eservimpl.getViewDiffs(self.entityId, 'LFDT', snapshot, 0)
        self.assertEqual(snapshot, snapshot2)
        self.assertFalse(viewdiffs2)

    def testSimpleUpdate(self):
        """User updates control, nothing else changes"""
        snapshot, viewdiffs = eservimpl.getViewDiffs(self.entityId, 'LFDT', "0", 0)
        pageid = getid2(viewdiffs, 'label', 'Page A')
        controlid = getid2(viewdiffs[pageid]['controls'], 'prompt', 'Option C')
        newSnapshot, interSnapshot = eservimpl.postViewChange(self.entityId, 'LFDT', pageid, controlid, "true", snapshot)

        # newSnapshot refers to the client's modified view assuming it applied the
        # change that it posted to the server. It should therefore differ from the
        # last snapshotId
        self.assertNotEqual(newSnapshot, snapshot)
        # ... and if we ask for the diffs between that modified view and the current
        # view it should be empty (because changing {Option C} doesn't affect anything
        # else. If it did then the diff would be non-empty)
        currentSnapshot, viewdiffs = eservimpl.getViewDiffs(self.entityId, 'LFDT', newSnapshot, 0)
        self.assertEqual(len(viewdiffs), 0)

        # A diff between the old snapshot (without the change applied) and the current
        # should however give us one item, the change of value of {Option C}
        anotherSnapshot, viewdiffs = eservimpl.getViewDiffs(self.entityId, 'LFDT', snapshot, 0)
        self.assertEqual(len(viewdiffs), 1)
        self.assertEqual(len(viewdiffs[pageid]), 1)
        self.assertEqual(len(viewdiffs[pageid]['controls']), 1)
        self.assertEqual(len(viewdiffs[pageid]['controls'][controlid]), 1)
        self.assertEqual(viewdiffs[pageid]['controls'][controlid]['val'], 'true')

    def testEchoUpdate(self):
        snapshot, viewdiffs = eservimpl.getViewDiffs(self.entityId, 'LFDT', "0", 0)
        pageid = getid2(viewdiffs, 'label', 'Page A')
        stringAid = getid2(viewdiffs[pageid]['controls'], 'prompt', 'String A')
        stringAEchoId = getid2(viewdiffs[pageid]['controls'], 'prompt', 'String A Echo')
        tempSnapshot, interSnapshot = eservimpl.postViewChange(self.entityId, 'LFDT', pageid, stringAid, 'foobar', snapshot)

        currentSnapshot, viewdiffs = eservimpl.getViewDiffs(self.entityId, 'LFDT', tempSnapshot, 0)
        self.assertNotEqual(currentSnapshot, tempSnapshot)
        self.assertEqual(len(viewdiffs), 1)
        self.assertEqual(len(viewdiffs[pageid]['controls']), 1)
        self.assertEqual(len(viewdiffs[pageid]['controls'][stringAEchoId]), 1)
        self.assertEqual(viewdiffs[pageid]['controls'][stringAEchoId]['val'], 'foobar')

    def testUpdateOptionA(self):
        snapshot, viewdiffs = eservimpl.getViewDiffs(self.entityId, 'LFDT', "0", 0)
        pageid = getid2(viewdiffs, 'label', 'Page A')
        controlid = getid2(viewdiffs[pageid]['controls'], 'prompt', 'Option A')
        dateAid = getid2(viewdiffs[pageid]['controls'], 'prompt', 'Date A')
        tempSnapshot, interSnapshot = eservimpl.postViewChange(self.entityId, 'LFDT', pageid, controlid, "true", snapshot)

        # The diff between tempSnapshot and current should be that
        # {Date A} becomes relevant
        currentSnapshot, viewdiffs = eservimpl.getViewDiffs(self.entityId, 'LFDT', tempSnapshot, 0)
        self.assertNotEqual(currentSnapshot, snapshot)
        self.assertEqual(len(viewdiffs), 1)
        self.assertEqual(len(viewdiffs[pageid]), 1)
        self.assertEqual(len(viewdiffs[pageid]['controls']), 1)
        self.assertEqual(len(viewdiffs[pageid]['controls'][dateAid]), 2)
        self.assertEqual(viewdiffs[pageid]['controls'][dateAid]['shown'], True)
        self.assertEqual(viewdiffs[pageid]['controls'][dateAid]['readonly'], False)

        # The diff between the old snapshot and the current should be that {Option A}
        # is true and {Date A} is relevant
        currentSnapshot2, viewdiffs = eservimpl.getViewDiffs(self.entityId, 'LFDT', snapshot, 0)
        self.assertNotEqual(snapshot, currentSnapshot)
        self.assertEqual(currentSnapshot2, currentSnapshot)
        self.assertEqual(len(viewdiffs), 1)
        self.assertEqual(len(viewdiffs[pageid]), 1)
        self.assertEqual(len(viewdiffs[pageid]['controls']), 2)
        self.assertEqual(len(viewdiffs[pageid]['controls'][controlid]), 1)
        self.assertEqual(viewdiffs[pageid]['controls'][controlid]['val'], 'true')
        self.assertEqual(len(viewdiffs[pageid]['controls'][dateAid]), 2)
        self.assertEqual(viewdiffs[pageid]['controls'][dateAid]['shown'], True)
        self.assertEqual(viewdiffs[pageid]['controls'][dateAid]['readonly'], False)

    def testValidityCheck(self):
        snapshot, viewdiffs = eservimpl.getViewDiffs(self.entityId, 'LFDT', "0", 0)
        pageid = getid2(viewdiffs, 'label', 'Page A')
        stringAid = getid2(viewdiffs[pageid]['controls'], 'prompt', 'String A')
        stringAprops = viewdiffs[pageid]['controls'][stringAid]
        self.assertEqual(stringAprops['validity'], 'ES_NoError')
        self.assertEqual(stringAprops['messages'], [])

        # Render {String A} invalid
        tempSnapshot, interSnapshot = eservimpl.postViewChange(self.entityId, 'LFDT', pageid, stringAid, 'bar', snapshot)
        currentSnapshot, viewdiffs = eservimpl.getViewDiffs(self.entityId, 'LFDT', tempSnapshot, 0)
        stringAprops = viewdiffs[pageid]['controls'][stringAid]
        self.assertEqual(len(stringAprops), 2)
        self.assertEqual(stringAprops['validity'], 'ES_Error')
        self.assertEqual(len(stringAprops['messages']), 1)
        self.assertEqual(pyscal.util.normaliseErrorMessage(stringAprops['messages'][0]), "String A must start with 'f', not 'b'")

    def testHidePageB(self):
        viewSnapshot, viewdiffs = eservimpl.getViewDiffs(self.entityId, 'LFDT', "0", 0)
        labels = getprops2(viewdiffs, 'label')
        self.assertEqual(set(labels), set(['Page A', 'Page B', 'Multi Combo Example', 'Tab Order Example']))
        pageAid = getid2(viewdiffs, 'label', 'Page A')
        pageBid = getid2(viewdiffs, 'label', 'Page B')
        self.assertEqual(viewdiffs[pageBid]['shown'], True)
        showPageBId = getid2(viewdiffs[pageAid]['controls'], 'prompt', 'Show Page B')
        viewSnapshot, interSnaphot = eservimpl.postViewChange(self.entityId, 'LFDT', pageAid, showPageBId, "false", viewSnapshot)
        viewSnapshot2, viewdiffs2 = eservimpl.getViewDiffs(self.entityId, 'LFDT', viewSnapshot, 0)
        self.assertNotEqual(viewSnapshot2, viewSnapshot)
        self.assertEqual(len(viewdiffs2), 1)
        self.assertEqual(len(viewdiffs2[pageBid]), 1)
        self.assertEqual(viewdiffs2[pageBid]['shown'], False)

    def testTabOrder(self):
        pageSnapshot, viewdiffs = eservimpl.getViewDiffs(self.entityId, 'LFDT', "0", 0)
        pageid = getid2(viewdiffs, 'label', 'Tab Order Example')
        for control, order in ('This one first', 1), ('This one second', 2), ('This one third', 3):
            controlid = getid2(viewdiffs[pageid]['controls'], 'prompt', control)
            self.assertEqual(viewdiffs[pageid]['controls'][controlid]['taborder'], order)

def main():
    try:
        TestProgramEx()
    finally:
        eservimpl.print_timing_summary()

if __name__ == "__main__":
    profiling = False
    if profiling:
        import cProfile
        cProfile.run('main()', 'main.prof')
    else:
        TestProgramEx()

