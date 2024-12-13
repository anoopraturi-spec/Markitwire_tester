import datetime

import pyscal
import _pyscal
import pyscal.util
import pyscal.factoryplus

from pyapi.swxml import Parse, EvalXPath
from pyscal.test import PyscalTestProgram, PyscalTestCase

fw = pyscal.factoryplus.FactoriesWrapper()

class TestBug38354(PyscalTestCase):

    def checkForMasterAgreement(self, entity, expected):
        self.assertEqual(entity.isRelevant('Master Agreement'), expected)
        self.assertEqual(entity.isRelevant('Master Agreement Date'), expected)

        swml = entity.generateSWML()
        xml = Parse(entity.generateSWML())
        expectedLength = 1 if expected else 0
        self.assertEqual(len(EvalXPath(xml, '//fpml:masterAgreement')), expectedLength)
        self.assertEqual(len(EvalXPath(xml, '//fpml:masterAgreementDate')), expectedLength)
        self.assertEqual(len(EvalXPath(xml, '//fpml:masterAgreementType')), expectedLength)

    def doTestCDSIndex(self, docsType, expected):
        entity = pyscal.Entity('Offline Trade Credit', fw.factories)
        entity['Offline Product Type'] = 'CDS Index'
        entity.nextButton()
        entity['Master Agreement Date'] = '2000-01-01'
        if docsType is None:
            self.checkForMasterAgreement(entity, True)
        else:
            entity['Docs Type Used'] = docsType
            self.checkForMasterAgreement(entity, expected)

    def testCDSIndex(self):
        self.doTestCDSIndex(None, None)
        self.doTestCDSIndex('MCA', False)
        self.doTestCDSIndex('STS', True)

    def doTestCDSSingleName(self, docsType, used, expected):
        entity = pyscal.Entity('Offline Trade Credit', fw.factories)
        entity['Offline Product Type'] = 'CDS Single Name'
        entity.nextButton()
        entity['Master Agreement Date'] = '2000-01-01'

        # Make sure that {Docs Type} is mandatory
        code, msgs = entity.validateAttribute('Docs Type')
        self.assertEqual(code, _pyscal.ErrorSeverity.ES_Error)
        self.assertEqual(len(msgs), 1)
        self.assertEqual(msgs[0], 'Master Document Transaction Type is required.')

        # For CDS Single Name trades {Docs Type Used} is set
        # indirectly by setting {Docs Type} to a value from the
        # {Transaction Types} list which has the value of {Docs Type Used}
        # as the first element of the string array of its data (obviously)
        entity['Docs Type'] = docsType
        self.assertEqual(entity['Docs Type Used'], used)
        self.checkForMasterAgreement(entity, expected)

    def testCDSSingleName(self):
        self.doTestCDSSingleName('ISDA2003CreditAsia', 'MCA', False)
        # Doesn't have "type" of MCA (has "Matrix")
        self.doTestCDSSingleName('EmergingEuropeanCorporateLPN', 'Matrix', True)

class TestDetailTrade(PyscalTestCase):

    def testBug39492(self):
        for productType in 'CDS Single Name', 'CDS Index', 'LCDS', 'ABS':
            entity = pyscal.Entity('Offline Trade Credit', fw.factories)
            entity['Offline Product Type'] = productType
            entity.nextButton()

            def checkval(val):
                entity['Fixed Rate'] = val
                self.assertEqual(entity['Fixed Rate'], val)
                self.assertEqual(entity.validateAttribute('Fixed Rate'), (_pyscal.ErrorSeverity.ES_NoError, []))

            checkval(999.12345678)
            checkval(111.11111111)
            checkval(999.99999900)
            checkval(999.99999901)
            checkval(999.99999999)

            entity['Fixed Rate'] = 1000.0
            code, messages = entity.validateAttribute('Fixed Rate')
            self.assertEqual(code, _pyscal.ErrorSeverity.ES_Error)
            self.assertEqual(len(messages), 1)
            self.assertEqual(messages[0], u'Fixed Rate must not be greater than 999.99999999.')

            # values with more than 8 dp should be truncated.
            entity['Fixed Rate'] = 0.123456789
            self.assertEqual(entity['Fixed Rate'], 0.12345679)


if __name__ == "__main__":
    PyscalTestProgram()
