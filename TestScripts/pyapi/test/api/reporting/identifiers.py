from pyapi.test.api.reporting.reporting_base import DF_LES, SetRepPrefs , DF
from pyapi.test.api.reporting.rates_gtr import *
from swig_pyapi import *
from pyapi.util import *
from pyapi.deal import CompleteDirectDeal, CompleteNovationDeal, WaitForChild, CompletePrimeBrokeredDeal,\
                        CompleteSwaptionCashExercise, CompleteSwaptionExercise, CompleteBrokeredDeal,\
                        CompleteUnderlyingDeal
from pyapi.swxml import *
from pyapi.mwxml.mwsharedxml import *
from pyapi.mwxml.mwExercise import GetPhysicalExerciseXml
from pyapi.mwxml.mwswbTradeEventReportingDetails import swbPrivatePartyTradeEventReportingDetails,\
                                                            swbPartyTradeInformation, swbIdentifiers, swbPartyIdentifiers
from pyapi.mwxml.mwSinkUpdate import *
from test_common import gen_curried_tests, disabled
from datetime import datetime

staticLEI = '001GPB6A9XPE8XJICC14'

# MWDEV-42017 - Verify that the notifications are being sent to the incoming2 when Book is same
class TestIdentifiers(RatesReportingBase):

    community_id = 903

    users = {'sender': 'bankAdapi1',
             'sender1': 'bankAdapi2',
             'receiver': 'bankBdapi1',
             'receiver2': 'bankBdapi2',
             'incoming': 'bankCdapi1',
             'primeBroker': 'bankDdapi1',
             'broker': 'brokerAbr1'}

    users_config = {'ai_users':['sender1','receiver2'],
                    'bics': ['1', '_REP', '_MASK', '_ESRS'],
                    'mcas' : [ 'All' ],
                    'revoke_les': [('broker','BRA_REP')],
                    'attributes': {'IndependentAmount': 'T'},
                    'permissions_roles' : [ 'DealerAPISysRole' , 'BrokerAPISysRole', 'AllNovationsSubRole', 'PrimeBrokerSubRole'],
                    'permissions': ['NonDeliverable', 'ReceiveAllocation', 'SingleSidedDeal.Trade',
                                    'Trade.AffirmAllocations', 'Trade.Allocate', 'Trade.ZeroCouponIRS',
                                    'ViewAllocation', 'OneStepPhysicalExercise', 'Trade.Exercise']
                    }

    @staticmethod
    def define_BK_LEs(community, participant):
        global staticLEI

        # Setting the Static LEI
        le_esrs = participant.defined_LEs['_ESRS']
        le_esrs.add_identifier('LEI', staticLEI, '')

        # Setting Masking Flag
        le_mask = participant.defined_LEs['_MASK']
        le_mask.attributes['GTRExcluded'] = 'F'
        le_mask.attributes['GTRMasked'] = 'T'
        le_mask.add_rep_product_group_prefs('DF','DoddFrank','Interest Rate Products','','F','DTCCSDR','T','','T')
        le_mask.add_rep_product_group_prefs('DF','DoddFrank','Equity Derivatives','','F','DTCCSDR','T','','T')
        le_mask.add_rep_product_group_prefs('EMIR','EMIR','Interest Rate Products','T','F','ETR','T','F','T')
        le_mask.add_rep_product_group_prefs('EMIR','EMIR','Equity Derivatives','T','F','ETR','T','F','T')
        le_mask.add_rep_type_prefs('EMIR','Interest Rate Products','PTC','DSD','Full','Yes if ESMA')
        le_mask.add_rep_type_prefs('EMIR','Interest Rate Products','CONF','DSD','Full','Yes if ESMA')


    deals_rates = [
            '{{sample_trades/valid/swdml/4.2/SingleCurrencyInterestRateSwap/o_USD_VANILLA_REC.xml.swdml.xml}}',
            '{{sample_trades/valid/swdml/4.2/Single_Currency_Basis_Swap/o_BASIS_USD_LIBOR_CP.xml.swdml.xml}}',
            '{{sample_trades/valid/swdml/4.2/Cross_Currency_IRS/XCCY_IRS_EUR_VS_USD_VANILLA.xml.swdml.xml}}',
            '{{sample_trades/valid/swdml/4.2/Swaption/o_SWAPTION_USD_BUY_PAYERS.xml.swdml.xml}}',
            '{{sample_trades/valid/swdml/4.2/FRA/o_FRA_CAD_VANILLA_PAY.xml.swdml.xml}}',
            '{{sample_trades/valid/swdml/4.2/OIS/o_OIS_JPY_VANILLA_PAY.xml.swdml.xml}}',
            '{{sample_trades/valid/swdml/4.2/CapFloor/o_CAP_JPY_BUY.xml.swdml.xml}}',
            '{{sample_trades/valid/swdml/4.2/ZC_Inflation_Swap/5_ZCIS024.xml.swdml.xml}}',
            ]
    deals_equities = [
            '{{sample_trades/valid/swdml/4.9/Equity_Index_Option/4.9_EIO_Spread_Call_xml.swdml.xml}}',
            '{{sample_trades/valid/swdml/4.9/Equity_Share_Option/4.9_ESO_USD_2004Interdealer.xml.swdml.xml}}',
            '{{sample_trades/valid/swdml/4.9/Index_Variance_Swap/4.9_IVS_KRW_fxFeature.xml.swdml.xml}}',
            '{{sample_trades/valid/swdml/4.9/Share_Variance_Swap/4.9_SVS_JPY.xml.swdml.xml}}',
            '{{sample_trades/valid/swdml/4.9/Index_Dividend_Swap/4.9_IDS_AmericasPrivate.xml.swdml.xml}}',
            '{{sample_trades/valid/swdml/4.9/Share_Dividend_Swap/1_ShareDivSwap001_Europe.xml.swdml.xml}}',
            '{{sample_trades/valid/swdml/4.9/Equity_Index_Volatility_Swap/SWDML_Vols_Eur_Index_MCA.xml.swdml.xml}}',
            '{{sample_trades/valid/swdml/4.9/Equity_Share_Volatility_Swap/SWDML_Vols_Americas_share_MCA.xml.swdml.xml}}',
            '{{sample_trades/valid/swdml/4.9/Equity_Accumulator/EqAcc_CAD_Physical_Gearing_BonusAcc.xml.swdml.xml}}',
            '{{sample_trades/valid/swdml/4.9/Equity_Decumulator/EqDec_EUR_Physical_KO_BonusAcc.xml.swdml.xml}}',
            '{{sample_trades/valid/swdml/4.9/Equity_Index_Swap/EIS_2004_SnP500_USDSett.xml.swdml.xml}}',
            '{{sample_trades/valid/swdml/4.9/Equity_Share_Swap/4.9_ESW_EUR.xml.swdml.xml}}',
            ]
    deals_credit = [
            '{{sample_trades/valid/swdml/4.9/CDS_Index/SWDML_4_9_CDSIndex_Clearing_CDX_iTraxxEU_ICEUTS.xml.swdml.xml}}',
            '{{sample_trades/valid/swdml/4.9/CDS_Matrix/MWDEV_48771_SEuFCorp_quotationStyleTR.xml.swdml.xml}}',
            '{{sample_trades/valid/swdml/4.9/CDS_on_Loans/SWDML_4_9_CDS_on_Loans_ELCDS_IA.xml.swdml.xml}}',
            '{{sample_trades/valid/swdml/4.9/CDS_Master/CDSMaster_StandardNorthAmericanCorporate_WithAddTerm.xml.swdml.xml}}',
            '{{sample_trades/valid/swdml/4.9/CDS_on_MBS/SWDML_4_9_CDSonMBS_CMBS_TRADE_New_A_To_MarkitWire_Submit.xml.swdml.xml}}',
            ]

    deals_Broker = [
            '{{sample_trades/valid/swbml/4.2/SingleCurrencyInterestRateSwap/o_IRS_GBP_VANILLA_PAY_SWBML_42.xml.swbml.xml}}',
            '{{sample_trades/valid/swbml/4.2/Single_Currency_Basis_Swap/o_BASIS_AUD_BBR_VANILLA_PAY_SWBML_3.xml.swbml.xml}}',
            '{{sample_trades/valid/swbml/4.2/FRA/o_FRA_AUD_VANILLA_SWBML_42.xml.swbml.xml}}',
            '{{sample_trades/valid/swbml/4.2/CapFloor/o_CAPFLOOR_CAD_CAP_VANILLA_SWBML_42.xml.swbml.xml}}',
            '{{sample_trades/valid/swbml/4.2/OIS/o_OIS_CAD_VANILLA_PAY_SWBML_42.xml.swbml.xml}}',
            '{{sample_trades/valid/swbml/4.2/Cross_Currency_IRS/XCCYIRS_USD_GBP_MTM.xml.swbml.xml}}',
            '{{sample_trades/valid/swbml/4.2/Cross_Currency_Basis_Swap/o_XCCY_BASIS_HUF_VS_EUR_2Y_MTM_INDEPAMT_SWBML.xml.swbml.xml}}',
            '{{sample_trades/valid/swbml/4.2/Swaption/o_SWAPTION_AUD_BBR_PAYERS_SWBML_42.xml.swbml.xml}}',
            '{{sample_trades/valid/swbml/4.2/ZC_Inflation_Swap/o_ZC-inflation_10yr_GBP_no_initialIndex.xml.swbml.xml}}',
            '{{sample_trades/valid/swbml/4.9/Equity_Index_Option/EIOAmericasEquityIndexOption.xml.swbml.xml}}',
            '{{sample_trades/valid/swbml/4.9/Equity_Share_Option/ESO_AEJ.xml.swbml.xml}}',
            '{{sample_trades/valid/swbml/4.9/Equity_Index_Swap/4.9_EIS_EuroPriv_FPV_false.xml.swbml.xml}}',
            '{{sample_trades/valid/swbml/4.9/Equity_Share_Swap/4.9_ESWLF_PanAsia_2009_1.xml.swbml.xml}}',
#           '{{sample_trades/valid/swbml/4.9/Share_Dividend_Swap/Americas_Master_Private_DivSwap.xml.swbml.xml}}',
#           '{{sample_trades/valid/swbml/4.9/Index_Dividend_Swap/Americas_Master_2013_Interdealer_DivSwap.xml.swbml.xml}}',
            '{{sample_trades/valid/swbml/4.9/CDS_Index/CDS_Structured_Indice_ABXTranche.xml.swbml.xml}}',
            '{{sample_trades/valid/swbml/4.9/CDS_Index_Swaption/SWBML_4_9_CDX_SWAPTION_HY_STS_NoCalcAgent.xml.swbml.xml}}',
            ]
    deals_novation_pb = [
            '{{sample_trades/valid/swdml/4.2/SingleCurrencyInterestRateSwap/o_USD_VANILLA_REC.xml.swdml.xml}}',
            '{{sample_trades/valid/swdml/4.2/Single_Currency_Basis_Swap/o_BASIS_USD_LIBOR_CP.xml.swdml.xml}}',
            '{{sample_trades/valid/swdml/4.2/Cross_Currency_Basis_Swap/1_XBS_001.xml.swdml.xml}}',
            '{{sample_trades/valid/swdml/4.2/Cross_Currency_IRS/XCCY_IRS_EUR_VS_USD_VANILLA.xml.swdml.xml}}',
            '{{sample_trades/valid/swdml/4.2/Swaption/o_SWAPTION_USD_BUY_PAYERS.xml.swdml.xml}}',
            '{{sample_trades/valid/swdml/4.2/FRA/o_FRA_CAD_VANILLA_PAY.xml.swdml.xml}}',
            '{{sample_trades/valid/swdml/4.2/OIS/o_OIS_JPY_VANILLA_PAY.xml.swdml.xml}}',
            '{{sample_trades/valid/swdml/4.2/ZC_Inflation_Swap/5_ZCIS024.xml.swdml.xml}}',
            '{{sample_trades/valid/swdml/4.9/Equity_Index_Option/4.9_EIO_EUR.xml.swdml.xml}}',
            '{{sample_trades/valid/swdml/4.9/Equity_Share_Option/4.9_ESO_USD_2004Interdealer.xml.swdml.xml}}',
            '{{sample_trades/valid/swdml/4.9/Share_Variance_Swap/4.9_SVS_JPY.xml.swdml.xml}}',
            '{{sample_trades/valid/swdml/4.9/Index_Dividend_Swap/4.9_IDS_AmericasPrivate.xml.swdml.xml}}',
            '{{sample_trades/valid/swdml/4.9/Share_Dividend_Swap/1_ShareDivSwap001_Europe.xml.swdml.xml}}',
            '{{sample_trades/valid/swdml/4.9/Equity_Index_Volatility_Swap/SWDML_Vols_Eur_Index_MCA.xml.swdml.xml}}',
            '{{sample_trades/valid/swdml/4.9/Equity_Share_Volatility_Swap/SWDML_Vols_Americas_share_MCA.xml.swdml.xml}}',
            '{{sample_trades/valid/swdml/4.9/Equity_Index_Swap/4.9_EIS_CNY_AEJ2005.xml.swdml.xml}}',
#           '{{sample_trades/valid/swdml/4.9/Equity_Share_Swap/4.9_ESS_AmPriv_1D.xml.swdml.xml}}',
            ]

    deals = [
            '{{sample_trades/valid/swdml/4.9/Equity_Index_Option/4.9_EIO_Spread_Call_xml.swdml.xml}}',
            '{{sample_trades/valid/swdml/4.9/Equity_Share_Option/4.9_ESO_USD_2004Interdealer.xml.swdml.xml}}',
            '{{sample_trades/valid/swdml/4.2/SingleCurrencyInterestRateSwap/o_USD_VANILLA_REC.xml.swdml.xml}}',
            '{{sample_trades/valid/swdml/4.2/Single_Currency_Basis_Swap/o_BASIS_USD_LIBOR_CP.xml.swdml.xml}}',
            '{{sample_trades/valid/swdml/4.2/Cross_Currency_Basis_Swap/1_XBS_001.xml.swdml.xml}}',
            '{{sample_trades/valid/swdml/4.2/Cross_Currency_IRS/XCCY_IRS_EUR_VS_USD_VANILLA.xml.swdml.xml}}',
            '{{sample_trades/valid/swdml/4.2/Swaption/o_SWAPTION_USD_BUY_PAYERS.xml.swdml.xml}}',
            '{{sample_trades/valid/swdml/4.2/FRA/o_FRA_CAD_VANILLA_PAY.xml.swdml.xml}}',
            '{{sample_trades/valid/swdml/4.2/OIS/o_OIS_JPY_VANILLA_PAY.xml.swdml.xml}}',
            '{{sample_trades/valid/swdml/4.2/CapFloor/o_CAP_JPY_BUY.xml.swdml.xml}}',
            '{{sample_trades/valid/swdml/4.2/ZC_Inflation_Swap/5_ZCIS024.xml.swdml.xml}}',
            '{{sample_trades/valid/swdml/4.9/Index_Variance_Swap/4.9_IVS_KRW_fxFeature.xml.swdml.xml}}',
            '{{sample_trades/valid/swdml/4.9/Share_Variance_Swap/4.9_SVS_JPY.xml.swdml.xml}}',
            '{{sample_trades/valid/swdml/4.9/Index_Dividend_Swap/4.9_IDS_AmericasPrivate.xml.swdml.xml}}',
            '{{sample_trades/valid/swdml/4.9/Share_Dividend_Swap/1_ShareDivSwap001_Europe.xml.swdml.xml}}',
            '{{sample_trades/valid/swdml/4.9/Equity_Index_Volatility_Swap/SWDML_Vols_Eur_Index_MCA.xml.swdml.xml}}',
            '{{sample_trades/valid/swdml/4.9/Equity_Share_Volatility_Swap/SWDML_Vols_Americas_share_MCA.xml.swdml.xml}}',
            '{{sample_trades/valid/swdml/4.9/Equity_Accumulator/EqAcc_CAD_Physical_Gearing_BonusAcc.xml.swdml.xml}}',
            '{{sample_trades/valid/swdml/4.9/Equity_Decumulator/EqDec_EUR_Physical_KO_BonusAcc.xml.swdml.xml}}',
            '{{sample_trades/valid/swdml/4.9/Equity_Index_Swap/EIS_2004_SnP500_USDSett.xml.swdml.xml}}',
            '{{sample_trades/valid/swdml/4.9/Equity_Share_Swap/4.9_ESW_EUR.xml.swdml.xml}}',
            '{{sample_trades/valid/swdml/4.9/CDS_Index/SWDML_4_9_CDSIndex_Clearing_CDX_iTraxxEU_ICEUTS.xml.swdml.xml}}',
            '{{sample_trades/valid/swdml/4.9/CDS_Matrix/MWDEV_48771_SEuFCorp_quotationStyleTR.xml.swdml.xml}}',
            '{{sample_trades/valid/swdml/4.9/CDS_on_Loans/SWDML_4_9_CDS_on_Loans_ELCDS_IA.xml.swdml.xml}}',
            '{{sample_trades/valid/swdml/4.9/CDS_Master/CDSMaster_StandardNorthAmericanCorporate_WithAddTerm.xml.swdml.xml}}',
            '{{sample_trades/valid/swdml/4.9/CDS_on_MBS/SWDML_4_9_CDSonMBS_CMBS_TRADE_New_A_To_MarkitWire_Submit.xml.swdml.xml}}',
            ]

    swaptionPath = '{{sample_trades/valid/swdml/4.2/Swaption/o_SWAPTION_USD_BUY_PAYERS.xml.swdml.xml}}'

    basicDeals = {
        'Rates': '{{sample_trades/valid/swdml/4.2/SingleCurrencyInterestRateSwap/o_USD_VANILLA_REC.xml.swdml.xml}}',
        'Equities': '{{sample_trades/valid/swdml/4.9/Equity_Index_Option/4.9_EIO_Spread_Call_xml.swdml.xml}}',
        'Credits': '{{sample_trades/valid/swdml/4.9/CDS_Index/SWDML_4_9_CDSIndex_Clearing_CDX_iTraxxEU_ICEUTS.xml.swdml.xml}}'
    }
    leiCases = [
            ('A_REP', 'B_REP'),
            ('A_ESRS', 'B_REP'),
            ('A_REP', 'B_ESRS'),
            ('A_ESRS', 'B_ESRS')
    ]
    maskingDeals = {
        'Rates': '{{sample_trades/valid/swdml/4.2/SingleCurrencyInterestRateSwap/o_USD_VANILLA_REC.xml.swdml.xml}}',
        'Equities': '{{sample_trades/valid/swdml/4.9/Equity_Index_Option/4.9_EIO_Spread_Call_xml.swdml.xml}}'
    }
    maskingCases = [
            ('A_REP', 'B_REP'),
            ('A_MASK', 'B_REP'),
            ('A_REP', 'B_MASK'),
            ('A_MASK', 'B_MASK')
    ]

    NUM_ALLOCATIONS = 2

    LEI_XPATH_IN_REPORT = '/fpml:nonpublicExecutionReport/fpml:party[@id="%s"]/fpml:partyId'
    LEI_XPATH_IN_REPORT_PUBLIC = '/fpml:publicExecutionReport/fpml:party[@id="%s"]/fpml:partyId'
    ON_BEHALF_XPATH = '//fpml:onBehalfOf/fpml:partyReference'
    LEI_ISO_17442_SCHEME = 'http://www.fpml.org/coding-scheme/external/iso17442'

    def setEveryRepPref(self, who, isCredit=False):
        regimes = ['swDFReporting', 'swESMAReporting']
        who.pd.swPriceFormingEvent = True
        for regime in regimes:
            pdReporting = getattr(who.pd, regime)
            if regime == 'swDFReporting':
                pdReporting.swRegulatoryReportable = True
                pdReporting.swReportRT = 'Yes if RCP'
                pdReporting.swReportPET = 'Yes if RCP' if isCredit else 'Yes if DF'
                if not isCredit:
                    pdReporting.swReportCONF = 'Yes if DF'
            else:
                pdReporting.swObligatoryReporting = True
                pdReporting.swReportPTC = 'Yes if %s' % (regime[2:6])
                if not isCredit:
                    pdReporting.swReportCONF = 'Yes if %s' % (regime[2:6])

    def getReportMessage(self, who, tradeId, regime, reportType):
        hrefMap = {self.sender: 'partyA', self.receiver: 'partyB'}
        reportRequest = self.getReportHistory(who, tradeId, regime, reportType)
        assert(reportRequest>=1), "No Reports Found !!"
        for request in reportRequest:
            msg = Parse(self.waitForReportMessage(who, request))
            if GetAttribute(msg, self.ON_BEHALF_XPATH, 'href') == hrefMap[who]:
#               print Print(msg)
                return msg
        return "No Report Present"

    @product_tag("CapFloor","Cross Currency Basis Swap","Cross Currency IRS","OIS","Single Currency Basis Swap","FRA",\
    "Single Currency Interest Rate Swap","Swaption", "ZC Inflation Swap", "Equity Index Option","Equity Share Option",\
    "Equity Index Variance Swap", "Equity Share Variance Option", "Equity Index Variance Option", "Equity Share Swap",\
    "Equity Index Swap", "Equity Share Volatility Swap", "Equity Index Volatility Swap", "Equity Accumulator",\
    "Equity Decumulator", "Equity Share Dividend Swap", "Equity Index Dividend Swap", "CDS Index", "CDS Master",\
    "CDS Matrix", "CDS on Loans", "CDS on MBS")
    @interface_tag("Fat API", "Thin API")
    @workflow_tag("Uniamend", "Affirmation")
    @user_type_tag("Dealer")
    @gen_curried_tests(path=deals)
    def testInvalidLEI(self,path):

        deal_xml =  self.readSrcFile(path.strip('{}'))
        swdml = ReaddressDirectDeal(deal_xml, self.sender, self.receiver)

        ## GUI005
        # Sender sends a deal with an LEI value greater than 20 characters.
        self.sender.pd = PrivateData(self.sender, swIdentifiers(swPartyIdentifiers
                                                                    (swCounterpartyLEI='abcdefghijk1234567891'),
                                                                    ))
        with AssertAPIError(swig_pyapi.SWERR_InvalidXML, specifics="LEI Value must not be longer than 20 characters."):
            dvh_s = self.sender.SubmitNewDirectDeal(swdml, self.sender.pd, self.receiver, '')


        ## GUI005
        # Sender sends a deal with an LEI value with special characters.
        self.sender.pd = PrivateData(self.sender, swIdentifiers(swPartyIdentifiers
                                                                    (swCounterpartyLEI='LEIWith20Chars@!#$%^'),
                                                                    ))
        with AssertAPIError(swig_pyapi.SWERR_InvalidXML, specifics="The LEI provided is invalid."):
            dvh_s = self.sender.SubmitNewDirectDeal(swdml, self.sender.pd, self.receiver, '')

        ## Sender sends a deal with an LEI value less than 20 characters
        self.sender.pd = PrivateData(self.sender, swIdentifiers(swPartyIdentifiers
                                                                    (swCounterpartyLEI='LEIshorterthan20'),
                                                                    ))
        with AssertAPIError(swig_pyapi.SWERR_InvalidXML, specifics="LEI Value must not be shorter than 20 characters."):
            dvh_s = self.sender.SubmitNewDirectDeal(swdml, self.sender.pd, self.receiver, '')

    @product_tag("CapFloor","Cross Currency Basis Swap","Cross Currency IRS","OIS","Single Currency Basis Swap","FRA",\
    "Single Currency Interest Rate Swap","Swaption", "ZC Inflation Swap", "Equity Index Option","Equity Share Option",\
    "Equity Index Variance Swap", "Equity Share Variance Option", "Equity Index Variance Option", "Equity Share Swap",\
    "Equity Index Swap", "Equity Share Volatility Swap", "Equity Index Volatility Swap", "Equity Accumulator",\
    "Equity Decumulator", "Equity Share Dividend Swap", "Equity Index Dividend Swap", "CDS Index", "CDS Master",\
    "CDS Matrix", "CDS on Loans", "CDS on MBS")
    @interface_tag("Fat API", "Thin API")
    @workflow_tag("Uniamend", "Affirmation")
    @user_type_tag("Dealer")
    @gen_curried_tests(path=deals)
    def testNewDeal(self, path):

        self.sender.bic, self.receiver.bic = ('903BKLEA1', '903BKLEB1')
        senderLEI, receiverLEI = 'sender12345678sender', 'receiver1234receiver'

        invalidCredit = False
        isCredit = False
        if "4.9/CDS" in path:
            isCredit = True
            if "CDS_Index" not in path:
                invalidCredit = True

        with SetRepPrefs(self, setLEI=True, venues=[ESMA] if invalidCredit else [DF, ESMA]):
            if not invalidCredit:
                for who in (self.sender, self.receiver):
                    self.setEveryRepPref(who, isCredit)
            self.sender.pd.swComplexTradeDetails = swComplexTradeDetails(swComplexTradeId='APICTIDNEW123456',  swComplexPriceNotation=swComplexPriceNotation(swAmount='12345556',swUnit='Price',swCurrency='GBP'))

            self.sender.pd.swIdentifiers.swPartyIdentifiers.swCounterpartyLEI = senderLEI
            self.receiver.pd.swIdentifiers.swPartyIdentifiers.swCounterpartyLEI = receiverLEI
            deal = CompleteDirectDeal(self.sender, self.receiver, path, **self.fnArgs())
            dealID = deal['dealId']

            if not invalidCredit:
                self.assertEqual(GetValue(self.getReportMessage(self.sender, dealID, DF, 'RT'), self.LEI_XPATH_IN_REPORT_PUBLIC % 'partyB'), senderLEI)
                self.assertEqual(GetAttribute(self.getReportMessage(self.sender, dealID, DF, 'RT'), self.LEI_XPATH_IN_REPORT_PUBLIC % 'partyB',
                                'partyIdScheme'), self.LEI_ISO_17442_SCHEME)
                self.assertEqual(GetValue(self.getReportMessage(self.sender, dealID, DF, 'PET'), self.LEI_XPATH_IN_REPORT % 'partyB'), senderLEI)
                self.assertEqual(GetAttribute(self.getReportMessage(self.sender, dealID, DF, 'PET'), self.LEI_XPATH_IN_REPORT % 'partyB',
                                'partyIdScheme'), self.LEI_ISO_17442_SCHEME)
                if not isCredit:
                    self.assertEqual(GetValue(self.getReportMessage(self.receiver, dealID, DF, 'PET'), self.LEI_XPATH_IN_REPORT % 'partyA'), receiverLEI)
                    self.assertEqual(GetAttribute(self.getReportMessage(self.receiver, dealID, DF, 'PET'), self.LEI_XPATH_IN_REPORT % 'partyA',
                                    'partyIdScheme'), self.LEI_ISO_17442_SCHEME)
                    self.assertEqual(GetValue(self.getReportMessage(self.sender, dealID, DF, 'CONF'), self.LEI_XPATH_IN_REPORT % 'partyB'), senderLEI)
                    self.assertEqual(GetAttribute(self.getReportMessage(self.sender, dealID, DF, 'CONF'), self.LEI_XPATH_IN_REPORT % 'partyB',
                                    'partyIdScheme'), self.LEI_ISO_17442_SCHEME)
                    self.assertEqual(GetValue(self.getReportMessage(self.receiver, dealID, DF, 'PET'), self.LEI_XPATH_IN_REPORT % 'partyA'), receiverLEI)
                    self.assertEqual(GetAttribute(self.getReportMessage(self.receiver, dealID, DF, 'PET'), self.LEI_XPATH_IN_REPORT % 'partyA',
                                    'partyIdScheme'), self.LEI_ISO_17442_SCHEME)

                self.assertEqual(GetValue(self.getReportMessage(self.sender, dealID, ESMA, 'STATE:PTC'), self.LEI_XPATH_IN_REPORT % 'partyB'), senderLEI)
                self.assertEqual(GetAttribute(self.getReportMessage(self.sender, dealID, ESMA, 'STATE:PTC'), self.LEI_XPATH_IN_REPORT % 'partyB',
                                'partyIdScheme'), self.LEI_ISO_17442_SCHEME)
                if isCredit and not invalidCredit:
                    self.assertEqual(GetValue(self.getReportMessage(self.receiver, dealID, ESMA, 'STATE:PTC'), self.LEI_XPATH_IN_REPORT % 'partyA'), receiverLEI)
                    self.assertEqual(GetAttribute(self.getReportMessage(self.receiver, dealID, ESMA, 'STATE:PTC'), self.LEI_XPATH_IN_REPORT % 'partyA',
                                    'partyIdScheme'), self.LEI_ISO_17442_SCHEME)
                else:
                    self.assertEqual(GetValue(self.getReportMessage(self.sender, dealID, ESMA, 'STATE:CONF'), self.LEI_XPATH_IN_REPORT % 'partyB'), senderLEI)
                    self.assertEqual(GetAttribute(self.getReportMessage(self.sender, dealID, ESMA, 'STATE:CONF'), self.LEI_XPATH_IN_REPORT % 'partyB',
                                    'partyIdScheme'), self.LEI_ISO_17442_SCHEME)
                    self.assertEqual(GetValue(self.getReportMessage(self.receiver, dealID, ESMA, 'STATE:CONF'), self.LEI_XPATH_IN_REPORT % 'partyA'), receiverLEI)
                    self.assertEqual(GetAttribute(self.getReportMessage(self.receiver, dealID, ESMA, 'STATE:CONF'), self.LEI_XPATH_IN_REPORT % 'partyA',
                                    'partyIdScheme'), self.LEI_ISO_17442_SCHEME)

        swml = self.sender.DealGetSWML(swig_pyapi.SWML_RECOMMENDED, deal['sender'])

        self.assertEqual(GetValue(swml,  '//fpml:swIdentifiers/fpml:swPartyIdentifiers/fpml:swCounterpartyLEI'),  senderLEI)
        self.assertEqual(GetValue(swml,  '//fpml:swComplexTradeDetails/fpml:swComplexPriceNotation/fpml:swAmount'),  '12345556.000000')
        self.assertEqual(GetValue(swml,  '//fpml:swComplexTradeDetails/fpml:swComplexPriceNotation/fpml:swUnit'),  'Price')
        self.assertEqual(GetValue(swml,  '//fpml:swComplexTradeDetails/fpml:swComplexPriceNotation/fpml:swCurrency'),  'GBP')
        self.assertEqual(GetValue(swml,  '//fpml:swComplexTradeDetails/fpml:swComplexTradeId'),  'APICTIDNEW123456')

        swml = self.receiver.DealGetSWML(swig_pyapi.SWML_RECOMMENDED, deal['receiver'])

        ## GUI005
        # Sender uniamends the trade to provide a 21 character LEI Value
        with AssertAPIError(swig_pyapi.SWERR_InvalidDeal, specifics="LEI Value must not be longer than 20 characters."):
            A_uniamend = self.sender.DealUpdate(deal['sender'], SinkUpdate(
                                                        swPrivateData(
                                                        swIdentifiers(swPartyIdentifiers
                                                            (swCounterpartyLEI='sender123456789sender'),
                                                            ))))
        senderAmendedLEI = 'sender12345678NewLEI'
        receiverAmendedLEI = 'receiver123456NewLEI'

        ## GUI005
        # Sender uniamends the trade to provide a 10 character LEI Value
        A_uniamend = self.sender.DealUpdate(deal['sender'], SinkUpdate(
                                                    swPrivateData(
                                                    swIdentifiers(swPartyIdentifiers
                                                        (swCounterpartyLEI=senderAmendedLEI),
                                                        ))))

        B_uniamend = self.receiver.DealUpdate(deal['receiver'], SinkUpdate(
                                                    swPrivateData(
                                                    swIdentifiers(swPartyIdentifiers
                                                        (swCounterpartyLEI=receiverAmendedLEI),
                                                        ))))

        swml = self.sender.DealGetSWML(swig_pyapi.SWML_RECOMMENDED, A_uniamend)
        self.assertEqual(GetValue(swml,  '//fpml:swIdentifiers/fpml:swPartyIdentifiers/fpml:swCounterpartyLEI'),  senderAmendedLEI)

        swml = self.receiver.DealGetSWML(swig_pyapi.SWML_RECOMMENDED, B_uniamend)
        self.assertEqual(GetValue(swml,  '//fpml:swIdentifiers/fpml:swPartyIdentifiers/fpml:swCounterpartyLEI'),  receiverAmendedLEI)

        ## Verify the reporting sequence after LEI is modified on trade and ensure that Exit report is triggered
        if not invalidCredit:
            self.assertDFReportingState(self.sender, dealID, ['NTR', 'NTR'], 'RT', cache=False)
            self.assertDFReportingState(self.sender, dealID, ['NTR', 'NEX', 'NTR'] if isCredit else ['NTR', 'NTR'], 'PET', cache=False)
            self.assertDFReportingState(self.receiver, dealID, ['NTR', 'NTR'] if not isCredit else [], 'PET', cache=False)
            for who in (self.sender, self.receiver):
                self.assertDFReportingState(who, dealID, ['NTR', 'NEX', 'NTR'] if not isCredit else [], 'CONF', cache=False)

            if '_CAP_' in path:
                self.assertESMAReportingState(self.sender, dealID, ['NTR', 'NTR', 'NEX', 'NTR'] if isCredit else ['NTR','NTR'], 'STATE:PTC', cache=False)
                self.assertESMAReportingState(self.receiver, dealID, ['NTR', 'NEX', 'NTR'] if isCredit else [], 'STATE:PTC', cache=False)
            else:
                self.assertESMAReportingState(self.sender, dealID, ['NTR', 'NTR', 'NEX', 'NTR'] if isCredit else ['NTR'], 'STATE:PTC', cache=False)
                self.assertESMAReportingState(self.receiver, dealID, ['NTR', 'NEX', 'NTR'] if isCredit else [], 'STATE:PTC', cache=False)
            for who in (self.sender, self.receiver):
                if '_CAP_' in path:
                    self.assertESMAReportingState(who, dealID, ['NTR', 'NTR', 'NEX', 'NEX', 'NTR', 'NTR'] if not isCredit else [], 'STATE:CONF', cache=False)
                else:
                    self.assertESMAReportingState(who, dealID, ['NTR', 'NEX', 'NTR'] if not isCredit else [], 'STATE:CONF', cache=False)

    @product_tag("Cross Currency Basis Swap","Cross Currency IRS","OIS","Single Currency Basis Swap","FRA",\
    "Single Currency Interest Rate Swap","Swaption", "ZC Inflation Swap", "Equity Index Option","Equity Share Option",\
    "Equity Index Variance Swap", "Equity Share Variance Option", "Equity Index Swap", "Equity Share Volatility Swap",\
    "Equity Index Volatility Swap", "Equity Share Dividend Swap", "Equity Index Dividend Swap")
    @interface_tag("Fat API", "Thin API")
    @workflow_tag("Allocation", "1 step allocation")
    @user_type_tag("Dealer")
    @gen_curried_tests(path=deals_rates)
    def testAllocations(self, path):

        partyIdentifer = "//fpml:swIdentifiers/fpml:swPartyIdentifiers/"
        tradeIdentifer = "//fpml:swIdentifiers/fpml:swTradeIdentifiers/"

        self.sender.pd = PrivateData(self.sender, swIdentifiers(swPartyIdentifiers
                                                                    (swCounterpartyLEI='senderValid123456LEI'),
                                                                    ))
        self.receiver.pd = PrivateData(self.receiver, swIdentifiers(swPartyIdentifiers
                                                                    (swCounterpartyLEI='receiverValid1234LEI'),
                                                                    ))

        deal = CompleteDirectDeal(self.sender, self.receiver, path, allocations=[{}] * self.NUM_ALLOCATIONS)

        for i in range(1, self.NUM_ALLOCATIONS):
            child =  WaitForChild(self.sender,deal)['dvh']

            swml = self.sender.DealGetSWML(swig_pyapi.SWML_RECOMMENDED, child)

            with self.assertRaises(NodeDoesNotExist):
                GetValue(swml,  '//fpml:swIdentifiers/fpml:swPartyIdentifiers/fpml:swCounterpartyLEI')

            child =  WaitForChild(self.receiver,deal)['dvh']

            swml = self.receiver.DealGetSWML(swig_pyapi.SWML_RECOMMENDED, child)

            with self.assertRaises(NodeDoesNotExist):
                GetValue(swml,  '//fpml:swIdentifiers/fpml:swPartyIdentifiers/fpml:swCounterpartyLEI')

    @product_tag("Cross Currency Basis Swap","Cross Currency IRS","OIS","Single Currency Basis Swap","FRA",\
    "Single Currency Interest Rate Swap","Swaption", "ZC Inflation Swap", "Equity Index Option","Equity Share Option",\
    "Equity Index Variance Swap", "Equity Share Variance Option", "Equity Index Swap", "Equity Share Volatility Swap",\
    "Equity Index Volatility Swap", "Equity Share Dividend Swap", "Equity Index Dividend Swap")
    @interface_tag("Fat API", "Thin API")
    @workflow_tag("Novation")
    @user_type_tag("Dealer")
    @gen_curried_tests(path=deals_novation_pb, isPartial=[True, False])
    def testNovation(self, path, isPartial):

        self.sender.bic='A1'
        self.receiver.bic='B1'

        self.sender.pd = PrivateData(self.sender, swIdentifiers(swPartyIdentifiers(swCounterpartyLEI='senderValid123456LEI')),swSalesLocation='BRB',swComplexTradeDetails=swComplexTradeDetails(swComplexPriceNotation(swAmount='123456',swUnit='Price',swCurrency='GBP'),swComplexTradeId='APICTIDNEW123456'))

        self.receiver.pd = PrivateData(self.receiver, swIdentifiers(swPartyIdentifiers
                                                                    (swCounterpartyLEI='receiverValid1234LEI'),
                                                                    ))

        # base trade
        deal = CompleteDirectDeal(self.sender, self.receiver, path)

        # novate, full or partial
        self.incoming.pd = PrivateData(swDFReporting(), swFeeDFReporting(swIdentifiers(swPartyIdentifiers(swCounterpartyLEI='FeeIncoming1LEI12345'),
                                                                    )),
                                                        swIdentifiers(swPartyIdentifiers(swCounterpartyLEI='incoming1LEI12345678')
                                                                    ))
        self.sender.pd = PrivateData(swDFReporting(), swFeeDFReporting(swIdentifiers(swPartyIdentifiers(swCounterpartyLEI='FeeOutgoing2LEI12345')))
                                                                    )
        self.receiver.pd = PrivateData(swDFReporting(),swIdentifiers(swPartyIdentifiers
                                                                    (swCounterpartyLEI='receiver1updateLEI12')
                                                                    ))

        novData = CompleteNovationDeal(self.sender, self.incoming, self.receiver, (deal['sender'], ''), partial=isPartial)

        swml = self.sender.DealGetSWML(swig_pyapi.SWML_RECOMMENDED, novData['olddeal']['outgoing'])

        self.assertEqual(GetValue(swml,  '//fpml:swPrivateTradeEventReportingDetails/fpml:swPartyTradeInformation/fpml:swIdentifiers/fpml:swPartyIdentifiers/fpml:swCounterpartyLEI'),  'senderValid123456LEI')
        self.assertEqual(GetValue(swml,  '//fpml:swNovationFeeTradePrivateReportingDetails/fpml:swPartyTradeInformation/fpml:swIdentifiers/fpml:swPartyIdentifiers/fpml:swCounterpartyLEI'),  'FeeOutgoing2LEI12345')
        swml = self.incoming.DealGetSWML(swig_pyapi.SWML_RECOMMENDED, novData['newdeal']['incoming'])

        self.assertEqual(GetValue(swml,  '//fpml:swPrivateTradeEventReportingDetails/fpml:swPartyTradeInformation/fpml:swIdentifiers/fpml:swPartyIdentifiers/fpml:swCounterpartyLEI'),  'incoming1LEI12345678')
        self.assertEqual(GetValue(swml,  '//fpml:swNovationFeeTradePrivateReportingDetails/fpml:swPartyTradeInformation/fpml:swIdentifiers/fpml:swPartyIdentifiers/fpml:swCounterpartyLEI'),  'FeeIncoming1LEI12345')

        swml = self.receiver.DealGetSWML(swig_pyapi.SWML_RECOMMENDED, novData['newdeal']['remaining'])
        self.assertEqual(GetValue(swml,  '//fpml:swPrivateTradeEventReportingDetails/fpml:swPartyTradeInformation/fpml:swIdentifiers/fpml:swPartyIdentifiers/fpml:swCounterpartyLEI'),  'receiver1updateLEI12')
        self.assertEqual(GetValue(swml,  '//fpml:swNovatedTradePrivateReportingDetails/fpml:swPartyTradeInformation/fpml:swIdentifiers/fpml:swPartyIdentifiers/fpml:swCounterpartyLEI'),  'receiverValid1234LEI')

    @product_tag("Cross Currency Basis Swap","Cross Currency IRS","OIS","Single Currency Basis Swap","FRA",\
    "Single Currency Interest Rate Swap","Swaption", "ZC Inflation Swap", "Equity Index Option","Equity Share Option",\
    "Equity Index Variance Swap", "Equity Share Variance Option", "Equity Index Swap", "Equity Share Volatility Swap",\
    "Equity Index Volatility Swap", "Equity Share Dividend Swap", "Equity Index Dividend Swap")
    @interface_tag("Fat API", "Thin API")
    @workflow_tag("Prime Broker")
    @user_type_tag("Dealer")
    @gen_curried_tests(path=deals_novation_pb, pb_type=['oneStep', 'twoStep'])
    def testPrimeBroker(self, path, pb_type):

        self.sender.pd = PrivateData(self.sender, swIdentifiers(swPartyIdentifiers(swCounterpartyLEI='senderValidLEI123456'))
                                                                    ,swSalesLocation='BRB')

        def override(swdml):
            if HasNode(swdml, '//fpml:swBackLoadingFlag'):
                RemoveNodes(swdml, '//fpml:swBackLoadingFlag')
            return swdml

        if pb_type == 'oneStep':
            dvhs = CompletePrimeBrokeredDeal(self.sender, self.receiver, self.primeBroker, path, override=override,submitOnly=True)
        else:
            deal = CompleteDirectDeal(self.sender,self.receiver,path)
            self.sender.pd = PrivateData(self.sender, swIdentifiers(swPartyIdentifiers(swCounterpartyLEI='sender1updateLEI1234'))
                                                                        ,swSalesLocation='AFG')
            dvhs = CompleteAmendToPrimeBrokered(self.sender,self.receiver,self.primeBroker,deal['sender'],path, override=override,submitOnly=True)

        pbDeal = dvhs['parent']['dealId']

        recDVH = self.receiver.DealGetVersionHandle(pbDeal, swig_pyapi.SWS_LATESTVERSION, swig_pyapi.SWS_LATESTVERSION, swig_pyapi.SWS_MYSIDE)
        recDVH = self.receiver.DealPickup(recDVH, PrivateData(self.receiver))
        self.receiver.pd = PrivateData(self.receiver,
                                                                    swIdentifiers(swPartyIdentifiers
                                                                    (swCounterpartyLEI='receiverValidLEI1234'),
                                                                    ))

        recDVH = self.receiver.DealAffirm(recDVH, "", self.receiver.pd, "")

        # PB gets notified of changes and affirm
        pbDVH = self.primeBroker.DealGetVersionHandle(pbDeal, swig_pyapi.SWS_LATESTVERSION, swig_pyapi.SWS_LATESTVERSION, swig_pyapi.SWS_MYSIDE)
        pbDVH = self.primeBroker.DealPickup(pbDVH, PrivateData(self.primeBroker))
        self.primeBroker.pd = PrivateData(self.primeBroker,swPBClientDFReporting(
                                                                    swIdentifiers(swPartyIdentifiers
                                                                    (swCounterpartyLEI='pbClientValidLEI1234'),
                                                                    ),swSalesLocation='BRB'),
                                                                    swIdentifiers(swPartyIdentifiers
                                                                    (swCounterpartyLEI='pbEuValidLEI12345678'),
                                                                    ),swSalesLocation='IND')

        pbDVH = self.primeBroker.DealAcceptAffirm(pbDVH, self.primeBroker.pd)
        swml = self.primeBroker.DealGetSWML(swig_pyapi.SWML_RECOMMENDED, pbDVH)

        # New Prime-Brokered - EB-PB Leg
        pbDVH = self.primeBroker.waitFor({'swPrimeBrokerTradeId': pbDeal, 'contractState': 'New-PrimeBrokered', 'newStateStr': 'Done'})['dvh']
        pbDVH = self.primeBroker.DealRelease(pbDVH, PrivateData(self.primeBroker))
        ebDVH = self.sender.waitFor({'swPrimeBrokerTradeId': pbDeal, 'contractState': 'New-PrimeBrokered', 'newStateStr': 'Done'})['dvh']
        ebDVH = self.sender.DealRelease(ebDVH, PrivateData(self.sender))

        pbDVH = self.primeBroker.waitFor({'swPrimeBrokerTradeId': pbDeal, 'contractState': 'New-PrimeBrokered', 'newStateStr': 'Released'})['dvh']

        swml = self.primeBroker.DealGetSWML(swig_pyapi.SWML_RECOMMENDED, pbDVH)
        if '0903BKA' == GetValue(swml, "//swml:swNegotiationParties/swml:swTrader[@id='traderB']/swml:swParticipantId"):
            self.assertEqual(GetValue(swml,  '//fpml:swIdentifiers/fpml:swPartyIdentifiers/fpml:swCounterpartyLEI'),  'pbEuValidLEI12345678')
        else:
            self.assertEqual(GetValue(swml,  '//fpml:swIdentifiers/fpml:swPartyIdentifiers/fpml:swCounterpartyLEI'),  'pbClientValidLEI1234')


        # New Prime-Brokered - Client-PB Leg
        pbDVH = self.primeBroker.waitFor({'swPrimeBrokerTradeId': pbDeal, 'contractState': 'New-PrimeBrokered', 'newStateStr': 'Done'})['dvh']
        pbDVH = self.primeBroker.DealRelease(pbDVH, PrivateData(self.primeBroker))
        recDVH = self.receiver.waitFor({'swPrimeBrokerTradeId': pbDeal, 'contractState': 'New-PrimeBrokered', 'newStateStr': 'Done'})['dvh']
        recDVH = self.receiver.DealRelease(recDVH, PrivateData(self.receiver))

        swml = self.primeBroker.DealGetSWML(swig_pyapi.SWML_RECOMMENDED, pbDVH)
        if '0903BKA' == GetValue(swml, "//swml:swNegotiationParties/swml:swTrader[@id='traderB']/swml:swParticipantId"):
            self.assertEqual(GetValue(swml,  '//fpml:swIdentifiers/fpml:swPartyIdentifiers/fpml:swCounterpartyLEI'),  'pbEuValidLEI12345678')
        else:
            self.assertEqual(GetValue(swml,  '//fpml:swIdentifiers/fpml:swPartyIdentifiers/fpml:swCounterpartyLEI'),  'pbClientValidLEI1234')

        # Check if the values are persisting
        swml = self.sender.DealGetSWML(swig_pyapi.SWML_RECOMMENDED, ebDVH)
        if pb_type=='twoStep':
            self.assertEqual(GetValue(swml,  '//fpml:swIdentifiers/fpml:swPartyIdentifiers/fpml:swCounterpartyLEI'),  'sender1updateLEI1234')
        else:
            self.assertEqual(GetValue(swml,  '//fpml:swIdentifiers/fpml:swPartyIdentifiers/fpml:swCounterpartyLEI'),  'senderValidLEI123456')

        swml = self.receiver.DealGetSWML(swig_pyapi.SWML_RECOMMENDED, recDVH)
        self.assertEqual(GetValue(swml,  '//fpml:swIdentifiers/fpml:swPartyIdentifiers/fpml:swCounterpartyLEI'),  'receiverValidLEI1234')

    @product_tag("Swaption")
    @interface_tag("Fat API", "Thin API")
    @workflow_tag("Swaption Exercise Physical")
    @user_type_tag("Dealer")
    @gen_curried_tests(oneStep=[True,False])
    def testSwaptionPhysicalExercise(self,oneStep):
        """ Confirm LEI is available  for Swaption Physical Exercise """

        self.sender.pd = PrivateData(self.sender, swIdentifiers(swPartyIdentifiers
                                                                    (swCounterpartyLEI='senderValidLEI123456'),
                                                                    ))
        self.receiver.pd = PrivateData(self.receiver, swIdentifiers(swPartyIdentifiers
                                                                    (swCounterpartyLEI='receiverValidLEI1234'),
                                                                    ))

        deal = CompleteDirectDeal(self.sender, self.receiver, self.swaptionPath)

        pExercise = GetPhysicalExerciseXml(self.sender,oneStep=oneStep)

        deal = CompleteSwaptionExercise(self.sender,self.receiver,deal['sender'],pExercise)
        if oneStep:
            # Wait for the auto affirmed/released swap
            n = self.receiver.waitFor({'productType': 'IRS', 'majorVer': 1,
                                        'contractState': 'New', 'newStateStr': 'Released',
                                        'linkId': deal['dealId']})
            n['sender'] = self.sender.waitFor({'productType': 'IRS', 'majorVer': 1,
                                        'contractState': 'New', 'newStateStr': 'Released',
                                        'linkId': deal['dealId']})['dvh']
        else:
            swdml = self.sender.DealGetUnderlyingDealSWDML(swig_pyapi.SWML_4_2, deal['sender'])
            self.sender.pd.swTradingBookId = self.sender.books[0]
            n = CompleteUnderlyingDeal(self.sender, self.receiver, deal['sender'], swdml)
            n['dvh'] = n['receiver']

        swml = self.sender.DealGetSWML(swig_pyapi.SWML_RECOMMENDED, deal['sender'])
        self.assertEqual(GetValue(swml,  '//fpml:swIdentifiers/fpml:swPartyIdentifiers/fpml:swCounterpartyLEI'),  'senderValidLEI123456')

        swml = self.receiver.DealGetSWML(swig_pyapi.SWML_RECOMMENDED, deal['receiver'])
        self.assertEqual(GetValue(swml,  '//fpml:swIdentifiers/fpml:swPartyIdentifiers/fpml:swCounterpartyLEI'),  'receiverValidLEI1234')

        swml = self.sender.DealGetSWML(swig_pyapi.SWML_RECOMMENDED, n['sender'])
        self.assertEqual(GetValue(swml,  '//fpml:swIdentifiers/fpml:swPartyIdentifiers/fpml:swCounterpartyLEI'),  'senderValidLEI123456')
        if oneStep:
            swml = self.receiver.DealGetSWML(swig_pyapi.SWML_RECOMMENDED, n['dvh'])
        else:
            swml = self.receiver.DealGetSWML(swig_pyapi.SWML_RECOMMENDED, n['receiver'])

        self.assertEqual(GetValue(swml,  '//fpml:swIdentifiers/fpml:swPartyIdentifiers/fpml:swCounterpartyLEI'),  'receiverValidLEI1234')

    @product_tag("Swaption")
    @interface_tag("Fat API", "Thin API")
    @workflow_tag("Swaption Exercise Cash")
    @user_type_tag("Dealer")
    def testSwaptionCashExercise(self):
        """ Confirm LEI is available for Swaption Cash Exercise """

        self.sender.pd = PrivateData(self.sender, swIdentifiers(swPartyIdentifiers
                                                                    (swCounterpartyLEI='senderValidLEI123456'),
                                                                    ))
        self.receiver.pd = PrivateData(self.receiver, swIdentifiers(swPartyIdentifiers
                                                                    (swCounterpartyLEI='receiverValidLEI1234'),
                                                                    ))

        deal = CompleteDirectDeal(self.sender, self.receiver, self.swaptionPath)

        deal = CompleteSwaptionCashExercise(self.sender,self.receiver,deal['sender'])

        swml = self.sender.DealGetSWML(swig_pyapi.SWML_RECOMMENDED, deal['sender'])
        self.assertEqual(GetValue(swml,  '//fpml:swIdentifiers/fpml:swPartyIdentifiers/fpml:swCounterpartyLEI'),  'senderValidLEI123456')

    @product_tag("CapFloor","Cross Currency Basis Swap","Cross Currency IRS","OIS","Single Currency Basis Swap","FRA",\
    "Single Currency Interest Rate Swap","Swaption", "ZC Inflation Swap", "Equity Index Option","Equity Share Option",\
    "Equity Share Swap", "Equity Index Swap", "CDS Index", "CDS Index Swaption")
    @interface_tag("Fat API", "Thin API")
    @workflow_tag("Broker")
    @user_type_tag("Broker")
    @gen_curried_tests(path=deals_Broker)
    def testBroker(self, path):

        isUnwantedEquity = True if ("Equity_Share_Option" in path or "Equity_Share_Swap" in path) else False

        swbml =  self.readSrcFile(path.strip('{}'))
        swbml = ReaddressBrokeredDeal(swbml, self.broker, self.sender, self.receiver)
        usi = self._generateUSI()

        swbTradeEventReportingDetails = """ <swbTradeEventReportingDetails>
              <swbReportingRegimeInformation>
                  <swbJurisdiction>DoddFrank</swbJurisdiction>
                  <swbUniqueTransactionId>
                    <swbIssuer issuerIdScheme="http://www.fpml.org/coding-scheme/external/cftc/issuer-identifier">101ABCDEFG</swbIssuer>
                    <swbTradeId tradeIdScheme="http://www.fpml.org/coding-scheme/external/unique-transaction-identifier">{usi}</swbTradeId>
                  </swbUniqueTransactionId>
                  <swbObligatoryReporting>false</swbObligatoryReporting>
                </swbReportingRegimeInformation>
            </swbTradeEventReportingDetails>""".format(usi=usi)

        swbPrivatePartyTradeEventReportingDetailsBroker = """ <swbPrivatePartyTradeEventReportingDetails>
                <swbPartyReference href="broker"/>
                <swbPriceFormingEvent>true</swbPriceFormingEvent>
                <swbPartyTradeInformation>
                    <swbExecutionVenueType>SEF</swbExecutionVenueType>
                    <swbVerificationMethod>Electronic</swbVerificationMethod>
                    <swbComplexTradeDetails>
                        <swbComplexTradeId linkIdScheme="http://www.dtcc.com/coding-scheme/external/report-details/emir-complex-trade-component-id">BROKERTEST1234CTID</swbComplexTradeId>
                        <swbComplexPriceNotation>
                            <swbAmount>12344.56667888</swbAmount>
                            <swbUnit unitScheme="http://www.markitwire.com/spec/2012/coding-scheme/price-quote-units">Price</swbUnit>
                            <swbCurrency>USD</swbCurrency>
                        </swbComplexPriceNotation>
                    </swbComplexTradeDetails>
                </swbPartyTradeInformation>"""
        if not isUnwantedEquity:
            swbPrivatePartyTradeEventReportingDetailsBroker = swbPrivatePartyTradeEventReportingDetailsBroker + """<swbPartyReportingRegimeInformation>
                    <swbJurisdiction swJurisdictionNameScheme="http://www.markitwire.com/spec/2012/coding-scheme/jurisdicton-name">DoddFrank</swbJurisdiction>
                    <swbReportingSpecification>
                        <swbReportingPurpose swReportingPurposeScheme="http://www.markitwire.com/spec/2012/coding-scheme/reporting-purpose">RT</swbReportingPurpose>
                        <swbReportingInstruction swReportingInstructionScheme="http://www.markitwire.com/spec/2012/coding-scheme/reporting-specification">Yes</swbReportingInstruction>
                    </swbReportingSpecification>
                    <swbReportingSpecification>
                        <swbReportingPurpose swReportingPurposeScheme="http://www.markitwire.com/spec/2012/coding-scheme/reporting-purpose">PET</swbReportingPurpose>
                        <swbReportingInstruction swReportingInstructionScheme="http://www.markitwire.com/spec/2012/coding-scheme/reporting-specification">Yes</swbReportingInstruction>
                    </swbReportingSpecification>
                    <swbReportingSpecification>
                        <swbReportingPurpose swReportingPurposeScheme="http://www.markitwire.com/spec/2012/coding-scheme/reporting-purpose">CONF</swbReportingPurpose>
                        <swbReportingInstruction swReportingInstructionScheme="http://www.markitwire.com/spec/2012/coding-scheme/reporting-specification">Yes</swbReportingInstruction>
                    </swbReportingSpecification>
                </swbPartyReportingRegimeInformation>"""
        swbPrivatePartyTradeEventReportingDetailsBroker = swbPrivatePartyTradeEventReportingDetailsBroker + """</swbPrivatePartyTradeEventReportingDetails>"""

        swbPrivatePartyTradeEventReportingDetailsPartyA = """ <swbPrivatePartyTradeEventReportingDetails>
                <swbPartyReference href="partyA"/>
                <swbPartyTradeInformation>
                    <swbIdentifiers>
                        <!--swbPartyReference href="partyA"/-->
                        <swbPartyIdentifiers>
                            <swbCounterpartyLEI swPartyIdSchemeLEI="http://www.fpml.org/coding-scheme/external/iso17442">broker1LEIForPartyAS</swbCounterpartyLEI>
                        </swbPartyIdentifiers>
                    </swbIdentifiers>
                </swbPartyTradeInformation>
                <swbPartyExtension href="partyA">
                </swbPartyExtension>
             </swbPrivatePartyTradeEventReportingDetails>"""

        swbPrivatePartyTradeEventReportingDetailsPartyB = """ <swbPrivatePartyTradeEventReportingDetails>
                <swbPartyReference href="partyB"/>
                <swbPartyTradeInformation>
                    <swbIdentifiers>
                        <!--swbPartyReference href="partyB"/-->
                        <swbPartyIdentifiers>
                            <swbCounterpartyLEI swPartyIdSchemeLEI="http://www.fpml.org/coding-scheme/external/iso17442">broker2LEIForPartyBS</swbCounterpartyLEI>
                        </swbPartyIdentifiers>
                    </swbIdentifiers>
                </swbPartyTradeInformation>
             </swbPrivatePartyTradeEventReportingDetails>"""

        # set the broker_trader_id
        broker_tradeid = datetime.strftime(datetime.now(),"LONGHUB%Y%m%d%H%M%S")

        usiDispVal = uuid4().hex.upper()
        usiDispValFrag = "<swbTradeId>%s</swbTradeId>" % usiDispVal
        swbml = SetValue(swbml, '//swml:swbHeader/swml:swbBrokerTradeId', broker_tradeid)
        swbml = ImportFragmentAfter(swbml, "//swml:swbStructuredTradeDetails", swbTradeEventReportingDetails, namespace='swml')
        swbml = ImportFragmentAfter(swbml, "//swml:swbTradeEventReportingDetails", swbPrivatePartyTradeEventReportingDetailsBroker, namespace='swml')
        swbml = ImportFragmentAfter(swbml, "//swml:swbPrivatePartyTradeEventReportingDetails", swbPrivatePartyTradeEventReportingDetailsPartyA, namespace='swml')
        swbml = ImportFragmentAfter(swbml, "//swml:swbPrivatePartyTradeEventReportingDetails", swbPrivatePartyTradeEventReportingDetailsPartyB, namespace='swml')
        swbml = ReplaceNode(swbml, '//swml:swbUniqueTransactionId/swml:swbTradeId', usiDispValFrag, namespace='swml')

        with SetRepPrefs(self, everyDF='Yes if RCP', lifecycleDF='Do Not Report', brokered=True, venues=[DF]):
            deal = CompleteBrokeredDeal(self.broker,self.sender,self.receiver,swbml,submitOnly=True)
            print deal

        # Verify that the generated swml has the same values which were sent.
        swml = self.sender.DealGetSWML(swig_pyapi.SWML_RECOMMENDED, deal['receiverA'])
        self.assertEqual(GetValue(swml,  '//fpml:swIdentifiers/fpml:swPartyIdentifiers/fpml:swCounterpartyLEI'),  'broker1LEIForPartyAS')

        swml = self.receiver.DealGetSWML(swig_pyapi.SWML_RECOMMENDED, deal['receiverB'])
        self.assertEqual(GetValue(swml,  '//fpml:swIdentifiers/fpml:swPartyIdentifiers/fpml:swCounterpartyLEI'),  'broker2LEIForPartyBS')


        reportRequests = self.getReportHistory(self.broker, deal['dealId'], DF, 'RT')
        for request in reportRequests:
            msg = Parse(self.waitForReportMessage(self.broker, request))
            self.assertEqual(GetValue(msg, self.LEI_XPATH_IN_REPORT_PUBLIC % 'partyA'), 'broker1LEIForPartyAS')
            self.assertEqual(GetAttribute(msg, self.LEI_XPATH_IN_REPORT_PUBLIC % 'partyA', 'partyIdScheme'), self.LEI_ISO_17442_SCHEME)
            self.assertEqual(GetValue(msg, self.LEI_XPATH_IN_REPORT_PUBLIC % 'partyB'), 'broker2LEIForPartyBS')
            self.assertEqual(GetAttribute(msg, self.LEI_XPATH_IN_REPORT_PUBLIC % 'partyB', 'partyIdScheme'), self.LEI_ISO_17442_SCHEME)

            self.assertEqual(GetValue(msg, self.LEI_XPATH_IN_REPORT % 'partyA'), 'broker1LEIForPartyAS')
            self.assertEqual(GetAttribute(msg, self.LEI_XPATH_IN_REPORT % 'partyA', 'partyIdScheme'), self.LEI_ISO_17442_SCHEME)
            self.assertEqual(GetValue(msg, self.LEI_XPATH_IN_REPORT % 'partyB'), 'broker2LEIForPartyBS')
            self.assertEqual(GetAttribute(msg, self.LEI_XPATH_IN_REPORT % 'partyB', 'partyIdScheme'), self.LEI_ISO_17442_SCHEME)

        reportRequests = self.getReportHistory(self.broker, deal['dealId'], DF, 'CONF')
        for request in reportRequests:
            msg = Parse(self.waitForReportMessage(self.broker, request))
            self.assertEqual(GetValue(msg, self.LEI_XPATH_IN_REPORT % 'partyA'), 'broker1LEIForPartyAS')
            self.assertEqual(GetAttribute(msg, self.LEI_XPATH_IN_REPORT % 'partyA', 'partyIdScheme'), self.LEI_ISO_17442_SCHEME)
            self.assertEqual(GetValue(msg, self.LEI_XPATH_IN_REPORT % 'partyB'), 'broker2LEIForPartyBS')
            self.assertEqual(GetAttribute(msg, self.LEI_XPATH_IN_REPORT % 'partyB', 'partyIdScheme'), self.LEI_ISO_17442_SCHEME)

#   @gen_curried_tests(assetClass=basicDeals.keys(), case=leiCases)
    @disabled("Need to update Community !!!!")
    def testLEIPrecedence(self, assetClass, case):
        """When Counterparty LEI is present in trade and in static both, the one present in static should take precedence while reporting the trade."""

        ## Setting the initial attributes and variables
        self.sender.bic, self.receiver.bic = case
        senderSetLEI, receiverSetLEI = 'MSERVREGTESTCICI0136', 'MSERVREGTESTCICI0330'
        global staticLEI

        ## Setting the flags
        senderLEIpresentInStatic = True if '_ESRS' in self.sender.bic else False
        receiverLEIpresentInStatic = True if '_ESRS' in self.receiver.bic else False

        isCredit = True if assetClass == 'Credits' else False

        with SetRepPrefs(self, setLEI=True, venues=[DF, ESMA]):
            for who in (self.sender, self.receiver):
                self.setEveryRepPref(who, isCredit)
            self.sender.pd.swIdentifiers.swPartyIdentifiers.swCounterpartyLEI = senderSetLEI
            self.receiver.pd.swIdentifiers.swPartyIdentifiers.swCounterpartyLEI = receiverSetLEI
            deal = CompleteDirectDeal(self.sender, self.receiver, self.basicDeals[assetClass], **self.fnArgs())
            dealID = deal['dealId']

            ## Verifying that LEIs are indeed set by checking their values in SWML for both the sides
            swml = self.sender.DealGetSWML(swig_pyapi.SWML_RECOMMENDED, deal['sender'])
            self.assertEqual(GetValue(swml,  '//fpml:swIdentifiers/fpml:swPartyIdentifiers/fpml:swCounterpartyLEI'), senderSetLEI)
            swml = self.receiver.DealGetSWML(swig_pyapi.SWML_RECOMMENDED, deal['receiver'])
            self.assertEqual(GetValue(swml,  '//fpml:swIdentifiers/fpml:swPartyIdentifiers/fpml:swCounterpartyLEI'), receiverSetLEI)

            ## Determining the LEIs that would be sent in the reports
            senderLEIinReport = staticLEI if senderLEIpresentInStatic else receiverSetLEI
            receiverLEIinReport = staticLEI if receiverLEIpresentInStatic else senderSetLEI

            ## Now verifying the LEIs actually reported
            self.assertEqual(GetValue(self.getReportMessage(self.sender, dealID, DF, 'RT'), self.LEI_XPATH_IN_REPORT_PUBLIC % 'partyB'), receiverLEIinReport)
            self.assertEqual(GetValue(self.getReportMessage(self.sender, dealID, DF, 'PET'), self.LEI_XPATH_IN_REPORT % 'partyB'), receiverLEIinReport)
            if not isCredit:
                self.assertEqual(GetValue(self.getReportMessage(self.receiver, dealID, DF, 'PET'), self.LEI_XPATH_IN_REPORT % 'partyA'), senderLEIinReport)
                self.assertEqual(GetValue(self.getReportMessage(self.sender, dealID, DF, 'CONF'), self.LEI_XPATH_IN_REPORT % 'partyB'), receiverLEIinReport)
                self.assertEqual(GetValue(self.getReportMessage(self.receiver, dealID, DF, 'CONF'), self.LEI_XPATH_IN_REPORT % 'partyA'), senderLEIinReport)

            self.assertEqual(GetValue(self.getReportMessage(self.sender, dealID, ESMA, 'STATE:PTC'), self.LEI_XPATH_IN_REPORT % 'partyB'), receiverLEIinReport)
            if isCredit:
                self.assertEqual(GetValue(self.getReportMessage(self.receiver, dealID, ESMA, 'STATE:PTC'), self.LEI_XPATH_IN_REPORT % 'partyA'), senderLEIinReport)
            else:
                self.assertEqual(GetValue(self.getReportMessage(self.sender, dealID, ESMA, 'STATE:CONF'), self.LEI_XPATH_IN_REPORT % 'partyB'), receiverLEIinReport)
                self.assertEqual(GetValue(self.getReportMessage(self.receiver, dealID, ESMA, 'STATE:CONF'), self.LEI_XPATH_IN_REPORT % 'partyA'), senderLEIinReport)

#   @gen_curried_tests(assetClass=maskingDeals.keys(), case=maskingCases)
    @disabled("Need to update Community !!!!")
    def testLEIWithMasking(self, assetClass, case):
        """When Counterparty LEI is masked in static, then the LEI provided in trade should simply be ignored
            and NameWithheld should be populated while reporting the trade."""

        ## Setting the initial attributes and variables
        self.sender.bic, self.receiver.bic = case
        senderSetLEI, receiverSetLEI = 'MSERVREGTESTCICI0136', 'MSERVREGTESTCICI0330'
        maskedLE_DF = 'Name Withheld'
        maskedLE_ESMA = 'NameWithheld'

        ## Setting the flags
        senderLEImaskedtInStatic = True if '_MASK' in self.sender.bic else False
        receiverLEImaskedInStatic = True if '_MASK' in self.receiver.bic else False

        with SetRepPrefs(self, setLEI=True, venues=[DF, ESMA]):
            for who in (self.sender, self.receiver):
                self.setEveryRepPref(who)
            self.sender.pd.swIdentifiers.swPartyIdentifiers.swCounterpartyLEI = senderSetLEI
            self.receiver.pd.swIdentifiers.swPartyIdentifiers.swCounterpartyLEI = receiverSetLEI
            deal = CompleteDirectDeal(self.sender, self.receiver, self.maskingDeals[assetClass], **self.fnArgs())
            dealID = deal['dealId']
            print dealID

            ## Verifying that LEIs are indeed set by checking their values in SWML for both the sides
            swml = self.sender.DealGetSWML(swig_pyapi.SWML_RECOMMENDED, deal['sender'])
            self.assertEqual(GetValue(swml,  '//fpml:swIdentifiers/fpml:swPartyIdentifiers/fpml:swCounterpartyLEI'), senderSetLEI)
            swml = self.receiver.DealGetSWML(swig_pyapi.SWML_RECOMMENDED, deal['receiver'])
            self.assertEqual(GetValue(swml,  '//fpml:swIdentifiers/fpml:swPartyIdentifiers/fpml:swCounterpartyLEI'), receiverSetLEI)

            ## Determining the LEIs that would be sent in the reports
            senderLEIinReport_DF = maskedLE_DF if senderLEImaskedtInStatic else receiverSetLEI
            receiverLEIinReport_DF = maskedLE_DF if receiverLEImaskedInStatic else senderSetLEI
            senderLEIinReport_ESMA = maskedLE_ESMA if senderLEImaskedtInStatic else receiverSetLEI
            receiverLEIinReport_ESMA = maskedLE_ESMA if receiverLEImaskedInStatic else senderSetLEI

            ## Now verifying the LEIs actually reported
            self.assertEqual(GetValue(self.getReportMessage(self.sender, dealID, DF, 'RT'), self.LEI_XPATH_IN_REPORT_PUBLIC % 'partyB'), receiverLEIinReport_DF)
            self.assertEqual(GetValue(self.getReportMessage(self.sender, dealID, DF, 'PET'), self.LEI_XPATH_IN_REPORT % 'partyB'), receiverLEIinReport_DF)
            self.assertEqual(GetValue(self.getReportMessage(self.receiver, dealID, DF, 'PET'), self.LEI_XPATH_IN_REPORT % 'partyA'), senderLEIinReport_DF)
            self.assertEqual(GetValue(self.getReportMessage(self.sender, dealID, DF, 'CONF'), self.LEI_XPATH_IN_REPORT % 'partyB'), receiverLEIinReport_DF)
            self.assertEqual(GetValue(self.getReportMessage(self.receiver, dealID, DF, 'CONF'), self.LEI_XPATH_IN_REPORT % 'partyA'), senderLEIinReport_DF)

            self.assertEqual(GetValue(self.getReportMessage(self.sender, dealID, ESMA, 'STATE:PTC'), self.LEI_XPATH_IN_REPORT % 'partyB'), receiverLEIinReport_ESMA)
            self.assertEqual(GetValue(self.getReportMessage(self.sender, dealID, ESMA, 'STATE:CONF'), self.LEI_XPATH_IN_REPORT % 'partyB'), receiverLEIinReport_ESMA)
            self.assertEqual(GetValue(self.getReportMessage(self.receiver, dealID, ESMA, 'STATE:CONF'), self.LEI_XPATH_IN_REPORT % 'partyA'), senderLEIinReport_ESMA)

if __name__ == "__main__":
    PyAPITestProgram()
