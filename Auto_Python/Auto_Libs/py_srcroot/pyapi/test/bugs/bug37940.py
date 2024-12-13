"""API test script for Bug 37940"""

from pyapi.util import *
from pyapi.deal import CompleteBrokeredDeal
from pyapi.swxml import PrivateData, GetValue


class TestBug37940(PyAPITestCase):
    """Broker Book Submission Test"""

    community_id = 75
    users_config = {'num_books': 5}
    users = {'broker': 'brokerAbr1',
             'receiverA': 'bankAdapi1',
             'receiverB': 'bankBdapi2'}
    path = '{{sample_trades/valid/swbml/4.2/SingleCurrencyInterestRateSwap/bug37940.xml.swbml.xml}}'

    def assertBook(self, who, dvh, book):
        swml = who.DealGetSWML(swig_pyapi.SWML_RECOMMENDED, dvh)
        self.assertEqual(GetValue(swml, 'swTradingBookId'), book)

    def testBrokerBookSubmission(self):
        """Test a Broker Can Submit a Book for Participants in a Deal"""

        self.broker.pd = self.receiverA.pd = self.receiverB.pd = swxml.PrivateData()
        deal = CompleteBrokeredDeal(self.broker, self.receiverA, self.receiverB, self.path)
        self.assertBook(self.receiverA, deal['receiverA'], 'Book5')
        self.assertBook(self.receiverB, deal['receiverB'], 'Book3')

    def testReceiverBookOverrid(self):
        """Test recipient can override the book the broker set for them"""
        self.receiverA.pd = PrivateData(swTradingBookId='Book2')
        self.receiverB.pd = PrivateData(swTradingBookId='Book4')
        deal = CompleteBrokeredDeal(self.broker, self.receiverA, self.receiverB, self.path)
        self.assertBook(self.receiverA, deal['receiverA'], 'Book2')
        self.assertBook(self.receiverB, deal['receiverB'], 'Book4')

if __name__ == "__main__":
    PyAPITestProgram()

