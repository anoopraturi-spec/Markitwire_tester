from layout import *

class Test_test_equity_options_pb(TestLayouts):
    def test_equity_options_pb(self):
        for region in g_regions:
            for type in g_equityTypes:
                for docsSubType in g_docsSubTypes:
                    for strategyType in [None, 'Straddle']:
                        for side in ['Recipient', 'Originator', 'Prime Broker']:

                            if side == 'Prime Broker':
                                groupSubType = 'Prime Broker'
                            else:
                                groupSubType = 'Bank'

                            #for classCorporateActionEnabled in True, False:
                            for classCorporateActionEnabled in [False, ]:
                                self._test_equity_option(region, type, docsSubType, groupSubType, 'Prime Brokered', side, strategyType, classCorporateActionEnabled=classCorporateActionEnabled)

if __name__ == "__main__":
    PyscalTestProgram()

