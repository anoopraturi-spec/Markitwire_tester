from layout import *

class Test_equity_options_brokered(TestLayouts):
    def test_equity_options_brokered(self):
        for region in g_regions:
            for type in g_equityTypes:
                for docsSubType in g_docsSubTypes:
                    for strategyType in [None, 'Straddle']:
                        for side in ['Recipient', 'Originator', 'Broker']:

                            if side == 'Broker':
                                groupSubType = 'Broker'
                            else:
                                groupSubType = 'Bank'

                            for classCorporateActionEnabled in True, False:
                                self._test_equity_option(region, type, docsSubType, groupSubType, 'Brokered', side, strategyType, classCorporateActionEnabled=classCorporateActionEnabled)

if __name__ == "__main__":
    PyscalTestProgram()
