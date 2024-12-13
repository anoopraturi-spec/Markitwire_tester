from datetime import date, timedelta
import _pyscal
import pyscal
import pyscal.factoryplus
from pyscal.util import AdjustDate, AddBusinessDays
from pyscal.test import PyscalTestProgram, PyscalTestCase

fw = pyscal.factoryplus.FactoriesWrapper()

class oisDKK():
    def __init__(self):
        self.entity = pyscal.Entity('OIS', fw.factories)
        self.entity['Currency'] = 'DKK'
        self.entity['Tenor'] = '1y'
        self.entity.nextButton()

    def getDate(self, attr):
        return self.entity[attr].strftime('%d %b %Y')

class TestOisDkkDefaults(PyscalTestCase):

    holidayCalendar = fw.factories.typeFactory.GetCalendarForCurrency('DKK')
    today = AdjustDate(holidayCalendar, date.today(), 'FOLL')
    spotDateFOLL = AddBusinessDays(holidayCalendar, today, 2, 'FOLL')

    def setUp(self):
        fw.factories.typeFactory.SetToday(self.today.year, self.today.month, self.today.day)

    #@disabled('onb test failing when trade date is 26/03/13 - investigating')
    def _testCancellationDateDefaults(self):
        """ test the default behaviour for Cancellation Fee Date"""
        ois = oisDKK()
        # assert that during a cancelled contract state, the 'Cancellation Fee Date' is a valid
        # business day and is (today + 2 days) date
        ois.entity.setAttributes({'Contract State' : 'Cancelled', 'Cancellation Fee': True})
        self.assertEqual(ois.getDate('Cancellation Fee Date'), self.spotDateFOLL.strftime('%d %b %Y'))

    # FIXME: Template actually sets Effective From to a data which is a holiday in the CCY HC
    #@disabled('onb test failing when trade date is 26/03/13 - investigating')
    def _testEffectiveDateDefaults(self):
        """ test the default behaviour for Modification Effective Date"""
        ois = oisDKK()

        # assert that during a cancelled contract state, the 'Modification Effective Date' is a valid
        # business day during the following Amendment Reasons
        for reason in ['Amendment', 'Exit', 'Partial Termination']:
            ois.entity.setAttributes({'Contract State' : 'Amended', 'Amendment Reason': reason})
            self.assertEqual(ois.getDate('Effective From'), self.today.strftime('%d %b %Y'))

        ois.entity.setAttributes({'Contract State' : 'Amended', 'Amendment Reason': 'Error Correction'})
        self.assertEqual(ois.entity['Effective From'], ois.entity['Trade Date'])

        # assert that during a cancelled contract state, the 'Modification Effective Date' is a valid
        # business day during the following Cancellation Reasons
        for reason in ['Cancellation','Booked in Error']:
            ois.entity.setAttributes({'Contract State' : 'Cancelled', 'Cancellation Reason' : reason})
            self.assertEqual(ois.getDate('Effective From'), self.spotDateFOLL.strftime('%d %b %Y'))

if __name__ == "__main__":
    PyscalTestProgram()

