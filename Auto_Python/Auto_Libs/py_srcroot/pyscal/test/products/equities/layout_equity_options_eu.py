from layout import *

class Test_test_equity_options_eu(TestLayouts):
    def test_equity_options_eu(self):
        for region in g_regions:
            for type in g_equityTypes:
                for docsSubType in g_docsSubTypes:
                    for strategyType in [None, 'Straddle']:
                        for side in ['Recipient', 'Originator']:

                            if side == 'Recipient':
                                groupSubType = 'End User'
                            else:
                                groupSubType = 'Bank'

                            for classCorporateActionEnabled in True, False:
                                self._test_equity_option(region, type, docsSubType, groupSubType, 'Direct', side, strategyType, classCorporateActionEnabled=classCorporateActionEnabled)

if __name__ == "__main__":
    PyscalTestProgram()

