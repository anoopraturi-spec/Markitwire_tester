# Trades

import os


class TradeFiles():
    tradeDataBasePath = r'M:\markitwire_qtp\tradedata'


    ## SWDML
    ### Rates
    #### Single Currency Interest Rate Swap
    irs_swdml_31 = ()
    irs_swdml_42 = ('{{' + os.path.join(tradeDataBasePath, 'SWDML', 'SingleCurrencyInterestRateSwap', '4_2',
                                        '42_64_30586_CME_AUD.xml.swdml.xml') + '}}',)

    irs_swdml = irs_swdml_31 + irs_swdml_42

    zcirs_swdml_30 = ('{{' + os.path.join(tradeDataBasePath, 'SWDML', 'SingleCurrencyInterestRateSwap', '3_0',
                                          '30_IRS_MXN_10y_ZCFixedFloat.xml.swdml.xml') + '}}',)
    zcirs_swdml = zcirs_swdml_30

    ccirs_swdml_42 = ('{{' + os.path.join(tradeDataBasePath, 'SWDML', 'CrossCurrencyIRS',
                                          'XXCYIRSAudvsCad.xml.swdml.xml') + '}}',)
    ccirs_swdml = ccirs_swdml_42

    irs_clearingElig_swdml = ('{{' + os.path.join(tradeDataBasePath, 'SWDML', 'ClearingEligibilityRules', 'LCH',
                                                  'Positive', 'LCH_IRS_GBP.xml') + '}}',)

    #### OIS
    ois_swdml = ('{{' + os.path.join(tradeDataBasePath, 'SWDML', 'OIS', '01_30_18119_Regression.xml.swdml.xml') + '}}',)

    #### Single Currency Basis Swap
    bsw_swdml = ('{{' + os.path.join(tradeDataBasePath, 'SWDML', 'BasisSwap',
                                     '00_BASIS_EUR_SCD_BREAK_EURO_AT_10Y.xml.swdml.xml') + '}}',)

    #### CapFloor
    cfl_swdml = ('{{' + os.path.join(tradeDataBasePath, 'SWDML', 'CapFloor', '01_42_FLOOR_CHF_SELL.xml.swdml.xml')
                 + '}}',)

    #### Swaption
    swp_swdml = ('{{' + os.path.join(tradeDataBasePath, 'SWDML', 'Swaption', '00_explore.xml.swdml.xml') + '}}',)

    #### FRA
    fra_swdml = ('{{' + os.path.join(tradeDataBasePath, 'SWDML', 'FRA', '30_53_E_FRA.xml.swdml.xml') + '}}',)

    #### Zero Coupon Interest Rate Swap

    #### Cross Currency Basis Swap

    #### Cross Currency Interest Rate Swap

    rates_clearingElig_swdml = irs_clearingElig_swdml

    rates_swdml = irs_swdml + ois_swdml + cfl_swdml + swp_swdml + fra_swdml  # + bsw_swdml

    ### Credit
    #### CDS Index
    cix_swdml_49 = ('{{' + os.path.join(tradeDataBasePath, 'SWDML', 'CDSIndex', '4_9',
                                        'CDSIndex_CDX.EM.12.xml.swdml.xml') + '}}',)
    cix_swdml = cix_swdml_49

    cmx_swdml_49 = ('{{' + os.path.join(tradeDataBasePath, 'SWDML', 'CDSMatrix', '4_9',
                                        'SWDML_4_9_CDSMatrix_EuCorp_0M_Tenor.xml.swdml.xml') + '}}',)
    cmx_swdml = cmx_swdml_49

    credit_swdml = cix_swdml + cmx_swdml

    clearingElig_trades = ('{{' + os.path.join(tradeDataBasePath, 'SWDML', 'ClearingEligibilityRules', 'LCH',
                                               'Positive', 'LCH_IRS_GBP.xml') + '}}',)

    ### Equity
    ####

    eso_swdml_49 = ('{{' + os.path.join(tradeDataBasePath, 'SWDML', 'EqShOp', '4.9', 'ESO.xml.swdml.xml') + '}}',)
    eso_swdml = eso_swdml_49

    eio_swdml_49 = ('{{' + os.path.join(tradeDataBasePath, 'SWDML', 'EquityIndex', '4_9',
                                        '49_EIO_AmericanStyle.xml.swdml.xml') + '}}',)
    eio_swdml = eio_swdml_49

    eis_swdml_49 = ('{{' + os.path.join(tradeDataBasePath, 'SWDML', 'EquityIndexSwap', '4.9', 'DF_Regression',
                                        'EIS_Eur_2007_ESMA.xml') + '}}',)
    eis_swdml = eis_swdml_49

    ess_swdml_49 = ('{{' + os.path.join(tradeDataBasePath, 'SWDML', 'EquityShareSwap', '4.9',
                                        'ESSAEJMaster2008ISDA.xml.swdml.xml') + '}}',)
    ess_swdml = ess_swdml_49

    svs_swdml_49 = ('{{' + os.path.join(tradeDataBasePath, 'SWDML', 'ShareVarianceSwap', '4.9',
                                        'ShareVarianceSwapDataEurop2005.xml.swdml.xml') + '}}',)
    svs_swdml = svs_swdml_49

    ivs_swdml_49 = ('{{' + os.path.join(tradeDataBasePath, 'SWDML', 'IndexVarianceSwap', '4.9', 'DF_Regression',
                                        'EIVS_Amer_2007_ESMA.xml') + '}}',)
    ivs_swdml = ivs_swdml_49

    sds_swdml_49 = ('{{' + os.path.join(tradeDataBasePath, 'SWDML', 'ShareDividendSwap', '4.9',
                                        'ShareDividendSwapDataEuro2006.xml.swdml.xml') + '}}',)
    sds_swdml = sds_swdml_49

    ids_swdml_49 = ('{{' + os.path.join(tradeDataBasePath, 'SWDML', 'IndexDividendSwap', '4.9', 'DF_Regression',
                                        'EIDS_Europe_2006.xml') + '}}',)
    ids_swdml = ids_swdml_49

    equity_swdml = eso_swdml + eio_swdml + eis_swdml + ess_swdml + svs_swdml + ivs_swdml + sds_swdml + ids_swdml

    ### Generic Templates
    gt_rates_swdml_53 = ('{{' + os.path.join(tradeDataBasePath, 'SWDML', 'Generic Product', '5.3',
                                             'PriAsset_InterestRate.xml.swdml.xml') + '}}',)
    gt_rates_swdml = gt_rates_swdml_53

    gt_equity_swdml_53 = ('{{' + os.path.join(tradeDataBasePath, 'SWDML', 'Generic Product', '5.3',
                                              'PriAsset_Equity.xml.swdml.xml') + '}}',)
    gt_equity_swdml = gt_equity_swdml_53

    # gt_credit_swdml_53 = ('{{' + os.path.join(tradeDataBasePath, 'SWDML', 'Generic Product', '5.3',
    # 'PriAsset_Credit.xml.swdml.xml') + '}}',)
    gt_credit_swdml_53 = ('{{' + os.path.join(tradeDataBasePath, 'SWDML', 'Generic Product',
                                              'CreditGT.xml.swdml.xml') + '}}',)
    gt_credit_swdml = gt_credit_swdml_53

    gt_swdml = gt_rates_swdml + gt_equity_swdml + gt_credit_swdml

    ## SWBML
    ### Rates
    irs_swbml_30 = ('{{' + os.path.join(tradeDataBasePath, 'SWBML', 'SingleCurrencyInterestRateSwap', '3.0',
                                        '30_IRS_GBP_VANILLA_PAY.xml.swbml.xml') + '}}',)
    irs_swbml_42 = ('{{' + os.path.join(tradeDataBasePath, 'SWBML', 'SingleCurrencyInterestRateSwap', '4.2',
                                        'IRS_JPY_LIBOR_VANILLA_PAY_SWBML_42.xml.swbml.xml') + '}}',)

    irs_swbml = irs_swbml_30 + irs_swbml_42

    #### Swaption
    swp_swbml_42 = ('{{' + os.path.join(tradeDataBasePath, 'SWBML', 'Swaption', '4_2',
                                        'Swaption_CHF_swbml_V4_2.xml.swbml.xml') + '}}',)
    swp_swbml = swp_swbml_42

    rates_swbml = irs_swbml + swp_swbml

    ### SEF
    sef_swbml_inElig = ('{{' + os.path.join(tradeDataBasePath, 'SWBML', 'Clearing', 'SEF',
                                            'Broker_SEF_Anon_Auto_MtoM_IneligTrade.xml.swbml.xml') + '}}',)

    ### CAN SEEDING

    canseed_rates_swdml_42 = ('{{' + os.path.join(tradeDataBasePath, 'SWDML','SingleCurrencyInterestRateSwap','4_2',
                                            'Seeding','IRS_EUR10Y_TDateNov14.xml.swdml.xml') + '}}',)

    canseed_rates_swdml = canseed_rates_swdml_42

    canseed_ratesPB_swdml = ('{{' + os.path.join(tradeDataBasePath, 'SWDML','SingleCurrencyInterestRateSwap','4_2',
                                            'Seeding','IRS_EUR10Y_TDateNov14_PrimeBroker.xml.swdml.xml') + '}}',)


