"""API test script for batch declearing"""

from pyapi.util import *
from pyapi.swxml import Parse, EvalXPath, GetValue
from pyapi.deal import CompleteDirectDeal
from pyapi.mwxml.mwSCML import *
from pyapi.mwxml.mwSinkUpdate import *

def DeclearDeals(session, batch):
    """Declear a list of deals. Returns a dict of dvh to declear status"""
    # Get the results
    dcXml = '<deals><dvh>%s</dvh></deals>' % '</dvh><dvh>'.join(batch)
    resXml = Parse(session.DealAllowDeClearingEx(dcXml))
    # Parse out the returned xml into a dict
    ys = int(GetValue(resXml, 'succeeded'))
    ns = int(GetValue(resXml, 'failed'))
    res = {}
    result_nodes = EvalXPath(resXml, 'result')
    for result in result_nodes:
        dvh = GetValue(result, 'dvh')
        if dvh in res:
            dvh += '_1'
        res[dvh] = GetValue(result, 'returnText')
    return ys, ns, res


class TestDeclearing(PyAPITestCase):

    users = { 'sender':   'ONBbankAdapi1',
              'receiver': 'ONBbankBdapi1',
              'clearer':  'ONBclearinghouseAch1' }

    def assertDeclearError(self, dvh, error):
        numGood, numBad, results = DeclearDeals(self.clearer, [dvh])
        self.assertEqual(numGood, 0)
        self.assertEqual(numBad, 1)
        self.assertEqual(results[dvh], error)

    def assertDeclearBatch(self, dvhList, batchSize):
        for succeeded, failed, returnText in [ (batchSize,0,'SWERR_Success'), (0,batchSize,'SWERR_AlreadyDeCleared') ]:
            ys, ns, results = DeclearDeals(self.clearer, dvhList[:batchSize])
            self.assertEqual(ys, succeeded)
            self.assertEqual(ns, failed)
            for dvh, dvhText in results.iteritems():
                self.assertEqual(dvhText, returnText)
        return dvhList[batchSize:]


    def testDeclearing(self):
        # Get the size of the clearing batch so we can test edge cases.
        try:
            batchSize = int(LoadConfigFile("tms_server.ini")['/clearing/batchsize'])
        except KeyError:
            batchSize = 100
        numDealsToCreate = batchSize * 3 + 2

        # Create a bunch of released trades to clear
        path = '{{sample_trades/valid/swdml/3.0/SingleCurrencyInterestRateSwap/Notifications_IRS_3_0.xml.swdml.xml}}'
        dvhs = [CompleteDirectDeal(self.sender, self.receiver, path)
                for i in range(numDealsToCreate)]

        # Send the deals for clearing
        updXml = SinkUpdate(swPrivateData(swSendForClearing=True))
        for deal in dvhs:
            self.sender.DealUpdate(deal['sender'], updXml)
            self.receiver.DealUpdate(deal['receiver'], updXml)

        # CH gets 2 clearing notifications for each deal - collect the latest
        dealIds = set([d['dealId'] for d in dvhs])
        chDvhs = {}
        for i in xrange(2 * len(dealIds)):
            n = self.clearer.waitFor({'dealId':dealIds, 'newStateStr': 'SentForClearing'})
            chDvhs[n['dealId']] = n['dvh']

        # Now clear them
        for dealId in dealIds:
            chXml = SCML(Accept(LchMatchedTradeReference=dealId), MatchingServiceTradeReference=dealId)
            chDvhs[dealId] = self.clearer.DealUpdate(chDvhs[dealId], chXml)

        dvhList = chDvhs.values() # Convert to list of latest DVHS

        # Declear a single trade using SW_DealAllowDeClearingEx()
        dvh = dvhList.pop()
        DeclearDeals(self.clearer, [dvh])

        # Declear an already decleared deal => SWERR_AlreadyDeCleared
        self.assertDeclearError(dvh, 'SWERR_AlreadyDeCleared')

        # Declear a bad trade => SWERR_UnknownDeal
        self.assertDeclearError('1'*64, 'SWERR_UnknownDeal')

        # Declear a batch => OK. Then re-declear => SWERR_AlreadyDeCleared, for batch size and batch size +/- 1
        for batchSize in (batchSize, batchSize + 1, batchSize - 1):
            dvhList = self.assertDeclearBatch(dvhList, batchSize)

        # Declear the last deal, sending it twice in the same request. The second also returns SWERR_Success.
        self.assertDeclearBatch([dvhList[0], dvhList[0]], 2)

        # Check invalid FpML version FIXME: belongs in param_check.py
        self.assertAPIError(self.clearer.DealGetXML, (dvh, swig_pyapi.FpML_3_0, swig_pyapi.SWX_Clearing), swig_pyapi.SWERR_UnsupportedXmlVersion)
        fpml = self.clearer.DealGetXML(dvh, swig_pyapi.FpML_4_2, swig_pyapi.SWX_Clearing) # Should succeed

if __name__ == "__main__":
    PyAPITestProgram()
