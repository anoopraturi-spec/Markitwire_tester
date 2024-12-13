"""API test script for Credit DF"""

import copy
from lxml import objectify
from reporting_base import *
from credit_base import *
from pyapi.swxml import *
from pyapi.mwxml.mwsharedxml import novationExecutionUniqueTransactionId
from pyapi.mwxml.mwswTradeEventReportingDetails import *

class TestDFCredit3(CreditReportingBase):

    community_id = 5
    users_config = {
        'permissions': ['ViewAllLEs', 'AddressBook.ExternallyVisible', 'ViewNovationsTracker',
                        'RetrieveData', 'Trade.ZeroCouponIRS', 'ReportingJFSATab.NoJurisdiction',
                        'ReportingJFSATab.NoReportingPreference'],
        'permissions_roles': ['AllNovationsSubRole', 'NovateSubRole', 'DealSinkSysRole', 'DealerAPISysRole',
                              'BreakOverrideSubRole', 'ClearingHouseSysRole', 'ClearSubRole'],
        'credit_reporting_les': True,
        'num_banks_le': 2,
        'ai_users': ['incoming_ai']
    }
    users = {'outgoing':    'bankAdapi1',
             'incoming':    'bankBdapi1',
             'incoming_ai': 'bankBdapi2',
             'remaining':   'bankCdapi1',
             'remaining2':  'bankCdapi2'}

    def _generateAndInstallUSI(self, rcp):
        usi = swUniqueTransactionId('111ABCDEFG', self._generateUSI())
        self.DFINFO.swReportingRegimeInformation.swReportingCounterpartyReference = {'href': rcp}
        self.DFINFO.swReportingRegimeInformation.swUniqueTransactionId.swIssuer = usi.swIssuer
        self.DFINFO.swReportingRegimeInformation.swUniqueTransactionId.swTradeId = usi.swTradeId
        return usi

    def testCEqCDFFeeUSINugatory(self):
        """ create a C=C backload, EE affirms with new Fee USI, RP affirms, Everyone releases """
        self.outgoing.bic, self.incoming.bic = 'A1', 'B_CREP'
        self.remaining.bic, self.remaining2.bic = 'C_CREP', 'C2'
        self.setRCP(self.outgoing, self.remaining)
        usi = self._generateAndInstallUSI('partyA')
        fee_usi = swUniqueTransactionId('103EENEWEE', usi.swTradeId[:-3] + 'EEE')

        with SetDFData(self, rt='Do Not Report', pfe=False):
            # fee trade USI - this also needs to go into extra fields! doesn't currently work - C=C does not call API_SetNovationAttributes
            details = swTradeEventReportingDetails(DF_GetRegimeInfo(usi.swTradeId, True))
            self.DFINFO.swNovationFeeTradeReportingDetails = details
            self.DFINFO.swNewNovatedTradeReportingDetails = copy.deepcopy(details)
            rri = self.DFINFO.swNewNovatedTradeReportingDetails.swReportingRegimeInformation
            rri.swReportingCounterpartyReference = {'href': 'partyB'}
            feeUSI = novationExecutionUniqueTransactionId(fee_usi.swIssuer, fee_usi.swTradeId)

            # OR submits the deal
            def affirmWithSwdml(who, dvh, swdml):
                # EE picks up and affirms with DF changes
                if who != self.incoming: return swdml

                dom = objectify.fromstring(swdml)
                # check the schema location is specific to C=C (MWDEV-32987)
                schemaLoc = dom.attrib["{http://www.w3.org/2001/XMLSchema-instance}schemaLocation"]
                self.assertEqual(schemaLoc, "http://www.fpml.org/2010/FpML-4-9 swdml-nc-cd-main-4-9.xsd")

                # the good fee EE shared data
                path = '//swml:swTradeEventReportingDetails/swml:swReportingRegimeInformation'
                return ImportFragmentAfter(swdml, path, feeUSI, namespace='swml')
            novData = self._CompleteCEqCDeal(self.OTC_INDEX_SWAPTION, affirmWithSwdml=affirmWithSwdml)
            del self.DFINFO.swNovationFeeTradeReportingDetails
            del self.DFINFO.swNewNovatedTradeReportingDetails

            # check the fee made it into the final OR version
            swml = self.outgoing.DealGetSWML(swig_pyapi.SWML_RECOMMENDED, novData['confirmation']['outgoing'])
            self.assertEqual(getUSI(swml, 'swNovationFeeTradeReportingDetails'), feeUSI)

    @gen_curried_tests(leHasAutoUSI=[False, True])
    def testCEqCDFBlankFee(self, leHasAutoUSI):
        """ Complete a C=C backload with a blank fee.
         - leHasAutoUSI=True:  test that sending a blank fee USI does not get overridden by LE config
         - leHasAutoUSI=False: test that fee USI is not mandatory"""
        self.outgoing.bic = 'A1'
        self.incoming.bic = 'B_DREP' if leHasAutoUSI else 'B_CREP'
        self.remaining.bic, self.remaining2.bic = 'C_CREP', 'C2'

        self.setRCP(self.remaining, self.outgoing)
        usi = self._generateAndInstallUSI('partyC')

        with SetDFData(self, rt='Do Not Report', pfe=False):
            self.DFINFO.swNewNovatedTradeReportingDetails = swTradeEventReportingDetails(DF_GetRegimeInfo(usi.swTradeId, True))
            rri = self.DFINFO.swNewNovatedTradeReportingDetails.swReportingRegimeInformation
            rri.swReportingCounterpartyReference = {'href': 'partyC'}

            # OR submits the deal
            novData = self._CompleteCEqCDeal(self.OTC_INDEX_SWAPTION)
            del self.DFINFO.swNewNovatedTradeReportingDetails

            # check the fee is still blank
            swml = self.outgoing.DealGetSWML(swig_pyapi.SWML_RECOMMENDED, novData['olddeal']['outgoing'])
            # make sure the fee usi and namespace are blank
            key_base = '//swml:swNovationFeeTradeReportingDetails/swml:swReportingRegimeInformation/swml:swUniqueTransactionId'
            self.assertFalse(HasNode(swml, key_base+'/swml:swIssuer'))
            self.assertFalse(HasNode(swml, key_base+'/swml:swTradeId'))

    def _sendDetailTrade(self, usi):
        # create the detail trade
        self.outgoing.bic, self.incoming.bic = 'A1', 'B_CREP'
        self.remaining.bic, self.remaining2.bic = 'C_CREP', 'C2'
        self.setRCP(self.outgoing, self.remaining)
        with SetDFData(self, rt='Do Not Report', pfe=False):
            self.DFINFO.set(DF_GetRegimeInfo(self._generateUSI(), True, 'partyA'))
            regime_b = DF_GetRegimeInfo(self._generateUSI(), True, 'partyB')
            self.DFINFO.swNewNovatedTradeReportingDetails = swTradeEventReportingDetails(regime_b)
            novUSI = novationExecutionUniqueTransactionId(usi.swIssuer, usi.swTradeId)

            def affirmWithSwdml(who, dvh, swdml):
                if who != self.incoming: return swdml
                # set the fee USI
                xpath = '//swml:swTradeEventReportingDetails/swml:swReportingRegimeInformation[swml:swJurisdiction="DoddFrank"]'
                return ImportFragmentAfter(swdml, xpath, novUSI, namespace='swml')

            # OR submits the deal with blank fee usi
            novData = self._CompleteCEqCDeal(self.OTC_INDEX_SWAPTION, affirmWithSwdml=affirmWithSwdml)

            # check the fee made it into the final OR version
            swml = self.outgoing.DealGetSWML(swig_pyapi.SWML_RECOMMENDED, novData['olddeal']['outgoing'])
            self.assertEqual(getUSI(swml, 'swNovationFeeTradeReportingDetails'), novUSI)

    def testCEqCDFFeeUSINoClash(self):
        """
        create C=C detail, EE affirms with Fee USI=X, create a C=C summary with USI=X, check equal
        USIs don't clash
        """
        # the usi and namespace we will use to test the clash
        usi = swUniqueTransactionId('111ABCDEFG', self._generateUSI())
        self.usi = usi.swTradeId

        # send a detail trade and set the fee USI
        self._sendDetailTrade(usi)

        outgoing, incoming, remaining = self.outgoing, self.incoming_ai, self.remaining
        outgoing.bic, incoming.bic, remaining.bic = 'A1', 'B_CREP', 'C1'
        self.setRCP(incoming, outgoing)

        # create the summary trade, this should not clash with the first detail trade
        with SetDFData(self, rt='Yes if RCP'):
            self.DFINFO.swReportingRegimeInformation = DF_GetRegimeInfo(usi.swTradeId, True, 'partyA')
            self.DFINFO.swReportingRegimeInformation.swUniqueTransactionId.swIssuer = usi.swIssuer
            override = lambda swdml: self._mungeFn(swdml, self._generateNotional(), True)
            kwargs = self.extArgs({'override': override}, makeId=False)
            summary_deal = CompleteOTCSDeal(incoming, outgoing, remaining, self.OTCS_INDEX_INTERNAL, **kwargs)

            # check the USI made it into the final version
            swml = incoming.DealGetSWML(swig_pyapi.SWML_RECOMMENDED, summary_deal['sender'])
            self.assertEqual(getUSI(swml, 'DoddFrank'), usi)

        # send a second detail trade and set the fee USI. this should not clash with either of the previous 2 USIs
        self._sendDetailTrade(usi)

        # withdraw the summary trade to keep things tidy
        incoming.MatchDelete(summary_deal['sender'])

    def testCEqCPullThenAffirm(self):
        """ create a C=C backload, pull it, then affirm """
        self.outgoing.bic, self.incoming.bic = 'A1', 'B_CREP'
        self.remaining.bic = 'C_CREP'
        self.setRCP(self.outgoing, self.remaining)
        self.DFINFO.swReportingRegimeInformation.swReportingCounterpartyReference = {'href': 'partyA'}

        def override(swdml):
            df_base = "//swml:swTradeEventReportingDetails/swml:"
            swdml = SetValue(swdml, df_base+"swPriceNotation", "") #creates node if not present in original SWDML
            swdml = SetValue(swdml, df_base+"swPriceNotation/swml:swUnit", "Percentage")
            swdml = SetValue(swdml, df_base+"swPriceNotation/swml:swAmount", "55")
            return swdml

        with SetDFData(self, rt='Do Not Report'):
            kwargs = self.extArgs({'override': override, 'submitOnly':True})
            deal = CompleteBackloadAndNovateDeal(self.outgoing, self.incoming, self.remaining, self.OTC_INDEX_SWAPTION, **kwargs)
            dvh = self.outgoing.DealPull(deal['confirmation']['outgoing'])
            dvh = self.outgoing.DealAffirm(dvh, '', PrivateData(), '')

if __name__ == "__main__":
    RunTestsIfEnabled()

