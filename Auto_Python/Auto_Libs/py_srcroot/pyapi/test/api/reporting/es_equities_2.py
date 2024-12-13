"""API test script for ESMA Equities """

from pyapi.mwxml.mwcancellation import cancellation
from pyapi.mwxml.mwDealInfoQuery import *
from pyapi.swxml import Parse, GetValue, SetValue, GeneratePositionChangeXML, GetAttribute, GetNode
from pyapi.mwxml.mwExercise import GetEquityExerciseXml
from pyapi.mwxml.mwadditionalPayment import MakeAdditionalPayment
from pyapi.mwxml.mwExit import Exit
from pyapi.deal import CompleteBrokeredDeal
from pyapi.mwxml.mwswBusinessConductDetails import *
from pyapi.mwxml.mwswAllocations import *
from reporting_base import *
from equities_base import *

cases = make_test_cases(
    fields=[  'Sender', 'Receiver' ],
    cases=[ ( 'A1',     'B1' ),
            ( 'A1',     'B_EQRP' ),
            ( 'A_EQRP', 'B1' ),
            ( 'A_EQRP', 'B_EQRP' )])

deals = make_test_cases(
    fields=[ 'path', 'regime' ],
    cases=[
        ('{{sample_trades/valid/swbml/4.9/Equity_Index_Option/EIO_JPY_2008_Cash.xml.swbml.xml}}', 'ESMA'),
        ('{{sample_trades/valid/swbml/4.9/Equity_Share_Option/ESOAmericaEquityShareOptionwithSettlementElection.xml.swbml.xml}}', 'ESMA'),
        ('{{sample_trades/valid/swbml/4.9/Index_Variance_Swap/VAR_NonDeliverableWithOverriddenSettlementDays.xml.swbml.xml}}', 'ESMA')
        ])

class TestEquitiesES_2(EquitiesReportingBase):

    community_id = 137
    users_config = {
        'permissions': ['SingleSidedDeal.Trade'],
        'mcas': ['Equity Index Swap', 'Equity Share Swap',
                 'Equity Index Variance Swap', 'Equity Share Variance Swap',
                 'Equity Index Variance Option', 'Equity Share Variance Option',
                 'Equity Index Dividend Swap', 'Equity Share Dividend Swap',
                 'Equity Index Option', 'Equity Share Option'],
        'equities_reporting_les': True,
    }
    users = { 'broker'       : 'brokerAbr1',
              'receiverA'    : 'bankAdapi1',
              'receiverB'    : 'bankBdapi1' }

    swdmlVersion = swig_pyapi.SWDML_4_9

    def fnArgs(self, makeId=True, addUSI=True, addESMAUTI=True, addHKMAUTI=False, addJFSAUTI=False,
               venues=[DF], acceptAffirm=False, order=[], regulatoryReportable=True):
        """ Replace the DF reporting info in the completed deal with the correct values we wish to test """
        regimeInfo = self.regimeInfo(makeId, addUSI, addESMAUTI, addHKMAUTI, addJFSAUTI, venues)
        return {'affirmWithSwdml': lambda who, dvh, swdml: self.ReplaceDFInfo(who, swdml, regimeInfo, regulatoryReportable),
                'swdmlVersion': swig_pyapi.SWDML_4_9,
                'acceptAffirm': acceptAffirm,
                'order': order}

    def assertNoESMAReports(self, who, dealId):
        for rt in ['STATE:PTC', 'STATE:CONF']:
            self.assertEqual(self.getReportHistory(who, dealId, ESMA, rt), [])

    @gen_curried_tests(case=cases, deal=deals)
    def testBrokered(self, case, deal):
        """ Test submitting a brokered deal for all dealer LE combinations """

        path, regime = deal
        self.receiverA.bic, self.receiverB.bic = case
        self.setRCP(self.receiverA, self.receiverB)
        with SetDFData(self, every='Do Not Report', everyESMA='Yes if ESMA', brokered=True, regulatoryReportable=False):
            deal = CompleteBrokeredDeal(self.broker, self.receiverA, self.receiverB, path,
                                        **self.fnArgs(makeId=False, acceptAffirm=True,
                                                      addESMAUTI=False, addHKMAUTI=False, addJFSAUTI=False,
                                                      venues=[ESMA], regulatoryReportable=False))

            for who in (self.receiverA, self.receiverB):
                #FIXME Restore when clash between 40185/40433 is resolved
                #self.assertESMAReportingState(who, deal['dealId'], [] if who.isVisible() else [], 'STATE:PTC')
                self.assertESMAReportingState(who, deal['dealId'], ['NTR'] if who.isVisible() else [], 'STATE:CONF')

            # Broker should not be able to see any reports he did not make
            self.assertNoESMAReports(self.broker, deal['dealId'])

if __name__ == "__main__":
    RunTestsIfEnabled()
