import os.path
import uuid

from pyapi.util import *
from pyapi.deal import *
from pyapi.swxml import PrivateData, GetNodes
from test_common import *


cases = make_test_cases(
    fields=['base', 'candidate', 'expected'],
    cases=[('CDS_Index/CDSIndex_DealCompare1.xml.swdml.xml',   'CDS_Index/CDSIndex_DealCompare2.xml.swdml.xml',   'CDSIndex_DealCompare_ExpectedResultDiff_12.xml'),
           ('CDS_Matrix/CDSMatrix_DealCompare1.xml.swdml.xml', 'CDS_Matrix/CDSMatrix_DealCompare2.xml.swdml.xml', 'CDSMatrix_DealCompare_ExpectedResultDiff_12.xml'),
           ('CDS_Master/CDSMaster_DealCompare1.xml.swdml.xml', 'CDS_Master/CDSMaster_DealCompare2.xml.swdml.xml', 'CDSMaster_DealCompare_ExpectedResultDiff_12.xml')])

class TestDealCompare(PyAPITestCase):

    community_id = 121
    users_config = {
        'ai_users': ['sender', 'receiver'],
        'attributes': {'IndependentAmount': 'T'},
        'mcas': ['CDS Index', 'CDS Master', 'CDS Matrix'],
    }
    users = {'sender': 'bankAdapi1',
             'receiver': 'bankBdapi1'}

    def _getTemplateFields(self, xml):
        for tradeNode in GetNodes(xml, 'Trade'):
            yield {node.get('id'): node.text
                   for node in GetNodes(tradeNode, 'swTemplatedField')}

    @gen_curried_tests(case=cases)
    def testDealCompare(self, case):
        # Unique broker id instead of munging notionals
        pd = PrivateData(swBrokerTradeId=uuid.uuid4())
        for who in [self.sender, self.receiver]:
            who.SetCapability(swig_pyapi.SW_CAP_MATCHINFO_NOTIFICATIONS, 1)
            who.pd = pd

        base, candidate, expected = case

        base = '{{sample_trades/valid/swdml/4.9/%s}}' % base
        candidate = '{{sample_trades/valid/swdml/4.9/%s}}' % candidate

        dealA = CompleteMatchDeal(self.sender, self.receiver, base,
                                  munge=False, submitOneSideOnly=True)
        dealB = CompleteMatchDeal(self.receiver, self.sender, candidate,
                                  munge=False, submitOneSideOnly=True)

        dealB['receiver'] = self.sender.waitFor(
                {'dealId': dealB['dealId'], 'contractState': 'New-Match',
                 'newState': swig_pyapi.SWDS_MatchInfo})['dvh']

        actual = self.sender.DealCompare(dealA['sender'], dealB['receiver'])
        expected = self.readFile(os.path.join('credit_deal_compare', expected))

        actual = list(self._getTemplateFields(actual))
        expected = list(self._getTemplateFields(expected))

        self.assertEqual(actual, expected)

        self.sender.MatchDelete(dealA['sender'])
        self.receiver.MatchDelete(dealB['sender'])


if __name__ == "__main__":
    PyAPITestProgram()
