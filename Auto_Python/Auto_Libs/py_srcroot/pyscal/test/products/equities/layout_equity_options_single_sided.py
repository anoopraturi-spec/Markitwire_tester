from layout import *

class Test_equity_options_single_sided(TestLayouts):
    def test_equity_options_single_sided(self):
        for region in g_regions:
            for type in g_equityTypes:
                for docsSubType in g_docsSubTypes:
                    for strategyType in [None, 'Straddle']:

                        side = 'Originator'
                        tradeType = 'Single Sided'

                        for classCorporateActionEnabled in True, False:
                            self._test_equity_option(region, type, docsSubType, 'Bank', tradeType, side, strategyType, classCorporateActionEnabled=classCorporateActionEnabled)

if __name__ == "__main__":
    PyscalTestProgram()

