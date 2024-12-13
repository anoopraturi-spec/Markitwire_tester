"""
General tests for allocations, originated by MWDEV-35793
"""

import pyscal
import pyscal.factoryplus
import datetime
from pyscal.test import PyscalTestProgram, PyscalTestCase

fw = pyscal.factoryplus.FactoriesWrapper()

class TestAllocations(PyscalTestCase):

    def CheckEqual(self, val1, val2):
        self.assertEqual(val1, val2, "Expected value is " + str(val1) + ", actual:" + str(val2))

    def createEntityAndAllocate(self, aSum, aProduct = 'Single Currency Interest Rate Swap'):
        irs = pyscal.Entity(aProduct, fw.factories)
        irs['Currency'] = 'USD'
        irs.nextButton()
        irs['End Date'] = datetime.date(2017, 10, 31)
        irs['Notional'] = aSum
        irs['Allocated'] = True
        return irs

    def setAdditionalPayment(self, aEntity, aIndex, aVal):
        """ Adds additional payment """
        aEntity["Additional Payment %d" % aIndex] = True
        aEntity["Add'l Payment %d Amount" % aIndex] = aVal

    # aAddlPaymentsAmounts - is a dictionary {<addl payment index>:amount [,...]}
    # example: {1:100000, 3:45677.67}
    def CheckAllocationsAndAddlPayments(self, aEntity, aAddlPaymentsAmounts):
        """ Hepler: tests entity for right allocation splits """
        # Make sure the sum is Ok
        s = 0.0
        allocCount = int(aEntity["Alloc Count"])
        for i in range(allocCount):
            s += aEntity['Alloc Notionals'][i]
        self.CheckEqual(round(aEntity["Notional"], 2), round(s, 2))

        # Make sure they are split as expected
        for addlIndex, addlSum in aAddlPaymentsAmounts.iteritems():
            s = 0.0
            for alloc in range(allocCount):
                amount = aEntity["Alloc Add'l Pay %d Amounts" % addlIndex][alloc]
                percentage = aEntity["Alloc Add'l Pay %d Percs" % addlIndex][alloc]/100
                s += amount
                self.CheckEqual(round(amount, 2), round(addlSum*percentage, 2))

            self.CheckEqual(addlSum, s)

    def testEqualSplits(self):
        """ Testing normal splits (like pressing Split button) """

        # Make 4 splits
        irs = self.createEntityAndAllocate(10000000)
        [irs.Alloc_AddRow() for i in range(3)]
        irs.Alloc_Split()

        # Add some add'l payments
        addlPaymentsSum = {1:6000000, 2:1000000}
        self.setAdditionalPayment(irs, 1, addlPaymentsSum[1])
        self.setAdditionalPayment(irs, 2, addlPaymentsSum[2])

        # Test it
        self.CheckAllocationsAndAddlPayments(irs, addlPaymentsSum)

        # Test 'generic' array access functions

        # SetIndexedArrayElem
        #--------------------
        allocCount = int(irs["Alloc Count"])
        for i in range(allocCount):
            val = i * 111.11
            irs.SetIndexedArrayElem("Alloc Add'l Pay # Amounts", 1, i, val)
            self.CheckEqual(val, irs["Alloc Add'l Pay 1 Amounts"][i])

    def testNotEqualSplits(self):
        """ Testing edited splits with different percentage """

        # Make 2 splits
        irs = self.createEntityAndAllocate(10000000)
        [irs.Alloc_AddRow() for i in range(1)]
        irs['Alloc Notionals'][0] = 8645934.45
        irs['Alloc Notionals'][1] = irs["Notional"] - irs['Alloc Notionals'][0]
        self.CheckEqual(round(irs['Alloc Notional Percentages'][0], 2), round(100 - irs['Alloc Notional Percentages'][1], 2))

        # Add some add'l payments
        addlPaymentsSum = {1:6000000, 2:1000000}
        self.setAdditionalPayment(irs, 1, addlPaymentsSum[1])
        self.setAdditionalPayment(irs, 2, addlPaymentsSum[2])

        # Test it
        self.CheckAllocationsAndAddlPayments(irs, addlPaymentsSum)

    def testGTEqualSplits(self):
        """ Testing GT normal splits (like pressing Split button) """

        # Make 5 splits
        gt = self.createEntityAndAllocate(10000000, "Generic Product")
        allocCount = 5
        [gt.Alloc_AddRow() for i in range(allocCount - 1)]
        gt.Alloc_Split()
        self.CheckEqual(allocCount, int(gt["Alloc Count"]))


        # Add all 6 addl payments
        for i in range(5):
            self.setAdditionalPayment(gt, i + 1, 1000000*(i+1))

        # Test all calculated values in splits
        for i in range(allocCount):
            for apIndex in range(1, 6):
                # Percentage always 20%
                self.CheckEqual(20, float(gt.GetIndexedArrayElem("Alloc Add'l Pay # Percs", apIndex, i)))
                # Amount depends:
                self.CheckEqual(200000 + 200000*(apIndex - 1), gt["Alloc Add'l Pay %d Amounts" % apIndex][i])

        # Add another split and percent 5% for this split
        gt.Alloc_AddRow()
        allocCount = int(gt["Alloc Count"])
        gt["Alloc Notional Percentages"][allocCount - 1] = 5
        self.CheckEqual(500000, gt["Alloc Notionals"][allocCount - 1])

        # Test all calculated values in splits
        for i in range(allocCount):
            for apIndex in range(1, 6):
                perc = 15 if i == 0 else (5 if i == allocCount - 1 else 20)
                self.CheckEqual(perc, float(gt.GetIndexedArrayElem("Alloc Add'l Pay # Percs", apIndex, i)))
                self.CheckEqual(perc*10000 + perc*10000*(apIndex - 1), gt["Alloc Add'l Pay %d Amounts" % apIndex][i])

if __name__ == "__main__":
    PyscalTestProgram()
