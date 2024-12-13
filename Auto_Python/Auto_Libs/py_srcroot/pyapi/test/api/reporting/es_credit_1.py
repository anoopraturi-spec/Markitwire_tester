"""API test script for Credit ESMA"""

from reporting_base import *
from credit_base import *
from pyapi.swxml import *
from pyapi.deal import CompleteSubmittedDeal

cases = make_test_cases(
    fields=[  'Sender',  'Receiver' ],
    cases=[ ( 'A_REP',  'B_REP' ),
            ( 'A_REP',  'B1' ),
            ( 'A1',      'B1' ),
            ( 'A1',      'B_REP' )])

deals = make_test_cases(
    fields=[ 'path', 'regime' ],
    cases=[
        ('{{sample_trades/valid/swdml/4.9/CDS_Index/CDSIndexTranche_iTraxx_Asia_ex-Japan_Series_Number_2_Version_1.xml.swdml.xml}}', 'ESMA'),
        ('{{sample_trades/valid/swdml/4.9/CDS_Matrix/CDSMatrix_StandardJapanCorporate_5Y_WithCalcAgentCenter.xml.swdml.xml}}', 'ESMA'),
        ('{{sample_trades/valid/swdml/4.9/CDS_Master/CDSMaster_StandardNorthAmericanCorporate_WithAddTerm.xml.swdml.xml}}', 'ESMA')
        ])

class TestESCredit1(CreditReportingBase):

    community_id = 140
    users_config = {
        'permissions': ['SingleSidedDeal.Trade'],
        'mcas': ['CDS Index', 'CDS Master', 'CDS Matrix'],
        'reporting_les': True
    }
    users = {'sender':       'bankAdapi1',
             'receiver':     'bankBdapi1',
             'receiver_ss' : 'singlesidedAssu1'}

    swdmlVersion = swig_pyapi.SWDML_4_9

    @gen_curried_tests(deal=deals, case=cases, affirmBackWithChanges=(False, True), withdraw=(False,True))
    def testDirect(self, deal, case, affirmBackWithChanges, withdraw):
        """ Test submision of direct deal creates the expected reports """
        path, regime = deal

        self.sender.bic, self.receiver.bic = case
        self.setRCP(self.sender, self.receiver)

        with SetDFData(self, ptcESMA='Yes if ESMA', confESMA='Do Not Report',):

            def affirmWithSwdml(who, dvh, swdml):
                if affirmBackWithChanges == True and who == self.receiver:
                    swdml = SetValue(swdml, '//swml:trade/swml:creditDefaultSwap/swml:protectionTerms//swml:amount', 12345678)
                return swdml

            # only ESMA is required
            self.DFINFO.swReportingRegimeInformation.swObligatoryReporting = False
            del self.sender.pd.swDFReporting.swRegulatoryReportable
            del self.receiver.pd.swDFReporting.swRegulatoryReportable

            # submit direct deal, withdraw first if necessary
            if withdraw:
                withdrawnDeal = CompleteDirectDeal(self.sender, self.receiver, path, submitOnly=True, **self.fnArgs(venues=[DF, ESMA]))
                withdrawnDeal['sender'] = self.sender.DealWithdraw(withdrawnDeal['sender'])

            deal = CompleteDirectDeal(self.sender, self.receiver, path, affirmWithSwdml=affirmWithSwdml, **self.fnArgs(venues=[DF, ESMA]))

            swdml = self.sender.DealGetSWDML(swig_pyapi.SWML_RECOMMENDED, deal['sender'])
            productType = GetValue(swdml, '//swml:swProductType')

            for who in (self.sender, self.receiver):
                if withdraw and who == self.sender:
                    reportingPTC = True if who.isVisible() else False
                    reportingCONF = False
                    expected = ['NTR','CTR']
                    self.assertESMAReportingState(who, withdrawnDeal['dealId'], expected if reportingPTC else [], 'STATE:PTC')
                    self.assertESMAReportingState(who, withdrawnDeal['dealId'], expected if reportingCONF else [], 'STATE:CONF')
                    expectedPTC = ['NTR','NTR']
                else:
                    expectedPTC = ['NTR','NTR'] if (who == self.sender or affirmBackWithChanges) else ['NTR']

                reportingPTC = True if who.isVisible() and (who == self.sender or affirmBackWithChanges) else False

                self.assertESMAReportingState(who, deal['dealId'], expectedPTC if who.isVisible() else [], 'STATE:PTC')
                self.assertESMAReportingState(who, deal['dealId'], [], 'STATE:CONF')

    @gen_curried_tests(deal=deals)
    def testRemoveJurisdiction(self, deal):
        """Remove jurisdiction on first major."""

        path, regime = deal
        self.sender.bic, self.receiver.bic = 'A_REP', 'B1'
        self.setRCP(self.sender, self.receiver)

        with SetDFData(self, ptcESMA='Yes if ESMA', confESMA='Do Not Report'):

            # only ESMA is required
            self.DFINFO.swReportingRegimeInformation.swObligatoryReporting = False
            del self.sender.pd.swDFReporting.swRegulatoryReportable
            del self.receiver.pd.swDFReporting.swRegulatoryReportable

            deal = CompleteDirectDeal(self.sender, self.receiver, path, **self.extArgs({'submitOnly': True}))

            deal['receiver'] = self.receiver.DealPickup(deal['receiver'], self.receiver.pd)
            swdml = self.receiver.DealGetSWDML(swig_pyapi.SWDML_4_9, deal['receiver'])
            swdml = SetValue(swdml, '//swml:trade/swml:creditDefaultSwap/swml:protectionTerms//swml:amount', 12345678)

            deal['receiver'] = self.receiver.DealAffirm(deal['receiver'], swdml, self.receiver.pd, 'pyapi affirm')

            deal['sender'] = self.sender.waitFor({'dealId': deal['dealId'], 'newState': swig_pyapi.SWDS_AwaitingMyAction})['dvh']
            self.sender.pd.swDFReporting.swRegulatoryReportable = False
            self.sender.pd.swPriceFormingEvent =  False
            self.sender.pd.swESMAReporting.swObligatoryReporting = False

            deal['sender'] = self.sender.DealAffirm(deal['sender'], '', self.sender.pd, 'affirming without jur')

            self.assertESMAReportingState(self.sender, deal['dealId'], ['NTR', 'NEX' ], 'STATE:PTC')
            self.assertESMAReportingState(self.sender, deal['dealId'], [], 'STATE:CONF')

    @gen_curried_tests(deal=deals)
    def testSingleSided(self, deal):
        """Test single sided deal """
        path, regime = deal

        self.receiver.bic, self.receiver_ss.bic = 'B_REP', 'A_REP'
        self.setRCP(self.receiver, self.receiver_ss)

        with SetDFData(self, ptcESMA='Yes if ESMA', confESMA='Do Not Report'):

            # only ESMA is required
            self.DFINFO.swReportingRegimeInformation.swObligatoryReporting = False
            del self.receiver.pd.swDFReporting.swRegulatoryReportable
            del self.receiver_ss.pd.swDFReporting.swRegulatoryReportable

            # OPC set by default
            deal = CompleteDirectDeal(self.receiver, self.receiver_ss, path, **self.extArgs({'override': SetManualConf}))

            # two PTCs on initial affirm, the second one - because Off Platform Confirmed is Electronic - is analagous to a "STATE:CONF"
            self.assertESMAReportingState(self.receiver, deal['dealId'], ['NTR','NTR'], 'STATE:PTC')
            self.assertESMAReportingState(self.receiver, deal['dealId'], [], 'STATE:CONF')

if __name__ == "__main__":
    RunTestsIfEnabled()
