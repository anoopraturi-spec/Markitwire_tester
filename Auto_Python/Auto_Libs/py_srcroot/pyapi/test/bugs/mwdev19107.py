from pyapi.util import *
from pyapi.deal import CompleteDirectDeal, CompleteNovationDeal
from pyapi.mwxml.mwSinkQuery import *
from pyapi.swxml import *

# MWDEV-19107 - Novation: Incoming is able to search for withdrawn novated trade
class TestMWDEV19107(PyAPITestCase):

    users = {'outgoing': 'mwdev19107outgoing',
             'remaining': 'mwdev19107remaining',
             'incoming': 'mwdev19107incoming',
             'incoming2': 'mwdev19107incoming_nodefaultbook'}

    def testMWDEV19107(self):
        path = '{{sample_trades/valid/swdml/3.0/Swaption/SWAPTION_USD_BUY_PAYERS.xml.swdml.xml}}'
        deal = CompleteDirectDeal(self.outgoing, self.remaining, path)
        dvh = deal['sender']

        swdml = self.outgoing.DealGetSWDML(swig_pyapi.SWML_RECOMMENDED, dvh)

        for session in [self.incoming, self.incoming2]:
            deal = CompleteNovationDeal(self.outgoing, session, self.remaining, (dvh, ''), submitOnly=True)
            confId, incomingDvh = deal['confirmation']['dealId'], deal['confirmation']['incoming']

            incomingDvh = session.DealReject(incomingDvh, '')

            newDealId = int(GetValue(session.DealGetSWML(swig_pyapi.SWML_RECOMMENDED, incomingDvh),
                                '//fpml:novation/fpml:newTransactionReference/partyTradeIdentifier[1]/tradeId'))

            for dealId in [confId, newDealId]:
                qXml = SinkQuery(sqPrivateData(swPrivateBookingState='Not Picked Up'), ExtendedInfo=1, tradeId=dealId)
                xml = Parse(session.QueryDeals(qXml))

                self.assertFalse(HasNode(xml, '/SinkQueryRes/QueryRow/tradeId[.="%s"]' % dealId))

if __name__ == "__main__":
    PyAPITestProgram()

