from pyscal.test.reporting import NovationBase
from pyscal.test.reporting import *

from hkmad import createTrade

from pyscal.test import PyscalTestProgram, PyscalTestCase

# The novation process is somewhat sensitive to the current
# date. Let today be Monday 12th June 2006
fw.factories.typeFactory.SetToday(2006, 6, 12)

def createTradeWrapper(factories):
    trade = createTrade('Single Currency Interest Rate Swap')
    trade['Start Date'] = '2006-06-05'
    trade['End Date'] = '2010-06-14'
    trade['Trade Date'] = '2006-06-05'
    return trade

class FullNovation(PyscalTestCase, NovationBase):

    createEntityFn = staticmethod(createTradeWrapper)

    def tweak(self, trade):
        trade['HK Within Jurisdiction'] = True
        trade['HK Report CONF'] = 'Yes if HKMA'
        trade['HK Report PTC'] = 'Yes if HKMA'
        trade['HK Intermediary Via'] = 'Direct'
        trade['HK UTI Namespace'] = '0000452A'

    def afterCreate(self):
        makeReportableForSide(self.entity, 'Originator')
        self.entity['DF Within Jurisdiction'] = True
        self.tweak(self.entity)

    def afterNovate(self, new, conf):
        new['DF Within Jurisdiction'] = True
        self.tweak(new)
        conf['Process State'] = 'Done'
        conf['Private Booking State'] = 'Done'

    def afterCreateFee(self, fee, conf):
        # Due to some horrible interaction in the templates, I can only make this
        # work by calling makeReportableForSide twice
        makeReportableForSide(fee, 'Originator')
        self.tweak(fee)
        conf['Assignment Fee Side'] = fee['Originator']
        makeReportableForSide(fee, 'Originator')
        self.tweak(fee)

        fee['DF Within Jurisdiction'] = True
        fee['DF Report RTR'] = 'Yes'

        requests = GetReportRequests(conf, 'Originator')
        self.assertEqual(len(requests), 4)

    def afterNovateOldTrade(self, novatedOldTrade):
        novatedOldTrade['DF Report CONF'] = 'Yes if RCP'
        novatedOldTrade['DF Reporting Side'] = novatedOldTrade['Recipient']
        novatedOldTrade['USI'] = 'foobarbaz'
        novatedOldTrade['USI Namespace'] = '101MARKSRV'
        novatedOldTrade['Price Forming Event'] = True
        novatedOldTrade['DF Regulatory Reportable'] = "T"
        self.tweak(novatedOldTrade)

    def afterCreateNew(self, new):
        new['DF Report CONF'] = "Yes if RCP"
        new['DF Reporting Side'] = new['Recipient']
        new['USI'] = 'foobarbaz'
        new['USI Namespace'] = '101MARKSRV'
        new['Price Forming Event'] = True
        new['DF Within Jurisdiction'] = True
        new['DF Regulatory Reportable'] = "T"
        self.tweak(new)

    def afterEverything(self, conf, novatedOldTrade, new):
        # All of the above is very convoluted, make some assertions to
        # check where we are
        assert conf['Old Trade Remaining Side'] == novatedOldTrade['Recipient']
        assert novatedOldTrade['Recipient'] == novatedOldTrade['DF Reporting Side']
        assert str(novatedOldTrade.sideId) == novatedOldTrade['DF Reporting Side']
        assert novatedOldTrade['DF Report CONF'] == 'Yes if RCP'
        assert new['DF Within Jurisdiction'] == True
        assert new['DF Regulatory Reportable'] == True
        assert novatedOldTrade['DF Regulatory Reportable'] == True
        assert conf['Old Trade'] == str(novatedOldTrade.versionId)
        assert conf['New Trade Remaining Side'] == new['Recipient']
        assert new['Recipient'] == new['DF Reporting Side']
        assert novatedOldTrade['Originator'] != conf['Originator']
        assert novatedOldTrade['Assignment'] == str(conf.versionId)

        # Should be two CONF reports, one for the old one for the new
        requests = GetDFReportRequests(conf, 'Remaining Side')
        self.assertEqual(len(requests), 2)

        requests = GetHKReportRequests(conf, 'Remaining Side')
        self.assertEqual(len(requests), 2)

    def setUp(self):
        NovationBase.setUp(self)

    def testOne(self):
        pass

if __name__ == "__main__":
    PyscalTestProgram()
