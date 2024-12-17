# Trades

import os

class TradeFiles():
    tradeDataBasePath = r'M:\markitwire_qtp\tradedata'
    #tradeDataBasePath = r'C:\Perforce\testing\markitwire_qtp\tradedata'
    ## SWDML
    ### Rates
    #### Single Currency Interest Rate Swap
    irs_swdml_31 = ()
    irs_swdml_42 = ('{{M:\MarkitWire_QTP\TradeData\SWDML\SingleCurrencyInterestRateSwap\4_2\42_64_30586_CME_AUD.xml.swdml.xml}}',)

    irs_swdml = irs_swdml_31 + irs_swdml_42

    irs_clearingElig_swdml = ('{{M:\MarkitWire_QTP\TradeData\SWDML\ClearingEligibilityRules\LCH\Positive\LCH_IRS_GBP.xml}}',)

    #### OIS
    ois_swdml = ('{{M:\MarkitWire_QTP\TradeData\SWDML\OIS\01_30_18119_Regression.xml.swdml.xml}}',)

    #### Single Currency Basis Swap
    bsw_swdml = ('{{M:\MarkitWire_QTP\TradeData\SWDML\BasisSwap\00_BASIS_EUR_SCD_BREAK_EURO_AT_10Y.xml.swdml.xml}}',)

    #### CapFloor
    cfl_swdml = ('{{M:\MarkitWire_QTP\TradeData\SWDML\CapFloor\01_42_FLOOR_CHF_SELL.xml.swdml.xml}}',)

    #### Swaption
    swp_swdml = ('{{M:\MarkitWire_QTP\TradeData\SWDML\Swaption\00_explore.xml.swdml.xml}}',)

    #### FRA
    fra_swdml = ('{{M:\MarkitWire_QTP\TradeData\SWDML\FRA\30_53_E_FRA.xml.swdml.xml}}',)

    #### Zero Coupon Interest Rate Swap

    #### Cross Currency Basis Swap

    #### Cross Currency Interest Rate Swap

    rates_clearingElig_swdml = irs_clearingElig_swdml

    rates_swdml = irs_swdml + ois_swdml+ cfl_swdml + swp_swdml + fra_swdml# + bsw_swdml

    ### Credit
    #### CDS Index
    cix_swdml_49 = ('{{' + os.path.join(tradeDataBasePath, r'SWDML\CDSIndex\4_9\CDSIndex_CDX.EM.12.xml.swdml.xml') + '}}',)
    cix_swdml = cix_swdml_49

    cmx_swdml_49 = ('{{' + os.path.join(tradeDataBasePath, r'SWDML\CDSMatrix\4_9\SWDML_4_9_CDSMatrix_EuCorp_0M_Tenor.xml.swdml.xml') + '}}',)
    cmx_swdml = cmx_swdml_49

    credit_swdml = cix_swdml + cmx_swdml

    clearingElig_trades = ('{{' + os.path.join(tradeDataBasePath, r'SWDML\ClearingEligibilityRules\LCH\Positive\LCH_IRS_GBP.xml') + '}}',)

    ### Generic Templates
    gt_rates_swdml = ('{{' + os.path.join(tradeDataBasePath, r'SWDML\Generic Product\5.3\PriAsset_InterestRate.xml.swdml.xml') + '}}',)

    gt_equity_swdml = ('{{' + os.path.join(tradeDataBasePath, r'SWDML\Generic Product\5.3\PriAsset_Equity.xml.swdml.xml') + '}}',)

    gt_credit_swdml = ('{{' + os.path.join(tradeDataBasePath, r'SWDML\Generic Product\5.3\PriAsset_Credit.xml.swdml.xml') + '}}',)

    gt_swdml = gt_rates_swdml + gt_equity_swdml + gt_credit_swdml

    ## SWBML
    ### Rates
    irs_swbml_30 = (r'{{M:\MarkitWire_QTP\TradeData\SWBML\SingleCurrencyInterestRateSwap\3.0\30_IRS_GBP_VANILLA_PAY.xml.swbml.xml}}',)
    irs_swbml_42 = (r'{{M:\MarkitWire_QTP\TradeData\SWBML\SingleCurrencyInterestRateSwap\4.2\IRS_JPY_LIBOR_VANILLA_PAY_SWBML_42.xml.swbml.xml}}',)

    irs_swbml = irs_swbml_30 + irs_swbml_42

    #### Swaption
    swp_swbml_42 = ('{{M:\MarkitWire_QTP\TradeData\SWBML\Swaption\4_2\Swaption_CHF_swbml_V4_2.xml.swbml.xml}}',)
    swp_swbml = swp_swbml_42

    rates_swbml = irs_swbml + swp_swbml