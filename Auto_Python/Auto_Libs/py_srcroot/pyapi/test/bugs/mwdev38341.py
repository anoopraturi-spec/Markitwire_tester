import swig_pyapi

from pyapi.util import *
from pyapi.deal import CompleteDirectDeal, CompleteNovationDeal
from pyapi.swxml import PrivateData

class TestMWDEV38341(PyAPITestCase):

# mwdev38341_send cloned from mwdev28841_send - default Book1, +novate permissions
# mwdev38341_recv cloned from mwdev28841_recv - no default book, permission'd only for Book2
# mwdev38341_incoming cloned from mwdev29476incoming
# mwdev38341_transferee cloned from mwdev28841_send

    users = {'sender'  : 'mwdev38341_send', # ONBbankA
             'receiver': 'mwdev38341_recv', # ONBbankB
             'incoming': 'mwdev38341_incoming', # ONBbankC
             'transferee': 'mwdev38341_transferee'} # ONBbankA

    def testMWDEV38341(self):
        path = '{{sample_trades/valid/swdml/4.2/SingleCurrencyInterestRateSwap/mwdev38341.xml.swdml.xml}}'

        self.sender.pd = PrivateData(swTradingBookId='Book2') # both sender and transferee are permission'd for Book2
        deal = CompleteDirectDeal(self.sender, self.receiver, path)
        del self.sender.pd.swTradingBookId # Remove explicit book, mwdev38341_send defaults to Book1 for novation
        deal = CompleteNovationDeal(self.sender, self.incoming, self.receiver, (deal['sender'], ''), submitOnly=True)
        deal['confirmation']['outgoing'] = self.sender.DealTransfer(deal['confirmation']['outgoing'], PrivateData(), self.transferee, "")
        deal['confirmation']['outgoing'] = self.transferee.DealPickup(deal['confirmation']['outgoing'], PrivateData())
        self.transferee.DealWithdraw(deal['confirmation']['outgoing'])

if __name__ == "__main__":
    PyAPITestProgram()

