from layout import *

class Test_1(TestLayouts):
    def test_1(self):

        self._test_equity_option('americas', 'index', '2007 ISDA', 'Broker', 'Direct', 'Broker')
        self._test_equity_option('americas', 'index', '2007 ISDA', 'Bank', 'Prime Brokered')
        self._test_equity_option('americas', 'index', '2007 ISDA', 'Bank', 'Prime Brokered', 'Prime Broker')
        self._test_equity_option('americas', 'index', '2007 ISDA', 'Broker', 'Direct', 'Broker', classCorporateActionEnabled=True)

if __name__ == "__main__":
    PyscalTestProgram()

