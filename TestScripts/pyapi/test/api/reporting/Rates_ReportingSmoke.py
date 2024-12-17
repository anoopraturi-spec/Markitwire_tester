# A port of the QTP Production Smoke tests for Rates

"""
Current tests:
testRatesSmoke_EndUserCancellation
testRatesSmoke_EndUserAmendments
testRatesSmoke_PBPullRevise
testRatesSmoke_BAPIAllocation
testRatesSmoke_DealerTransfer
testRatesSmoke_Clearing_MtoNMCB
testRatesSmoke_Clearing_MtoM
testRatesSmoke_5WayPartialNovation
testRatesSmoke_4WayFullNovation
"""
from pyapi.util import *
from datetime import date, timedelta
import calendar
from pyapi.swxml import (SetValue, EvalXPath, GetValue, Parse, SampleTradeInfo, GenerateNewBrokeredDealId, ImportFragmentUnder,
                         RemoveNode, SetNovationFee, Print)
from pyapi.deal import CompleteDirectDeal, CompleteCancellation, CompleteAmendment, CompletePrimeBrokeredDeal, CompleteNovationDeal, CompleteBrokeredDeal
from pyapi.mwxml.mwswbAllocations import *
from pyapi.mwxml.mwPrivateData import *
from pyapi.mwxml.mwSinkUpdate import *
from pyapi.mwxml.mwSinkQuery import *
from pyapi.mwxml.mwDealInfoQuery import *
from pyapi.mwxml.mwadditionalPayment import *

from mwtest_libs.mw_versionsupport import getOneDeal
from test_reporting_base import *

TEST_REPORTING = True

# Novation Fee payment fragment
class payment(additionalPayment):
    root = 'payment'
    
def setupTunneling():
    """
    In order to connect to a tunneled connection the path to the certificate must be specified in c:\pycom\bin\pyapi.ini
    """
    env = os.environ.get('SW_UNIT_TEST_HOST', ':').split(':')[0]
    # Look up host in M:\MarkitWire_QTP\EnvSetup\bin\Release\config.xml
    envConfigXML = Parse(open(r'M:\MarkitWire_QTP\EnvSetup\bin\Release\config2.xml').read())
    envCertIni = GetValue(envConfigXML, '//config/platforms/platform[@id="%s"]/tunnelCertIni' % env)
    envTunnelTMS = GetValue(envConfigXML, '//config/platforms/platform[@id="%s"]/tmsTunnelServer' % env)
    import shutil
    shutil.copyfile(envCertIni, r'C:\PyCOM\bin\pyapi.ini')
    return envTunnelTMS

class swClearingHouse(XMLObject):
    elements = ['partyId', 'partyName']

class swMandatoryClearing(XMLObject):
    elements = ['swJurisdiction', 'swMandatoryClearingIndicator']

class swClearingBroker(XMLObject):
    elements = ['partyId', 'partyName']
    
class swTradeHeader(XMLObject):
    root = 'swTradeHeader'

    elements = ['swManualConfirmationRequired',
                'swClearingNotRequired',
                'swStandardSettlementInstructions',
                'swAutoSendForClearing',
                ('swMandatoryClearing', swMandatoryClearing()),
                'swClientClearing',
                ('swClearingHouse', swClearingHouse()),
                ('swClearingBroker', swClearingBroker())]

# Returns existing or new partyId to a SampleTradeInfo. Returns the party href
def FindOrAddPartyToSwdml(swdml, partyLE, partyName=None, hash=''):
    existing = EvalXPath(swdml, "//fpml:party[fpml:partyId='%s']/@id" % partyLE)
    if existing:
        return hash + existing[0]

    if partyName is None:
        partyName = partyLE
    parties = EvalXPath(swdml, "//fpml:party/@id")

    assert len(parties) < 26 # Can't be bothered to write the code for more than 26 for now, partyAA, partyAB
    newPartyId = 'party' + chr(65 + len(parties))
    assert not newPartyId in parties

    newPartyXML = '<party id="%s">' % newPartyId + \
        "<partyId>%s</partyId>" % partyLE+ \
        "<partyName>%s</partyName>" % partyName + \
        "</party>"

    swdml = ImportFragmentUnder(swdml, "FpML", newPartyXML, namespace='fpml')
    return hash + newPartyId

class RatesSmoke_EndUserCancellation(TestReportingBase):
    global TEST_REPORTING
    rates_swdml = ('{{M:\MarkitWire_QTP\TradeData\SWDML\SingleCurrencyInterestRateSwap\4_2\42_IRS_CAD_WithBreak.xml.swdml.xml}}',)
    users = {'sender':    '%sTESTbankAt11' % ('DF' if TEST_REPORTING else 'MW'),
             'receiver':  '%sTESTenduserAeut1' % ('DF' if TEST_REPORTING else 'MW')}

    def _getCancellationXmlNoFee(self):
        return """<cancellation xmlns="http://www.fpml.org/2005/FpML-4-2" xmlns:dsig="http://www.w3.org/2000/09/xmldsig#" xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" xsi:schemaLocation=" http://www.fpml.org/2005/FpML-4-2 Cancellation.xsd">
                      <swCancellationType>BookedInError</swCancellationType>
                      <swModificationTradeDate>2012-01-24</swModificationTradeDate>
                      <swModificationEffectiveDate>2012-01-24</swModificationEffectiveDate>
                  </cancellation>"""

    def testRatesSmoke_EndUserCancellation(self):
        """
        COMPLETE
        MWTestName = D2E_Cancellation_EUCancel
        MWTestProcess = Exported\Smoke\V31\D2E_Cancellation_EUCancel.txt
        """
        
        print '\ntestRatesSmoke_EndUserCancellation:'
        try:
            for trade in self.rates_swdml:
                self.sender.defaultLE  = '%sTESTBKLEA1' % ('DF' if TEST_REPORTING else 'MW')
                self.receiver.defaultLE =  '%sTESTEULEA1' % ('DF' if TEST_REPORTING else 'MW')
                #self.setRCP(self.sender, self.receiver)
                self.receiver.pd = PrivateData(swTradingBookId='Book1').toxml()
                #with SetDFData(self, every='Yes if RCP'):   # Sets specific reporting details in users pd
                deal = CompleteDirectDeal(self.sender, self.receiver, trade)
                deal = getOneDeal(deal)
                deal = CompleteCancellation(self.receiver, self.sender, deal['receiver'], self._getCancellationXmlNoFee())
                deal = getOneDeal(deal)
                #FIXME: Any checks we can do here?
                print 'Trade[%s] -> dealId[%s]' % (str(trade), str(deal['dealId']))

                if TEST_REPORTING:
                    # Reporting Checks
                    self.delayForReports()

                    # Scenario 1: Checking all expected reports (Baseline) against all actual reports
                    print 'Sender checks Report History'
                    # FIXME: Function to build baseline path just like QTP
                    kwargs = {'baseline': r'M:\MarkitWire_QTP\SupportFiles\Reports\Reporting_Baseline\10.0\RATES\Reporting_Smoke\D2E_Cancellation_EUCancel\Sender_CancelDeal.csv',
                              'venues': [ODRF, DF]}
                    # FIXME: When baseline is on server, we should probably store Actual on filer? so provide param to override actual path
                    self.compareDFReportingDetails(self.sender, deal['dealId'], **kwargs)
                        
                   
        except Exception, e:
            print 'Exception: %s' % str(e)
            pass
        finally:
            self.outputRepCompFailures()
            
class RatesSmoke_EndUserAmendments(PyAPITestCase):
    rates_swdml = ('{{M:\MarkitWire_QTP\TradeData\SWDML\CapFloor\3_0\CapFloor001_EUR_10Y_Cap_Buy_SWDML30.xml.swdml.xml}}',)

    amendments = {'CapFloor':   {'//fpml:notionalStepSchedule/fpml:initialValue': 120000001},}

    @disabled('tunneling issues')
    def testRatesSmoke_EndUserAmendments(self):
        """
        COMPLETE
        MWTestName = EUT_EUUniandBiAmend
        MWTestProcess = Exported\Smoke\V31\EUT_EUUniandBiAmend.txt
        """
        print '\ntestRatesSmoke_EndUserAmendments:'
        tunnelTMS = setupTunneling()
        APISession.api_is_initialised = False
        self.sender = APISession(iniFile=GetConfigFilePath('pyapi.ini'))
        self.sender.Connect(os.getenv('SW_UNIT_TEST_HOST'), 240, None)
        self.sender.Login('MWTESTbankBt12', 'MWTESTbankBt12')

        APISession.api_is_initialised = False
        self.receiver = APISession(iniFile=GetConfigFilePath('pyapi.ini'))
        self.receiver.Connect(tunnelTMS, 240, None)
        self.receiver.Login('MWTESTenduserAeut4', 'MWTESTenduserAeut4')
        
        for trade in self.rates_swdml:
            #FIXME: Receiver needs to tunnel
            
            self.sender.defaultLE, self.receiver.defaultLE = 'MWTESTBKLEB1', 'MWTESTEULEA1'
            self.sender.pd = PrivateData(swTradingBookId='Book1').toxml()
            self.receiver.pd = PrivateData(swTradingBookId='Book1').toxml()
            deal = CompleteDirectDeal(self.sender, self.receiver, trade, submitOnly=True)
            deal = getOneDeal(deal)
            with AssertAPIError(swig_pyapi.SWERR_ActionUnavailable):
                self.receiver.DealUpdatePrivateData(deal['receiver'], SinkUpdate(swPrivateData(swPrivateTradeId='BeforePickup')))
            deal['receiver'] = self.receiver.DealPickup(deal['receiver'], self.receiver.pd)
            self.receiver.DealUpdatePrivateData(deal['receiver'], SinkUpdate(swPrivateData(swPrivateTradeId='AfterPickup')))
            deal['receiver'] = self.receiver.waitFor({'dealId':deal['dealId'], 'contractState': 'New', 'newStateStr': 'Pending'})['dvh']
            deal['receiver'] = self.receiver.DealAffirm(deal['receiver'], '', self.receiver.pd, '')
            deal['receiver'] = self.receiver.DealGetVersionHandle(deal['dealId'], swig_pyapi.SWS_LATESTVERSION, swig_pyapi.SWS_LATESTVERSION, swig_pyapi.SWS_MYSIDE)
            swml = self.receiver.DealGetSWML(swig_pyapi.SWML_RECOMMENDED, deal['receiver'])
            self.assertEqual(GetValue(swml, '//swml:swPrivateData/swml:swPrivateTradeId'), 'AfterPickup')
            self.receiver.DealUpdatePrivateData(deal['receiver'], SinkUpdate(swPrivateData(swPrivateTradeId='AfterAffirm')))
            
            deal['sender'] = self.sender.waitFor({'dealId':deal['dealId'], 'contractState': 'New', 'newStateStr': 'Done'})['dvh']
            deal['sender'] = self.sender.DealRelease(deal['sender'], self.sender.pd)
            deal['receiver'] = self.receiver.waitFor({'dealId':deal['dealId'], 'contractState': 'New', 'newStateStr': 'Released'})['dvh']
            deal['receiver'] = self.receiver.DealGetVersionHandle(deal['dealId'], swig_pyapi.SWS_LATESTVERSION, swig_pyapi.SWS_LATESTVERSION, swig_pyapi.SWS_MYSIDE)
            swml = self.receiver.DealGetSWML(swig_pyapi.SWML_RECOMMENDED, deal['receiver'])
            self.assertEqual(GetValue(swml, '//swml:swPrivateData/swml:swPrivateTradeId'), 'AfterAffirm')
            deal['receiver'] = self.receiver.DealUpdatePrivateData(deal['receiver'], SinkUpdate(swPrivateData(swPrivateTradeId='AfterRelease')))
            deal['receiver'] = self.receiver.DealGetVersionHandle(deal['dealId'], swig_pyapi.SWS_LATESTVERSION, swig_pyapi.SWS_LATESTVERSION, swig_pyapi.SWS_MYSIDE)
            swml = self.receiver.DealGetSWML(swig_pyapi.SWML_RECOMMENDED, deal['receiver'])
            amendArgs = self.amendments[GetValue(swml, '//swml:swProductType')]
            deal = CompleteAmendment(self.sender, self.receiver, deal['sender'], trade, submitOnly=True, override=amendArgs)[0]
            deal['receiver'] = self.receiver.DealGetVersionHandle(deal['dealId'], swig_pyapi.SWS_LATESTVERSION, swig_pyapi.SWS_LATESTVERSION, swig_pyapi.SWS_MYSIDE)
            swml = self.receiver.DealGetSWML(swig_pyapi.SWML_RECOMMENDED, deal['receiver'])
            self.assertEqual(GetValue(swml, '//swml:swPrivateData/swml:swPrivateTradeId'), 'AfterRelease')
            print '--',trade,'->','dealId:',deal['dealId']

class RatesSmoke_PBPullRevise(PyAPITestCase):
    rates_swdml = ('{{M:\MarkitWire_QTP\TradeData\SWDML\BasisSwap\4.2\PrimeBrokered\BS_42_EUR_1Y.xml.swdml.xml}}',)
    
    users = {'sender':        'MWTESTbankAt13',
             'receiver':      'MWTESTenduserAeut3',
             'primebroker':   'MWTESTbankCt11'}

    amendments = {'Single Currency Basis Swap':     {'//fpml:swapStream[1]//fpml:notionalStepSchedule/fpml:initialValue': 120000001,
                                                     '//fpml:swapStream[2]//fpml:notionalStepSchedule/fpml:initialValue': 120000001},}

    def testRatesSmoke_PBPullRevise(self):
        """
        COMPLETE - FAILING
        MWTestName = PB_A2E_PullRevise
        MWTestProcess = Exported\Smoke\V31\PB_A2E_PullRevise.txt
        """
        print '\ntestRatesSmoke_PBPullRevise:'
        for trade in self.rates_swdml:
            pb = self.primebroker
            eb = self.sender
            eu = self.receiver
            eb.defaultLE, eu.defaultLE, pb.defaultLE = 'MWTESTBKLEA1', 'MWTESTEULEA1', 'MWTESTBKLEC1'
            eb.pd = PrivateData(swTradingBookId='Book1').toxml()
            eu.pd = PrivateData(swTradingBookId='Book1').toxml()
            pb.pd = PrivateData(swTradingBookId='Book1').toxml()
            dvhs = CompletePrimeBrokeredDeal(eb, eu, pb, trade, submitOnly=True)
            if dvhs.has_key('parent'):
                parent, ebDeal, euDeal = dvhs['parent'], [], []
            else:
                # support older versions
                parent, ebDeal, euDeal = dvhs['primeBroker'][0], [], []
            
            parent['endUser'] = eu.DealPickup(parent['endUser'], eu.pd)
            eb.waitFor({'dealId': parent['dealId'], 'contractState': 'PrimeBrokered', 'newStateStr': 'Pending'})['dvh']
            parent['primeBroker'] = pb.waitFor({'dealId': parent['dealId'], 'contractState': 'PrimeBrokered', 'newStateStr': 'Pending'})['dvh']
            parent['primeBroker'] = pb.DealPickup(parent['primeBroker'], pb.pd)
            parent['execBroker'] = eb.waitFor({'dealId': parent['dealId'], 'contractState': 'PrimeBrokered', 'newStateStr': 'Pending'})['dvh']
            parent['execBroker'] = eb.DealPull(parent['execBroker'])
            parent['endUser'] = eu.waitFor({'dealId': parent['dealId'], 'contractState': 'PrimeBrokered', 'newState': swig_pyapi.SWDS_AwaitingCptyAction})['dvh']
            eu.DealSendChatMessage(parent['endUser'], 'Awaiting change')
            eb.waitFor({'dealId': parent['dealId'], 'contractState': 'PrimeBrokered', 'newStateStr': 'CptyChat'})
            parent['primeBroker'] = pb.waitFor({'dealId': parent['dealId'], 'contractState': 'PrimeBrokered', 'newStateStr': 'CptyChat'})['dvh']
            pb.DealSendChatMessage(parent['primeBroker'], 'Awaiting change')
            parent['execBroker'] = eb.waitFor({'dealId': parent['dealId'], 'contractState': 'PrimeBrokered', 'newStateStr': 'CptyChat'})['dvh']
            parent['execBroker'] = eb.DealSendChatMessage(parent['execBroker'], 'Making change now')
            swdml = self.parseSampleTrade(trade)
            amendArgs = self.amendments[GetValue(swdml, '//swml:swProductType')]
            for key, value in amendArgs.iteritems() :
                swdml = SetValue(swdml, key, value)
            parent['execBroker'] = eb.DealAffirm(parent['execBroker'], swdml, eb.pd, '')
            parent['endUser'] = eu.waitFor({'dealId': parent['dealId'], 'contractState': 'PrimeBrokered', 'newStateStr': 'Pending', 'newState': swig_pyapi.SWDS_AwaitingMyAction})['dvh']
            parent['endUser'] = eu.DealAffirm(parent['endUser'], '', eu.pd, '')
            
            parent['endUser'] = eu.waitFor({'dealId': parent['dealId'], 'contractState': 'PrimeBrokered', 'newStateStr': 'PrimaryAgree'})
            parent['primeBroker'] = pb.DealGetVersionHandle(parent['dealId'], swig_pyapi.SWS_LATESTVERSION, swig_pyapi.SWS_LATESTVERSION, swig_pyapi.SWS_MYSIDE)
            parent['primeBroker'] = pb.DealAccept(parent['primeBroker'], pb.pd)
            parent['primeBroker'] = pb.waitFor({'dealId': parent['dealId'], 'contractState': 'PrimeBrokered', 'newStateStr': 'Released'})['dvh']
            # Seems flaky at this point - needs further investigation
            dealIdA = pb.waitFor({'swPrimeBrokerTradeId': parent['dealId'], 'contractState': 'New-PrimeBrokered', 'newStateStr': 'Pending'})['dealId']
            dealIdB = pb.waitFor({'swPrimeBrokerTradeId': parent['dealId'], 'contractState': 'New-PrimeBrokered', 'newStateStr': 'Sent'})['dealId']

            try:
                eb.DealGetVersionHandle(dealIdA, swig_pyapi.SWS_LATESTVERSION, swig_pyapi.SWS_LATESTVERSION, swig_pyapi.SWS_MYSIDE)
                ebDeal = ({'dealId': dealIdA})
                euDeal = ({'dealId': dealIdB})
            except APIError, e:
                ebDeal = ({'dealId': dealIdB})
                euDeal = ({'dealId': dealIdA})

            euDeal['primeBroker'] = pb.DealGetVersionHandle(euDeal['dealId'], swig_pyapi.SWS_LATESTVERSION, swig_pyapi.SWS_LATESTVERSION, swig_pyapi.SWS_MYSIDE)
            euDeal['primeBroker'] = pb.DealAffirm(euDeal['primeBroker'], '', pb.pd, '')
            ebDeal['primeBroker'] = pb.DealGetVersionHandle(ebDeal['dealId'], swig_pyapi.SWS_LATESTVERSION, swig_pyapi.SWS_LATESTVERSION, swig_pyapi.SWS_MYSIDE)
            ebDeal['primeBroker'] = pb.DealAffirm(ebDeal['primeBroker'], '', pb.pd, '')
            ebDeal['primeBroker'] = pb.waitFor({'dealId': ebDeal['dealId'], 'contractState': 'New-PrimeBrokered', 'newStateStr': 'Done', 'newState': swig_pyapi.SWDS_DealUpdated})['dvh']
            pb.DealRelease(ebDeal['primeBroker'], pb.pd)
            ebDeal['execBroker'] = eb.DealGetVersionHandle(ebDeal['dealId'], swig_pyapi.SWS_LATESTVERSION, swig_pyapi.SWS_LATESTVERSION, swig_pyapi.SWS_MYSIDE)
            eb.DealRelease(ebDeal['execBroker'], eb.pd)
            euDeal['primeBroker'] = pb.waitFor({'dealId': euDeal['dealId'], 'contractState': 'New-PrimeBrokered', 'newStateStr': 'Done', 'newState': swig_pyapi.SWDS_DealUpdated})['dvh']
            pb.DealRelease(euDeal['primeBroker'], pb.pd)
            euDeal['endUser'] = eu.waitFor({'dealId': euDeal['dealId'], 'contractState': 'New-PrimeBrokered', 'newStateStr': 'Released', 'newState': swig_pyapi.SWDS_DealUpdated})['dvh']
            print '--',trade,'->','parent:',parent['dealId'],'execBroker:',ebDeal['dealId'],'endUser:',euDeal['dealId']

class RatesSmoke_BAPIAllocation(PyAPITestCase):
    rates_swbml = ('{{M:\MarkitWire_QTP\TradeData\SWBML\SingleCurrencyInterestRateSwap\4.2\IRS_JPY_LIBOR_VANILLA_PAY_SWBML_42.xml.swbml.xml}}',)

    if os.environ.get('SW_CLIENTFACING', 'no') == 'no':
        # host is not client facing, probably a TnH env
        users = {'broker':         'MWTESTbrokerAbr1',
                 'receiverA':      'MWTESTbankBdapi1',
                 'receiverB':      'MWTESTbankCdapi1'}
    else:
        users = {'broker':         'MWTESTbrokerAbra1',
                 'receiverA':      'MWTESTbankBdapi1',
                 'receiverB':      'MWTESTbankCdapi1'}

    def testRatesSmoke_BAPIAllocation(self):
        """
        MWTestName = SMK_BAPIAlloc_DAPI2DAPI
        MWTestProcess = Exported\Smoke\V31\SMK_BAPIAlloc_DAPI2DAPI.txt

        Note: only works in 10.0 client or greater
        """
        print '\ntestRatesSmoke_BAPIAllocation:'
        for trade in self.rates_swbml:
            inf = SampleTradeInfo(PyAPITestCase.readSrcFile(trade[2:-2])).populate()

            def MakeAllocation(amount):
                # Create a product specific allocation of the given amount including IA
                # (because we include IA, we have to manually create the allocations here)
                partyHRef = lambda party: {'href': inf.getPartyRef(party)}
                notional = allocatedNotional(inf.currency, amount)
                ia = independentAmount(paymentDetail(paymentAmount('USD', '100000')),
                                       payerPartyReference=partyHRef('A'),
                                       receiverPartyReference=partyHRef('B'))
                alloc = swbAllocation(notional, ia, swbBrokerTradeId=GenerateNewBrokeredDealId())
                if inf.allocationsRequireStreamRefs:
                    alloc.payerPartyReference, alloc.receiverPartyReference = partyHRef('A'), partyHRef('B')
                    alloc.swbStreamReference = {'href': inf.hash + inf.streams[0]}
                else:
                    alloc.buyerPartyReference, alloc.sellerPartyReference = partyHRef('A'), partyHRef('B')
                return alloc

            inf.amount = int(float(inf.amount))
            amt1 = inf.amount / 2
            amt2 = inf.amount - amt1
            allocs = swbAllocations(swbAllocation=[MakeAllocation(amt1), MakeAllocation(amt2)])
            self.receiverA.defaultLE, self.receiverB.defaultLE = 'MWTESTBKLEB1', 'MWTESTBKLEC1'
            self.broker.pd = PrivateData(swTradingBookId='Book1').toxml()
            self.receiverA.pd = PrivateData(swTradingBookId='Book1').toxml()
            self.receiverB.pd = PrivateData(swTradingBookId='Book1').toxml()
            deal = CompleteBrokeredDeal(self.broker, self.receiverA, self.receiverB, trade, allocations=allocs, affirmWithSwdml=True)
            deal = getOneDeal(deal)
            for who, role  in ((self.receiverA, 'receiverA'), (self.receiverB, 'receiverB')):
                swml = Parse(who.DealGetSWML(inf.version.replace('-', '.'), deal[role]))
                # Notionals
                self.assertEqual(GetValue(swml, '//swml:swAllocation[1]/fpml:allocatedNotional/fpml:amount'), str(amt1))
                self.assertEqual(GetValue(swml, '//swml:swAllocation[2]/fpml:allocatedNotional/fpml:amount'), str(amt2))
                # Independent amounts
                swAllocations = EvalXPath(swml, '//swml:swAllocations')[0]
                self.assertEqual(GetValue(swAllocations, './/swml:swAllocation[1]/fpml:independentAmount//fpml:amount'), '100000')
                self.assertEqual(GetValue(swAllocations, './/swml:swAllocation[2]/fpml:independentAmount//fpml:amount'), '100000')

                if inf.version in ('3-0', '3-1'):
                    payment = EvalXPath(swml, '//fpml:additionalPayment')[0]
                    self.assertEqual(GetValue(payment, 'paymentType'), 'Independent Amount')
                else:
                    payment = EvalXPath(swml, '//fpml:collateral//fpml:independentAmount')[0]

                self.assertEqual(GetValue(payment, 'amount'), '200000')
                
            # Wait for Allocated - released notifications
            self.receiverA.waitFor({'dealId':deal['dealId'], 'contractState': 'Allocated', 'newStateStr':'Released'})
            # Wait for the 2 children to be released
            criteria = { 'contractState': 'New-Allocation', 'newStateStr': 'Released', 'swAllocatedParentTradeId': deal['dealId'] }
            nfs = [self.receiverA.waitFor(criteria)['dealId'] for i in xrange(2)]
            print '--',trade,'->','brokerId:',deal['brokerId'],'dealId:',deal['dealId'],'childIds:',nfs

class RatesSmoke_DealerTransfer(TestReportingBase):
    global TEST_REPORTING
    rates_swdml = ('{{M:\MarkitWire_QTP\TradeData\SWDML\FRA\3_0\FRA001_EUR_6m_Spot_Buy_SWDML30.xml.swdml.xml}}',)
    users = {'sender':         '%sTESTbankCt12' % ('DF' if TEST_REPORTING else 'MW'),
             'receiver':       '%sTESTbankBt13' % ('DF' if TEST_REPORTING else 'MW'),
             'senderTransfer': '%sTESTbankCt13' % ('DF' if TEST_REPORTING else 'MW')}

    def testRatesSmoke_DealerTransfer(self):
        """
        COMPLETE
        MWTestName = D2D_Transfer
        MWTestProcess = Exported\Smoke\V31\D2D_Transfer.txt
        """
        print '\ntestRatesSmoke_DealerTransfer:'
        try:
            for trade in self.rates_swdml:
                self.sender.defaultLE, self.receiver.defaultLE = 'MWTESTBKLEC1', 'MWTESTBKLEB1'
                self.senderTransfer.defaultLE = self.sender.defaultLE
                self.sender.pd = PrivateData(swTradingBookId='Book1').toxml()
                self.senderTransfer.pd = PrivateData(swTradingBookId='Book1').toxml()
                self.receiver.pd = PrivateData(swTradingBookId='Book1').toxml()
                deal = CompleteDirectDeal(self.sender, self.receiver, trade, submitOnly=True)
                deal = getOneDeal(deal)
                deal['receiver'] = self.receiver.DealPickup(deal['receiver'], self.receiver.pd)
                deal['sender'] = self.sender.waitFor({'dealId':deal['dealId'], 'newStateStr':'Pending', 'newState': swig_pyapi.SWDS_AwaitingCptyAction})['dvh']
                deal['sender'] = self.sender.DealTransfer(deal['sender'], self.sender.pd, self.senderTransfer, 'Please take this deal')
                deal['senderTransfer'] = self.senderTransfer.waitFor({'dealId':deal['dealId'], 'newStateStr':'Transferred'})['dvh']
                deal['receiver'] = self.receiver.DealAffirm(deal['receiver'], '', self.receiver.pd, '')
                deal['senderTransfer'] = self.senderTransfer.waitFor({'dealId':deal['dealId'], 'newStateStr':'Done'})['dvh']
                deal['senderTransfer'] = self.senderTransfer.DealPickup(deal['senderTransfer'], self.senderTransfer.pd)
                deal['senderTransfer'] = self.senderTransfer.DealRelease(deal['senderTransfer'], self.senderTransfer.pd)
                deal['receiver'] = self.receiver.waitFor({'dealId':deal['dealId'], 'newStateStr':'Done'})['dvh']
                deal['receiver'] = self.receiver.DealRelease(deal['receiver'], self.receiver.pd)
                print '--',trade,'->','dealId:',deal['dealId']

                if TEST_REPORTING:
                    # Reporting Checks
                    self.delayForReports()

                    # Scenario 1: Checking all expected reports (Baseline) against all actual reports
                    print 'Sender checks Report History'
                    # FIXME: Function to build baseline path just like QTP
                    kwargs = {'baseline': r'M:\MarkitWire_QTP\SupportFiles\Reports\Reporting_Baseline\10.0\RATES\Reporting_Smoke\D2D_Transfer\ReceiverSideA1_D2DTransfer.csv',
                              'venues': [ODRF, DF]}
                    # FIXME: When baseline is on server, we should probably store Actual on filer? so provide param to override actual path
                    self.compareDFReportingDetails(self.sender, deal['dealId'], **kwargs)
                    
        except Exception, e:
            print 'Exception: %s' % str(e)
            pass
        finally:
            self.outputRepCompFailures()

def SetClearing(swdml, ClientClearing='false'):
    hdr = swTradeHeader(swClearingHouse(partyId='SWTESTCHLE1'),
                        swManualConfirmationRequired='false',
                        swClearingNotRequired='false',
                        swStandardSettlementInstructions='true',
                        swAutoSendForClearing='true',
                        swClientClearing=ClientClearing)
    return ImportFragmentUnder(RemoveNode(swdml, 'swTradeHeader'), '//swml:swExtendedTradeDetails' , hdr.toxml(), namespace='swml')
                      
def overrideTradeDates(swdml):
    #Note: This will overwrite swdml dates
    today = date.today()
    
    termDate = today + timedelta(calendar.monthrange(today.year, today.month)[1])
    
    rollConvention = str(termDate.day)
    # the 31st is not allowed as a rolldate by the XML stylesheet, so we have to use EOM (end of month) instead.
    if rollConvention == "31":
        rollConvention = "EOM"

    swdml = SetValue(swdml, '//fpml:tradeHeader/fpml:tradeDate', today)
    for leg in ['floatingLeg', 'fixedLeg']:
        swdml = SetValue(swdml, '//fpml:swapStream[@id="%s"]//fpml:effectiveDate/fpml:unadjustedDate' % leg, today.strftime('%Y-%m-%d'))
        swdml = SetValue(swdml, '//fpml:swapStream[@id="%s"]//fpml:terminationDate/fpml:unadjustedDate' % leg, termDate.strftime('%Y-%m-%d'))
        swdml = SetValue(swdml, '//fpml:swapStream[@id="%s"]//fpml:rollConvention' % leg, rollConvention)
    return swdml

class RatesSmoke_Clearing_MtoNMCB(PyAPITestCase):
    rates_swdml = ('{{M:\MarkitWire_QTP\TradeData\SWDML\SingleCurrencyInterestRateSwap\4_2\42_IRS_CAD_WithBreak.xml.swdml.xml}}',)

    users = {'sender':       'MWbankEtrader4',
             'receiver':     'MWbankFtrader4'}

    def testRatesSmoke_Clearing_MtoNMCB(self):
        """
        MWTestName = D2C_MtoNMCB
        MWTestProcess = Exported\Smoke\V31\D2C_MtoNMCB.txt
        """
        print '\ntestRatesSmoke_Clearing_MtoNMCB:'
        def override(swdml):
            swdml = overrideTradeDates(swdml)
            swdml = SetClearing(swdml, ClientClearing='true')
            #print Print(swdml)
            return swdml
        
        for trade in self.rates_swdml:
            self.sender.defaultLE, self.receiver.defaultLE, self.receiver.privateFundLE, self.receiver.clearingBrokerId = 'MWBKLEE2', 'MWBKLEF1', 'MWBKLEF1', 'MWBKLEG2'
            self.sender.pd = PrivateData(swTradingBookId='Book1', swClearingBrokerId=self.receiver.clearingBrokerId).toxml()
            self.receiver.pd = PrivateData(swTradingBookId='Book1', swClearingBrokerId=self.receiver.clearingBrokerId).toxml()
            deal = CompleteDirectDeal(self.sender, self.receiver, trade, submitOnly=True, override=override)
            deal = getOneDeal(deal)
            deal['receiver'] = self.receiver.DealPickup(deal['receiver'], self.receiver.pd)
            deal['receiver'] = self.receiver.DealAffirm(deal['receiver'], '', PrivateData(swPrivateFundId=self.receiver.privateFundLE, swClearingBrokerId=self.receiver.clearingBrokerId,swTradingBookId='Book1').toxml(), '')
            deal['receiver'] = self.receiver.DealRelease(deal['receiver'], self.receiver.pd)
            deal['sender'] = self.sender.waitFor({'dealId': deal['dealId'], 'newStateStr': 'Done'})['dvh']
            deal['sender'] = self.sender.DealRelease(deal['sender'], self.sender.pd)
            self.sender.waitFor({'dealId': deal['dealId'], 'majorVer': 2, 'contractState': 'Clearing', 'newStateStr': 'SentForClearing'})
            self.receiver.waitFor({'dealId': deal['dealId'], 'majorVer': 2, 'contractState': 'Clearing', 'newStateStr': 'SentForClearing'})
            print '--',trade,'->','dealId:',deal['dealId']
            
class RatesSmoke_Clearing_MtoM(PyAPITestCase):
    rates_swdml = ('{{M:\MarkitWire_QTP\TradeData\SWDML\SingleCurrencyInterestRateSwap\4_2\42_IRS_CAD_WithBreak.xml.swdml.xml}}',)

    users = {'sender':        'MWbankEtrader5',
             'receiver':      'MWbankFtrader5'}

    def testRatesSmoke_Clearing_MtoM(self):
        """
        MWTestName = D2D_MtoM
        MWTestProcess = Exported\Smoke\V31\D2D_MtoM.txt
        """
        print '\ntestRatesSmoke_Clearing_MtoM:'
        
        def override(swdml):
            swdml = overrideTradeDates(swdml)
            swdml = SetClearing(swdml)
            #print Print(swdml)
            return swdml

        for trade in self.rates_swdml:
            self.sender.defaultLE, self.receiver.defaultLE, self.receiver.clearingBrokerId = 'MWBKLEE2', 'MWBKLEF2', 'MWBKLEG2'
            self.sender.pd = PrivateData(swTradingBookId='Book1', swClearingBrokerId=self.receiver.clearingBrokerId).toxml()
            self.receiver.pd = PrivateData(swTradingBookId='Book1', swClearingBrokerId=self.receiver.clearingBrokerId).toxml()
            deal = CompleteDirectDeal(self.sender, self.receiver, trade, submitOnly=True, override=override)
            deal = getOneDeal(deal)
            deal['receiver'] = self.receiver.DealPickup(deal['receiver'], PrivateData(swClearingHouseId='SWTESTCHLE1',swTradingBookId='Book1').toxml())
            deal['receiver'] = self.receiver.DealAffirm(deal['receiver'], '', self.receiver.pd, '')
            deal['receiver'] = self.receiver.DealRelease(deal['receiver'], self.receiver.pd)
            deal['sender'] = self.sender.waitFor({'dealId': deal['dealId'], 'newStateStr': 'Done'})['dvh']
            deal['sender'] = self.sender.DealRelease(deal['sender'], self.sender.pd)
            self.sender.waitFor({'dealId': deal['dealId'], 'majorVer': 2, 'contractState': 'Clearing', 'newStateStr': 'SentForClearing'})
            self.receiver.waitFor({'dealId': deal['dealId'], 'majorVer': 2, 'contractState': 'Clearing', 'newStateStr': 'SentForClearing'})
            print '--',trade,'->','dealId:',deal['dealId']

class RatesSmoke_5WayPartialNovation(PyAPITestCase):
    rates_swdml = ('{{M:\MarkitWire_QTP\TradeData\SWDML\Swaption\4_2\DFNovation\SwaptionAUD1y6m3y.xml.swdml.xml}}',)

    users = {'outgoing':       'MWTESTbankAt14',
             'remaining':      'MWTESTbankBt14',
             'incoming':       'MWTESTbankCt14'}

    swdmlVersion = swig_pyapi.SWDML_4_2
    feeXml = payment(paymentDate(dateAdjustments(businessCenters(businessCenter='CATO'),
                                                 businessDayConvention='MODFOLLOWING'),
                                 unadjustedDate='2013-04-24'),
                     paymentAmount(currency='CAD', amount='10000'),
                     payerPartyReference={'href':'partyA'},
                     receiverPartyReference={'href':'partyE'},
                     paymentType='Novation').toxml()
    
    def addNovationFee(self, swdml, addFee, feeXml, feeLEs):
        if not addFee:
            return swdml
        swdml = Parse(swdml)
        if feeLEs is not None:
            # Allow the LE used for the Fee to be overridden
            # FeeLEs must be [bicA, bicB] for payer and receiver of the fee
            FindOrAddPartyToSwdml(swdml, feeLEs[0])
            FindOrAddPartyToSwdml(swdml, feeLEs[1])
        return SetNovationFee(swdml, feeXml)

    def fnArgsNov(self, outgoing, submitOnly=False, addFee=False, feeXml=None, feeLEs=None, earlyAffirm=False, remainingAffirmWithChanges=False):
        # forcing remaining to affirm with changes means incoming has to re-affirm to take to Done
        self.remainingAffirmWithChanges = remainingAffirmWithChanges

        # We use hackConfSWDML to poke in the correct df info for incoming & remaining when affirming
        return {'swdmlVersion': self.swdmlVersion,
                'submitOnly': submitOnly,
                'earlyAffirm': earlyAffirm,
                'confOverride': lambda swdml: self.addNovationFee(swdml, addFee=addFee, feeXml=feeXml, feeLEs=feeLEs)}

    def testRatesSmoke_5WayPartialNovation(self):
        """
        MWTestName = 5WayParNov_D2A2A
        MWTestProcess = Exported\Smoke\V31\5WayParNov_D2A2A.txt

        Note: only works in 10.0 client or greater
        """
        print '\ntestRatesSmoke_5WayPartialNovation:'
        for trade in self.rates_swdml:
            self.outgoing.pd = PrivateData(swTradingBookId='Book1').toxml()
            self.remaining.pd = PrivateData(swTradingBookId='Book1').toxml()
            self.incoming.pd = PrivateData(swTradingBookId='Book1').toxml()
            self.outgoing.defaultLE, self.incoming.defaultLE, self.remaining.defaultLE, self.remaining.secondLE = 'MWTESTBKLEA1', 'MWTESTBKLEC1', 'MWTESTBKLEB1', 'MWTESTBKLEB2'
            deal = CompleteDirectDeal(self.outgoing, self.remaining, trade)
            deal = getOneDeal(deal)
            feeLEs = ['MWTESTBKLEA1', 'MWTESTBKLEC2']
            deal = CompleteNovationDeal(self.outgoing, self.incoming, self.remaining, (deal['sender'], ''), newRemaining=self.remaining, newRemainingLE=self.remaining.secondLE, **self.fnArgsNov(self.outgoing, addFee=True, feeXml=self.feeXml, feeLEs=feeLEs, remainingAffirmWithChanges=False))
            oldDeal = getOneDeal(deal['olddeal'])
            conf = getOneDeal(deal['confirmation'])
            newDeal = getOneDeal(deal['newdeal'])
            print '--',trade,'->','olddeal:',oldDeal['dealId'],'confirmation:',conf['dealId'],'newdeal:', newDeal['dealId']
            
class RatesSmoke_4WayFullNovation(PyAPITestCase):
    rates_swdml = ('{{M:\MarkitWire_QTP\TradeData\SWDML\OIS\3_0\Smoke_OIS001_USD_SWDML30.xml.swdml.xml}}',)

    users = {'sender':       'MWTESTbankBdapi5',
             'receiver':     'MWTESTsinglesidedAssu1',
             'incoming':     'MWTESTbankCdapi4'}

    if os.environ.get('SW_CLIENTFACING', 'no') == 'no':
        # host is not client facing, probably a TnH env
        les = 'MWTESTBKLEB1', 'MWTESTBKLEC1', 'MWTESTSSLEA1', 'MWTESTSSLEA2'
    else:
        les = 'MWTESTBKLEB1', 'MWTESTBKLEC1', 'MWTESTSSLEA1_SSP', 'MWTESTSSLEA2_SSP'

    def testRatesSmoke_4WayFullNovation(self):
        """
        MWTestName = 4WayFullNov_API2SS
        MWTestProcess = Exported\Smoke\V31\4WayFullNov_API2SS.txt

        Note: only works in 10.0 client or greater
        """
        print '\ntestRatesSmoke_4WayFullNovation:'
        for trade in self.rates_swdml:
            outgoing = self.sender
            remaining = self.receiver
            incoming = self.incoming
            outgoing.defaultLE, incoming.defaultLE, remaining.defaultLE, remaining.secondLE = self.les
            setManualConf = lambda swdml: SetValue(swdml, '//swml:swManualConfirmationRequired', 'true')
            kwArgs = {'override': setManualConf}
            deal = CompleteDirectDeal(outgoing, remaining, trade, **kwArgs)
            deal = getOneDeal(deal)
            deal = CompleteNovationDeal(outgoing, incoming, remaining, (deal['sender'], ''), newRemaining=remaining, newRemainingLE=remaining.secondLE)
            oldDeal = getOneDeal(deal['olddeal'])
            conf = getOneDeal(deal['confirmation'])
            newDeal = getOneDeal(deal['newdeal'])
            print '--',trade,'->','olddeal:',oldDeal['dealId'],'confirmation:',conf['dealId'],'newdeal:',newDeal['dealId']
    
if __name__ == "__main__":
    main_test()
