__author__ = 'Stephen.Swannell'

"""

"""

from auto_testbase import AutoTestCase, runAutoTest, assertEqual
from auto_tradedata import TradeFiles
from auto_logger import fnInfo
from pyapi.deal import CompleteDirectDeal
from pyapi.mwxml.mwPrivateData import PrivateData
from pyapi.mwxml.mwSinkUpdate import SinkUpdate, swPrivateData
from test_common import gen_curried_tests


class Test_Framework_ExpectedResult(AutoTestCase):
    """
    Tests the following aspects:
    - ExpectedResult of API Calls

    'Still to do:
    Read error code file
    Support regexps
    """
    auto_community_id = 'SBS'
    users = {'sender':           'bankAdapi1',
             'receiver':         'bankBdapi1'}
    les = {'senderLE':           'BKLEA1',
           'receiverLE':         'BKLEB1'}

    @gen_curried_tests(trade=getattr(TradeFiles, 'irs_swdml_42'))
    def testExpectedResult(self, trade):
        self.sender.bic, self.receiver.bic = self.les['senderLE'], self.les['receiverLE']
        self.sender.pd = PrivateData(swTradingBookId='Book1').toxml()
        self.receiver.pd = PrivateData(swTradingBookId='Book1').toxml()
        deal = CompleteDirectDeal(self.sender, self.receiver, trade, submitOnly=True)
        self.sender.waitFor({'dealId': deal['dealId'], 'contractState': 'New', 'newStateStr': 'Sent'})
        old_dvh = self.sender.DealGetVersionHandle(deal['dealId'], 1, 1, -1)
        self.processFns.UniAmend(User='sender', DVH=deal['sender'], DSUpdateXML=SinkUpdate(swPrivateData(
            swSalesCredit="40000", swPrivateTradeId="TEST0")))
        new_dvh = self.sender.DealGetVersionHandle(deal['dealId'], -1, -1, -1)

        self.log.info('Test1: Verify API call successful')
        self.processFns.UniAmend(User='sender', DVH=new_dvh, DSUpdateXML=SinkUpdate(swPrivateData(
            swSalesCredit="40000", swPrivateTradeId="TEST1")), ExpectedResult='%APICODE0%')

        self.log.info('Test2: Verify API call fails with expected error')
        self.processFns.UniAmend(User='sender', DVH=old_dvh, DSUpdateXML=SinkUpdate(swPrivateData(
            swSalesCredit="40000", swPrivateTradeId="TEST2")), ExpectedResult='%APICODE-662%')

        self.log.info('Test3: Verify Error is raised when API call fails with unexpected error')
        self.processFns.UniAmend(User='sender', DVH=old_dvh, DSUpdateXML=SinkUpdate(swPrivateData(
            swSalesCredit="40000", swPrivateTradeId="TEST3")), ExpectedResult='%APICODE0%')

if __name__ == "__main__":
    runAutoTest()

