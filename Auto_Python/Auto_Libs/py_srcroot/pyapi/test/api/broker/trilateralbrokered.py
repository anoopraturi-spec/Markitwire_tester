"""API test script for trilateral brokered trades (MWDEV-22118)"""

from swig_pyapi import *
from pyapi.util import *
from pyapi.deal import CompleteTrilateralBrokeredDeal
from pyapi.swxml import *
from test_common import *
import datetime

DEALS  = ['{{sample_trades/valid/swbml/3.0/SingleCurrencyInterestRateSwap/USD_VANILLA_PAY.xml.swbml.xml}}',
          '{{sample_trades/valid/swbml/4.2/SingleCurrencyInterestRateSwap/o_IRS_GBP_VANILLA_PAY_SWBML_42.xml.swbml.xml}}',
          '{{sample_trades/valid/swbml/3.0/FRA/FRA_GBP_VANILLA_PAY.xml.swbml.xml}}',
          '{{sample_trades/valid/swbml/4.2/FRA/o_FRA_GBP_VANILLA_SWBML_42.xml.swbml.xml}}',
          '{{sample_trades/valid/swbml/3.0/OIS/OIS_GBP_VANILLA_PAY.xml.swbml.xml}}',
          '{{sample_trades/valid/swbml/4.2/OIS/o_OIS_GBP_VANILLA_PAY_SWBML_42.xml.swbml.xml}}',
          '{{sample_trades/valid/swbml/4.2/Single_Currency_Basis_Swap/o_BASIS_AUD_BBR_VANILLA_PAY_SWBML_3.xml.swbml.xml}}',
          '{{sample_trades/valid/swbml/4.6/CDS_Index/SWBML4-6_CDSIndex_USD_CDX_EM.xml.swbml.xml}}',
          '{{sample_trades/valid/swbml/4.6/CDS_Matrix/CDSMatrix-STEC_1M-Tenor.xml.swbml.xml}}']


def GetPartyBICByHref(xml, href):
    href = href.lstrip('#')
    return GetValue(xml, '//fpml:party[@id = "%s"]/fpml:partyId' % href)


class TestTrilateralBrokerage(PyAPITestCase):

    users = { 'broker' : 'bug37287 broker',
              'EB' : 'bug37287 A',
              'client' : 'bug37287 B',
              'PB' : 'bug37287 C',
              'EB_NoPerm' : 'bug37287 A no perm',
              'receiverB' : 'bug39319 B',
              'receiverC' : 'bug39319 C' }

    def CheckAlternateLEs(self, deal):
        """Check SWML contents (primary or secondary trades) in relation to Alternate LE"""
        for user, which, role in [(self.EB, 'ebchild', 'execBroker'),
                                  (self.client, 'euchild', 'endUser'),
                                  (self.PB, 'parent', 'primeBroker')]:
            swml = Parse(user.DealGetSWML(SWML_RECOMMENDED, deal[which][role]))
            isNewPB = not HasNode(swml, 'swGiveUp')
            swGiveUpNode = None if isNewPB else GetNode(swml, 'swGiveUp')

            if isNewPB or user == self.PB:
                if isNewPB:
                    EB_href = GetAttribute(swml, 'swExecutingDealerReference', 'href')
                else:
                    # PB side never sees the alternate LE tag in swGiveUp
                    self.assertFalse(HasNode(swGiveUpNode, 'swExecutingDealerCustomerTransaction'))
                    EB_href = GetAttribute(swGiveUpNode, 'swExecutingDealer', 'href')
                # check EB's bic is the main LE
                bic = GetPartyBICByHref(swml, EB_href)
                self.assertEqual(bic, "ONBBKLEA1")
            else:
                swEDNodes = GetNodes(swGiveUpNode, 'swExecutingDealer')
                self.assertEqual(len(swEDNodes), 2)
                for parent, bic in [('swInterDealerTransaction', 'ONBBKLEA1'),
                                    ('swExecutingDealerCustomerTransaction', 'ONBBKLEA2')]:
                    EB_href = GetAttribute(swGiveUpNode, '//swml:%s/swml:swExecutingDealer', 'href')
                    self.assertEqual(bic, GetPartyBICByHref(swml, EB_href))

    def CheckAllocations(self, who, dvh):
        allocs = EvalXPath(who.DealGetSWML(SWML_RECOMMENDED, dvh), '//swml:swAllocation')
        self.assertEqual(len(allocs), 2)

    def doTrilateralBrokered(self, path, allocate, receiverD):
        """Test Submitting a trilateral brokered deal with and without allocations"""

        # Submit initial deal without allocations
        override = lambda swbml: swbml
        if allocate:
            override = lambda swbml: ImportFragmentBefore(swbml, 'swbStructuredTradeDetails', '<swbBlockTrade/>', namespace='swml')
        deal = CompleteTrilateralBrokeredDeal(self.broker, self.EB, self.client, self.PB, path, submitOnly=True, receiverD=receiverD)
        # Broker withdraws and resubmits (with or without allocations)
        self.broker.DealWithdraw(deal['brokerId'])
        swbml = self.broker.BrokeredDealGetXML(deal['brokerId'], SWS_LATESTVERSION, SWS_LATESTVERSION)
        if allocate:
            alloc = {'payerLE': 'ONBBKLEC1', 'receiverLE': 'ONBBKLEB1'}
            swbml = MakeAllocationTradeXml(swbml, [alloc, alloc])
        deal = CompleteTrilateralBrokeredDeal(self.broker, self.EB, self.client, self.PB, swbml, resubmit=True, brokerId=deal['brokerId'])
        if allocate:
            self.CheckAllocations(self.client, deal['euchild']['endUser'])
            self.CheckAllocations(self.PB, deal['parent']['primeBroker'])
        if receiverD is not None:
            self.CheckAlternateLEs(deal)

    @gen_curried_tests(path = DEALS, allocate=(False, True))
    def testTrilateralBrokered(self, path, allocate):
        """Test Submitting a trilateral brokered deal with and without allocations"""
        self.doTrilateralBrokered(path, allocate, None)

    @gen_curried_tests(path = DEALS)
    def testTrilateralBrokeredAlternateLE(self, path):
        """Test Submitting a trilateral brokered deal with an executing dealer alternate LE"""
        receiverD = MockSession('ONBbklegalentityA2', 'ONBBKLEA2')
        self.doTrilateralBrokered(path, False, receiverD)

    def testContinueWithNoPB(self):
        """ Test that a trilateral PB deal rejected by the PB and continued without the PB works as expected """

        path = '{{sample_trades/valid/swbml/3.0/SingleCurrencyInterestRateSwap/USD_VANILLA_PAY_ASYMMETRIC.xml.swbml.xml}}'
        dvhs = CompleteTrilateralBrokeredDeal(self.broker, self.EB, self.client, self.PB, path, affirmWithSwdml=True, continueWithNoPB=True)
        rejectedDeal = dvhs['parent']
        pbRejectedDealId = rejectedDeal['dealId']
        brokerTradeId = rejectedDeal['brokerId']
        deal = dvhs['direct']

        # Check the continued deals SWML
        for who, role, ccy, amt in [(self.EB,     'execBroker', 'USD', '20000'),
                                    (self.client, 'endUser',    'EUR', '10000')]:
            swml = Parse(who.DealGetSWML(SWML_RECOMMENDED, deal[role]))
            self.assertEqual(long(GetValue(swml, 'swReplacedTradeId')), pbRejectedDealId)

            pd = GetNode(swml, "swPrivateData")
            self.assertEqual(GetValue(pd, 'swml:swBrokerageAmount//fpml:currency'), ccy)
            self.assertEqual(GetValue(pd, 'swml:swBrokerageAmount//fpml:amount'), amt)
            self.assertEqual(GetValue(pd, 'swml:swBrokerTradeId'), brokerTradeId)
            self.assertEqual(GetValue(pd, 'swml:swBrokerPartyId'), 'BrokerCode1')

    def testMWDEV_22118(self):
        """Test brokered trade submitted to a combination of group and user"""

        class MockSessionUserAndGroup(MockSession):
            def getRecipientXml(self, name):
                return GetRecipientXml(name, self.participantId, self.userName, groupIds=self.group)

        self.receiverA = MockSessionUserAndGroup('ONBBKA', 'ONBBKLEA1', 'Bug39319 A', 'Bug 39319 Interest Group A')

        deal = CompleteTrilateralBrokeredDeal(self.broker, self.receiverA, self.receiverB, self.receiverC,
            '{{sample_trades/valid/swbml/3.0/SingleCurrencyInterestRateSwap/USD_VANILLA_PAY.xml.swbml.xml}}',
            submitOnly=True)

        rXml = self.broker.BrokeredDealGetRecipientXML(deal['brokerId'], -1, -1, '_1')
        self.broker.ValidateXML(rXml)
        rXml = Parse(rXml)

        for k, v in { 'ParticipantId': 'ONBBKA',
                      'UserId': 'Bug39319 A',
                      'GroupId': 'Bug 39319 Interest Group A' }.iteritems():
            self.assertEqual(GetValue(rXml, k), v)

if __name__ == "__main__":
    PyAPITestProgram()
