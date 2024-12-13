"""API test script for Credit ESMA"""

from reporting_base import *
from credit_base import *
from pyapi.swxml import *
from pyapi.deal import CompleteSubmittedDeal
from pyapi.mwxml.mwswAllocations import *

cases = make_test_cases(
    fields=[  'Sender',  'Receiver' ],
    cases=[ ( 'A_REP',  'B_REP' ),
            ( 'A_REP',  'B1' ),
            ( 'A1',      'B1' ),
            ( 'A1',      'B_REP' )])

alloc_cases = make_test_cases(
      fields=[  'Sender', 'Snd/child', 'Receiver', 'Rec/child', 'Reported', 'ChildReported'],
      cases=[ ( 'A_REP',  'A_CRES',    'B_REP',    'B_CRES',     True,       True  ),
              ( 'A_REP',  'A1',        'B_REP',    'B1',         True,       False ),
              ( 'A1',     'A_CRES',    'B1',       'B_CRES',     False,      True ),
              ( 'A1',     'A1',        'B1',       'B1',         False,      False ) ])

deals = make_test_cases(
    fields=[ 'path', 'regime' ],
    cases=[
        ('{{sample_trades/valid/swdml/4.9/CDS_Index/CDSIndexTranche_iTraxx_Asia_ex-Japan_Series_Number_2_Version_1.xml.swdml.xml}}', 'ESMA'),
        ('{{sample_trades/valid/swdml/4.9/CDS_Matrix/CDSMatrix_StandardJapanCorporate_5Y_WithCalcAgentCenter.xml.swdml.xml}}', 'ESMA'),
        ('{{sample_trades/valid/swdml/4.9/CDS_Master/CDSMaster_StandardNorthAmericanCorporate_WithAddTerm.xml.swdml.xml}}', 'ESMA')
        ])

class TestESCredit2(CreditReportingBase):

    community_id = 142
    users_config = {
        'permissions': ['SingleSidedDeal.Trade'],
        'mcas': ['CDS Index', 'CDS Master', 'CDS Matrix'],
        'credit_reporting_les': True
    }
    users = {'sender':       'bankAdapi1',
             'receiver':     'bankBdapi1',
             'receiver_ss' : 'singlesidedAssu1'}

    swdmlVersion = swig_pyapi.SWDML_4_9

    def getAllocations(self, receiverChildLE, senderChildLE):
        block_rcp = 'partyA' if self.sender.reporting else 'partyB'
        block_usi = self._generateUSI()
        return [{'payerLE': receiverChildLE, 'receiverLE': senderChildLE,
                 'reporting':  swAllocationReportingDetails(swUniqueTransactionId('101ABCDEFG', block_usi),
                                                            swObligatoryReporting=True,
                                                            swReportingCounterpartyReference={'href':block_rcp})} for i in xrange(2)]

    def waitForChild(self, deal):
        return self.sender.waitFor({'contractState': 'New-Allocation',
                                    'newStateStr': 'Released', 'swAllocatedParentTradeId': deal['dealId']})

    def assertChildESMAReports(self, dealId, dvh, sender, senderChildLE, receiver, receiverChildLE):
        for who, childLE in ((sender, senderChildLE), (receiver, receiverChildLE)):
            if who.singleSided :
                continue
            # For ESMA the allocation children are "CONF" PTC reported if reporting preferences say so
            self.assertESMAReportingState(who, dealId, ['NTR'] if self.isESMAObligated(childLE) else [], 'STATE:PTC', childLE)

    @gen_curried_tests(case=alloc_cases)
    def testAllocation(self, case):
        """Test allocation scenarios for ESMA"""
        path = '{{sample_trades/valid/swdml/4.9/CDS_Index/CDSIndexTranche_iTraxx_Asia_ex-Japan_Series_Number_2_Version_1.xml.swdml.xml}}'

        self.sender.bic, senderChildLE, self.receiver.bic, receiverChildLE, isReported, childReported = case

        prefix = self.community_prefix
        senderChildLE, receiverChildLE = prefix + 'BK' + senderChildLE, prefix + 'BK' + receiverChildLE
        self.setRCP(self.sender, self.receiver)

        # Create an allocated deal, two splits (one only errs...)
        allocations = self.getAllocations(receiverChildLE, senderChildLE)

        with SetDFData(self, ptcESMA='Yes if ESMA', confESMA='Do Not Report'):

            # only ESMA is required
            self.DFINFO.swReportingRegimeInformation.swObligatoryReporting = False
            del self.sender.pd.swDFReporting.swRegulatoryReportable
            del self.receiver.pd.swDFReporting.swRegulatoryReportable

            extArgs = self.extArgs({'allocations':allocations})
            deal = CompleteDirectDeal(self.sender, self.receiver, path, **extArgs)

            # Wait for the child deal to be created before checking the reporting status,
            # to ensure the async allocation has completed.
            n = self.waitForChild(deal)
            # Check the parent.
            for who in (self.sender, self.receiver):
                ## For ESMA, the block trade is PTC|CONF NEW TRADE reported.
                expectedPTC = []
                if who.isVisible() and who == self.sender:
                    expectedPTC = ['NTR', 'NTR']
                elif who.isVisible():
                    expectedPTC = ['NTR']

                self.assertESMAReportingState(who, deal['dealId'], expectedPTC, 'STATE:PTC')
                self.assertESMAReportingState(who, deal['dealId'], [], 'STATE:CONF')

            # Check the child
            #self.sender.bic, self.receiver.bic = case
            #self.setRCP(self.sender, self.receiver)
            args = (n['dealId'], n['dvh'], self.sender, senderChildLE, self.receiver, receiverChildLE )
            self.assertChildESMAReports(*args)

if __name__ == "__main__":
    RunTestsIfEnabled()
