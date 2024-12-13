"""API test script for verifying the NFT test interface """

from pyapi.util import *
from nft_session_base import NFTSessionBase
from pyapi.mwxml.mwSinkQuery import *
from pyapi.deal import CompleteDirectDeal
from datetime import datetime

class DummyStop(object):
    value = 0

class TestNFT(PyAPITestCase):

    def testNFT(self):
        """ Test the NFT test interface """
        prototype = APITestSession()
        startDate = datetime.utcnow()

        def GetNFSessionAndMock(user):
            session = NFTSessionBase()
            session.Connect(prototype.host, prototype.timeout, None)
            session.Login(user, user)
            mock = { 'participant': session.participantId, 'LE': session.getALegalEntity(), 'addressee': session.userName }
            return session, mock

        def AdjustMock(mock, suffix):
            return { k+suffix: v for k, v in mock.iteritems() }

        broker, brokerMock = GetNFSessionAndMock('nft_broker')
        sender, senderMock = GetNFSessionAndMock('nft_sender')
        receiver, receiverMock = GetNFSessionAndMock('nft_receiver')
        execBroker, execBrokerMock = GetNFSessionAndMock('nft_eb')
        endUser, endUserMock = GetNFSessionAndMock('nft_eu')
        primeBroker, primeBrokerMock = GetNFSessionAndMock('nft_pb')

        receiverMockIG = { 'participant': receiverMock['participant'], 'LE': receiverMock['LE'], 'group': 'NFT_IG' }
        receiver.getswml = True # Get swml before every call
        incoming, incomingMock = GetNFSessionAndMock('nft_incoming')

        # MWReadConfigValue
        sender.MWReadConfigValue('/storm/11g')

        # MWSendDirect
        path = 'sample_trades/valid/swdml/4.2/SingleCurrencyInterestRateSwap/o_IRS_JPY_VANILLA_PAY_WITH_BREAK_2000_ISDA.xml.swdml.xml'
        ids = []
        for num_allocs in (2, 0):
            sender.MWSendDirect(path, receiverMockIG, num_allocs) # To interest group
            deal = sender.MWSendDirect(path, receiverMock, num_allocs) # To user
            ids.append(deal['dealId'])

        # MWSendBrokered
        broker_path = 'sample_trades/valid/swbml/3.0/SingleCurrencyInterestRateSwap/Notitifcations_brokeredtrade.xml.swbml.xml'
        recips = AdjustMock(senderMock, '1')
        recips.update(AdjustMock(receiverMock, '2'))
        brokered_deal = broker.MWSendBrokered(broker_path, recips)

        # MWSendPB
        primeBrokerPath = 'sample_trades/valid/swdml/3.0/SingleCurrencyInterestRateSwap/Bug31555_Allocated_For_PB.xml.swdml.xml'
        endUserMock = AdjustMock(endUserMock, '')
        primeBrokerMock = AdjustMock(primeBrokerMock, '')
        primeBrokeredDeal = execBroker.MWSendPB(primeBrokerPath, endUserMock, primeBrokerMock)

        # MWProcessActive
        sender.deal_ids = ids
        receiver.deal_ids = ids
        for i in xrange(4):
            for who in (sender, receiver):
                who.MWProcessActive()

        # MWCheckActive
        for who in (sender, receiver):
            who.MWCheckActive()

        # MWCheckReleased
        for who in (sender, receiver):
            who.MWCheckReleased()

        # MWProcessReleased
        for who in (sender, receiver):
            who.MWProcessReleased(startDate)

        # MWQueryDeals
        res = sender.MWQueryDeals(1, SinkQuery(tradeId=deal['dealId']))
        self.assertEqual(len(res.keys()), 1)

        # MWDealExtract
        sender.MWDealExtract(SinkQuery(tradeId=deal['dealId']), 1, DummyStop)

        # MWBiamend
        deal = CompleteDirectDeal(sender, receiver, '{{'+path+'}}')
        deal = sender.MWBiamend(deal['sender'], receiverMock)

        # MWNovate
        deal = CompleteDirectDeal(sender, receiver, '{{'+path+'}}')
        deal = sender.MWNovate(deal['sender'], incomingMock, receiverMock)

        # Cleanup and log out
        for who in (sender, receiver, broker, execBroker, endUser, primeBroker):
            who.Poll(2000, 2000)
            who.Logout()
            who.Disconnect()

if __name__ == "__main__":
    PyAPITestProgram()
