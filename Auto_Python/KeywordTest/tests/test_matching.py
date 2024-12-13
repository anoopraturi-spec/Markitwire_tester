__author__ = 'vaibhav.sagar'

import unittest
from platform_unification.matching import MatchingData


class MatchingTest(unittest.TestCase):
    """
    """
    def setUp(self):
        """
        Initialisation
        """
        self.matching_data = MatchingData()

    def test_matchid(self):
        """
        """
        match_id = self.matching_data.generate_match_id()
        print 'Generating a MatchID = ' + match_id

    def test_trade_date(self):
        """
        """
        trade_date = self.matching_data.generate_trade_date()
        print 'Generating TradeDate = ' + trade_date

    def test_deal_rate(self):
        """
        """
        deal_rate = self.matching_data.generate_deal_rate()
        print 'Generating DealRate : Positive number: 8 whole numbers and 8 decimals = ' + str(deal_rate)

    def test_currency_amount(self):
        """
        """
        currency_amount = self.matching_data.generate_currency_amount()
        print 'Generating Currency Amount: Positive number: 15 whole numbers and 2 decimals = ' + str(currency_amount)

    def test_reverse_role(self):
        """
        """
        cpty_role, cpty_action = self.matching_data.reverse_role(role='Buyer', action='Pay')
        print 'If Party_Role = Buyer and Party_Action = Pay then Counterparty_Role = {cr}' \
              ' and Counterparty_Action = {ca}'.format(cr=cpty_role, ca=cpty_action)


if __name__ == '__main__':
    unittest.main()

