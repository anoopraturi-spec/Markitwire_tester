from rates_gtr import *
import argparse
import os.path
import fnmatch
from pyapi.mwxml.mwcancellation import cancellation
from pyapi.mwxml.mwswAllocations import *
from pyapi.mwxml.mwcancellationFee import MakeCancellationFee
from pyapi import swxml

paths = ['{{sample_trades/valid/swdml/4.2/SingleCurrencyInterestRateSwap/o_STUB_FLOAT_ONLY.xml.swdml.xml}}']

hkmaCases = make_test_cases(
        fields=[  'Sender', 'Receiver' ],
        cases=[ ( 'A_REP',  'B_REP' ), # NB: Must be first case
                ( 'A_HKRS', 'B_HKRS' ),
                ( 'A_HKEX', 'B_HKRS' ),
                ( 'A_HKUTI','B_HKRS' ),
                ( 'A_HKRS', 'B_HKDIR' ),
                ( 'A_HKDIR','B_HKRS' ),
                ( 'A_HKDIR','B_HKDIR' ),
                ( 'A_HKRS', 'B_HKUTI' ) ])

hkmaAmendCases = make_test_cases(
        fields=[  'Sender', 'Receiver' ],
        cases=[ ( 'A_HKEX', 'B_HKRS' ),
                ( 'A_HKRS', 'B_HKEX' ) ])

hkCases = [ ( 'A_HKDIR', 'B_HKRS' ),
            ( 'A_HKRS', 'B_HKDIR' ),
            ( 'A_HKDIR', 'B_HKDIR' )]

usiCopyCases = make_test_cases(
        fields=[  'Sender',  'Receiver' ],
        cases=[ ( 'A_RCP',   'B1' ),
                ( 'A_HKDIR', 'B_HKDIR') ])

clearing_cases=[
            ( 'A_REP',  'B_REP',   'A_REP',  True,       True,        True  ),
            ( 'A_REP',  'B1',      'A_REP',  False,      True,        False ),
            ( 'A_REP',  'B_REP',   'LEA1',   False,      False,       False ) ]

def glob_rates_trades(path):
    if os.path.isdir(path):
        for root, dirnames, filenames in os.walk(path):
            for filename in fnmatch.filter(filenames, '*.swdml.xml'):
                yield os.path.join(root, filename)
    else:
        assert os.path.isfile(path) and os.path.exists(path)
        yield path

if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('-t', '--use-trades', type=str, action='store', default='')
    parser.add_argument('-n', '--no-le-permutations', action='store_true', default=False)
    args, remaining = parser.parse_known_args()
    sys.argv = sys.argv[:1] + remaining
    if args.use_trades:
        paths = ['{{%s}}' % path for path in glob_rates_trades(args.use_trades)]
    if args.no_le_permutations:
        hkmaCases = hkmaCases[:1]
        hkmaAmendCases = hkmaAmendCases[:1]


class TestRatesGTR_11(RatesReportingBase):

    community_id = 135
    users_config = {
        'reporting_les': True,
        #'permissions': ['ViewNonPickedUpTrades', 'PreSendTransfer.AmendCancel', 'Clear'],
        'permissions': ['Clear',
                        'Trade.Exercise',
                        'Trade.OutsideNovate',
                        'OneStepPhysicalExercise'],
        'participant_attributes': {'GTRReportable': 'T',
                                   'AllowsActionOnClearedTrade': 'Both'},
    }
    users = { 'sender'      : 'bankAdapi1',
              'receiver'    : 'bankBdapi1',
              'receiver2'   : 'bankBdapi2',
              'incoming'    : 'bankCdapi1',
              'clearer'     : 'clearinghouseAch1' }

    @gen_curried_tests(case=hkmaCases, amendCase=hkmaAmendCases, jurisdiction=['HKMA'], path=paths)
    def testHKMASWML(self, case, amendCase, jurisdiction, path):
        """HKMA sanity swml testing"""

        xpathPPRI = "//swml:swPrivateTradeEventReportingDetails/swml:swPartyReportingRegimeInformation[swml:swJurisdiction='" + jurisdiction + "']"
        xpathPref = xpathPPRI + "/swml:swReportingSpecification[swml:swReportingPurpose='%s']/swml:swReportingInstruction"
        xpathUTIBase = "//swml:swReportingRegimeInformation[swml:swJurisdiction='" + jurisdiction + "']/swml:swUniqueTransactionId/swml:%s"

        def checkSWML(who, dvh, **kwargs):
            swml = Parse(who.DealGetSWML(swig_pyapi.SWML_4_2, dvh))
            isVisible = who.isVisible() and not \
                    (self.sender.isESMAExempt() or self.receiver.isESMAExempt()) and not \
                    (self.sender.isHKMAExempt() or self.receiver.isHKMAExempt()) and not \
                    (self.sender.isJFSAExempt() or self.receiver.isJFSAExempt())
            if isVisible:
                self.assertEqual(GetValue(swml, xpathPPRI + '/swml:swObligatoryReporting') , "true")
                self.assertEqual(GetValue(swml, xpathPref % 'PTC'), 'Yes if ' + jurisdiction)
                self.assertEqual(GetValue(swml, xpathPref % 'CONF'), 'Yes if ' + jurisdiction)
            else:
                self.assertFalse(HasNode(swml, xpathPPRI))

            return dvh

        def afterPickup(who, dvh, **kwargs):
            swml = Parse(who.DealGetSWML(swig_pyapi.SWML_4_2, dvh))
            if jurisdiction == 'HKMA' and not addHKMAUTI:
                self.assertEqual(HKMA_GLOBAL_UTI_NAMESPACE, GetValue(swml, xpathUTIBase % 'swIssuer'))
                self.assertEqual('MARKITWIRE' + GetValue(swml, '//swml:swHeader/swml:tradeId'), GetValue(swml, xpathUTIBase % 'swTradeId'))
            return dvh

        venues = [{'ESMA': ESMA, 'HKMA': HKMA, 'JFSA': JFSA}[jurisdiction]]
        self.sender.bic, self.receiver.bic = case
        self.setRCP(self.sender, self.receiver)
        with SetDFData(self, every="Do Not Report", regulatoryReportable=False,
                       everyESMA='Yes if ESMA' if jurisdiction == 'ESMA' else None,
                       everyHKMA='Yes if HKMA' if jurisdiction == 'HKMA' else None,
                       everyJFSA='Yes if JFSA' if jurisdiction == 'JFSA' else None, reportableHKMA=True if jurisdiction == 'HKMA' else False ):
            addESMAUTI = not self.sender.isESMAUTI() and not self.receiver.isESMAUTI()
            addHKMAUTI = not self.sender.isHKMAUTI() and not self.receiver.isHKMAUTI()
            addJFSAUTI = not self.sender.isJFSAUTI() and not self.receiver.isJFSAUTI()
            # due to new USI/UTI rules, we have to make sure that both UTIs are identical
            if addESMAUTI or addHKMAUTI or addJFSAUTI:
                addESMAUTI = True
                addHKMAUTI = True
                addJFSAUTI = True

            extArgs = self.extArgs({'afterPickup': afterPickup, 'afterRelease': checkSWML, 'submitOnly': False},
                                   addESMAUTI=addESMAUTI, addHKMAUTI=addHKMAUTI, addJFSAUTI=addJFSAUTI,
                                   venues=venues)
            deal = CompleteDirectDeal(self.sender, self.receiver, path, **extArgs)

        self.sender.bic, self.receiver.bic = amendCase
        self.setRCP(self.sender, self.receiver)
        with SetDFData(self, every="Do Not Report", regulatoryReportable=False,
                       everyESMA='Yes if ESMA' if jurisdiction == 'ESMA' else None,
                       everyHKMA='Yes if HKMA' if jurisdiction == 'HKMA' else None,
                       everyJFSA='Yes if JFSA' if jurisdiction == 'JFSA' else 'Do Not Report', reportableHKMA=True if jurisdiction == 'HKMA' else False ):
            extArgs = self.extArgs({'afterRelease': checkSWML, 'submitOnly': False}, makeId=False,
                                   addESMAUTI=False, addHKMAUTI=False, addJFSAUTI=False,
                                   venues=venues)
            CompleteAmendment(self.sender, self.receiver, deal['sender'], path, **extArgs)

    @gen_curried_tests(path=paths,case=hkCases)
    def testWithdraw(self,path,case):
        """ Test withdraw for HKMA """
        self.sender.bic, self.receiver.bic = case
        self.setRCP(self.sender, self.receiver)
        with SetDFData(self, every='Yes if RCP', everyESMA='Yes if ESMA', everyHKMA='Yes if HKMA', everyJFSA='Yes if JFSA', opv='Electronic', reportableHKMA=True):
            # A submits as RCP then withdraws
            deal = CompleteDirectDeal(self.sender, self.receiver, path, **self.extArgs({'submitOnly': True}))
            deal['receiver'] = self.receiver.DealPickup(deal['receiver'], self.receiver.pd)
            deal['receiver'] = self.receiver.DealWithdraw(deal['receiver'])
            deal['sender'] = self.sender.waitFor({'dealId':deal['dealId'], 'newStateStr':'Cancelled'})['dvh']
            deal['sender'] = self.sender.DealAcknowledge(deal['sender'])
            for rt in ['STATE:PTC', 'STATE:CONF']:
                self.assertHKMAReportingState(self.sender, deal['dealId'], ['NTR','CTR'] if rt == 'STATE:PTC' else [], rt)
                self.assertHKMAReportingState(self.receiver, deal['dealId'], [], rt)
                self.assertESMAReportingState(self.sender, deal['dealId'], ['NTR','CTR'] if rt == 'STATE:PTC' else [], rt)
                self.assertESMAReportingState(self.receiver, deal['dealId'], [], rt)
                self.assertJFSAReportingState(self.sender, deal['dealId'], ['NTR','CTR'] if rt == 'STATE:PTC' else [], rt)
                self.assertJFSAReportingState(self.receiver, deal['dealId'], [], rt)

    @gen_curried_tests(path=paths,case=hkCases)
    def testExit(self, path, case):
        """Test Exit for HKMA"""
        self.sender.bic, self.receiver.bic = case
        self.setRCP(self.sender, self.receiver)

        with SetDFData(self, every='Yes if RCP', everyESMA='Yes if ESMA', everyJFSA='Yes if JFSA',everyHKMA='Yes if HKMA',reportableHKMA=True):
            deal = CompleteDirectDeal(self.sender, self.receiver, path, **self.fnArgs())
        with SetDFData(self, every='Yes if RCP', everyESMA='Yes if ESMA', everyJFSA='Yes if JFSA',everyHKMA='Yes if HKMA', pfe=False, reportableHKMA=True):
            deal = CompleteExit(self.sender, self.receiver, deal['sender'], 'noreason', **self.fnArgs())
            # In DF, the original deal (major 1) sends RT|PET|CONF NEW TRADE.
            # The exit sends a STATE NEW EXIT - only once the deal goes to done.
            for who in (self.sender, self.receiver):
                self.assertDFReportingState(who, deal['dealId'], ['NTR'] if who.reporting else [], 'RT')
                for rt in ('PET','CONF'):
                    self.assertDFReportingState(who, deal['dealId'], ['NTR'] if who.reporting or who.voluntary else [], rt)
                expected =  ['NEX'] if who.reporting or who.voluntary else []
                self.assertDFReportingState(who, deal['dealId'], expected, 'STATE')
                self.assertESMAReportingState(who, deal['dealId'], ['NTR'] if who.isVisible() and who == self.sender else [], 'STATE:PTC')
                self.assertESMAReportingState(who, deal['dealId'], ['NTR', 'NEX'] if who.isVisible() else [], 'STATE:CONF')
                self.assertHKMAReportingState(who, deal['dealId'], ['NTR'] if who.isVisible() and who == self.sender else [], 'STATE:PTC')
                self.assertHKMAReportingState(who, deal['dealId'], ['NTR', 'NEX'] if who.isVisible() else [], 'STATE:CONF')

    @gen_curried_tests(path=paths, case=hkCases,amendCase=hkmaAmendCases)
    def testAmendErrorCorrection(self, path, case,amendCase):
        """Test amendment (ErrorCorrection) for all LE combinations.
           As ODRF treats all rates amends the same, only check DF reporting here"""
        # Error correction sends the same report types, transaction type and mode of the previous action.

        self.sender.bic, self.receiver.bic = case
        self.setRCP(self.sender, self.receiver)

        # Amendment of LE's/Amendment of economics (when case == amendCase)
        self.sender.bic, self.receiver.bic = case
        self.setRCP(self.sender, self.receiver)
        prefix = self.community_prefix
        self.sender.les = (prefix+'BK'+case[0], prefix+'BK'+amendCase[0])
        self.receiver.les = (prefix+'BK'+case[1], prefix+'BK'+amendCase[1])

        with SetDFData(self, every='Yes if RCP',everyHKMA='Yes if HKMA',reportableHKMA=True):
            deal = CompleteDirectDeal(self.sender, self.receiver, path, **self.fnArgs())
            # In DF, the original deal sends RT|PET|CONF NEW TRADE for the RCP
            for who in (self.sender, self.receiver):
                who.reportedInitial = who.reporting
                who.expected = {'RT':[], 'PET':[], 'CONF':[], 'STATE':[]}
                for rt in ('RT','PET','CONF'):
                    who.expected[rt] = ['NTR'] if who.reporting else []
        self.sender.bic, self.receiver.bic = amendCase
        self.setRCP(self.sender, self.receiver)
        with SetDFData(self, every='Yes if RCP',everyHKMA='Yes if HKMA',reportableHKMA=True):
            amendArgs = self.extArgs({'override': SetEC}, makeId=False)
            # Perform the error correction.
            deal = CompleteAmendment(self.sender, self.receiver, deal['sender'], path, **amendArgs)
            for who in (self.sender, self.receiver):
                for rt in ('RT','PET','CONF'):
                    who.expected[rt] += ['NTR'] if who.reporting else []
                if who.reportedInitial and not who.reporting:
                    who.expected['RT'] += ['CTR']

        for who in (self.sender, self.receiver):
            for rt in ('RT','PET','CONF','STATE'):
                self.assertDFReportingState(who, deal['dealId'], who.expected[rt], rt, who.les)
            #self.assertHKMAReportingState(who, deal['dealId'], ['NTR', 'NTR'] if who.isVisible() and who == self.sender else [], 'STATE:PTC')
            #self.assertHKMAReportingState(who, deal['dealId'], ['NTR', 'NTR', 'NGC'] if who.isVisible() else [], 'STATE:CONF')

        self.sender.bic, self.receiver.bic = case
        self.setRCP(self.sender, self.receiver)

        for who in (self.sender, self.receiver):
            del who.les, who.expected

    @gen_curried_tests(path=paths,case=hkCases)
    def testCancelBookedInError(self, path, case):
        """Test a direct deal which is then amended and cancelled as booked in error for HKMA"""
        self.sender.bic, self.receiver.bic = case
        self.setRCP(self.sender, self.receiver)

        cXml = cancellation(swCancellationType='BookedInError',
                            swModificationTradeDate='2012-01-24', swModificationEffectiveDate='2012-01-24')
        with SetDFData(self, every='Yes if RCP', everyESMA='Yes if ESMA', everyHKMA='Yes if HKMA', everyJFSA='Yes if JFSA',reportableHKMA=True):
            deal = CompleteDirectDeal(self.sender, self.receiver, path, **self.fnArgs())
            deal = CompleteAmendment(self.sender, self.receiver, deal['sender'], path, **self.fnArgs(makeId=False))
        with SetDFData(self, every='Yes if RCP', everyESMA='Yes if ESMA', everyHKMA='Yes if HKMA', everyJFSA='Yes if JFSA', pfe=None,reportableHKMA=True):
            deal = CompleteCancellation(self.sender, self.receiver, deal['sender'], cXml.toxml(), **self.fnArgs())

        for who in (self.sender, self.receiver):
            self.assertDFReportingState(who, deal['dealId'], ['NTR','CTR','NAM','CAM'] if who.reporting else [], 'RT')
            self.assertDFReportingState(who, deal['dealId'], ['NTR'] if who.reporting else [], 'PET')
            self.assertDFReportingState(who, deal['dealId'], ['NTR'] if who.reporting else [], 'CONF')
            expected = ['NAM','NAM','NEX'] if who.reporting else []
            if who.reporting and who != self.sender:
                expected = expected[1:]
            self.assertDFReportingState(who, deal['dealId'], expected, 'STATE')

            self.assertESMAReportingState(who, deal['dealId'], ['NTR', 'NTR'] if who.isVisible() and who == self.sender else [], 'STATE:PTC')
            self.assertESMAReportingState(who, deal['dealId'], ['NTR', 'NTR', 'NEX'] if who.isVisible() else [], 'STATE:CONF')
            self.assertHKMAReportingState(who, deal['dealId'], ['NTR', 'NTR'] if who.isVisible() and who == self.sender else [], 'STATE:PTC')
            self.assertHKMAReportingState(who, deal['dealId'], ['NTR', 'NTR', 'NEX'] if who.isVisible() else [], 'STATE:CONF')


    def getAllocations(self, receiverChildLE, senderChildLE):
        block_rcp = 'partyA' if self.sender.reporting else 'partyB'
        block_usi = self._generateUSI()
        return [{'payerLE': receiverChildLE, 'receiverLE': senderChildLE,
                 'reporting':  swAllocationReportingDetails(swUniqueTransactionId('101ABCDEFG', block_usi),
                                                            swObligatoryReporting=True,
                                                            swReportingCounterpartyReference={'href':block_rcp})}]

    def waitForChild(self, deal):
        return self.sender.waitFor({'contractState': 'New-Allocation',
                                    'newStateStr': 'Released', 'swAllocatedParentTradeId': deal['dealId']})

    def assertChildESMAReports(self, dealId, dvh, sender, senderChildLE, receiver, receiverChildLE):
        for who, childLE in ((sender, senderChildLE), (receiver, receiverChildLE)):
            if who.singleSided :
                continue
            # For ESMA the allocation children are CONF reported if reporting preferences say so
            self.assertESMAReportingState(who, dealId, [], 'STATE:PTC', childLE)
            self.assertESMAReportingState(who, dealId, ['NTR'] if who.isESMAObligated() else [], 'STATE:CONF', childLE)

    def assertChildHKMAReports(self, dealId, dvh, sender, senderChildLE, receiver, receiverChildLE):
        for who, childLE in ((sender, senderChildLE), (receiver, receiverChildLE)):
            if who.singleSided :
                continue
            # For HKMA the allocation children are CONF reported if reporting preferences say so
            self.assertHKMAReportingState(who, dealId, [], 'STATE:PTC', childLE)
            self.assertHKMAReportingState(who, dealId, ['NTR'] if who.isHKMAObligated() else [], 'STATE:CONF', childLE)

    @gen_curried_tests(path=paths, case=hkCases, numAmendments=[0, 1, 2])
    def testAllocation(self, path, case, numAmendments):
        """Test allocation scenarios for HKMA"""
        self.sender.bic, self.receiver.bic = case
        prefix = self.community_prefix
        #switched around due to how the getAllocations function uses them for Payer/Receiver
        senderChildLE, receiverChildLE = self.receiver.bic, self.sender.bic
        self.setRCP(self.sender, self.receiver)
        # 3 cases: 0=Direct to Allocated, 1=Direct->Amend to Allocated, 2=Direct->Amend->Amend to Allocated
        allocations = self.getAllocations(receiverChildLE, senderChildLE)
        with SetDFData(self, every='Do Not Report', everyESMA='Do Not Report', everyHKMA='Yes if HKMA', everyJFSA='Do Not Report', reportableHKMA=True):
            if numAmendments > 0:
                deal = CompleteDirectDeal(self.sender, self.receiver, path, **self.fnArgs())
                if numAmendments > 1:
                    # Perform an initial amendment to the economics before amending to allocated.
                    deal = CompleteAmendment(self.sender, self.receiver, deal['sender'], path, **self.fnArgs(makeId=False))
                extArgs = self.extArgs({'allocations':allocations}, makeId=False)
                deal = CompleteAmendment(self.sender, self.receiver, deal['sender'], path, **extArgs)
            else:
                extArgs = self.extArgs({'allocations':allocations})
                deal = CompleteDirectDeal(self.sender, self.receiver, path, **extArgs)

            # Wait for the child deal to be created before checking the reporting status,
            # to ensure the async allocation has completed.
            n = self.waitForChild(deal)
            # Check the parent.
            # For ODRF, If sent initially as allocated, it should not be reported.
            # If it was amended into an allocation,  it must have been exited if it was reported.
            parentReported = True and numAmendments > 0
            expected = "SSE" if numAmendments > 1 else "SE"
            for who in (self.sender, self.receiver):
                ## For ESMA, the block trade is PTC|CONF NEW TRADE reported.
                #expectedESMA = ['NTR'] * (1 + numAmendments)
                # ESMA not reported
                expectedESMA = []
                self.assertESMAReportingState(who, deal['dealId'], expectedESMA if who == self.sender and who.isVisible() else [], 'STATE:PTC')

                # For HKMA, the block trade is not reported.

            # Check the child
            #self.sender.bic, self.receiver.bic = case
            #self.setRCP(self.sender, self.receiver)
            args = (n['dealId'], n['dvh'], self.sender,receiverChildLE , self.receiver,senderChildLE )
            self.assertChildESMAReports(*args)
            self.assertChildHKMAReports(*args)

            # Check that the allocation children get the correct UTI for HKMA
            for ver in (swig_pyapi.SWML_3_1, swig_pyapi.SWML_4_2):
                swdml = Parse(self.sender.DealGetSWDML(ver, n['dvh']))
                for k,v in (('swIssuer', allocations[0]['reporting'].swUniqueTransactionId.swIssuer),
                            ('swTradeId', allocations[0]['reporting'].swUniqueTransactionId.swTradeId)):
                    self.assertEqual(GetValue(swdml, '//swml:swReportingRegimeInformation[swml:swJurisdiction="HKMA"]//swml:swUniqueTransactionId/fpml:'+k), v)

    def updatePrivateTradeID(self, who, dvh, **kwargs):
        dvh = who.DealUpdate(dvh, SinkUpdate(swPrivateData(swPrivateTradeId=999999)))
        return dvh

    @gen_curried_tests(path=paths, case=hkCases, uniamend=[False,True])
    def testChangePrivateTradeIDPostAffirm(self,path,case,uniamend):
        """ Test reports are sent when Private Internal ID is changed post affirm/pre releasel"""

        self.sender.bic, self.receiver.bic = case
        self.setRCP(self.sender, self.receiver)

        with SetDFData(self, every='Yes if RCP', everyESMA='Yes if ESMA', everyHKMA='Yes if HKMA', everyJFSA='Yes if JFSA', reportableHKMA=True):
            # A submits as Non-RCP, B Picks Up and uniamends USI, affirms with changes, uniamends again, deal is completed
            args = self.extArgs({'afterAffirm': self.updatePrivateTradeID} if uniamend else {})
            deal = CompleteDirectDeal(self.sender, self.receiver, path, **args)
            if '_HK' in self.receiver.bic and uniamend:
                self.assertHKMAReportingState(self.receiver, deal['dealId'], ['NTR','NTR'], 'STATE:CONF')
            else:
                self.assertHKMAReportingState(self.receiver, deal['dealId'], ['NTR'], 'STATE:CONF')
            self.assertHKMAReportingState(self.sender, deal['dealId'], ['NTR'], 'STATE:CONF')

    @gen_curried_tests(path=paths, case=[
        ('A_HKRS', 'DTCCGTR', 'B_HKRS', 'DTCCGTR'),
        ( 'A_HKDIR','Direct', 'B_HKRS', 'DTCCGTR' ),
        ( 'A_HKRS','DTCCGTR','B_HKDIR','Direct' ),
        ( 'A_HKDIR','Direct', 'B_HKDIR','Direct' )])
    def testHKMAViaStatic(self,path,case):
        self.sender.bic, exp1, self.receiver.bic, exp2 = case
        self.setRCP(self.sender, self.receiver)
        #ensure no Private Data never is sent with values, other than the book
        self.sender.pd = lambda s,d,f: swxml.PrivateData(s)
        self.receiver.pd = lambda s,d,f: swxml.PrivateData(s)
        args = self.fnArgs()
        deal = CompleteDirectDeal(self.sender, self.receiver, path, **args)
        s_swml = self.sender.DealGetSWML(swig_pyapi.SWML_4_2, deal['sender'])
        r_swml = self.receiver.DealGetSWML(swig_pyapi.SWML_4_2, deal['receiver'])
        self.assertEqual(GetValue(s_swml, "//swml:swIntermediary"), exp1)
        self.assertEqual(GetValue(r_swml, "//swml:swIntermediary"), exp2)

    @gen_curried_tests(path=paths, case=hkCases, isPartial=[True, False], is4way=[True, False])
    def testSWML(self, path, case, isPartial, is4way):
        """Test reports are sent for HKMA partial/Full Novations """
        def checkSWML(who, dvh, initialSwml, **kwargs):
            # FIXME: this is as per spec although I think the spec is wrong
            if who.isVisible():
                swml = Parse(who.DealGetSWML(swig_pyapi.SWML_4_2, dvh))
                contractState = GetValue(swml, "//swml:swTradeStatus")
                if contractState == "Novated":
                    for venue in [ESMA, HKMA]:
                        regimeInfo = "//swml:swPrivateTradeEventReportingDetails/swml:swPartyReportingRegimeInformation[swml:swJurisdiction='%s']" % venue.regulator
                        if not venue in venues:
                            # FIXME: This check was never run before - it would have caused a TypeError.
                            # self.assertFalse(HasNode(swml, regimeInfo))
                            pass
                        else:
                            self.assertEqual(GetValue(swml, regimeInfo + '/swml:swObligatoryReporting'), 'true')
                            for pref in ('PTC', 'CONF'):
                                prefInfo = regimeInfo + "/swml:swReportingSpecification[swml:swReportingPurpose='%s']/swml:swReportingInstruction"
                                self.assertEqual(GetValue(swml, prefInfo % pref), 'Yes if ' + venue.regulator)

                elif contractState == "New-Novated" and who in (self.receiver, self.receiver2):
                    for venue in [ESMA, HKMA]:
                        if venue in venues:
                            self.assertEqual(getUSI(swml, 'PriorUTI', venue.regulator), getUSI(initialSwml, venue.regulator))

            return dvh

        self.sender.bic, self.receiver.bic = case
        self.incoming.bic, self.receiver2.bic = 'C_HKRS', 'B_REP'
        self.setNovRCP(self.sender, self.receiver)

        # Complete the full/partial novation between the LEs
        self.esOnly = 'B_E' in self.receiver.bic
        self.hkOnly = 'B_H' in self.receiver.bic
        venues = [ESMA] if self.esOnly else [HKMA] if self.hkOnly else [ESMA, HKMA, DF]
        everyESMA = 'Yes if ESMA' if ESMA in venues else None
        everyHKMA = 'Yes if HKMA' if HKMA in venues else None
        regReportable = False if self.esOnly or self.hkOnly else None

        outgoing, remaining = self.sender, self.receiver2 if is4way else self.receiver
        with SetDFData(self, every='Do Not Report', regulatoryReportable=regReportable,
                       everyESMA=everyESMA, everyHKMA=everyHKMA,reportableHKMA=True):
            deal = CompleteDirectDeal(outgoing, self.receiver, nov_deals[0], **self.fnArgs(venues=venues))
            initialSwml = self.receiver.DealGetSWML(swig_pyapi.SWML_RECOMMENDED, deal['receiver'])

        self.setIncomingRCP(self.sender, self.receiver, self.incoming, remaining if is4way else None, venues=venues)

        with SetDFData(self, every='Do Not Report', regulatoryReportable=regReportable,
                       everyESMA=everyESMA, everyHKMA=everyHKMA, reportableHKMA=True):
            self.hackNovPD(outgoing, self.incoming, self.receiver, regulatoryReportable=regReportable,reportableHKMA=True)
            fnArgsNov = self.fnArgsNov(outgoing, venues=venues)
            fnArgsNov.update({'beforeRelease': lambda who, dvh, **kwargs: checkSWML(who, dvh, initialSwml, **kwargs)})
            rec2, rec2_bic = (self.receiver2, self.receiver2.bic) if is4way else (None, None)
            CompleteNovationDeal(outgoing, self.incoming, self.receiver, (deal['sender'], nov_deals[0]),
                                 rec2, rec2_bic, partial=isPartial, **fnArgsNov)

    # FIXME: complete this test to get more reporting coverage for this workflow.
    #@gen_curried_tests(path=paths, case=hkCases, isPartial=[True, False], is4way=[True, False])
    def testMWDEV40634(self):

        isPartial, is4way = False, False
        self.sender.bic, self.receiver.bic = 'A_REP', 'B_REP'
        self.incoming.bic, self.receiver2.bic = 'C_REP', 'B1'
        self.setNovRCP(self.sender, self.receiver)

        # Complete the full/partial novation between the LEs
        self.esOnly = self.receiver.bic.startswith('B_E')
        self.hkOnly = self.receiver.bic.startswith('B_H')
        everyESMA = 'Yes if ESMA' if not self.hkOnly else None
        everyHKMA = 'Yes if HKMA' if not self.esOnly else None
        venues = (ESMA,) if self.esOnly else (HKMA,) if self.hkOnly else(DF,)
        regReportable = False if self.esOnly or self.hkOnly else None

        outgoing, remaining = self.sender, self.receiver2 if is4way else self.receiver
        with SetDFData(self, every='Do Not Report', regulatoryReportable=regReportable,
                       everyESMA=everyESMA, everyHKMA=everyHKMA,reportableHKMA=True):
            senderChildLE, receiverChildLE = self.incoming.bic, self.receiver.bic
            allocations = self.getAllocations(receiverChildLE, senderChildLE)
            extArgs = self.extArgs({'allocations':allocations})
            dvhs = CompletePrimeBrokeredDeal(outgoing, self.incoming, remaining, nov_deals[0], **extArgs)
#            initialSwml = self.receiver.DealGetSWML(swig_pyapi.SWML_RECOMMENDED, deal['receiver'])

        self.setIncomingRCP(self.sender, self.receiver, self.incoming, remaining if is4way else None, venues=venues)

        with SetDFData(self, every='Do Not Report', regulatoryReportable=regReportable,
                       everyESMA=everyESMA, everyHKMA=everyHKMA, reportableHKMA=True) as sfd:
            self.hackNovPD(sfd, outgoing, self.incoming, self.receiver, regulatoryReportable=regReportable,reportableHKMA=True)
            fnArgsNov = self.fnArgsNov(outgoing, venues=venues)
          #  fnArgsNov.update({'beforeRelease': lambda who, dvh, **kwargs: checkSWML(who, dvh, initialSwml, **kwargs)})
            rec2, rec2_bic = (self.receiver2, self.receiver2.bic) if is4way else (None, None)
            CompleteNovationDeal(outgoing, self.incoming, self.receiver, (dvhs['ebchild']['execBroker'], nov_deals[0]),
                                 rec2, rec2_bic, partial=isPartial, **fnArgsNov)

    @gen_curried_tests(case=usiCopyCases, changeUSI=[False, True], changeUTI=[False, True], inDF=[False, True])
    def testMWDEV39246(self, case, changeUSI, changeUTI, inDF):
        """ test copy over of USI into UTI on new trade submission """

        def setIDs(swdml):
            swdml = RemoveNode(swdml, '//swml:SWDML/swml:swTradeEventReportingDetails')

            if not inDF:
                self.dfinfo.swReportingRegimeInformation.swObligatoryReporting = False
                del self.sender.pd.swDFReporting.swRegulatoryReportable

            if inDF and (changeUSI or self.sender.bic.endswith('_HKDIR')):
                self.dfinfo.swReportingRegimeInformation.swUniqueTransactionId.swIssuer = '101ABCDEFH'
                self.dfinfo.swReportingRegimeInformation.swUniqueTransactionId.swTradeId = self._generateUSI()
            else:
                del self.dfinfo.swReportingRegimeInformation.swUniqueTransactionId

            if changeUTI:
                self.hkinfo.swReportingRegimeInformation.swUniqueTransactionId.swIssuer = '101HHHHHHH'
                self.hkinfo.swReportingRegimeInformation.swUniqueTransactionId.swTradeId = self._generateUSI()
            else:
                del self.hkinfo.swReportingRegimeInformation.swUniqueTransactionId

            regInfo = self.concatVenues([DF, HKMA])
            return ImportFragmentAfter(swdml, '//swml:swLongFormTrade', regInfo, namespace='swml')

        def checkIDs(who, dvh, swdml, **kwargs):
            swml = Parse(who.DealGetSWML(swig_pyapi.SWML_4_2, dvh))
            tradeId = GetValue(swml, '//swml:swHeader/swml:tradeId')

            if inDF and (changeUSI or self.sender.bic.endswith('_HKDIR')):
                expectedUSINS = self.dfinfo.swReportingRegimeInformation.swUniqueTransactionId.swIssuer
                expectedUSI = self.dfinfo.swReportingRegimeInformation.swUniqueTransactionId.swTradeId
            elif inDF and self.sender.bic.endswith('_RCP'):
                expectedUSINS = '102ABCDEFG'
                expectedUSI = 'MARKITWIRE000000000000000' + tradeId
            else:
                expectedUSINS = expectedUSI = None

            if changeUTI:
                expectedUTINS = self.hkinfo.swReportingRegimeInformation.swUniqueTransactionId.swIssuer
                expectedUTI = self.hkinfo.swReportingRegimeInformation.swUniqueTransactionId.swTradeId
            elif inDF:
                expectedUTINS = expectedUSINS
                expectedUTI = expectedUSI
            else:
                expectedUTINS = '0000452A'
                expectedUTI = 'MARKITWIRE' + tradeId

            if inDF:
                self.assertEqual(getUSI(swml, 'DoddFrank'), swUniqueTransactionId(expectedUSINS, expectedUSI))
            self.assertEqual(getUSI(swml, 'HKMA'), swUniqueTransactionId(expectedUTINS, expectedUTI))

            return dvh

        self.sender.bic, self.receiver.bic = case

        if self.sender.bic.endswith('_RCP') and not inDF and not changeUTI:
            # system doesn't support reverting the copied USI (which would happen her on changing DF WJ from True to False)
            return

        self.setRCP(self.sender, self.receiver)
        with SetDFData(self, every="Yes if RCP", everyHKMA="Yes if HKMA", reportableHKMA=True):
            # make sure trade falls into HKMA so that SWML contains HKMA info
            self.sender.pd.swHKMAReporting.swObligatoryReporting = True
            extArgs = self.extArgs({'submitOnly': True, 'override': setIDs, 'afterSubmit': checkIDs}, makeId=False, venues=[DF, HKMA])
            deal = CompleteDirectDeal(self.sender, self.receiver, paths[0], **extArgs)

    @gen_curried_tests(case=clearing_cases)
    @disabled("Incomplete - has bugs, probably static")
    def testClearingNew(self, case):
        """Test clearing/declearing scenarios for a single deal type and all LE combinations"""
        path = rates_deals[0]

        self.sender.bic, self.receiver.bic, self.clearer.bic, isReported, reportSCH, reportRCH = case
        self.setRCP(self.sender, self.receiver)
        with SetDFData(self, every='Yes if RCP', everyJFSA='Yes if JFSA', everyESMA='Yes if ESMA', everyHKMA='Yes if HKMA', reportableHKMA=True):
            deal = CompleteDirectDeal(self.sender, self.receiver, path, **self.fnArgs())
            CHECK_SWML = case == clearing_cases[0]
            venues = [GTR, DF, JFSA, ESMA, HKMA] if not self.clearer.bic.endswith('A1') else [ESMA]
            self.assertClearDeclear(self.sender, self.receiver, self.clearer, deal, isReported, reportSCH, reportRCH, venues, CHECK_SWML)
        del self.clearer.bic

    @gen_curried_tests(cancel=[False, True])
    def testDeclearPostPTE(self, cancel):
        """Test that a Declear/De-reclear on a raised PTE reports correctly"""
        path = '{{sample_trades/valid/swdml/4.2/SingleCurrencyInterestRateSwap/o_USD_AUTOCLEAR.xml.swdml.xml}}'

        self.sender.bic, self.receiver.bic, self.clearer.bic = 'A_REP', 'B1', 'A_REP'
        self.setRCP(self.sender, self.receiver)
        with SetDFData(self, every='Yes if RCP', everyJFSA='Yes if JFSA', everyESMA='Yes if ESMA'):
            # Direct auto-clear deal between A+B is cleared
            self.sender.pd.swClearingHouseId, self.receiver.pd.swClearingHouseId = [self.clearer.bic] * 2
            deal = CompleteDirectDeal(self.sender, self.receiver, path, **self.fnArgs())
            chXml = SCML(Accept(self._makeClearingRRU(self.sender, self.receiver, venues=[GTR, DF, JFSA, ESMA]), LchMatchedTradeReference=deal['dealId']),
                         MatchingServiceTradeReference=deal['dealId'])
            deal = CompleteBilateralClearingDeal(self.sender, self.receiver, self.clearer, deal, ['',''], chXml, isAutoClear=True)
            # Sender submits PTE, receiver affirms, CH de(re)clears, PTE completes.
            def dereclear(deal, dvh):
                self.clearer.waitFor({'dealId':deal['dealId'], 'newStateStr': 'SentForClearingUpdate'})
                scml = SCML(AcceptDeclear='') if cancel else SCML(AcceptDereclear(LchMatchedTradeReference=deal['dealId']))
                scml.MatchingServiceTradeReference=deal['dealId']
                self.clearer.DealUpdate(deal['clearer'], scml)
                return dvh
            args = self.extArgs({'afterAffirm': lambda who, dvh, **kwargs: dereclear(deal, dvh)}, makeId=False)
            if cancel:
                cancelFee = MakeCancellationFee(123, 'GBP', '2013-01-21', 'GBLO')
                deal = CompleteCancellation(self.sender, self.receiver, deal['sender'], cancelFee, **args)
            else:
                deal = CompleteAmendment(self.sender, self.receiver, deal['sender'], path, **args)

            # DF: for the initial deal, we expect RT|PET|CONF NEW TRADE on submission,
            # STATE NEW EXIT when cleared, STATE NEW TRADE when decleared, RT|STATE NEW AMEND
            # or RT|STATE NEW TERMINATION when the PTE completes. If the PTE isn't terminal,
            # then we expect STATE NEW EXIT when the still-live deal is recleared.
            self.assertDFReportingState(self.sender, deal['dealId'], ['NTR','NTE' if cancel else 'NAM'], 'RT')
            self.assertDFReportingState(self.sender, deal['dealId'], ['NTR'], 'PET')
            self.assertDFReportingState(self.sender, deal['dealId'], ['NTR'], 'CONF')
            expected = ['NEX','NTR','NEX'] if cancel else ['NEX','NTR','NAM','NEX']
            self.assertDFReportingState(self.sender, deal['dealId'], expected, 'STATE')
            # JFSA: for the initial deal, we expect PTC|CONF on submission,
            # CONF NEW EXIT when cleared, CONF NEW TRADE when decleared,
            # then we expect CONF NEW EXIT when on cancellation or reclear.
            self.assertJFSAReportingState(self.sender, deal['dealId'], ['NTR'] if cancel else ['NTR','NTR'], 'STATE:PTC')
            self.assertJFSAReportingState(self.sender, deal['dealId'], ['NTR','NEX','NTR','NEX'], 'STATE:CONF')
            # ESMA: for the initial deal, we expect PTC|CONF on submission,
            # CONF NEW TRADE (Clearing Status=Yes) and CONF NEW EXIT when cleared, CONF NEW TRADE when decleared,
            # then we expect CONF NEW EXIT on cancellation or CONF NEW TRADE|EXIT on reclear.
            self.assertESMAReportingState(self.sender, deal['dealId'], ['NTR'] if cancel else ['NTR','NTR'], 'STATE:PTC')
            expected = ['NTR','NTR','NEX','NTR','NEX'] if cancel else ['NTR','NTR','NEX','NTR','NTR','NEX']
            self.assertESMAReportingState(self.sender, deal['dealId'], expected, 'STATE:CONF')
        del self.clearer.bic



if __name__ == "__main__":
    RunTestsIfEnabled()

