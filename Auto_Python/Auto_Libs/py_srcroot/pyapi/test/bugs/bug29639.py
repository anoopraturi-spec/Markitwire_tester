"""API test script for Bug 29639"""

from pyapi.util import *
from pyapi.swxml import ReaddressDirectDeal, Parse, PrivateData
from test_common import *

class TestBug29639(PyAPITestCase):
    community_id = 38
    users = {'sender': 'bankAdapi1',
             'receiver': 'bankBdapi1'}
    userNames = {'sender': 'MW0012bankAdealerapi1',
                 'receiver': 'MW0012bankBdealerapi1'}

    def GetDealXml(self, sender, receiver):
        # Load deal and readdress it.
        xml = self.readSrcFile("sample_trades/valid/swdml/4.2/SingleCurrencyInterestRateSwap/o_IRS_EUR_2000_ISDA.xml.swdml.xml")
        return ReaddressDirectDeal(xml, sender, receiver)

    def GetTraderXml(self, swml, traderId):
        xml = Parse(swml)
        nodes = xml.xpath("//swTrader[@id='%s']" % traderId)
        if nodes:
            return nodes[0]
        else:
            return None

    @disabled('test disabled pending fix to MWDEV-18330')
    def testBug29639(self):
        deal = self.GetDealXml(self.sender, self.receiver)
        dvhBeforePU = self.sender.SubmitNewDirectDeal(deal, "<PrivateData/>", self.receiver, "")

        # check on sender's SWML that swNegotiationParties/swTrader output has swUserName for traderA...
        swmlBeforePU = self.sender.DealGetSWML(swig_pyapi.SWML_RECOMMENDED, dvhBeforePU)
        traderA = self.GetTraderXml(swmlBeforePU, 'traderA')
        self.assertNotEqual(len(traderA.findall('swUserName')), 0)
        self.assertEqual(traderA.find("swUserName").text, self.userNames['sender'])

        # ...but not for trader B (not visible as side does not exist yet before pickup)
        traderB = self.GetTraderXml(swmlBeforePU, 'traderB')
        self.assertEqual(len(traderB.findall('swUserName')), 0)

        # sender waits for sent notification and gets the deal id
        dealId = self.sender.waitFor({'dvh':dvhBeforePU})['dealId']

        # receiver picks up
        pudvh = self.receiver.waitFor({'contractState':'New','newStateStr':'Pending','dealId':dealId})['dvh']
        self.receiver.DealPickup(pudvh, PrivateData(self.receiver))

        # sender gets dvh after pickup
        dvhAfterPU = self.sender.waitFor({'contractState':'New','newStateStr':'Pending','dealId':dealId})['dvh']

        # check on sender's SWML that swNegotiationParties/swTrader output has swUserName for traderA...
        swmlAfterPU = self.sender.DealGetSWML(swig_pyapi.SWML_RECOMMENDED, dvhAfterPU)
        traderA = self.GetTraderXml(swmlAfterPU, 'traderA')
        self.assertNotEqual(len(traderA.findall('swUserName')), 0)
        self.assertEqual(traderA.find('swUserName').text, self.userNames['sender'])

        # ...and traderB
        swmlAfterPU = self.sender.DealGetSWML(swig_pyapi.SWML_RECOMMENDED, dvhAfterPU)
        traderB = self.GetTraderXml(swmlAfterPU, 'traderB')
        self.assertNotEqual(len(traderB.findall('swUserName')), 0)
        self.assertEqual(traderB.find('swUserName').text, self.userNames['receiver'])

        # re-check sender's SWML generated from the old dvh (before receiver picked up)
        # ie swNegotiationParties/swTrader output has swUserName for traderA...
        swmlBeforePU_2ndRound = self.sender.DealGetSWML(swig_pyapi.SWML_RECOMMENDED, dvhBeforePU)
        traderA = self.GetTraderXml(swmlBeforePU_2ndRound, 'traderA')
        self.assertNotEqual(len(traderA.findall('swUserName')), 0)
        self.assertEqual(traderA.find('swUserName').text, self.userNames['sender'])

        # ...but not for trader B
        traderB = self.GetTraderXml(swmlBeforePU_2ndRound, 'traderB')
        self.assertEqual(len(traderB.findall('swUserName')), 0)


if __name__ == "__main__":
    PyAPITestProgram()
