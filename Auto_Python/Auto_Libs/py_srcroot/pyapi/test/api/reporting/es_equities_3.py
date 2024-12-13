"""API test script for ESMA Equities """

from pyapi.mwxml.mwcancellation import cancellation
from pyapi.mwxml.mwDealInfoQuery import *
from pyapi.swxml import Parse, GetValue, SetValue, GeneratePositionChangeXML, GetAttribute, GetNode
from pyapi.mwxml.mwExercise import GetEquityExerciseXml
from pyapi.mwxml.mwadditionalPayment import MakeAdditionalPayment
from pyapi.mwxml.mwExit import Exit
from pyapi.deal import CompleteSubmittedDeal, CompletePostTradeEvent
from pyapi.mwxml.mwswBusinessConductDetails import *
from pyapi.mwxml.mwswAllocations import *
from reporting_base import *
from equities_base import *

cases = make_test_cases(
    fields=[  'Sender',  'Receiver' ],
    cases=[ ( 'A_EQRP',  'B_EQRP' ),
            ( 'A_EQRP',  'B1' ),
            ( 'A1',      'B1' ),
            ( 'A1',      'B_EQRP' )])

alloc_cases = make_test_cases(
      fields=[  'Sender', 'Snd/child', 'Receiver', 'Rec/child', 'Reported', 'ChildReported'],
      cases=[ ( 'A_EQRP',  'A_EQES',     'B_EQRP',    'B_EQES',      True,       True  ),
              ( 'A_EQRP',  'A1',         'B_EQRP',    'B1',          True,       False ),
              ( 'A1',      'A_EQES',     'B1',        'B_EQES',      False,      True ),
              ( 'A1',      'A1',         'B1',        'B1',          False,      False ) ])

exercise_cases = make_test_cases(
    fields=[  'exerciseType',     'numOpts',  'remOpts' ],
    cases=[ ( 'FullExercise',      12,         0 ) ,
            ( 'PartialExercise',   10,         2 )])

opv_cases = ['', 'Electronic', 'NonElectronic']

deals = make_test_cases(
    fields=[ 'path', 'regime' ],
    cases=[
#        ('{{sample_trades/valid/swdml/4.9/Equity_Index_Swap/EIS_2004_SnP500_USDSett.xml.swdml.xml}}', 'ESMA'),
#        ('{{sample_trades/valid/swdml/4.9/Equity_Share_Swap/4.9_ESW_EUR.xml.swdml.xml}}', 'ESMA'),
        ('{{sample_trades/valid/swdml/4.9/Index_Variance_Swap/4.9_IVS_KRW_fxFeature.xml.swdml.xml}}', 'ESMA'),
        ('{{sample_trades/valid/swdml/4.9/Share_Variance_Swap/4.9_SVS_EUR.xml.swdml.xml}}', 'ESMA'),
        ('{{sample_trades/valid/swdml/4.9/Equity_Index_Option/4.9_EIO_Eligible_For_Reporting.xml.swdml.xml}}', 'ESMA'),
        ('{{sample_trades/valid/swdml/4.9/Equity_Share_Option/4.9_ESO_EUR_2007Master.xml.swdml.xml}}', 'ESMA'),
        ('{{sample_trades/valid/swdml/4.9/Index_Dividend_Swap/4.9_IDS_AmericasPrivate.xml.swdml.xml}}', 'ESMA'),
        ('{{sample_trades/valid/swdml/4.9/Share_Dividend_Swap/1_ShareDivSwap001_Europe.xml.swdml.xml}}', 'ESMA')
        ])

class TestEquitiesES_1(EquitiesReportingBase):

    community_id = 139
    users_config = {
        'permissions': ['SingleSidedDeal.Trade'],
        'mcas': ['Equity Index Swap', 'Equity Share Swap',
                 'Equity Index Variance Swap', 'Equity Share Variance Swap',
                 'Equity Index Variance Option', 'Equity Share Variance Option',
                 'Equity Index Dividend Swap', 'Equity Share Dividend Swap',
                 'Equity Index Option', 'Equity Share Option'],
        'equities_reporting_les': True,
    }
    users = {'sender':       'bankAdapi1',
             'receiver':     'bankBdapi1',
             'receiver_ss' : 'singlesidedAssu1'}

    swdmlVersion = swig_pyapi.SWDML_4_9

    def GetProductGroup(self, productType):
        productGroups = {
            'Equity Index Swap': 'Equity Swap',
            'Equity Share Swap': 'Equity Swap',
            'Equity Index Option': 'Equity Option',
            'Equity Share Option': 'Equity Option',
            'Index Variance Swap': 'Variance Swap',
            'Share Variance Swap': 'Variance Swap',
            'Index Dividend Swap': 'Dividend Swap',
            'Share Dividend Swap': 'Dividend Swap'
        }
        return productGroups[productType]

    @gen_curried_tests(deal=deals, case=cases, pcType=('Increase', 'Termination'), affirmBackWithChanges=(False, True), withdraw=(False,True))
    def testDirect(self, deal, case, pcType, affirmBackWithChanges, withdraw):
        """ Test submision of direct deal creates the expected reports """
        path, regime = deal

        self.sender.bic, self.receiver.bic = case
        self.setRCP(self.sender, self.receiver)

        with SetDFData(self, everyESMA='Yes if ESMA'):

            # functions to change the swdml so the deal is affirmed back with changes
            def affirmWithSwdmlNew(who, dvh, swdml):
                return affirmWithSwdml(who, dvh, swdml, '4')

            def affirmWithSwdmlAmend(who, dvh, swdml):
                return affirmWithSwdml(who, dvh, swdml, '5')

            def affirmWithSwdml(who, dvh, swdml, days):
                if affirmBackWithChanges == True and who == self.receiver:
                    productType = GetValue(swdml, '//swml:swProductType')
                    affirmationValues = {
                        'Equity Swap': {'//swml:paymentDatesInterim//swml:periodMultiplier': days, '//swml:paymentDateFinal//swml:periodMultiplier': days},
                        'Equity Option': {'//swml:settlementDate//swml:periodMultiplier': days},
                        'Variance Swap': {'//swml:cashSettlementPaymentDate//swml:periodMultiplier': days},
                        'Dividend Swap': {'//swml:dividendPeriod//swml:paymentDate//swml:periodMultiplier': days}
                    }
                    swdml = swxml.CreateTradeXml(swdml, affirmationValues[self.GetProductGroup(productType)])
                return swdml

            # only ESMA is required
            self.DFINFO.swReportingRegimeInformation.swObligatoryReporting = False
            del self.sender.pd.swDFReporting.swRegulatoryReportable
            del self.receiver.pd.swDFReporting.swRegulatoryReportable

            # submit direct deal, withdraw first if necessary
            if withdraw:
                withdrawnDeal = CompleteDirectDeal(self.sender, self.receiver, path, submitOnly=True, **self.fnArgs(venues=[DF, ESMA]))
                withdrawnDeal['sender'] = self.sender.DealWithdraw(withdrawnDeal['sender'])

            deal = CompleteDirectDeal(self.sender, self.receiver, path, affirmWithSwdml=affirmWithSwdmlNew, **self.fnArgs(venues=[DF, ESMA]))

            swdml = self.sender.DealGetSWDML(swig_pyapi.SWML_RECOMMENDED, deal['sender'])
            productType = GetValue(swdml, '//swml:swProductType')

            # baseline the trades to the same number of units etc, so we can use the same increase/decrease amounts
            def mungeSwdml(swdml):
                amendmentValues = {
                    'Equity Index Swap': {'//swml:openUnits': '10', '//swml:notionalAmount/swml:amount': '890'},
                    'Equity Share Swap': {'//swml:openUnits': '10', '//swml:notionalAmount/swml:amount': '150'},
                    'Equity Index Option': {'//swml:numberOfOptions': '10', '//swml:paymentAmount/swml:amount': '120'},
                    'Equity Share Option': {'//swml:numberOfOptions': '10', '//swml:paymentAmount/swml:amount': '5.3'},
                    'Index Variance Swap': {},
                    'Share Variance Swap': {'//swml:vegaNotionalAmount': '10', '//swml:varianceAmount/swml:amount': '0.26'},
                    'Index Dividend Swap': {},
                    'Share Dividend Swap': {}
                }
                return swxml.CreateTradeXml(swdml, amendmentValues[productType])

            # change the number of units and amend
            if withdraw:
                pteDeal = CompleteAmendment(self.sender, self.receiver, deal['sender'], '', submitOnly=True, **self.extArgs({'override':mungeSwdml}, makeId=False, venues=[DF, ESMA]))
                pteDeal['sender'] = self.sender.DealWithdraw(pteDeal['sender'])

            pteDeal = CompleteAmendment(self.sender, self.receiver, deal['sender'], '', affirmWithSwdml=affirmWithSwdmlAmend, **self.extArgs({'override':mungeSwdml}, makeId=False, venues=[DF, ESMA]))

            # wait for the base deal to have been amended (only really needed for equity swaps with matching turned on)
            baseDvh = self.sender.waitFor({'dealId':deal['dealId'], 'contractState':'Amended', 'newStateStr':'Released'})['dvh']

            # now perform position change
            positionChangeDetails = {
                'Equity Swap': {'Increase': True, 'Termination': True},
                'Equity Option': {'Increase': True, 'Termination': True},   # GeneratePositionChangeXML translates to 'Decrease'
                'Variance Swap': {'Increase': False, 'Termination': True},
                'Dividend Swap': {'Increase': False, 'Termination': False},
            }
            swdml = Parse(self.sender.DealGetSWDML(swig_pyapi.SWML_4_9, baseDvh))
            performPosChange = positionChangeDetails[self.GetProductGroup(productType)][pcType]
            performFullTerm = positionChangeDetails[self.GetProductGroup(productType)]['Termination']
            newUnits = '10'
            if performPosChange:
                # affirm back with position change xml, changing fee etc
                def AffirmBackPosChangeXml(who, dvh, swdml):
                    if affirmBackWithChanges == True and who == self.receiver:
                        # change the fee forcing sender to have to affirm again (this time with '')
                        if HasNode(who.posChange, '//fpml:positionChangeFee//fpml:amount'):
                            feeAmount = float(GetValue(who.posChange, '//fpml:positionChangeFee//fpml:amount'))
                            who.posChange = SetValue(who.posChange, '//fpml:positionChangeFee//fpml:amount', feeAmount * 2)
                        elif HasNode(who.posChange, '//fpml:equityPremium'):
                            pricePerOption = float(GetValue(who.posChange, '//fpml:equityPremium//fpml:pricePerOption//fpml:amount'))
                            who.posChange = SetValue(who.posChange, '//fpml:equityPremium//fpml:pricePerOption//fpml:amount', pricePerOption * 2)
                        elif HasNode(who.posChange, '//fpml:terminationFee//fpml:amount'):
                            feeAmount = float(GetValue(who.posChange, '//fpml:terminationFee//fpml:amount'))
                            who.posChange = SetValue(who.posChange, '//fpml:terminationFee//fpml:amount', feeAmount * 2)
                        return who.posChange
                    else:
                        return ''

                newUnits = '15' if pcType == 'Increase' else '5'
                termType = 'Partial' if pcType == 'Termination' else None
                posChange = GeneratePositionChangeXML(swdml, amendmentType=pcType, terminationType=termType, numberOfUnits='5', newNumberOfUnits=newUnits)
                self.receiver.posChange = posChange

                if withdraw:
                    pteDeal = CompletePositionChange(self.sender, self.receiver, baseDvh, posChange, submitOnly=True)
                    pteDeal['sender'] = self.sender.DealWithdraw(pteDeal['sender'])

                pteDeal = CompletePositionChange(self.sender, self.receiver, baseDvh, posChange, affirmWithSwdml=AffirmBackPosChangeXml)

                # wait for the base deal to have been amended (only really needed for equity swaps with matching turned on)
                baseDvh = self.sender.waitFor({'dealId':deal['dealId'], 'contractState':'Amended', 'newStateStr':'Released'})['dvh']

            if performFullTerm:
                # now fully terminate, yielding an Exit
                posChange = GeneratePositionChangeXML(swdml, amendmentType='Termination', terminationType='Full', numberOfUnits=newUnits, newNumberOfUnits='0')
                pteDeal = CompletePositionChange(self.sender, self.receiver, baseDvh, posChange)

            for who in (self.sender, self.receiver):
                if withdraw and who == self.sender:
                    reportingPTC = True if who.isVisible() else False
                    reportingCONF = False
                    expected = ['NTR','CTR']
                    self.assertESMAReportingState(who, withdrawnDeal['dealId'], expected if reportingPTC else [], 'STATE:PTC')
                    self.assertESMAReportingState(who, withdrawnDeal['dealId'], expected if reportingCONF else [], 'STATE:CONF')
                    expectedPTC = ['NTR','NTR','CTR','NTR','NTR','CTR','NTR'] if performPosChange else ['NTR','NTR','CTR','NTR']
                    expectedCONF = ['NTR','NTR','NTR'] if performPosChange else ['NTR','NTR']
                else:
                    expectedPTC = ['NTR','NTR','NTR'] if performPosChange else ['NTR','NTR']
                    expectedCONF = ['NTR','NTR','NTR'] if performPosChange else ['NTR','NTR']

                if performFullTerm:
                    expectedCONF = expectedCONF + ['NEX']

                reportingPTC = True if who.isVisible() and (who == self.sender or affirmBackWithChanges) else False
                reportingCONF = True if who.isVisible() else False
                self.assertESMAReportingState(who, deal['dealId'], expectedPTC if reportingPTC else [], 'STATE:PTC')
                self.assertESMAReportingState(who, deal['dealId'], expectedCONF if reportingCONF else [], 'STATE:CONF')

if __name__ == "__main__":
    RunTestsIfEnabled()
