# Test Position Change submissions via api calls

from pyapi.swxml import GeneratePositionChangeXML, Parse, GetValue, SetValue, EvalXPath, GetAttribute, HasNode, RemoveNode, GetNodes, Print
from pyapi.deal import CompleteDirectDeal, CompletePostTradeEvent, CompletePositionChange, CompleteAmendment, CompleteSubmittedDeal, CompleteNovationDeal
from swig_pyapi import *
from pyapi.mwxml.mwPrivateData import *
from pyapi.mwxml.mwDealInfoQuery import *
from pyapi.util import *
from test_common import *
deals = ['{{sample_trades/valid/swdml/4.9/Equity_Index_Swap/EIS_2004_NADSAQ_2mTenor_6mFreq.xml.swdml.xml}}']
#deals = ['{{sample_trades/valid/swdml/4.9/Equity_Index_Swap/EIS_2004_SnP500_USDSett.xml.swdml.xml}}',
#         '{{sample_trades/valid/swdml/4.9/Index_Variance_Swap/4.9_IVS_USD_2007Master.xml.swdml.xml}}',
#         '{{sample_trades/valid/swdml/4.9/Equity_Index_Option/4.9_EIO_KRW_CashSettledVanilla.xml.swdml.xml}}']

deals1 = ['{{sample_trades/valid/swdml/4.9/Equity_Index_Option/4.9_EIO_KRW_CashSettledVanilla.xml.swdml.xml}}']

def GetLatestDVH(session, dealId, major=swig_pyapi.SWS_LATESTVERSION):
    return session.DealGetVersionHandle(dealId, major,
                                        swig_pyapi.SWS_LATESTVERSION,
                                        swig_pyapi.SWS_MYSIDE)

position_change_cases = make_test_cases(
    fields=[ 'amendmentType', 'terminationType', 'iaType',         'iaValue', 'numberOfUnits', 'newNumberOfUnits' ],
    cases=[ ('Termination',   'Full',            'amount',         '2',       '767676',        '0'),
            ('Termination',   'Full',            'swIAPercentage', '2',       '767676',        '0'),
            ('Increase',      ' '   ,            'amount' ,        '2', '10000',        '777676'),
            ('Increase',      ' '   ,            'swIAPercentage' , '2', '10000',        '777676')])

position_change_cases_1 = make_test_cases(
    fields=[ 'amendmentType', 'terminationType', 'dcChange',         'dcDelta', 'dcPrice', 'numberOfUnits', 'newNumberOfUnits' ],
    cases=[ ('Termination',   'Full',            '13',               '0.13',    '1',       '12345',         '0'),
            ('Termination',   'Full',            '14',               '0.2',     '2',       '12345',         '0'),
            ('Increase',      ' '   ,            '17',               '0.7',     '3',       '10000',         '22345'),
            ('Increase',      ' '   ,            '19',               '0.1',     '4',       '10000',         '22345')])

position_change_cases_2 = make_test_cases(
    fields=[ 'amendmentType', 'terminationType', 'dcChange',         'dcPrice', 'numberOfUnits', 'newNumberOfUnits' ],
    cases=[ ('Termination',   'Full',            '13',               '1',       '767676',         '0'),
            ('Increase',      ' '   ,            '19',               '4',       '10000',         '777676')])

class TestPositionChange(PyAPITestCase):

    community_id = 132
    users_config = {
        'attributes': {'IndependentAmount': 'T'},
        'mcas': ['Equity Index Swap', 'Equity Index Variance Swap', 'Equity Index Option', 'Equity Share Option']
    }
    users = {'sender':       'bankAdapi1',
             'receiver':     'bankBdapi1',
             'incoming':     'bankCdapi1'}

    def GetIAPercentage(self, swml):
        assert HasNode(swml, '//swml:swIndependentAmountPercentage')
        assert not HasNode(swml, '//fpml:collateral//fpml:independentAmount')
        details = EvalXPath(swml, '//swml:swIndependentAmountPercentage')[0]
        iaValueActual = GetValue(details, 'swIAPercentage')
        return iaValueActual

    def GetIAAmount(self, swml):
        assert HasNode(swml, '//fpml:collateral//fpml:independentAmount')
        assert not HasNode(swml, '//swml:swIndependentAmountPercentage')
        iaValueActual = GetValue(EvalXPath(swml, '//fpml:collateral//fpml:independentAmount')[0],'amount')
        return iaValueActual

    def VerifySWML(self, dvh, iaType=None, iaValue=None, dcQuantity=None, dcDelta=None, dcPrice=None, xml=None):
        if xml is None:
            xml = Parse(self.sender.DealGetSWML(swig_pyapi.SWML_RECOMMENDED, dvh))

        # check independent amount type and value match the submitted
        if iaType == 'swIAPercentage':
            if iaValue == '':
                assert not HasNode(xml, '//swml:swIndependentAmountPercentage')
            else:
                iaValueActual = self.GetIAPercentage(xml)
        elif iaType == 'amount':
            if iaValue == '':
                assert not HasNode(xml, '//fpml:collateral//fpml:independentAmount')
            else:
                iaValueActual = self.GetIAAmount(xml)
        elif iaType != None:
            raise ValueError('error: unknown independent amount type %s' % iaType)

        if iaType != None:
            if iaValue == '':
                iaValueActual = ''
            else:
                iaValue = float(iaValue)
                iaValueActual = float(iaValueActual)
            self.assertEqual(iaValue, iaValueActual)

        if dcQuantity != None:
            if HasNode(xml, '//swml:swEquityOptionDetails/swml:swDeltaCross'):
                details = EvalXPath(xml, '//swml:swEquityOptionDetails/swml:swDeltaCross')[0]
                dcQ = float(GetValue(details, 'swQuantity'))
                price_details = EvalXPath(xml, '//swml:swEquityOptionDetails/swml:swDeltaCross/swml:swPrice')[0]
                dcP = float(GetValue(price_details, 'amount'))
                self.assertEqual(float(dcQuantity), dcQ)
                self.assertEqual(float(dcPrice), dcP)
                if dcDelta != 'None':
                    dcD = float(GetValue(details, 'swDelta'))
                    self.assertEqual(float(dcDelta), dcD)
            elif HasNode(xml,  '//swml:swEquitySwapDetails/swml:swDeltaCross'):
                details = EvalXPath(xml, '//swml:swEquitySwapDetails/swml:swDeltaCross')[0]
                dcQ = float(GetValue(details, 'swQuantity'))
                price_details = EvalXPath(xml, '//swml:swEquitySwapDetails/swml:swDeltaCross/swml:swPrice')[0]
                dcP = float(GetValue(price_details, 'amount'))
                self.assertEqual(float(dcQuantity), dcQ)
                self.assertEqual(float(dcPrice), dcP)

    @gen_curried_tests(path=deals,change=position_change_cases)
    def testPositionChange(self, path, change):
        """ Test positionChange with independent amount specification """
        amendmentType, terminationType, iaType, iaValue, numberOfUnits, newNumberOfUnits = change

        deal = CompleteDirectDeal(self.sender, self.receiver, path)
        swdml = Parse(self.sender.DealGetSWDML(swig_pyapi.SWML_4_9, deal['sender']))
        posChange= GeneratePositionChangeXML(swdml, amendmentType=amendmentType, terminationType=terminationType, iaType=iaType, iaValue=iaValue, numberOfUnits=numberOfUnits, newNumberOfUnits=newNumberOfUnits)
        deal = CompletePositionChange(self.sender, self.receiver, deal['sender'], posChange)
        self.VerifySWML(deal['sender'], iaType, iaValue)

    @gen_curried_tests(path=deals,change=position_change_cases)
    def testPostTradeEvent(self, path, change):
        """ Test Position Change Xml with independent amount specification """
        amendmentType, terminationType, iaType, iaValue, numberOfUnits, newNumberOfUnits = change

        deal = CompleteDirectDeal(self.sender, self.receiver, path)
        swdml = Parse(self.sender.DealGetSWDML(swig_pyapi.SWML_4_9, deal['sender']))
        posChange= GeneratePositionChangeXML(swdml, amendmentType=amendmentType, terminationType=terminationType, iaType=iaType, iaValue=iaValue, numberOfUnits=numberOfUnits, newNumberOfUnits=newNumberOfUnits)
        deal = CompletePostTradeEvent(self.sender, self.receiver, deal['sender'], posChange)
        self.VerifySWML(deal['sender'], iaType, iaValue)

    @gen_curried_tests(path=deals1,change=position_change_cases_1)
    def testPositionChangeDelta(self, path, change):
        """ Test positionChange with delta cross specification """
        amendmentType, terminationType, dcQuantity, dcDelta, dcPrice, numberOfUnits, newNumberOfUnits = change

        deal = CompleteDirectDeal(self.sender, self.receiver, path)
        swdml = Parse(self.sender.DealGetSWDML(swig_pyapi.SWML_4_9, deal['sender']))
        posChange= GeneratePositionChangeXML(swdml, amendmentType=amendmentType, terminationType=terminationType, dcQuantity=dcQuantity, dcDelta=dcDelta, dcPrice=dcPrice, numberOfUnits=numberOfUnits, newNumberOfUnits=newNumberOfUnits)
        deal = CompletePositionChange(self.sender, self.receiver, deal['sender'], posChange)
        self.VerifySWML(deal['sender'], dcQuantity=dcQuantity, dcDelta=dcDelta, dcPrice=dcPrice)

    @gen_curried_tests(path=deals,change=position_change_cases_2)
    def testSwapsPositionChangeDelta(self, path, change):
        """ Test positionChange with delta cross specification """
        amendmentType, terminationType, dcQuantity, dcPrice, numberOfUnits, newNumberOfUnits = change

        deal = CompleteDirectDeal(self.sender, self.receiver, path)
        swdml = Parse(self.sender.DealGetSWDML(swig_pyapi.SWML_4_9, deal['sender']))
        posChange= GeneratePositionChangeXML(swdml, amendmentType=amendmentType, terminationType=terminationType, dcQuantity=dcQuantity, dcPrice=dcPrice, numberOfUnits=numberOfUnits, newNumberOfUnits=newNumberOfUnits)
        deal = CompletePositionChange(self.sender, self.receiver, deal['sender'], posChange)
        self.VerifySWML(deal['sender'], dcQuantity=dcQuantity, dcPrice=dcPrice)


    def VerifyIAFields(self, dvh, swIAPercentage, amount):
        xml = Parse(self.sender.DealGetSWML(swig_pyapi.SWML_RECOMMENDED, dvh))
        self.VerifySWML(dvh, 'swIAPercentage', swIAPercentage, xml=xml)
        self.VerifySWML(dvh, 'amount', amount, xml=xml)

    def testPostTradeEvents(self):
        """ Test amendment with alternate IA fields """

        # submit deal with percentage
        path = "{{sample_trades/valid/swdml/4.9/Equity_Share_Option/ESO_IAPercentage.xml.swdml.xml}}"
        value_in = self.GetIAPercentage(self.parseSampleTrade(path))
        amend_path = "{{sample_trades/valid/swdml/4.9/Equity_Share_Option/ESO_IA.xml.swdml.xml}}"
        value_up = self.GetIAAmount(self.parseSampleTrade(amend_path))
        deal = CompleteDirectDeal(self.sender, self.receiver, path)
        self.VerifyIAFields(deal['sender'], value_in, '')
        # amend with amount
        deal = CompleteAmendment(self.sender, self.receiver, deal['sender'], amend_path)
        self.VerifyIAFields(deal['sender'], '', value_up)

    def testPullAmend(self):
        """ Test pull/affirm with alternate IA fields """
        # submit deal with amount
        path = "{{sample_trades/valid/swdml/4.9/Equity_Share_Option/ESO_IA.xml.swdml.xml}}"
        value_in = self.GetIAAmount(self.parseSampleTrade(path))
        amend_path = "{{sample_trades/valid/swdml/4.9/Equity_Share_Option/ESO_IAPercentage.xml.swdml.xml}}"
        value_up = self.GetIAPercentage(self.parseSampleTrade(amend_path))

        def afterSubmit(who, dvh, swdml, **kwargs):
            if who == self.sender:
                self.VerifyIAFields(dvh, '', value_in)
                dvh = who.DealPull(dvh)
                # Affirm with percentage
                swdml = swxml.ReaddressDirectDeal(self.parseSampleTrade(amend_path), self.sender, self.receiver)
                dvh = who.DealAffirm(dvh, swdml, PrivateData(), '')
            return dvh

        def afterRelease(who, dvh, **kwargs):
            if who == self.sender:
                self.VerifyIAFields(dvh, value_up, '')
            return dvh

        CompleteDirectDeal(self.sender, self.receiver, path,
                           afterSubmit=afterSubmit, afterRelease=afterRelease)

    def testRemoveDcDelta(self):
        """ Test that if a party submits a value for dcDelta and the cpty removes it, it reflects """
        #submit a deal with delta cross swDelta supplied
        path = "{{sample_trades/valid/swdml/4.9/Equity_Share_Option/4.9_ESO_ISDA_AEJ_Composite_PercentIn_DC.xml.swdml.xml}}"

        def affirmWithSwdml(who, dvh, swdml):
            assert HasNode(swdml, '//swml:swEquityOptionDetails/swml:swDeltaCross')
            swdml = RemoveNode(swdml, '//swml:swEquityOptionDetails/swml:swDeltaCross/swml:swDelta')
            self.assertFalse(HasNode(swdml, '//swml:swEquityOptionDetails/swml:swDeltaCross/swml:swDelta'))
            return swdml

        def afterRelease(who, dvh, **kwargs):
            if who == self.sender:
                xml = Parse(self.sender.DealGetSWML(swig_pyapi.SWML_RECOMMENDED, dvh))
                self.assertFalse(HasNode(xml, '//swml:swEquityOptionDetails/swml:swDeltaCross/swml:swDelta'))
            return dvh

        CompleteDirectDeal(self.sender, self.receiver, path, affirmWithSwdml=affirmWithSwdml, afterRelease=afterRelease)

    def testMWDEV_36626(self):
        """ Check we can submit an Increase with 8 dp """
        path = '{{sample_trades/valid/swdml/4.9/Equity_Share_Option/4.9_ESO_AEJ_NotionalInput.xml.swdml.xml}}'

        # Submit base AEJ deal for which the max dp is 8
        deal = CompleteDirectDeal(self.sender, self.receiver, path)
        swdml = self.sender.DealGetSWDML('4.9', deal['sender'])

        # A position change should fail with 9 DP but succeed with 8
        for digit in ('9', ''):
            with AssertAPIErrorIf(digit != '', swig_pyapi.SWERR_InvalidXML):
                pcXml = GeneratePositionChangeXML(swdml, amendmentType='Increase',
                                                  numberOfUnits=50000, newNumberOfUnits=100000,
                                                  pricePerUnit='123.32565258' + digit)
                CompletePositionChange(self.sender, self.receiver, deal['sender'], pcXml)

    def testMWDEV32745(self):
        """Tests a positionChange on a deal where premium payment currency is different from original trade"""
        path = '{{sample_trades/valid/swdml/4.9/Equity_Index_Option/bug30276.xml.swdml.xml}}'

        # Submit base AEJ deal for which the payment currency is USD
        deal = CompleteDirectDeal(self.sender, self.receiver, path)
        swdml = self.sender.DealGetSWDML('4.9', deal['sender'])

        # A position change should fail with KRW but succeed with USD
        for ccy in ('KRW', 'HKD'):
            with AssertAPIErrorIf(ccy == 'KRW', swig_pyapi.SWERR_InvalidXML):
                pcXml = GeneratePositionChangeXML(swdml, paymentCurrency=ccy,
                                                  numberOfUnits='1000', newNumberOfUnits='0')
                CompletePositionChange(self.sender, self.receiver, deal['sender'], pcXml)

    @gen_curried_tests(path=deals, queue=(False,True), affirmBackPosChangeXml=(False,True))
    def testPositionChangeHistory(self, path, queue, affirmBackPosChangeXml):
        """ Test historical position change amendments with queued and non-queued PTEs """
        deal = CompleteDirectDeal(self.sender, self.receiver, path)
        swdml = Parse(self.sender.DealGetSWDML(swig_pyapi.SWML_4_9, deal['sender']))

        Pce = namedtuple('Pce', 'amendmentType, terminationType, numberOfUnits, newNumberOfUnits, pcEntry, affirmPcEntry, historySize, modifiedEntry, returnCode')
        positionChangeEvents=[
            ('Increase',             '',        '1',      '767677', None, None, 1, 1, SWERR_Success),
            ('IncreaseAmendment',    '',        '2',      '767678', 1,    1,    1, 1, SWERR_Success),
            ('Termination',          'Partial', '767677', '1',      None, None, 2, 2, SWERR_Success),
            ('Termination',          'Partial', '1',      '0',      None, None, 2, 2, SWERR_InvalidDeal),       # fails as remaining units would be zero
            ('TerminationAmendment', 'Partial', '767676', '2',      1,    None, 2, 2, SWERR_ActionUnavailable), # can't partial term amend an increase
            ('TerminationAmendment', 'Partial', '767676', '2',      2,    1,    2, 2, SWERR_InvalidXML if affirmBackPosChangeXml else SWERR_Success),
                                                                                                                # ^ attempt to affirm back wrong pcEntry
            ('TerminationAmendment', 'Partial', '767676', '2',      2,    2,    2, 2, SWERR_Success),
            ('Increase',             '',        '3',      '5',      1,    None, 3, 3, SWERR_InvalidXML),        # unexpected pcEntry tag
            ('Increase',             '',        '3',      '5',      None, None, 3, 3, SWERR_Success),
            ('Termination',          'Partial', '4',      '1',      None, None, 4, 4, SWERR_Success),
            ('Increase',             '',        '3',      '4',      None, None, 5, 5, SWERR_Success),
            ('IncreaseAmendment',    '',        '2',      '3',      3,    None, 5, 3, SWERR_InvalidDeal),       # fails as takes entry 4 to zero
            ('IncreaseAmendment',    '',        '4',      '3',      3,    None, 5, 3, SWERR_InvalidXML),        # fails as newNumberOfUnits should be 5
            ('IncreaseAmendment',    '',        '4',      '5',      2,    None, 5, 3, SWERR_ActionUnavailable), # can't increase amend a term
            ('IncreaseAmendment',    '',        '4',      '5',      None, None, 5, 3, SWERR_InvalidXML),        # missing pcEntry tag
            ('IncreaseAmendment',    '',        '4',      '5',      -3,   None, 5, 3, SWERR_InvalidXML),        # fails as -3 is invalid pcEntry
            ('IncreaseAmendment',    '',        '4',      '5',      0,    None, 5, 3, SWERR_InvalidXML),        # fails as 0 is invalid pcEntry
            ('IncreaseAmendment',    '',        '4',      '5',      6,    None, 5, 3, SWERR_InvalidXML),        # fails as 6 is invalid pcEntry
            ('IncreaseAmendment',    '',        '4',      '5',      3,    3,    5, 3, SWERR_Success),
            ('Termination',          'Full',    '6',      '0',      None, None, 6, 6, SWERR_InvalidXML),        # fails as numberOfUnits should be 5
            ('Termination',          'Full',    '5',      '1',      None, None, 6, 6, SWERR_InvalidXML),        # fails as newNumberOfUnits should be 0
            ('Termination',          'Full',    '5',      '0',      None, None, 6, 6, SWERR_Success),
            ('Increase',             '',        '3',      '3',      None, None, 7, 7, SWERR_ActionUnavailable), # can't increase after full term
            ('IncreaseAmendment',    '',        '4',      '5',      3,    None, 6, 3, SWERR_ActionUnavailable), # can't increase amend after full term
            ('TerminationAmendment', 'Partial', '4',      '1',      6,    None, 6, 6, SWERR_ActionUnavailable), # can't partial term amend after full term
            ('TerminationAmendment', 'Full',    '5',      '0',      5,    None, 6, 5, SWERR_ActionUnavailable), # can't full term amend wrong row
            ('TerminationAmendment', 'Full',    '5',      '0',      6,    6,    6, 6, SWERR_Success)
            ]

        # map from position change xml type to type in swml position change history
        def GetSwmlPositionChangeType(positionChangeType):
            mapping = { 'Increase': 'Increase', 'IncreaseAmendment': 'Increase', 'PartialTermination': 'Partial Termination', 'PartialTerminationAmendment': 'Partial Termination', 'FullTermination': 'Full Termination', 'FullTerminationAmendment': 'Full Termination' }
            return mapping[positionChangeType]

        # return whether a pte is queueable
        def PteQueueable(positionChangeType):
            return True if positionChangeType == 'Increase' or positionChangeType == 'Termination' else False

        def ValidateHistory(parentDealId, pce):
            # wait for the base deal to have been amended/cancelled
            contractState = 'Cancelled' if pce.terminationType == 'Full' else 'Amended'
            parentDvh = self.sender.waitFor({'dealId':parentDealId, 'contractState':contractState, 'newStateStr':'Released'})['dvh']

            # if swml contains history container, historic pte amendments is on
            swml = Parse(self.sender.DealGetSWML(swig_pyapi.SWML_4_9, parentDvh))
            pcHistoryCount = EvalXPath(swml, 'count(//swml:swEquitySwapDetails/swml:swPositionChangeHistory)')
            if pcHistoryCount != 0:
                # checks
                self.assertEqual(pcHistoryCount, pce.historySize)
                self.assertEqual(GetAttribute(swml, '//swml:swEquitySwapDetails/swml:swPositionChangeHistory[@pcEntry="%s"]' % pce.modifiedEntry, 'isModified'), 'true' )
                swmlPosChangeType = GetValue(swml, '//swml:swEquitySwapDetails/swml:swPositionChangeHistory[@pcEntry="%s"]/swml:swPositionChangeType' % pce.modifiedEntry)
                self.assertEqual(swmlPosChangeType, GetSwmlPositionChangeType(pce.terminationType + pce.amendmentType))
            return parentDvh

        # affirm back with position change xml, setting pcEntry if appropriate and changing fee
        def AffirmBackPosChangeXml(who, dvh, swdml):
            if affirmBackPosChangeXml == True and who == self.receiver:
                # set pcEntry to (possibly) erroneous value
                if pce.affirmPcEntry != None:
                    who.posChange = SetValue(who.posChange, '//fpml:pcEntry', pce.affirmPcEntry)
                # change the fee forcing sender to have to affirm again (this time with '')
                feeAmount = float(GetValue(who.posChange, '//fpml:positionChangeFee//fpml:amount'))
                who.posChange = SetValue(who.posChange, '//fpml:positionChangeFee//fpml:amount', feeAmount * 2)
                return who.posChange
            else:
                return ''

        pteAppIds = []
        queuedDvhs = []
        queuedPces = []
        parentDvh = deal['sender']
        parentDealId = deal['dealId']
        for positionChangeEvent in positionChangeEvents:

            pce = Pce._make(positionChangeEvent)
            posChange = GeneratePositionChangeXML(swdml, amendmentType=pce.amendmentType, terminationType=pce.terminationType, numberOfUnits=pce.numberOfUnits, newNumberOfUnits=pce.newNumberOfUnits, posChangeEntry=pce.pcEntry)
            self.receiver.posChange = posChange

            # queue appropriate post trade events
            if queue == True and PteQueueable(pce.amendmentType) == True:
                if pce.returnCode == SWERR_Success:
                    pteDeal = CompletePositionChange(self.sender, self.receiver, parentDvh, posChange, submitOnly=True, waitForRecipient=False)
                    queuedDvhs.append(pteDeal['sender'])
                    queuedPces.append(pce)
                else:
                    with AssertAPIError(pce.returnCode):
                        pteDeal = CompletePositionChange(self.sender, self.receiver, parentDvh, posChange, submitOnly=True, waitForRecipient=False)
                continue
            else:
                # any queued up position changes?
                index = 0
                for queuedDvh in queuedDvhs:
                    pteDeal = CompleteSubmittedDeal(self.sender, self.receiver, queuedDvh)
                    pteAppIds.append(pteDeal['dealId'])
                    parentDvh = ValidateHistory(parentDealId, queuedPces[index])
                    index = index + 1

                queuedDvhs = []
                queuedPces = []

                # happy path this non-queued or non-queuable position change (i.e. latter case, historic PTE amendment)
                if pce.returnCode == SWERR_Success:
                    pteDeal = CompletePositionChange(self.sender, self.receiver, parentDvh, posChange, affirmWithSwdml=AffirmBackPosChangeXml)
                    pteAppIds.append(pteDeal['dealId'])
                    parentDvh = ValidateHistory(parentDealId, pce)
                else:
                    with AssertAPIError(pce.returnCode):
                        # two steps so we can grap the pteDeal return containing the app id of the pte child
                        pteDeal = CompletePositionChange(self.sender, self.receiver, parentDvh, posChange, submitOnly=True, waitForRecipient=False)
                        CompleteSubmittedDeal(self.sender, self.receiver, pteDeal['sender'], affirmWithSwdml=AffirmBackPosChangeXml)

                # if an error occurred such that the amendment failed when the receiver affirmed back, we need to withdraw the
                # deal so the next position change can take place unaffected
                # if no error the pte child will have been cancelled
                dealInfoQuery = Parse(self.sender.QueryDeals(DealInfoQuery(tradeId=pteDeal['dealId'],EndTradeId=pteDeal['dealId'])))
                if GetValue(dealInfoQuery, '//swTradeStatus') == 'Amended':
                    self.sender.DealWithdraw(GetValue(dealInfoQuery, '//DealVersionHandle'))

                # get swdml for next position change
                swdml = Parse(self.sender.DealGetSWDML(swig_pyapi.SWML_4_9, parentDvh))

        # verify PTE children have all been cancelled
        for appId in pteAppIds:
            dealInfoQuery = Parse(self.sender.QueryDeals(DealInfoQuery(tradeId=appId,EndTradeId=appId)))
            self.assertEqual(GetValue(dealInfoQuery, '//swTradeStatus'), 'Cancelled')

    # bankAdapi1
    @gen_curried_tests(path=deals, increase=(False, True))
    def testInitialUnits(self, path, increase):
        """ Test that the initial number of units is locked down once we do a position change or novation """
        deal = CompleteDirectDeal(self.sender, self.receiver, path)

        # change the number of units and amend
        values = {'//swml:openUnits': '10', '//swml:notionalAmount/swml:amount': '67670'}
        pteDeal = CompleteAmendment(self.sender, self.receiver, deal['sender'], '', override=values)

        # wait for the base deal to have been amended
        parentDvh = self.sender.waitFor({'dealId':deal['dealId'], 'contractState':'Amended', 'newStateStr':'Released'})['dvh']

        if increase == True:
            # increase 1
            swdml = Parse(self.sender.DealGetSWDML(swig_pyapi.SWML_4_9, deal['sender']))
            posChange = GeneratePositionChangeXML(swdml, amendmentType='Increase', numberOfUnits=2, newNumberOfUnits=12)
            pteDeal = CompletePositionChange(self.sender, self.receiver, parentDvh, posChange)

            # wait for the base deal to have been amended
            parentDvh = self.sender.waitFor({'dealId':deal['dealId'], 'contractState':'Amended', 'newStateStr':'Released'})['dvh']

            # increase 2
            posChange = GeneratePositionChangeXML(swdml, amendmentType='Increase', numberOfUnits=2, newNumberOfUnits=14)
            pteDeal = CompletePositionChange(self.sender, self.receiver, parentDvh, posChange)

            # wait for the base deal to have been amended
            parentDvh = self.sender.waitFor({'dealId':deal['dealId'], 'contractState':'Amended', 'newStateStr':'Released'})['dvh']

        swdml = self.sender.DealGetSWDML(swig_pyapi.SWML_4_9, parentDvh)
        novData = CompleteNovationDeal(self.sender, self.incoming, self.receiver, (parentDvh, swdml), partial=True)
        parentDvh = novData['olddeal']['outgoing']

        # initial number of units should be 10, not the value on the original deal (767676)
        swml = Parse(self.sender.DealGetSWML(swig_pyapi.SWML_4_9, parentDvh))
        self.assertEqual(GetValue(swml, '//swml:swEquitySwapDetails/swml:initialUnits'), '10')

        # https://msjira.markitserv.com/browse/MWDEV-38737
        # pc grid should not be present on new novated trade
        newDvh = novData['newdeal']['incoming']
        swml = Parse(self.incoming.DealGetSWML(swig_pyapi.SWML_4_9, newDvh))
        assert not HasNode(swml, '//swml:swEquitySwapDetails/swml:swPositionChangeHistory')

    # 0132bankAdapi1
    @gen_curried_tests(path=deals)
    def testIACarryOver(self, path):
        """ Test that the IA on a deal carries over to next version when doing a position change amendment """
        deal = CompleteDirectDeal(self.sender, self.receiver, path)

        # change the number of units and amend
        values = {'//swml:openUnits': '10', '//swml:notionalAmount/swml:amount': '67670'}
        pteDeal = CompleteAmendment(self.sender, self.receiver, deal['sender'], '', override=values)

        # wait for the base deal to have been amended
        parentDvh = self.sender.waitFor({'dealId':deal['dealId'], 'contractState':'Amended', 'newStateStr':'Released'})['dvh']

        # increase adding IA
        swdml = Parse(self.sender.DealGetSWDML(swig_pyapi.SWML_4_9, parentDvh))
        posChange = GeneratePositionChangeXML(swdml, amendmentType='Increase', numberOfUnits=2, newNumberOfUnits=12, iaType='amount', iaValue=2)
        pteDeal = CompletePositionChange(self.sender, self.receiver, parentDvh, posChange)

        # wait for the base deal to have been amended
        parentDvh = self.sender.waitFor({'dealId':deal['dealId'], 'contractState':'Amended', 'newStateStr':'Released'})['dvh']

        # increase amendment
        swdml = Parse(self.sender.DealGetSWDML(swig_pyapi.SWML_4_9, parentDvh))
        self.assertEqual(GetValue(swdml, '//swml:independentAmount//swml:amount'), '2')
        posChange = GeneratePositionChangeXML(swdml, amendmentType='IncreaseAmendment', numberOfUnits=4, newNumberOfUnits=14, posChangeEntry='1')
        pteDeal = CompletePositionChange(self.sender, self.receiver, parentDvh, posChange)

        # wait for the base deal to have been amended
        parentDvh = self.sender.waitFor({'dealId':deal['dealId'], 'contractState':'Amended', 'newStateStr':'Released'})['dvh']

        # IA should be present after the position change amendment
        swdml = Parse(self.sender.DealGetSWDML(swig_pyapi.SWML_4_9, parentDvh))
        self.assertEqual(GetValue(swdml, '//swml:independentAmount//swml:amount'), '2')

    # 0132bankAdapi1
    @gen_curried_tests(path=deals)
    def testDCCarryOver(self, path):
        """ Test that the DC on a deal carries over to next version when doing a position change amendment """
        deal = CompleteDirectDeal(self.sender, self.receiver, path)

        # change the number of units and amend
        values = {'//swml:openUnits': '10', '//swml:notionalAmount/swml:amount': '67670'}
        pteDeal = CompleteAmendment(self.sender, self.receiver, deal['sender'], '', override=values)

        # wait for the base deal to have been amended
        parentDvh = self.sender.waitFor({'dealId':deal['dealId'], 'contractState':'Amended', 'newStateStr':'Released'})['dvh']

        # increase adding DC
        swdml = Parse(self.sender.DealGetSWDML(swig_pyapi.SWML_4_9, parentDvh))
        posChange = GeneratePositionChangeXML(swdml, amendmentType='Increase', numberOfUnits=2, newNumberOfUnits=12,  dcQuantity='13', dcDelta='0.13', dcPrice='1.2')
        pteDeal = CompletePositionChange(self.sender, self.receiver, parentDvh, posChange)

        # wait for the base deal to have been amended
        parentDvh = self.sender.waitFor({'dealId':deal['dealId'], 'contractState':'Amended', 'newStateStr':'Released'})['dvh']

        # increase amendment
        swdml = Parse(self.sender.DealGetSWDML(swig_pyapi.SWML_4_9, parentDvh))
        self.assertEqual(GetValue(swdml, '//swml:swEquitySwapDetails/swml:swDeltaCross/swml:swPrice/swml:amount'), '1.2')
        posChange = GeneratePositionChangeXML(swdml, amendmentType='IncreaseAmendment', numberOfUnits=4, newNumberOfUnits=14, posChangeEntry='1')
        pteDeal = CompletePositionChange(self.sender, self.receiver, parentDvh, posChange)

        # wait for the base deal to have been amended
        parentDvh = self.sender.waitFor({'dealId':deal['dealId'], 'contractState':'Amended', 'newStateStr':'Released'})['dvh']

        # IA should be present after the position change amendment
        swdml = Parse(self.sender.DealGetSWDML(swig_pyapi.SWML_4_9, parentDvh))
        self.assertEqual(GetValue(swdml, '//swml:swEquitySwapDetails/swml:swDeltaCross/swml:swPrice/swml:amount'), '1.2')

    # 0132bankAdapi1
    @gen_curried_tests(path=deals)
    def testPCHWithDC(self, path):
        """ Test that we get an error when doing a position change amendment with a DC """
        deal = CompleteDirectDeal(self.sender, self.receiver, path)

        # change the number of units and amend
        values = {'//swml:openUnits': '10', '//swml:notionalAmount/swml:amount': '67670'}
        pteDeal = CompleteAmendment(self.sender, self.receiver, deal['sender'], '', override=values)

        # wait for the base deal to have been amended
        parentDvh = self.sender.waitFor({'dealId':deal['dealId'], 'contractState':'Amended', 'newStateStr':'Released'})['dvh']

        # increase adding DC
        swdml = Parse(self.sender.DealGetSWDML(swig_pyapi.SWML_4_9, parentDvh))
        posChange = GeneratePositionChangeXML(swdml, amendmentType='Increase', numberOfUnits=2, newNumberOfUnits=12,  dcQuantity='13', dcDelta='0.13', dcPrice='1.2')
        pteDeal = CompletePositionChange(self.sender, self.receiver, parentDvh, posChange)

        # wait for the base deal to have been amended
        parentDvh = self.sender.waitFor({'dealId':deal['dealId'], 'contractState':'Amended', 'newStateStr':'Released'})['dvh']

        # increase amendment
        swdml2 = Parse(self.sender.DealGetSWDML(swig_pyapi.SWML_4_9, parentDvh))
        self.assertEqual(GetValue(swdml2, '//swml:swEquitySwapDetails/swml:swDeltaCross/swml:swPrice/swml:amount'), '1.2')
        posChange = GeneratePositionChangeXML(swdml, amendmentType='IncreaseAmendment', numberOfUnits=4, newNumberOfUnits=14, dcQuantity='13', dcDelta='0.13', dcPrice='1.2', posChangeEntry='1')
        with AssertAPIError(SWERR_InvalidDeal):
            pteDeal = CompletePositionChange(self.sender, self.receiver, parentDvh, posChange)

   # 0132bankAdapi1
    @gen_curried_tests(path=deals)
    def testPCHWithIA(self, path):
        """ Test that we get an error when doing a position change amendment with a DC """
        deal = CompleteDirectDeal(self.sender, self.receiver, path)

        # change the number of units and amend
        values = {'//swml:openUnits': '10', '//swml:notionalAmount/swml:amount': '67670'}
        pteDeal = CompleteAmendment(self.sender, self.receiver, deal['sender'], '', override=values)

        # wait for the base deal to have been amended
        parentDvh = self.sender.waitFor({'dealId':deal['dealId'], 'contractState':'Amended', 'newStateStr':'Released'})['dvh']

        # increase adding DC
        swdml = Parse(self.sender.DealGetSWDML(swig_pyapi.SWML_4_9, parentDvh))
        posChange = GeneratePositionChangeXML(swdml, amendmentType='Increase', numberOfUnits=2, newNumberOfUnits=12,  dcQuantity='13', dcDelta='0.13', dcPrice='1.2')
        pteDeal = CompletePositionChange(self.sender, self.receiver, parentDvh, posChange)

        # wait for the base deal to have been amended
        parentDvh = self.sender.waitFor({'dealId':deal['dealId'], 'contractState':'Amended', 'newStateStr':'Released'})['dvh']

        # increase amendment
        swdml2 = Parse(self.sender.DealGetSWDML(swig_pyapi.SWML_4_9, parentDvh))
        self.assertEqual(GetValue(swdml2, '//swml:swEquitySwapDetails/swml:swDeltaCross/swml:swPrice/swml:amount'), '1.2')
        posChange = GeneratePositionChangeXML(swdml, amendmentType='IncreaseAmendment', numberOfUnits=4, newNumberOfUnits=14, iaType='amount', iaValue=2, posChangeEntry='1')
        with AssertAPIError(SWERR_InvalidDeal):
            pteDeal = CompletePositionChange(self.sender, self.receiver, parentDvh, posChange)

    # 0132bankAdapi1
    @gen_curried_tests(path=deals)
    def testIncreasePull(self, path):
        """ Test that the pull and re-affirm of a position change gives correct results """
        deal = CompleteDirectDeal(self.sender, self.receiver, path)

        # increase
        swdml = Parse(self.sender.DealGetSWDML(swig_pyapi.SWML_4_9, deal['sender']))
        posChange = GeneratePositionChangeXML(swdml, amendmentType='Increase', numberOfUnits=1, newNumberOfUnits=767677)
        pteDeal = CompletePositionChange(self.sender, self.receiver, deal['sender'], posChange, submitOnly=True, waitForRecipient=False)

        # wait for the deal to have been queued
        self.sender.waitFor({'dealId':pteDeal['dealId'], 'contractState':'Amended', 'newState':SWDS_PendingDirectDealWithCpty})
        self.sender.waitFor({'dealId':pteDeal['dealId'], 'contractState':'Amended', 'newState':SWDS_DealUpdated})

        # get latest DVH rather than using pteDeal['sender'] because Increase will have been queued
        latestDVH = GetLatestDVH(self.sender, pteDeal['dealId'])

        # pull and change the Increase
        dvh = self.sender.DealPull(latestDVH)
        posChange = GeneratePositionChangeXML(swdml, amendmentType='Increase', numberOfUnits=2, newNumberOfUnits=767678)
        dvh = self.sender.DealAffirm(dvh, posChange, PrivateData(), '')
        pteDeal = CompleteSubmittedDeal(self.sender, self.receiver, dvh)

        # wait for the base deal to have been amended
        parentDvh = self.sender.waitFor({'dealId':deal['dealId'], 'contractState':'Amended', 'newStateStr':'Released'})['dvh']

        # modified number of units on the first (only) position change entry should be the amount after the Pull (2)
        swml = Parse(self.sender.DealGetSWML(swig_pyapi.SWML_4_9, parentDvh))
        self.assertEqual(GetValue(swml, '//swml:swEquitySwapDetails/swml:swPositionChangeHistory[@pcEntry="1"]/swml:swModifiedNumberOfUnits'), '2')

    # 0132bankAdapi1
    @gen_curried_tests(path=deals)
    def testFullTermAmendment(self, path):
        """ Test that the optional fee values get updated on a Full Term Amendment """
        deal = CompleteDirectDeal(self.sender, self.receiver, path)

        swdml = Parse(self.sender.DealGetSWDML(swig_pyapi.SWML_4_9, deal['sender']))
        posChange = GeneratePositionChangeXML(swdml, amendmentType='Termination', numberOfUnits='767676', newNumberOfUnits='0')
        posChangeNoFee = RemoveNode(posChange, 'positionChangeFee')

        # position change with no fee
        pteDeal = CompletePositionChange(self.sender, self.receiver, deal['sender'], posChangeNoFee)

        # wait for the base deal to have been amended
        parentDvh = self.sender.waitFor({'dealId':deal['dealId'], 'contractState':'Cancelled', 'newStateStr':'Released'})['dvh']

        # amendment should fail if IA is specified
        swdml = Parse(self.sender.DealGetSWDML(swig_pyapi.SWML_4_9, parentDvh))
        posChange = GeneratePositionChangeXML(swdml, amendmentType='TerminationAmendment', numberOfUnits='767676', newNumberOfUnits='0', iaType='amount', iaValue=2, posChangeEntry='1')
        with AssertAPIError(SWERR_InvalidDeal):
            deal = CompletePositionChange(self.sender, self.receiver, parentDvh, posChange)

        # amendment should fail if delta cross is specified
        swdml = Parse(self.sender.DealGetSWDML(swig_pyapi.SWML_4_9, parentDvh))
        posChange = GeneratePositionChangeXML(swdml, amendmentType='TerminationAmendment', numberOfUnits='767676', newNumberOfUnits='0', dcQuantity='13', dcDelta='0.13', dcPrice='1', posChangeEntry='1')
        with AssertAPIError(SWERR_InvalidDeal):
            deal = CompletePositionChange(self.sender, self.receiver, parentDvh, posChange)

        # position change with fee
        swdml = Parse(self.sender.DealGetSWDML(swig_pyapi.SWML_4_9, parentDvh))
        posChange = GeneratePositionChangeXML(swdml, amendmentType='TerminationAmendment', numberOfUnits='767676', newNumberOfUnits='0', posChangeEntry='1')
        pteDeal = CompletePositionChange(self.sender, self.receiver, parentDvh, posChange)

        # wait for the base deal to have been amended
        parentDvh = self.sender.waitFor({'dealId':deal['dealId'], 'contractState':'Cancelled', 'newStateStr':'Released'})['dvh']

        # check the fee details
        swml = Parse(self.sender.DealGetSWML(swig_pyapi.SWML_4_9, parentDvh))
        self.assertEqual(GetValue(swml, '//swml:swEquitySwapDetails/swml:swPositionChangeHistory[@pcEntry="1"]//swml:swPositionChangeFee/swml:amount'), '0.01')

        # position change with fee got rid of
        swdml = Parse(self.sender.DealGetSWDML(swig_pyapi.SWML_4_9, parentDvh))
        posChange = GeneratePositionChangeXML(swdml, amendmentType='TerminationAmendment', numberOfUnits='767676', newNumberOfUnits='0', posChangeEntry='1')
        posChangeNoFee = RemoveNode(posChange, 'positionChangeFee')
        pteDeal = CompletePositionChange(self.sender, self.receiver, parentDvh, posChangeNoFee)

        # wait for the base deal to have been amended
        parentDvh = self.sender.waitFor({'dealId':deal['dealId'], 'contractState':'Cancelled', 'newStateStr':'Released'})['dvh']

        # check the fee details are removed from the Position Change now
        swml = Parse(self.sender.DealGetSWML(swig_pyapi.SWML_4_9, parentDvh))
        self.assertFalse(HasNode(swml, '//swml:swEquitySwapDetails/swml:swPositionChangeHistory[@pcEntry="1"]//swml:swPositionChangeFee'))


    # 0132bankAdapi1
    @gen_curried_tests(path=deals)
    def testEffectiveDate(self, path):
        """ Test that the effective date validates correctly """
        deal = CompleteDirectDeal(self.sender, self.receiver, path)

        swdml = Parse(self.sender.DealGetSWDML(swig_pyapi.SWML_4_9, deal['sender']))
        posChange = GeneratePositionChangeXML(swdml, amendmentType='Termination', numberOfUnits='767676', newNumberOfUnits='0')

        # position change with correct effective date
        pteDeal = CompletePositionChange(self.sender, self.receiver, deal['sender'], posChange)

        # wait for the base deal to have been amended
        parentDvh = self.sender.waitFor({'dealId':deal['dealId'], 'contractState':'Cancelled', 'newStateStr':'Released'})['dvh']

        swdml = Parse(self.sender.DealGetSWDML(swig_pyapi.SWML_4_9, parentDvh))
        posChange = GeneratePositionChangeXML(swdml, amendmentType='TerminationAmendment', numberOfUnits='767676', newNumberOfUnits='0', effectiveDate='2009-06-22', posChangeEntry='1')

        # position change amendment with incorrect effective date
        with AssertAPIError(SWERR_InvalidDeal):
            CompletePositionChange(self.sender, self.receiver, parentDvh, posChange)

if __name__ == "__main__":
    PyAPITestProgram()
