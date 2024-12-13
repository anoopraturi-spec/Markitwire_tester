#! /usr/bin/env python

import _pyscal
import pyscal
import pyscal.factoryplus

import datetime
from pyscal.test import PyscalTestProgram, PyscalTestCase

fw = pyscal.factoryplus.FactoriesWrapper()


class testBug30020(PyscalTestCase):

    def testEquityNotionalReset(self):

        for docsType in ['European Master', 'Americas Master', 'AEJ Master', 'Japanese Master']:
            for type in ['Index', 'Share']:
                for docsSubType in 'Private', '2009 ISDA', '2004 ISDA':
                    for valuationDates in ['2001-06-06;2001-12-12', '2001-06-06;2001-12-12;2010-10-09']:

                        productName = 'Equity %s Swap' % type

                        # Create the entity
                        entity = pyscal.Entity(productName, fw.factories)
                        entity['Docs Type'] = docsType
                        entity.nextButton()
                        entity['Docs Sub Type'] = docsSubType
                        entity['Trade Date'] = datetime.date(2001, 1, 1)
                        entity['Valuation Dates'] = valuationDates

                        numValuationDates = valuationDates.count(';') + 1
                        self.assertEqual(len(entity['Equity Start Dates']), numValuationDates - 1)

                        # then {Equity Notional Reset} shall be editable (default true).
                        # Otherwise it's false and non-editable
                        if len(entity['Equity Start Dates']) > 1:
                            self.assertEqual(entity['Equity Notional Reset'], True)
                            self.assertEqual(entity.isRelevant('Equity Notional Reset'), True)
                            self.assertEqual(entity.isEnabled('Equity Notional Reset'), True)
                            self.assertEqual(entity.validateAttribute('Equity Notional Reset'), (_pyscal.ErrorSeverity.ES_NoError, []))

                            # As {Equity Notional Reset} should be editable, edit it. A value of false
                            # should be ok
                            entity['Equity Notional Reset'] = False
                            self.assertEqual(entity['Equity Notional Reset'], False)
                            self.assertEqual(entity.validateAttribute('Equity Notional Reset'), (_pyscal.ErrorSeverity.ES_NoError, []))

                        else:
                            self.assertEqual(entity['Equity Notional Reset'], False)
                            self.assertEqual(entity.isRelevant('Equity Notional Reset'), True)
                            self.assertEqual(entity.isEnabled('Equity Notional Reset'), False)
                        entity.purge()

if __name__ == "__main__":
    PyscalTestProgram()
