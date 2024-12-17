# A port of the QTP Production Smoke tests for Equities

"""
Current test implementations:
testEquitySmoke_DealerTerminate
testEquitySmoke_3WayFullNovation
testEquitySmoke_UniamendSingleSided
"""

from pyapi.util import *
from pyapi.swxml import GeneratePositionChangeXML, PrivateData, Print, GetValue
from pyapi.deal import CompleteDirectDeal, CompletePostTradeEvent, CompleteBrokeredDeal, CompleteNovationDeal
from pyapi.mwxml.mwSinkUpdate import *

class EquitySmoke_DealerTerminate(PyAPITestCase):
    equity_swdml = ('{{M:\MarkitWire_QTP\TradeData\SWDML_Equity_4.9\EIVS.xml.swdml.xml}}',)
    users = {'sender':         'MWTESTbankAdapi2',
             'receiver':       'MWTESTbankBdapi2'}

    def testEquitySmoke_DealerTerminate(self):
        """
        MWTestName = A2D_Terminate
        MWTestProcess = Exported\Smoke\V31\A2D_Terminate.txt
        """
        print '\ntestEquitySmoke_DealerTerminate:'
        for trade in self.equity_swdml:
            self.sender.defaultLE, self.receiver.defaultLE = 'MWTESTBKLEA1', 'MWTESTBKLEB1'
            self.sender.pd = PrivateData(swTradingBookId='Book1').toxml()
            self.receiver.pd = PrivateData(swTradingBookId='Book1').toxml()
            deal = CompleteDirectDeal(self.sender, self.receiver, trade)[0]
            swdml = self.sender.DealGetSWDML(swig_pyapi.SWML_RECOMMENDED, deal['sender'])
            numberOfUnits = GetValue(swdml, '//fpml:variance/fpml:vegaNotionalAmount')
            pteXml = GeneratePositionChangeXML(swdml, amendmentType='Termination', terminationType='Full', newNumberOfUnits='0', numberOfUnits=numberOfUnits)
            deal = CompletePostTradeEvent(self.sender, self.receiver, deal['sender'], pteXml)[0]
            self.sender.waitFor({'dealId': deal['dealId'], 'contractState': 'Cancelled', 'newStateStr': 'Released'})
            print '--',trade,'->','dealId:',deal['dealId']

class EquitySmoke_3WayFullNovation(PyAPITestCase):
    equity_swbml = ('{{M:\MarkitWire_QTP\TradeData\SWBML\EquityIndexOption\4_9\EIO_AmericasISDA2009_4.9WithAveraging.xml.swbml.xml}}',)
    if os.environ.get('SW_CLIENTFACING', 'no') == 'no':
        # host is not client facing, probably a TnH env
        users = {'broker':     'MWTESTbrokerAbr3',
                 'outgoing':   'MWTESTbankAdapi4',
                 'remaining':  'MWTESTbankBdapi4',
                 'incoming':   'MWTESTbankCdapi3'}
    else:
        users = {'broker':     'MWTESTbrokerAbra3',
                 'outgoing':   'MWTESTbankAdapi4',
                 'remaining':  'MWTESTbankBdapi4',
                 'incoming':   'MWTESTbankCdapi3'}

    def testEquitySmoke_3WayFullNovation(self):
        """
        MWTestName = 3WayFullNovation_B2A2A
        MWTestProcess = Exported\Smoke\V31\3WayFullNovation_B2A2A.txt
        """
        print '\ntestEquitySmoke_3WayFullNovation:'
        for trade in self.equity_swbml:
            self.outgoing.defaultLE, self.remaining.defaultLE, self.incoming.defaultLE = 'MWTESTBKLEA1', 'MWTESTBKLEB1', 'MWTESTBKLEC1'
            self.outgoing.pd = PrivateData(swTradingBookId='Book1').toxml()
            self.remaining.pd = PrivateData(swTradingBookId='Book1').toxml()
            self.incoming.pd = PrivateData(swTradingBookId='Book1').toxml()
            deal = CompleteBrokeredDeal(self.broker, self.outgoing, self.remaining, trade)[0]
            deal = CompleteNovationDeal(self.outgoing, self.incoming, self.remaining, (deal['receiverA'], ''), partial=False)
            print '--',trade,'->','olddeal:',deal['olddeal'][0]['dealId'],'confirmation:',deal['confirmation'][0]['dealId'],'newdeal:',deal['newdeal'][0]['dealId']

class EquitySmoke_UniamendSingleSided(PyAPITestCase):
    equity_swdml = ('{{M:\MarkitWire_QTP\TradeData\SWDML\EquityShareSwap\4.9\Smoke_4.9_ESS_SWDML_V10.xml.swdml.xml}}',)
    users = {'sender':     'MWTESTbankCdapi2',
             'receiver':   'MWTESTsinglesidedAssu1',
             'ds_sender':  'MWTESTbankCds1'}
    if os.environ.get('SW_CLIENTFACING', 'no') == 'no':
        # host is not client facing, probably a TnH env
        les = ('MWTESTBKLEC1', 'MWTESTSSLEA1')
    else:
        les = ('MWTESTBKLEC1', 'MWTESTSSLEA1_SSP')
        
    def testEquitySmoke_UniamendSingleSided(self):
        """
        MWTestName = UniAmend_API2SS
        MWTestDescription = 
        MWTestProcess = Exported\Smoke\ALL_ENV\UniAmend_API2SS.txt
        MWUserMap = Smoke\ALL_ENV_UserMap\SV2_DAPI2SS.txt
        MWTestData = SWDML\EquityShareSwap\4.9\Smoke_4.9_ESS_SWDML.xml
        """
        print '\ntestEquitySmoke_UniamendSingleSided:'
        for trade in self.equity_swdml:
            self.sender.defaultLE, self.receiver.defaultLE = self.les
            salesCredit = '40000'
            privTradeId = 'TEST16'
            deal = CompleteDirectDeal(self.sender, self.receiver, trade, submitOnly=True)[0]
            deal['ds_sender'] = self.ds_sender.waitFor({'dealId': deal['dealId'], 'newState': swig_pyapi.SWDS_DealUpdated, 'newStateStr': 'Done'})['dvh']
            self.ds_sender.DealUpdatePrivateData(deal['ds_sender'], SinkUpdate(swPrivateData(swSalesCredit=salesCredit, swPrivateTradeId=privTradeId)))
            deal['sender'] = self.sender.waitFor({'dealId': deal['dealId'], 'newState': swig_pyapi.SWDS_DealUpdated, 'newStateStr': 'Done'})['dvh']
            deal['sender'] = self.sender.DealGetVersionHandle(deal['dealId'], swig_pyapi.SWS_LATESTVERSION, swig_pyapi.SWS_LATESTVERSION, swig_pyapi.SWS_MYSIDE)
            swml = self.sender.DealGetSWML(swig_pyapi.SWML_RECOMMENDED, deal['sender'])        
            self.assertEqual(GetValue(swml, '//swml:swPrivateData/swml:swSalesCredit'), salesCredit)
            self.assertEqual(GetValue(swml, '//swml:swPrivateData/swml:swPrivateTradeId'), privTradeId)
            deal['sender'] = self.sender.DealRelease(deal['sender'], "<PrivateData/>")
            print '--',trade,'->','dealId:',deal['dealId']

class EquitySmoke_TransferPrePickup(PyAPITestCase):
    equity_swbml = ('{{M:\MarkitWire_QTP\TradeData\SWBML\EquityShareOption\4_9\ESO_AmericasPrivate_4.9.xml.swbml.xml}}',)
    if os.environ.get('SW_CLIENTFACING', 'no') == 'no':
        # host is not client facing, probably a TnH env
        users = {'broker':     'MWTESTbrokerAbr2',
                 'receiverA':  'MWTESTbankAdapi2',
                 'receiverA2': 'MWTESTbankAdapi3',
                 'receiverB':  'MWTESTbankBdapi2'}
    else:
        users = {'broker':     'MWTESTbrokerAbra2',
                 'receiverA':  'MWTESTbankAdapi2',
                 'receiverA2': 'MWTESTbankAdapi3',
                 'receiverB':  'MWTESTbankBdapi2'}
        
    def testEquitySmoke_TransferPrePickup(self):
        """
        MWTestName = BAPI2API2API_TransferPrePickUp
        MWTestProcess = Exported\Smoke\ALL_ENV\BAPI2API2API_TransferPrePickUp.txt
        """
        print '\ntestEquitySmoke_TransferPrePickup:'
        for trade in self.equity_swbml:
            self.receiverA.defaultLE, self.receiverB.defaultLE = 'MWTESTBKLEA1', 'MWTESTBKLEB1'
            self.receiverA.pd = PrivateData(swTradingBookId='Book1').toxml()
            self.receiverB.pd = PrivateData(swTradingBookId='Book1').toxml()
            self.receiverA2.pd = PrivateData(swTradingBookId='Book1').toxml()

            kwargs = {'submitOnly': True}
            deal = CompleteBrokeredDeal(self.broker, self.receiverA, self.receiverB, trade, **kwargs)[0]
            deal['receiverA'] = self.receiverA.DealTransfer(deal['receiverA'], self.receiverA.pd, self.receiverA2, 'Please take this deal')
            deal['receiverA2'] = self.receiverA2.waitFor({'dealId':deal['dealId'], 'newState':swig_pyapi.SWDS_PendingBrokeredDeal})['dvh']
            deal['receiverA2'] = self.receiverA2.DealPickup(deal['receiverA2'], self.receiverA2.pd)
            deal['receiverB'] = self.receiverB.DealPickup(deal['receiverB'], self.receiverB.pd)
            deal['receiverA2'] = self.receiverA2.DealAcceptAffirm(deal['receiverA2'], self.receiverA2.pd)
            deal['receiverB'] = self.receiverB.DealAcceptAffirm(deal['receiverB'], self.receiverB.pd)
            deal['receiverB'] = self.receiverB.waitFor({'dealId':deal['dealId'], 'newStateStr':'Done'})['dvh']
            deal['receiverB'] = self.receiverB.DealRelease(deal['receiverB'], self.receiverB.pd)
            deal['receiverA2'] = self.receiverA2.waitFor({'dealId':deal['dealId'], 'newStateStr':'Done'})['dvh']
            deal['receiverA2'] = self.receiverA2.DealRelease(deal['receiverA2'], self.receiverA2.pd)
            print '--',trade,'->','dealId:',deal['dealId']

if __name__ == "__main__":
    main_test()
