import pyscal
import pyscal.factoryplus
from pyscal.test import PyscalTestProgram, PyscalTestCase

fw = pyscal.factoryplus.FactoriesWrapper()

class MWDEV27549(PyscalTestCase):

    def testMWDEV27549(self):
        """If public holiday falls the day after trade date the
        premium payment date is calculated incorrectly."""

        cases = [
            #(trade date, premium payment date)
            ## USD holiday 2 Sep 2013 - PPD 30 Aug + 2d = 4 Sep
            ('USD','30 Aug 2013', '2013-09-04'),
            ## JPY holiday 10 Sep 2011 - PPD 7 Jan + 2d = 12 Jan
            ('JPY','7 Jan 2011','2011-01-12'),
        ]

        for ccy, tradeDate, premiumDate in cases:
            entity = pyscal.Entity('Swaption;1', fw.factories)
            entity.setAttributes({'Currency': ccy, 'Tenor': '1y',
                                  'Option Expiration Tenor': '1m',
                                  'Option Type': 'Payers'})
            entity.nextButton()
            entity['Trade Date'] = tradeDate
            self.assertEqual(str(entity['Premium Payment Date']), premiumDate)

if __name__ == "__main__":
    PyscalTestProgram()
