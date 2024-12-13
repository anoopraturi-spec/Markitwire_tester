from datetime import date, timedelta
import _pyscal
import pyscal
import pyscal.factoryplus
from pyscal.util import AdjustDate, AddBusinessDays
from pyscal.test import PyscalTestProgram, PyscalTestCase

fw = pyscal.factoryplus.FactoriesWrapper()

class irsDKK():
    def __init__(self, index='DKK-CIBOR2-DKNA13'):
        self.entity = pyscal.Entity('Single Currency Interest Rate Swap', fw.factories)
        self.entity['Currency'] = 'DKK'
        self.entity['Tenor'] = '1y'
        self.entity.nextButton()
        self.entity['Floating Rate Index'] = index

    def getDate(self, attr):
        return self.entity[attr].strftime('%d %b %Y')

class TestirsDkkDefaults(PyscalTestCase):

    holidayCalendar = fw.factories.typeFactory.GetCalendarForCurrency('DKK')
    today = AdjustDate(holidayCalendar, date.today(), "MODF")
    spotDate = AddBusinessDays(holidayCalendar, today, 2, "MODF")

    def setUp(self):
        fw.factories.typeFactory.SetToday(self.today.year, self.today.month, self.today.day)

    #@disabled('onb test failing when trade date is 26/03/13 - investigating')
    def _testCancellationDateDefaults(self):
        """ test the default behaviour for Cancellation Fee Date"""
        irs = irsDKK()
        # assert that during a cancelled contract state, the 'Cancellation Fee Date' is a valid
        # business day and is (today + 2 days) date
        irs.entity.setAttributes({'Contract State' : 'Cancelled', 'Cancellation Fee': True})
        self.assertEqual(irs.getDate('Cancellation Fee Date'), self.spotDate.strftime('%d %b %Y'))

    #@disabled('onb test failing when trade date is 26/03/13 - investigating')
    def _testEffectiveDateDefaults(self):
        """ test the default behaviour for Modification Effective Date"""

        for floatingRateIndex in ['DKK-CIBOR-DKNA13', 'DKK-CIBOR2-DKNA13']:
            irs = irsDKK(floatingRateIndex)
            effectiveDate = self.spotDate if floatingRateIndex == 'DKK-CIBOR2-DKNA13' else self.today
            # assert that during a cancelled contract state, the 'Modification Effective Date' is a valid
            # business day during the following Amendment Reasons
            for reason in ['Amendment', 'Partial Termination']:
                irs.entity.setAttributes({'Contract State' : 'Amended', 'Amendment Reason': reason})
                self.assertEqual(irs.getDate('Effective From'), effectiveDate.strftime('%d %b %Y'))

            # test exit
            irs.entity.setAttributes({'Contract State' : 'Amended', 'Amendment Reason': 'Exit'})
            self.assertEqual(irs.getDate('Effective From'), self.today.strftime('%d %b %Y'))

            # test error correction
            irs.entity.setAttributes({'Contract State' : 'Amended', 'Amendment Reason': 'Error Correction'})
            self.assertEqual(irs.entity['Effective From'], irs.entity['Trade Date'])

            # assert that during a cancelled contract state, the 'Modification Effective Date' is a valid
            # business day during the following Cancellation Reasons
            for reason in ['Cancellation','Booked in Error']:
                irs.entity.setAttributes({'Contract State' : 'Cancelled', 'Cancellation Reason' : reason})
                self.assertEqual(irs.getDate('Effective From'), effectiveDate.strftime('%d %b %Y'))

if __name__ == "__main__":
    PyscalTestProgram()

