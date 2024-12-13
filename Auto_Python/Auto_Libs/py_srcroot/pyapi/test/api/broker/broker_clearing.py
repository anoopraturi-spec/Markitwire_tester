import copy
from swig_pyapi import *
from pyapi.util import *
from pyapi.deal import CompleteBrokeredDeal
from pyapi.swxml import *
from pyapi.mwxml.mwswbTradeHeader import *
from test_common import *

class TestBrokerClearing(PyAPITestCase):

    users = { 'broker' : 'bug42168 broker',
              'receiverA' : 'bug42168 A',
              'receiverB' : 'bug42168eu',
              'dealerB'   : 'bug42168dealerB'
            }

    def _checkCME(self, xml, deal):
        # detect payer or buyer tag in splits
        payerPartyRef = './/fpml:buyerPartyReference/@href'
        receiverPartyRef = './/fpml:sellerPartyReference/@href'
        if len(EvalXPath(xml, payerPartyRef)) == 0:
            payerPartyRef = './/fpml:payerPartyReference/@href'
            receiverPartyRef = './/fpml:receiverPartyReference/@href'

        isAllocated = len(EvalXPath(xml, '//swml:swbAllocations')) > 0

        # Check SWML
        EB_SWML = self.receiverA.DealGetSWML(swig_pyapi.SWML_RECOMMENDED, deal['receiverA'])
        Client_SWML = self.receiverB.DealGetSWML(swig_pyapi.SWML_RECOMMENDED, deal['receiverB'])

        # check the block trade - we're testing broker submission, the splits will be as per dealer submitted trades
        for test, swml in {"eb": EB_SWML, "client": Client_SWML}.items():
            swmlParsed = Parse(swml)

            # Client clearing trades should have no private CH:
            self.assertFalse(HasNode(swmlParsed, '//swml:swPrivateData/swml:swClearingHouse'))
            if isAllocated:
                # 1st split between A (ONBBKLEA1) and B (ONBEULEA1)
                allocs = EvalXPath(swmlParsed, '//swml:swAllocations')[0]
                self.assertIn('partyA', EvalXPath(allocs, payerPartyRef)[0])
                self.assertIn('partyB', EvalXPath(allocs, receiverPartyRef)[0])

                # 2nd split between A and C (ONBEULEA2) but EB should see B (block fund) and Client should see C (the real/private fund)
                self.assertIn('partyA', EvalXPath(allocs, payerPartyRef)[1])
                self.assertIn('partyB' if test == 'eb' else 'partyC', EvalXPath(allocs, receiverPartyRef)[1])

                # netting string is private data, each side sees only it's own netting strings
                netting_strings = EvalXPath(allocs, '//swml:swNettingString')
                self.assertEqual(len(netting_strings), 2)
                self.assertEqual(netting_strings[0].text, 'CMEID_partyA' if test == 'eb' else 'CMEID_partyB')
                self.assertEqual(netting_strings[1].text, 'CMEID_partyA_2' if test == 'eb' else 'CMEID_partyB_2')
                # party details
                parties = EvalXPath(swmlParsed, '//fpml:party')
                self.assertEqual(len(parties), 2 if test == 'eb' else 3)
                self.assertEqual(parties[0].get('id'), 'partyA')
                self.assertEqual(GetValue(parties[0], 'partyId'), 'ONBBKLEA1')
                self.assertEqual(parties[1].get('id'), 'partyB')
                self.assertEqual(GetValue(parties[1], 'partyId'), 'ONBEULEA1')

                if test == "client":
                    self.assertEqual(parties[2].get('id'), 'partyC')
                    self.assertEqual(GetValue(parties[2], 'partyId'), 'ONBEULEA2')
                # EB should not see anywhere in SWML private funds
                if test == "eb":
                    self.assertNotIn('ONBEULEA2', swml)
            else:
                # EB should see 'Cpty' as the block fund (ONBEULEA1), while Client should see 'We' as the real/private fund (ONBEULEA2)
                parties = EvalXPath(swmlParsed, '//fpml:party')
                self.assertEqual(len(parties), 2)
                self.assertEqual(parties[0].get('id'), 'partyA')
                self.assertEqual(GetValue(parties[0], 'partyId'), 'ONBBKLEA1')
                self.assertEqual(parties[1].get('id'), 'partyB')
                self.assertEqual(GetValue(parties[1], 'partyId'), 'ONBEULEA1' if test == 'eb' else 'ONBEULEA2')
                # each side sees only it's own netting string
                self.assertEqual(GetValue(swmlParsed, 'swNettingString'), 'CMEID_partyA' if test == 'eb' else 'CMEID_partyB')
                # EB should not see anywhere in SWML the private fund
                if test == "eb":
                    self.assertNotIn('ONBEULEA2', swml)
                # there should be no swExternalInteropabilityId or swInteropNettingString as this clearing house is not VCON flow.
                self.assertNotIn('swExternalInteropabilityId', swml)
                self.assertNotIn('swInteropNettingString', swml)

    def _checkICE(self, deal, expectCH):
        expected_ch_id, expected_ch_name = expectCH
        # Get SWML for both parties:
        swmls = [user.DealGetSWML(swig_pyapi.SWML_RECOMMENDED, deal[name])
                 for user, name in [(self.receiverA, 'receiverA'),
                                    (self.dealerB, 'receiverB')]]

        for swml in swmls:
            swmlParsed = Parse(swml)
            self.assertEqual(GetValue(swmlParsed, '//swml:swPrivateData/swml:swClearingHouse/fpml:partyId'), expected_ch_id)
            self.assertEqual(GetValue(swmlParsed, '//swml:swPrivateData/swml:swClearingHouse/fpml:partyName'), expected_ch_name)

        # there should be no swExternalInteropabilityId or swInteropNettingString as this clearing house is not VCON flow.
        self.assertNotIn('swExternalInteropabilityId', swml)
        self.assertNotIn('swInteropNettingString', swml)

    _sample_paths = [
        '{{sample_trades/valid/swbml/4.2/Single_Currency_Basis_Swap/o_BASIS_USD_ratecutoff_PAY_SWBML_42.xml.swbml.xml}}',
        '{{sample_trades/valid/swbml/4.2/FRA/o_FRA_USD_VANILLA_SWBML_42.xml.swbml.xml}}',
        '{{sample_trades/valid/swbml/4.2/SingleCurrencyInterestRateSwap/o_IRS_USD_EOM_SWBML_42.xml.swbml.xml}}',
        '{{sample_trades/valid/swbml/4.2/OIS/o_OIS_USD_VANILLA_PAY_SWBML_42.xml.swbml.xml}}',
        '{{sample_trades/valid/swbml/4.6/CDS_Index/SWBML4-6_CDSIndex_USD_CDX_HY.xml.swbml.xml}}',
        '{{sample_trades/valid/swbml/4.6/CDS_Matrix/CDSMatrix_SNAC_10Y_100bps_Spread_NotPreferred.xml.swbml.xml}}',]

    def _testTrade(self, path, processTradeFun, removeSwbClientFund=True, **kwargs):
        def get_override(CH, clientFundLE, clientFundName, cbParty="ONBBKLEC1", cbName="ONBbklegalentityC1"):
            def override(swbml):
                details = swbTradeHeader(
                    swbClearingHouse(partyId=CH, partyName='Chicago Mercantile Exchange'),
                    swbAutoSendForClearing='true', swbClientClearing='true',
                    swbExecutingBroker={'href':'partyA'}, swbClearingClient={'href':'partyB'},
                    swbClientFund=swbClientFund(partyId=clientFundLE, partyName=clientFundName),
                    swbPartyClearingBroker=[
                        swbPartyClearingBroker(partyReference={'href': 'partyA'},
                            swbClearingBroker=swbClearingBroker(partyId='')),
                        swbPartyClearingBroker(partyReference={'href': 'partyB'},
                            swbClearingBroker=swbClearingBroker(partyId=cbParty,
                                                                partyName=cbName))],
                    swbPartyNettingString=[
                        swbPartyNettingString(partyReference={'href': 'partyA'},
                                              swbNettingString='CMEID_partyA'),
                        swbPartyNettingString(partyReference={'href': 'partyB'},
                                              swbNettingString='CMEID_partyB')])
                beforeNode = '//swml:swbProductTerm' if HasNode(swbml, 'swbProductTerm') else '//swml:swbMessageText'
                return ImportFragmentBefore(swbml, beforeNode, details, namespace='swml')
            return override

        processTradeFun(path, get_override, **kwargs)

        # Same deal, but with allocations
        def get_allocs_override(CH, clientFundLE, clientFundName, cbParty="ONBBKLEC1", cbName="ONBbklegalentityC1"):
            def override(swbml):
                swbml = get_override(CH, clientFundLE, clientFundName, cbParty, cbName)(swbml)
                swbml = MakeAllocationTradeXml(swbml, [{}, {'receiverLE': clientFundLE}])

                # "Block CB should not be present on an Allocated trade" - move clearing
                # tags from block trade to allocations
                toappend = []
                for tag in ['swbPartyClearingBroker', 'swbPartyNettingString']:
                    for el in GetNodes(swbml, tag):
                        toappend.append(el)
                        el.getparent().remove(el)

                for i, tag in enumerate(GetNodes(swbml, 'swbAllocation')):
                    # for each allocation put clearing tags in it
                    for subtag in toappend:
                        subtag = copy.deepcopy(subtag)
                        # partyB is changed to partyD in second allocation:
                        # (FindOrAddParty in MakeAllocationTradeXml starts with 'D')
                        if subtag.tag.endswith('swbPartyNettingString') and i == 1 and \
                                GetNode(subtag, 'partyReference').attrib['href'] == 'partyB' and \
                                clientFundLE == 'ONBEULEA2':
                            GetNode(subtag, 'partyReference').attrib['href'] = 'partyD'
                        # add _2 to netting string of second allocation
                        if subtag.tag.endswith('swbPartyNettingString') and i == 1:
                            subtag = SetValue(subtag, 'swbNettingString', GetValue(subtag, 'swbNettingString') + '_2')
                        tag.append(subtag)

                # remove swbClientFund from allocated trade - otherwise the test fails, as
                # in testSwbClientFundAllocatedInvisible:
                if removeSwbClientFund:
                    swbml = RemoveNode(swbml, 'swbClientFund')
                return swbml
            return override

        processTradeFun(path, get_override=get_allocs_override, **kwargs)

    def _processCMESample(self, path, get_override, with_allocs=False):
        get_override_args = ('ONBCHLEC1', 'ONBEULEA2', 'ONBeulegalentityA2')
        xml = get_override(*get_override_args)(self.readSrcFile(path[2:-2]))
        # do not affirm with SWDML for now, see bug 42888
        dvhs = CompleteBrokeredDeal(self.broker, self.receiverA, self.receiverB, path,
                                    override=get_override(*get_override_args),
                                    affirmWithSwdml=False)
        self._checkCME(xml, dvhs)

    def _processICESample(self, path, get_override, no_CHs_LE=False):
        """D2D clearing - use dealerB (BK) instead of receiverB (EU)"""

        if 'CDS' not in path and no_CHs_LE:
            # new functionality about 'reject on submission if rules fail' is
            # specifically only for credit products
            return

        # CDS and IRS need different CHs (B, C), use A by default
        CHs = {'IRS': 'B', 'CDS': 'C'}
        for k, v in CHs.iteritems():
            if k in path:
                CH = v
                cbParty, cbName = ("ONBBKLEC1", "ONBbklegalentityC1")
            else:
                CH = 'A'
                cbParty, cbName= ('','')
        CH = 'ONBCHLE%s1' % CH[0]

        def override(swbml):
            swbml = get_override(CH, 'ONBBKLEB1', 'ONBbklegalentityB1', '', '')(swbml)
            # Disable client clearing and auto-send for clearing
            swbml = RemoveNode(swbml, 'swbClientClearing')
            swbml = RemoveNode(swbml, 'swbAutoSendForClearing')
            return swbml

        # Process as usual, using dealerB instead of receiverB:
        dvhs_d2d = CompleteBrokeredDeal(self.broker, self.receiverA, self.dealerB, path,
            affirmWithSwdml=True, override=override)

        # Verify private data in SWML:
        self._checkICE(dvhs_d2d, (CH, CH.replace('CHLE', 'chlegalentity')))

    #@gen_curried_tests(path=_sample_paths)
    @disabled("testSwbClientFundAllocatedInvisible disabled - MWDEV-35091")
    def testSwbClientFundAllocatedInvisible(self, path):
        # Currently fails with SWERR_UnknownDeal on DealGetVersionHandle on correct deal id
        self._testTrade(path, self._processCMESample, removeSwbClientFund=False)

    @gen_curried_tests(path=_sample_paths, CH=['CME', 'ICE'])
    def testBrokerClearing(self, path, CH):
        """Tests bilateral clearing by broker (CME), and D2D clearing by broker (ICE)"""
        fun = {'CME': self._processCMESample, 'ICE': self._processICESample}[CH]
        self._testTrade(path, fun)

if __name__ == "__main__":
    PyAPITestProgram()
