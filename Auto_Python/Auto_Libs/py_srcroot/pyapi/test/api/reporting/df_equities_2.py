"""API test script for Dodd Frank Equities """

from pyapi.swxml import Parse, ImportFragmentAfter
from reporting_base import *
from equities_base import *

deals = make_test_cases(
    fields=[ 'path', 'regime' ],
    cases=[
        ('{{sample_trades/valid/swdml/4.9/Equity_Index_Swap/EIS_2004_SnP500_USDSett.xml.swdml.xml}}', 'DF'),
        ('{{sample_trades/valid/swdml/4.9/Index_Dividend_Swap/4.9_IDS_AmericasPrivate.xml.swdml.xml}}', 'DF'),
        ('{{sample_trades/valid/swdml/4.9/Equity_Index_Option/4.9_EIO_Eligible_For_Reporting.xml.swdml.xml}}', 'DF ODRF')
        ])

class TestEquitiesDF_2(EquitiesReportingBase):

    community_id = 8
    users_config = {
        'mcas': ['Equity Index Swap', 'Equity Index Dividend Swap', 'Equity Index Option'],
        'equities_reporting_les': True,
    }
    users = {'sender':     'bankAdapi1',
             'receiver':   'bankBdapi1',
             'incoming' : 'bankCdapi1'}

    swdmlVersion = swig_pyapi.SWDML_4_9
    feeXml = payment(paymentDate(dateAdjustments(businessDayConvention='NotApplicable'), unadjustedDate='2013-10-13'),
                     paymentAmount(currency='GBP', amount=1234),
                     payerPartyReference={'href':'partyA'},
                     receiverPartyReference={'href':'partyB'},
                     paymentType='Novation').toxml()

    def GetReportMapping(self):
        return { 'CNN': 'Confirm New NovationTrade' }

    @gen_curried_tests(deal=deals, isPartial=[True, False], remainingInDF=[True, False], forceIncomingAffirmLast=[True, False])
    def testNovation(self, deal, isPartial, remainingInDF, forceIncomingAffirmLast):
        """ Test novation messages """
        path, regime = deal
        def getVenue(rt):
            return Venue('DF' if rt != 'CONF' else regime, 'CFTC', 'DTCC SDR')

        outgoing, remaining, incoming = self.sender, self.receiver, self.incoming
        outgoing.bic, remaining.bic, incoming.bic = 'A_EQRP', 'B_EQRP', 'C_EQRP'
        self.setRCP(outgoing, remaining)

        with SetDFData(self, rt='Yes if RCP', pet='Yes if RCP', conf='Yes if RCP'):
            oldDeal = CompleteDirectDeal(outgoing, remaining, path, **self.fnArgs())

        self.setIncomingRCP(outgoing, remaining, incoming, None)

        with SetDFData(self, rt='Do Not Report', pet='Yes if RCP', conf='Yes if RCP', lifecycle='Yes if RCP', fee='Yes if RCP',  everyESMA='Yes if ESMA'):
            delattr(remaining.pd, 'swPriceFormingEvent') # remaining cant set PFE/Fee reporting
            delattr(remaining.pd, 'swFeeDFReporting')
            remaining.reportingNew = remainingInDF
            remaining.voluntaryNew = remainingInDF
            for who in (outgoing, remaining, incoming):
                who.oldpd = who.pd
                who.pd = self.hackPrivateData

            # work in progress
            novData = CompleteNovationDeal(outgoing, incoming, remaining, (oldDeal['sender'], path), partial=isPartial, **self.fnArgsNov(outgoing, addFee=True, feeXml=self.feeXml, remainingAffirmWithChanges=forceIncomingAffirmLast))
            oldId, confId, newId = [novData[x]['dealId'] for x in ('olddeal', 'confirmation', 'newdeal')]

            for who in (outgoing, remaining):
                # Check the Novated trade reports
                petExpected = ['NTR'] if not isPartial else ['NTR','NNO']
                confExpected = ['NTR','NNO']
                for rt, expected in (('RT', ['NTR']), ('PET', petExpected), ('CONF', confExpected), ('STATE', [])):
                    self.assertDFReportingState(who, oldId, expected, rt, leFilter=(outgoing.bic,), matchTradeId=True, venue=getVenue(rt), skipNotifications=True)

                # Check the Fee reports
                # In DF, we expect RT NEW NOVATIONFEE for the fee
                for rt, exp in (('RT', ['NNF']), ('PET', []), ('CONF', []), ('STATE', [])):
                    expected = exp if who == outgoing else []
                    self.assertDFReportingState(who, confId, expected, rt, matchTradeId=True, venue=getVenue(rt), facets=['NovFee'])
                self.assertESMAReportingState(who, confId, [], 'STATE', facets=['NovFee'])

                # Check the New Novated trade reports
                rtExpected = []
                petExpected = ['NNT'] if remainingInDF else []
                confExpected = ['NNT'] if remainingInDF else []
                odrfExpected = ['CNN'] if remainingInDF == False and regime == "DF ODRF" else []
                for rt, exp in (('RT', rtExpected), ('PET', petExpected), ('CONF', confExpected), ('STATE', [])):
                    expected = exp if who == remaining else []
                    self.assertDFReportingState(who, newId, expected, rt, matchTradeId=True, venue=getVenue(rt))
#                print newId
                if who == remaining:
                    self.assertBilateralLEReportingState(incoming, remaining, newId, odrfExpected, True, Venue('ODRF', 'Equity', 'DTCC GTR'))

                self.assertESMAReportingState(who, oldId, ['NTR'] if isPartial and (who == outgoing or forceIncomingAffirmLast) else [], 'STATE:PTC')
                self.assertESMAReportingState(who, oldId, ['NTR'] if isPartial else ['NEX'], 'STATE:CONF')
            self.assertESMAReportingState(incoming, newId, ['NTR'], 'STATE:PTC')
            self.assertESMAReportingState(incoming, newId, ['NTR'], 'STATE:CONF')

            for who in (outgoing, remaining, incoming):
                who.pd = who.oldpd

if __name__ == "__main__":
    RunTestsIfEnabled()

