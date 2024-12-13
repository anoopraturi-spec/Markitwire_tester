"""API test script for Credit GTR"""

from reporting_base import *
from pyapi.swxml import *
from pyapi.mwxml.mwPML import *
import pyapi.mwxml.mwReportingStatusUpdate as rsu
from pyapi.deal import CompleteBilateralPublishingDeal, CompletePublishingDeal, GetPMLAccept, CompleteBackloadAndNovateDeal

GTR = Venue('ODRF', 'Credit', 'DTCC GTR', 'ODRF')

class TestCreditGTR(ReportingBase):

    community_id = 2
    users_config = {
        'mcas': ['CDS Matrix'],
        'participant_attributes': {'GTRReportable': 'T'},
        'permissions': ['Publish', 'RetrieveData', 'ViewNonPickedUpTrades',
                        'DealSetReportingStatusUser', 'TrackerViewer.Use'],
        'reporing_les': True,
        'no_default_rero_source': True
    }

    users = {'sender':     'bankAdapi1',
             'receiver':   'bankBdapi1',
             'subscriber': 'subscriberAsc1',
             'enduser':    'enduserAeut1',
             'outgoing':   'bankAdapi2',
             'incoming':   'bankBdapi2',
             'remaining':  'bankCdapi1'}

    CDS_MATRIX = '{{sample_trades/valid/swdml/4.9/CDS_Matrix/CDSMatrix_StandardJapanCorporate_5Y_WithCalcAgentCenter.xml.swdml.xml}}'
    OTC_SINGLE_NAME = '{{sample_trades/valid/swdml/4.9/Offline_Trade_Credit/mwdev28995_1.xml.swdml.xml}}'

    def _update(self, dvh, whoFrom, whoTo, status, reportTo='DTCC GTR', reportRegime='ODRF', regulator='Credit', msgType='', errorMsg='', externalErrorMsg='', atomicUpdate=False):
        mkrsu = lambda deal, atomic: rsu.ReportingStatusUpdate(deal, atomicUpdate=atomic)
        upd = mkrsu(rsu.deal(dvh=dvh, reportTo=reportTo, reportRegime=reportRegime, regulator=regulator, requestType='DSMatch',
                             messageType=msgType, status=status, bicFrom=whoFrom.getALegalEntity(), bicTo=whoTo.getALegalEntity(),
                             idValue='2', reportType='CONF', transactionMode='New', transactionType='Trade', errorMsg=errorMsg,
                            externalErrorMsg=externalErrorMsg), atomicUpdate)
        return self.subscriber.DealSetReportingStatus(upd, 0)

    def _checkDealResultsXml(self, resultXml, succeeded, failed, dvh, returnCode, returnText):
        resultXml = Parse(resultXml)
        self.assertEqual(succeeded, GetValue(resultXml, '//dealResults/succeeded'))
        self.assertEqual(failed, GetValue(resultXml, '//dealResults/failed'))
        self.assertEqual(dvh, GetValue(resultXml, '//dealResults/result/dvh'))
        self.assertEqual(returnCode, GetValue(resultXml, '//dealResults/result/returnCode'))
        self.assertEqual(returnText, GetValue(resultXml, '//dealResults/result/returnText'))

    def testD2D_MWDEV28811(self):
        self.sender.pd = PrivateData(swPrivateTradeId = GenerateNewBrokeredDealId())
        self.receiver.pd = PrivateData(swPrivateTradeId = GenerateNewBrokeredDealId())

        # Submit 2 deals with the same MatchingTradeReference
        CompletePublishingDeal(self.sender, self.receiver, self.subscriber, self.CDS_MATRIX)
        deal = CompletePublishingDeal(self.sender, self.receiver, self.subscriber, self.CDS_MATRIX)
        for reportTo in 'DTCC GTR', 'DTCC SDR':
            for reportRegime, regulator in ('ODRF', 'Credit'), ('DF', 'CFTC'):
                for status in 'Sent', 'Completed':
                    self._update(deal['clearer'], self.sender, self.receiver, status, reportTo)

        del self.sender.pd
        del self.receiver.pd

    def testD2E_MWDEV28906(self):
        deal = CompletePublishingDeal(self.sender, self.enduser, self.subscriber, self.CDS_MATRIX, '333')
        self._update(deal['clearer'], self.sender, self.enduser, 'Sent')
        self._update(deal['clearer'], self.sender, self.enduser, 'Completed')
        for session in [self.sender, self.enduser]:
            session.waitFor({'dealId': deal['dealId'], 'newState': swig_pyapi.SWDS_ReportInfo})
            self.assertEqual(len(self.getReportHistory(session, deal['dealId'], GTR, 'CONF')), 2)

    def testD2D_MWDEV29421(self):
        deal = CompletePublishingDeal(self.sender, self.receiver, self.subscriber, self.CDS_MATRIX)
        self._update(deal['clearer'], self.sender, self.receiver, 'Sent')
        self._update(deal['clearer'], self.sender, self.receiver, 'Error', errorMsg='SomeErrorText', externalErrorMsg='SomeExternalErrorText')
        self.assertEqual(self.getReportHistory(self.sender, deal['dealId'], GTR, 'CONF')[1]['Error'], 'SomeExternalErrorText')

    def testNoRepStatusRecordCreated(self):
        deal = CompletePublishingDeal(self.sender, self.receiver, self.subscriber, self.CDS_MATRIX)
        self.assertEqual(len(self.getReportHistory(self.sender, deal['dealId'], GTR, 'CONF')), 0)

    def testRepStatusComplete(self):
        deal = CompletePublishingDeal(self.sender, self.receiver, self.subscriber, self.CDS_MATRIX)
        self._update(deal['clearer'], self.sender, self.receiver, 'Sent', errorMsg='SomeErrorText')
        self._update(deal['clearer'], self.sender, self.receiver, 'Error', errorMsg='SomeErrorText')
        self.assertEqual(len(self.getReportHistory(self.sender, deal['dealId'], GTR, 'CONF')), 2)

    def testRepStatusErrorExternalOnly(self):
        deal = CompletePublishingDeal(self.sender, self.receiver, self.subscriber, self.CDS_MATRIX)
        self._update(deal['clearer'], self.sender, self.receiver, 'Sent', externalErrorMsg='SomeExternalErrorText')
        self._update(deal['clearer'], self.sender, self.receiver, 'Error', externalErrorMsg='SomeExternalErrorText')
        self.assertEqual(len(self.getReportHistory(self.sender, deal['dealId'], GTR, 'CONF')), 2)

    def testRepStatusDealResultsSuccess(self):
        deal = CompletePublishingDeal(self.sender, self.receiver, self.subscriber, self.CDS_MATRIX)
        resultXml = self._update(deal['clearer'], self.sender, self.receiver, 'Sent')
        self._checkDealResultsXml(resultXml, '1', '0', deal['clearer'], '0', 'SWERR_Success')

    def testRepStatusDealResultsFailAndThenSucceedesAtomic(self):
        deals = [rsu.deal(dvh='', reportTo='', reportRegime='', regulator='', requestType='DSMatch',
                          messageType='', status='', bicFrom=self.sender.getALegalEntity(), bicTo=self.receiver.getALegalEntity(),
                          idValue='2', reportType='CONF', transactionMode='New', transactionType='Trade', errorMsg='', externalErrorMsg='')] * 2

        deal = CompletePublishingDeal(self.sender, self.receiver, self.subscriber, self.CDS_MATRIX)
        deals[0].dvh, deals[1].dvh = deal['clearer'], 'BROKENDVH'

        for reportTo in 'DTCC GTR', 'DTCC SDR':
            for reportRegime, regulator in ('ODRF', 'Credit'), ('DF', 'CFTC'):
                for status in 'Sent', 'Completed':
                    for i in xrange(2):
                        deals[i].reportTo, deals[i].reportRegime, deals[i].regulator, deals[i].status = reportTo, reportRegime, regulator, status
                    self.subscriber.DealSetReportingStatus(rsu.ReportingStatusUpdate(deal=deals, atomicUpdate=True), 0)
                    # One of the two updates will fail, because its atomic all will roll back, so no reports
                    self.assertEqual(len(self.getReportHistory(self.sender, deal['dealId'], GTR, 'CONF', cache=False)), 0)

        self._update(deal['clearer'], self.sender, self.receiver, 'Sent', externalErrorMsg='SomeExternalErrorText')
        self._update(deal['clearer'], self.sender, self.receiver, 'Error', externalErrorMsg='SomeExternalErrorText')
        # Both updates should succeed
        self.assertEqual(len(self.getReportHistory(self.sender, deal['dealId'], GTR, 'CONF')), 2)

    def testRepStatusDealResultsErrorSuccess(self):
        deal = CompletePublishingDeal(self.sender, self.receiver, self.subscriber, self.CDS_MATRIX)
        resultXml = self._update(deal['clearer'], self.sender, self.receiver, 'Sent', errorMsg='SomeErrorText', externalErrorMsg='SomeExternalErrorText')
        self._checkDealResultsXml(resultXml, '1', '0', deal['clearer'], '0', 'SWERR_Success')
        resultXml = self._update(deal['clearer'], self.sender, self.receiver, 'Error', errorMsg='SomeErrorText', externalErrorMsg='SomeExternalErrorText')
        self._checkDealResultsXml(resultXml, '1', '0', deal['clearer'], '0', 'SWERR_Success')

    def testRepStatusBadLE(self):
        deal = CompletePublishingDeal(self.sender, self.receiver, self.subscriber, self.CDS_MATRIX)
        self.sender._bic = 'InvalidLegalEntity'
        resultXml = self._update(deal['clearer'], self.sender, self.receiver, 'Sent')
        del self.sender.bic
        self._checkDealResultsXml(resultXml, '0', '1', deal['clearer'], '-520', 'SWERR_InvalidLegalEntity')

    def testRepStatusDealResultsBadDvh(self):
        for dvh, ret, retstr in [('DEADBEEF', '-80', 'SWERR_UnknownDeal'), ('1'*64, '-579', 'SWERR_InvalidDeal')]:
            resultXml = self._update(dvh, self.sender, self.receiver, 'Sent')
            self._checkDealResultsXml(resultXml, '0', '1', dvh, ret, retstr)

    def testConfRepFirst(self):
        deal = CompleteDirectDeal(self.sender, self.receiver, self.CDS_MATRIX)
        pml = GetPMLAccept('123', deal['dealId'])
        CompleteBilateralPublishingDeal(self.sender, self.receiver, self.subscriber, deal, None, pml)

    def testConfRepThenConfRep(self):
        deal = CompleteDirectDeal(self.sender, self.receiver, self.CDS_MATRIX)
        pml = GetPMLAccept('123', deal['dealId'])
        deal = CompleteBilateralPublishingDeal(self.sender, self.receiver, self.subscriber, deal, None, pml)
        with AssertAPIError(swig_pyapi.SWERR_ActionUnavailable, specifics='Deal is not Publishing Pending'):
            self.subscriber.DealUpdate(deal['clearer'], pml)


    def testConfRepThenConf(self):
        deal = CompleteDirectDeal(self.sender, self.receiver, self.CDS_MATRIX)
        pml = GetPMLAccept('123', deal['dealId'])
        deal = CompleteBilateralPublishingDeal(self.sender, self.receiver, self.subscriber, deal, None, pml)
        with AssertAPIError(swig_pyapi.SWERR_ActionUnavailable, specifics='Deal is not Publishing Pending'):
            self.subscriber.DealUpdate(deal['clearer'], pml)

    def testConfNotAsSubscriber(self):
        deal = CompletePublishingDeal(self.sender, self.receiver, self.subscriber, self.CDS_MATRIX)
        with AssertAPIError(swig_pyapi.SWERR_InvalidPermissions, specifics='The user does not have the correct permissions'):
            self.sender.DealUpdate(deal['sender'], GetPMLAccept('123', deal['dealId']))

    def testMWDEV28996(self):
        self.outgoing.pd = PrivateData(swOutgoingReAffirmsNovation=True)
        deal = CompleteBackloadAndNovateDeal(self.outgoing, self.incoming, self.remaining, self.OTC_SINGLE_NAME)
        for dvh, ret, retstr, succeeded, failed in [(deal['confirmation']['incoming'], '-579', 'SWERR_InvalidDeal', '0', '1'),
                                 (deal['newdeal']['incoming'], '0', 'SWERR_Success', '1', '0')]:
            resultXml = self._update(dvh, self.incoming, self.remaining, 'Sent')
            self._checkDealResultsXml(resultXml, succeeded, failed, dvh, ret, retstr)
            resultXml = self._update(dvh, self.incoming, self.remaining, 'Completed')
            self._checkDealResultsXml(resultXml, succeeded, failed, dvh, ret, retstr)

    def testCeqCUSIUPIUpdate(self):
        deal = CompleteBackloadAndNovateDeal(self.outgoing, self.incoming, self.remaining, self.OTC_SINGLE_NAME)['newdeal']
        pml = GetPMLAccept('123', deal['dealId'])
        with AssertAPIError(swig_pyapi.SWERR_InvalidPermissions):
            self.incoming.DealUpdate(deal['incoming'], pml)
        # FIXME: Should the subscriber really be using the incomings dvh below?
        with AssertAPIError(swig_pyapi.SWERR_UnknownDeal):
            self.subscriber.DealUpdate(deal['incoming'], pml)

if __name__ == "__main__":
    RunTestsIfEnabled()

