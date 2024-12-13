"""Tests for SW_QueryDeals()"""

import os
from time import strptime
from datetime import datetime

from pyapi.util import PyAPITestCase, PyAPITestProgram
from pyapi.swxml import MockSession, ReaddressDirectDeal, EvalXPath, GetValue, Parse, PrivateData
from pyapi.mwxml.mwDealInfoQuery import *
from pyapi.test.api.swml.sampler import GetSamples

def GetSinkQueryXML(params):
    sinkQueryXML = "<SinkQuery>"
    for elemName in ["ActivityStartDate",
                     "ActivityEndDate",
                     "NonDeliverable",
                     "ClientClearing",
                     "ExpiryOptionStartDate",
                     "ExpiryOptionEndDate",
                     "ContractState",
                     "AllVersions",
                     "tradeId",
                     "EndTradeId",
                     "ExtendedInfo",
                     "activityType",
                     "ResultBatchSize"]:
        if elemName in params:
            sinkQueryXML += "<" + elemName + ">" + str(params[elemName]) + "</"+ elemName + ">"

    sinkQueryXML += "<swPrivateData>"
    for elemName in ["swPrivateProcessState",
                     "swPrivateBookingState",
                     "swPrivateDealSinkConfirmation",
                     "swBatchId"]:
        if elemName in params:
            sinkQueryXML += "<" + elemName + ">" + str(params[elemName]) + "</"+ elemName + ">"

    return sinkQueryXML + "</swPrivateData></SinkQuery>"

class QueryDealsTest(PyAPITestCase):
    users = {'user': 'ONBQDbankAdapi1'}

    @staticmethod
    def _equals_query(value, trades, field, negate=False):
        """Generates trades that have some field (not) equal to given value"""
        for tid, trade in trades.iteritems():
            if trade['extendedInfo'].get(field) == value:
                if not negate:
                    yield tid
            elif negate:
                yield tid

    def _make_simple_bool_query(tag):
        """Generates trades with value='true' for value ('true', 't', '1', 1),
        or with value!='true' for any other value"""
        def fun(value, trades):
            value = value in ('true', 't', '1', 1)
            return QueryDealsTest._equals_query('true', trades, tag, not value)
        return staticmethod(fun)

    _query_NonDeliverable = _make_simple_bool_query('Non-Deliverable')
    _query_ClientClearing = _make_simple_bool_query('Client Clearing')
    @staticmethod
    def _query_swBatchId(value, trades):
        """For value=0, get trades without batchId, for value=1 get trades with batchId,
        for other values, get trades with batchId=value"""
        return QueryDealsTest._equals_query('' if value in (0,1) else value, trades,
                                            'Private Batch ID', value == 1)

    _make_simple_bool_query = staticmethod(_make_simple_bool_query)

    @staticmethod
    def _query_ExpiryOption(value, trades):
        """Searches for options with expiry time from given datetime range (value = (start, end))"""
        start, end = map(lambda dt: strptime(dt, '%Y%m%d%H%M%S'), value)
        for tid, trade in trades.iteritems():
            trade = trade['longFormXml']
            try:
                dt = EvalXPath(trade, '//fpml:expirationDate//fpml:unadjustedDate')[0].text
                tm = EvalXPath(trade, '//fpml:expirationTime/fpml:hourMinuteTime')[0].text
            except IndexError:
                continue
            tm = strptime('%s %s' % (dt, tm), '%Y-%m-%d %H:%M:%S')
            if start <= tm and tm <= end:
                yield tid

    def _query(self, key, value, trades):
        if not key:
            return trades.keys()
        return getattr(self, '_query_%s' % key)(value, trades)

    def testSinkQuery(self):
        receiver = MockSession('ONBBKA',
                               'ONBBKLEA1',
                               'onb_query_querydeals_receiver')

        startTime = datetime.utcnow()
        samples = []
        NUM_IRS = 10
        NUM_OIS = 10
        NUM_SWAPTIONS = 15
        samples += GetSamples(['sample_trades/valid/swdml/4.2/'
                               'SingleCurrencyInterestRateSwap/*.xml.swdml.xml'])[:500:500/NUM_IRS]
        samples += GetSamples(['sample_trades/valid/swdml/4.2/'
                               'OIS/*.xml.swdml.xml'])[:28:28/NUM_OIS]
        NUM_IRSOIS = len(samples)
        samples += GetSamples(['sample_trades/valid/swdml/4.2/'
                               'Swaption/*.xml.swdml.xml'])[:118:118/NUM_SWAPTIONS]
        samples = map(lambda f: file(f, 'r').read(), samples)
        # lists of trades to make sure they get found
        check_trades = {}
        # We want to make sure we check non-deliverable trades search:
        check_trades['non_deliverable'] = [len(samples)]
        samples += [self.readSrcFile('sample_trades/valid/sf_swdml/3.0/Irs/KRW-explicit-deliv.xml.swdml.xml')]
        # We want to make sure we check client clearing trades search:
        check_trades['client_clearing'] = [len(samples)]
        samples += [self.readSrcFile('sample_trades/valid/swdml/4.2/SingleCurrencyInterestRateSwap/o_USD_CLIENTCLEAR.xml.swdml.xml')]

        trades = {}
        tradeIds = []
        cleanup_dvhs = []
        check_trades['batch_id'] = []
        for i, xml in enumerate(samples):
            batchId = (i%3 == 0) and i < NUM_IRSOIS # swaptions don't support batchId
            xml = Parse(ReaddressDirectDeal(xml, self.user, receiver))
            if len(EvalXPath(xml, '//swml:swShortFormTrade')) > 0:
                # Our swdml is actually short form swdml, convert it to
                # long form and re-parse the xml
                xml = Parse(self.user.GetLongFromShortSWDML(xml, receiver))

            kwargs = {}
            if batchId:
                kwargs['swBatchId'] = 'batchId'
            dvh = self.user.SubmitNewDirectDeal(xml, PrivateData(self.user, **kwargs), receiver, '')
            cleanup_dvhs.append(dvh)
            tradeId, _, _, _ = self.user.DealGetIDVersionsAndSide(dvh)
            if i == 0:
                firstTradeId = tradeId
            if i == len(samples)-1:
                lastTradeId = tradeId
            # keep long form for expiry date search
            trades[tradeId] = {'longFormXml': xml}
            tradeIds.append(tradeId)
            if batchId:
                check_trades['batch_id'].append(i)
        # transform indexes into trade ids
        for k in check_trades:
            check_trades[k] = map(lambda i: tradeIds[i], check_trades[k])
        # search only in trades we've just submitted
        qdict = {'tradeId': firstTradeId,
                 'EndTradeId': lastTradeId}
        endTime = datetime.utcnow()

        # SinkQuery

        for case in (('ExtendedInfo', 1),
                     ('NonDeliverable', 1, check_trades['non_deliverable']),
                     ('NonDeliverable', 0),
                     ('ClientClearing', 1, check_trades['client_clearing']),
                     ('ClientClearing', 0),
                     ('ExpiryOption', ('19990101000000', '20150814235959')),
                     ('ExpiryOption', ('20150815000000', '20251020000000')),
                     ('swBatchId', 1, check_trades['batch_id']),
                     ('swBatchId', 0),
                     ):
            k, v = case[:2]
            cur_dict = qdict.copy()
            if isinstance(v, tuple):
                (cur_dict[k+'StartDate'], cur_dict[k+'EndDate']) = v
            else:
                cur_dict[k] = v
            xml = Parse(self.user.QueryDeals(GetSinkQueryXML(cur_dict)))
            rows = EvalXPath(xml, '//QueryRow')
            if k == 'ExtendedInfo':
                k = '' # make _query return all trades
                for trade in rows:
                    tid = int(GetValue(trade, 'tradeId'))
                    # parse fields for searching
                    extInfo = {t.get('id'): t.text or ''
                               for t in EvalXPath(trade, './/swTemplatedField')}
                    trades[tid]['extendedInfo'] = extInfo
            # get found trade ids
            found = [int(GetValue(row, 'tradeId')) for row in rows]
            # compare to our own search
            self.assertItemsEqual(found, self._query(k, v, trades))
            if len(case) > 2:
                # if we have list of trades we should find, make sure they are there
                self.assertTrue(all(t in found for t in case[2]))

        # DealInfoQuery

        # All trades should be returned if queried by trade ids
        xml = Parse(self.user.QueryDeals(DealInfoQuery(tradeId=firstTradeId,EndTradeId=lastTradeId)))
        foundTotal = 0
        for row in EvalXPath(xml, '//Deal'):
            tradeId = int(GetValue(row, 'tradeId'))
            if tradeId in tradeIds:
                foundTotal += 1
                # Validate the returned state as well
                self.assertEqual(GetValue(row, 'swTradeVersionId'), '1')
                self.assertEqual(GetValue(row, 'swTradeStatus'), 'New')
                self.assertEqual(GetValue(row, 'BrokeredDeal'), 'false')
                self.assertEqual(GetValue(row, 'DealState'), '15')
                dvh = GetValue(row, 'DealVersionHandle')
                appId, _, _, _ = self.user.DealGetIDVersionsAndSide(dvh)
                self.assertEqual(appId, tradeId)

        self.assertEqual(foundTotal, len(tradeIds))

        # All trades should be returned if queried by deal state or time
        stateXml = Parse(self.user.QueryDeals(DealInfoQuery(DealState='15')))
        def _iso(t):
            return t.replace(microsecond=0).isoformat() + 'Z'
        timeXml = Parse(self.user.QueryDeals(DealInfoQuery(StartTimestamp=_iso(startTime), EndTimestamp=_iso(endTime))))
        for xml in [ stateXml, timeXml ]:
            foundTotal = 0
            for row in EvalXPath(xml, '//Deal'):
                if int(GetValue(row, 'tradeId')) in tradeIds:
                    foundTotal += 1
            self.assertEqual(foundTotal, len(tradeIds))

        # Don't leave loads of active deals in the system
        for dvh in cleanup_dvhs:
            self.user.DealWithdraw(dvh)

if __name__  == '__main__':
    PyAPITestProgram()
