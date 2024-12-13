"""Non functional tests for MWDEV28835"""

from pyapi.util import PyAPITestCase, PyAPITestProgram
from pyapi.deal import CompletePrimeBrokeredDeal
import util

suffix = '_mwdev28835'

class TestMWDEV28835(PyAPITestCase):

    users = {'sender':  'mwdev28835_sender',
             'receiver':  'mwdev28835_receiver',
             'primeBroker': 'mw28835_pb'}

    def testPVAssert(self):
        self.setupIniFile(suffix, sections={'[/PDF/EntityFactory]': {'CacheSize': '1'}})
        path = '{{sample_trades/valid/swdml/4.2/SingleCurrencyInterestRateSwap/o_JPY_STUB_ELS.xml.swdml.xml}}'
        CompletePrimeBrokeredDeal(self.sender, self.receiver, self.primeBroker, path)

if __name__ == "__main__":
    PyAPITestProgram()

