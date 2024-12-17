# Trades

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

# Credit

## SWBML
### Rates
#### Swaption
swp_swbml_42 = ('{{M:\MarkitWire_QTP\TradeData\SWBML\Swaption\4_2\Swaption_CHF_swbml_V4_2.xml.swbml.xml}}',)
swp_swbml = swp_swbml_42