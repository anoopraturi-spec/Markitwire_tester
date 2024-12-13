"""API test script for PTE's on cleared deals"""

from pyapi.util import *
from pyapi.deal import CompleteDirectDeal, CompleteBilateralClearingDeal
from pyapi.mwxml.mwSCML import *
from pyapi.mwxml.mwSinkUpdate import *
#from pyapi.mwxml.mwReportingStatusQuery import deals
from util import *

from lxml import objectify

class TestNettingAndBunchedOrders(PyAPITestCase):

    users = { 'bankB4': 'ONBbankBdapi4',
              'bankC4': 'ONBbankCdapi4',
              'clearerB4': 'ONBclearinghouseBch4' }

    clearDealPaths = ['{{sample_trades/valid/swdml/3.0/SingleCurrencyInterestRateSwap/Notifications_IRS_3_0.xml.swdml.xml}}']

    def _CreateClearedVersion(self, sender, receiver, clearer, deal, clearerBic=None):

        """Dealer sides send deal for clearing, then clearing house accepts"""
        def mkUpd(ns):
            updXml = SinkUpdate(swPrivateData(swSendForClearing=True, swNettingString=ns))
            if clearerBic is not None:
                updXml.swPrivateData.swClearingHouseId = clearerBic
            return updXml

        updates = [mkUpd('NS_1'), mkUpd('NS_2')]
        chXml = SCML(Accept(LchMatchedTradeReference=GenCHRef(deal['dealId'], 2)),
                     MatchingServiceTradeReference=deal['dealId'])

        deal = CompleteBilateralClearingDeal(sender, receiver, clearer, deal, updates, chXml)
        return deal

    def _CreateClearedDeal(self, sender, receiver, clearer, path, clearerBic=None):
        deal = CompleteDirectDeal(sender, receiver, path)
        return self._CreateClearedVersion(sender, receiver, clearer, deal, clearerBic)


    def testTradeDivision(self):
        sender, receiver, clearer = self.bankB4, self.bankC4, self.clearerB4
        sender.bic, receiver.bic = 'ONBBKLEB_DIV', 'ONBBKLEC_DIV'

        # Because I'm too lazy to type long strings over and over
        xpath_swml_associated_trade = '/swml:SWML/swml:swStructuredTradeDetails/swml:swExtendedTradeDetails/swml:swTradeHeader/swml:swAssociatedTrades/swml:swAssociatedTrade'
        xpath_swml_ch_ref = '/swml:SWML/swml:swPrivateData/swml:swClearing/swml:swClearingTradeId'

        xpath_cxml_ccp_tid = '/cxml:ClearingXML/cxml:swClearingHouseTradeIdentifiers/cxml:swClearingHouseTradeIdentifier'
        xpath_cxml_associated_trade = 'cxml:swAssociatedTrades/cxml:swAssociatedTrade'

        # Create a released and cleared trade
        deal = self._CreateClearedDeal(sender, receiver, clearer, self.clearDealPaths[0], 'ONBCHLEB_DIV')
        parentId = deal['dealId']

        # Parent (alpha) deal should get cancelled in one stroke
        alpha_ns_prefix = 'PreAgreed - TradeReplacedByCCPNovation Id: '

        # Sender and receiver get notifications - fetch SWML and get ids of new child trades
        dealers_children = []
        for who in (sender, receiver):
            n = who.waitFor({'dealId':parentId,
                             'contractState':'Cancelled'})
            ns = n['newStateStr']
            self.assertTrue(ns.startswith(alpha_ns_prefix))

            swml = Parse(who.DealGetSWML(swig_pyapi.SWML_4_2, n['dvh']))
            child_id_swml = int(GetValue(swml, xpath_swml_associated_trade+'[@name="DividedChild"]'))
            ch_ref_swml = GetValue(swml, xpath_swml_ch_ref)

            self.assertEqual(ns, alpha_ns_prefix + str(child_id_swml) + ' - CCP Id: ' + ch_ref_swml)
            dealers_children.append((who, child_id_swml, ch_ref_swml, ns))

        # Ensure clearer also gets same notifications
        clearers_notifications = []
        for _ in dealers_children:
            n = clearer.waitFor({'dealId':parentId,
                                 'contractState':'Cancelled'})

            cxml = Parse(clearer.DealGetXML(n['dvh'], swig_pyapi.FpML_4_2, swig_pyapi.SWX_Clearing))
            action = GetValue(cxml, '/cxml:ClearingXML/cxml:swClearingAction')
            self.assertEqual(action, 'TradeReplacedByCCPNovation')

            # ClearingXML should contain all the divided child ids
            child_id_nodes = GetNodes(cxml, xpath_cxml_ccp_tid)
            clearers_children = []
            for node in child_id_nodes:
                child_id_cxml = int(GetValue(node, xpath_cxml_associated_trade+'[@name="DividedChild"]'))
                ch_ref_cxml = GetValue(node, 'cxml:swClearingHouseTradeId')
                clearers_children.append((child_id_cxml, ch_ref_cxml))

            self.assertEqual(clearers_children.sort(),
                             [dc[1:3] for dc in dealers_children].sort())

            clearers_notifications.append(n['newStateStr'])

        # Check dealers and clearers saw the same notification strings
        self.assertEqual(clearers_notifications.sort(),
                         [dc[3] for dc in dealers_children].sort())

        # Child (beta/gamma) deals should appear between clearer and each side
        child_ns_prefix = 'PreAgreed - AlphaParent: ' + str(parentId) + ' - CCP Id: '
        for (dealer, child_id, ch_ref_expected, _) in dealers_children:
            expected_ns = child_ns_prefix + ch_ref_expected

            n = dealer.waitFor({'dealId':child_id,
                                'contractState':'New-Clearing',
                                'newStateStr':expected_ns})

            swml = Parse(dealer.DealGetSWML(swig_pyapi.SWML_4_2, n['dvh']))
            parent_id_swml = int(GetValue(swml, xpath_swml_associated_trade+'[@name="AlphaParent"]'))
            ch_ref_swml = GetValue(swml, xpath_swml_ch_ref)
            self.assertEqual(parent_id_swml, parentId)
            self.assertEqual(ch_ref_swml, ch_ref_expected)

            n = clearer.waitFor({'dealId':child_id,
                                 'contractState':'New-Clearing',
                                 'newStateStr':expected_ns})

            cxml = Parse(clearer.DealGetXML(n['dvh'], swig_pyapi.FpML_4_2, swig_pyapi.SWX_Clearing))
            ch_ref_cxml = GetValue(cxml, xpath_cxml_ccp_tid+'/cxml:swClearingHouseTradeId')
            parent_id_cxml = int(GetValue(cxml, xpath_cxml_ccp_tid+'/'+xpath_cxml_associated_trade+'[@name="AlphaParent"]'))
            self.assertEqual(parent_id_cxml, parentId)
            self.assertEqual(ch_ref_cxml, ch_ref_expected)


if __name__ == "__main__":
    PyAPITestProgram()
