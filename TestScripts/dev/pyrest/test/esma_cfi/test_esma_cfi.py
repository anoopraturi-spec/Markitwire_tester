from pyrest.api import TestCase, released_trade_id, released_biamended_deal

from test_common import TestProgramEx, user_type_tag, product_tag, interface_tag, regime_tag, workflow_tag, specid_tag, \
    keyword_tag
from test_common import disabled
from pyrest.trade_data import AddressedTrade
from test_common import gen_curried_tests
from pyapi.swxml import GetAttribute, GetValue, GetNode


class TestCFIworkflows(TestCase):
    community_id = 912

    users = {
        'sender': 'bankAdapi1',
        'receiver': 'bankBdapi1',
        'incoming': 'bankCdapi1',
        'broker': 'brokerAbr1'
    }

    users_config = {'mcas': ['All'],
                    'permissions': ['BreakOverride.Enter', 'NonDeliverable', 'Trade.AffirmAllocations',
                                    'Trade.ZeroCouponIRS', 'Publish', 'SingleSidedDeal.Trade',
                                    'Trade.OutsideNovate', 'Trade.PartialNovate', 'Trade.AffirmNovations'],
                    'attributes': {'IndependentAmount': 'T'},
                    'bics': ['_CRES', '_EQES', '_ESRS'],  # for ESMA reeporting across rates credits and equities
                    'participant_attributes': {'Trade.Strategy': 'T', 'Receive.Strategy': 'T', 'Amortising':'T'},
                    'users_permissions': {'sender': ['ViewReportMessageContents'],
                                          'receiver': ['ViewReportMessageContents'], }

                    }

    def setUp(self):
        self.sender = self.tc_web_logged_on(self.users['sender'])
        self.sender.add_columns_to_folder('Brokered Deals', 'Broker ID')
        self.sender.add_columns_to_folder('Active Deals', 'Contract State', 'Message', 'Broker ID')
        self.sender.add_columns_to_folder('Blotter', 'Trade ID', 'Booking State', 'Contract State',
                                          'Version', 'Notional')
        self.sender.add_columns_to_folder('Intermediated Deals', 'Description', 'Message', 'Contract State')

        self.receiver = self.tc_web_logged_on(self.users['receiver'])
        self.receiver.add_columns_to_folder('Brokered Deals', 'Broker ID')
        self.receiver.add_columns_to_folder('Direct Deals', 'Contract State')
        self.receiver.add_columns_to_folder('Active Deals', 'Contract State', 'Message', 'Broker ID')
        self.receiver.add_columns_to_folder('Blotter', 'Trade ID', 'Booking State', 'Contract State',
                                            'Version', 'Notional')
        self.receiver.add_columns_to_folder('Intermediated Deals', 'Description', 'Message', 'Contract State')

        self.incoming = self.tc_web_logged_on(self.users['incoming'])
        self.incoming.add_columns_to_folder('Direct Deals', 'Contract State')
        self.incoming.add_columns_to_folder('Active Deals', 'Contract State', 'Message')
        self.incoming.add_columns_to_folder('Blotter', 'Trade ID', 'Booking State', 'Contract State',
                                            'Version', 'Notional')
        self.incoming.add_columns_to_folder('Intermediated Deals', 'Description', 'Message', 'Contract State')

        self.broker = self.broker_user_logged_on(self.users['broker'])
        self.broker.add_columns_to_folder('Active Deals', 'Broker ID')
        self.broker.add_columns_to_folder('Results', 'Trade ID', 'Contract State', 'Deal Date', 'Deal Status')

    def get_les_for_asset_class(self, asset_class):
        if asset_class == 'rates':
            sender_le = '0912BKA_ESRS'
            receiver_le = '0912BKB_ESRS'
        elif asset_class == 'equities':
            sender_le = '0912BKA_EQES'
            receiver_le = '0912BKB_EQES'
        elif asset_class == 'credits':
            sender_le = '0912BKA_CRES'
            receiver_le = '0912BKB_CRES'
        else:
            raise Exception('Invalid asset class passed should be: rates/equities/credits')

        return sender_le, receiver_le

    def GetAttribute(xml, xpath_or_node_name, attr):
        xml = GetAttribute.Parse(xml)
        node = GetNode(xml, xpath_or_node_name)
        return node.get(attr)

    @regime_tag('ESMA')
    @user_type_tag('Dealer')
    @interface_tag('TC_Web')
    @keyword_tag('CFI Defaulting')
    @specid_tag('RM-1687')
    @gen_curried_tests(case=[('test/trades/IRS.txt', 'rates', 'true','decrease', 'false','false', '9000000', 'SRCDSC'),
                             ('test/trades/IRS.txt', 'rates', 'true','increase', 'false','false', '11000000', 'SRCISC'),
                             ('test/trades/IRS.txt', 'rates', 'true','random', 'false','false', '11000000', 'SRCYSC'),
                             ('test/trades/IRS_ZC_Float.txt', 'rates', 'true','increase', 'false','false', '11000000', 'SRZISC'),
                             ('test/trades/IRS_ZC_Float.txt', 'rates', 'true','decrease', 'false','false', '9000000', 'SRZDSC'),
                             ('test/trades/IRS_ZC_Float.txt', 'rates', 'true','random', 'false','false', '9000000', 'SRZYSC'),
                             ('test/trades/FFS.txt', 'rates', 'true','decrease','false','false', '9000000', 'SRDDSC'),
                             ('test/trades/FFS.txt', 'rates', 'true','increase','false', 'false', '11000000', 'SRDISC'),
                             ('test/trades/FFS.txt', 'rates', 'true','random','false', 'false', '11000000', 'SRDYSC'),
                             ('test/trades/FFS.txt', 'rates', 'true','same','false', 'false', '10000000', 'SRDCSC'),
                             # ('test/trades/FFS.txt', 'rates', 'true','increase','true', 'false', '11000000', 'SRDISC'), # Getting issues, Need more understanding on maual workflow
                             ('test/trades/FFS.txt', 'rates', 'true','same','false', 'true', '10000000', 'SRZCSC'),
                             ('test/trades/FFS.txt', 'rates', 'true','increase','false', 'true', '11000000', 'SRZYSC'),
                             ('test/trades/BasisSwap.txt', 'rates','true','decrease','false', 'false', '11000000', 'SRAISC'),
                             ('test/trades/BasisSwap.txt', 'rates','true', 'random','false', 'false', '5000000', 'SRAYSC'),
                             ('test/trades/BasisSwap.txt', 'rates','true', 'same','false', 'false', '10000000', 'SRACSC'),
                             ('test/trades/BasisSwap.txt', 'rates', 'true','decrease','false', 'false', '9000000', 'user_defined')
                             ])
    def test_cfi_values_amortising_true_increase_decrease_workflow(self, case):
        """MWDEV-56098 Creation of New Tests for CFI - Amortizing trends with one test per asset class(Increase/Decrease)"""

        trade, asset_class, amortising, workflow, zero_coupon_fixed1, zero_coupon_fixed2, accreting_notional, cfi_value_expected = case
        # Creating a new released trade
        sender_le, receiver_le = self.get_les_for_asset_class(asset_class)

        trade = AddressedTrade(trade, sender_le, receiver_le)

        # Updating the trade Tenor
        trade.update('Template Selection','Main','Tenor', '1y')
        trade.update('LFDT','Main','Notional', '10M')

        # There is difference for FFS
        if 'Fixed Fixed Swap'==trade.product():
            trade.update('Template Selection', 'Main', 'Tenor', '2y')

        if 'random' == workflow:
            accreting_notional = "1:2:" + accreting_notional
        elif 'same' == workflow:
            pass
        else:
            accreting_notional = "1:3:" + accreting_notional

        trade.append('LFDT', 'Amortising/Accreting', 'Amortising', amortising)

        # Providing amortising notional values for Basis Swap
        if 'Basis Swap' == trade.product():
            trade.append('LFDT', 'Amortising/Accreting', 'Float Grid', accreting_notional)
            trade.append('LFDT', 'Amortising/Accreting', 'Copy Float1 to Float2', 'true')
        else:
            trade.append('LFDT', 'Amortising/Accreting', 'Fixed Grid', accreting_notional)

        # Values need to be copied from fixed to floating
        if 'IRS' == trade.product():
            trade.append('LFDT', 'Amortising/Accreting', 'Copy Fixed to Floating', 'true')
        elif 'Fixed Fixed Swap' == trade.product():
            # Providing the values for Zero Coupon
            if 'true' == zero_coupon_fixed1:
                trade.append('Template Selection', 'Main', 'Zero Coupon Fixed', zero_coupon_fixed1)
            if 'true' == zero_coupon_fixed2:
                trade.append('Template Selection', 'Main', 'Zero Coupon Fixed 2', zero_coupon_fixed2)

            # should be done to Fixed 2 as done for IRS
            trade.append('LFDT', 'Amortising/Accreting', 'Copy Fixed 1 to Fixed 2', 'true')


        # Providing USER DEFINED CFI values
        if 'user_defined' == cfi_value_expected:
            cfi_value_expected = 'USERAB'
            trade.append('LFDT', 'DF Reporting', 'CFI', cfi_value_expected)

        trade_id = released_trade_id('direct', self.sender, self.receiver, trade.json())

        result = self.sender.blotter_search('Trade ID|is|{t}'.format(t=trade_id))
        sender_dvh = result.rows[0].dvh
        self.sender.get_deal_details(sender_dvh, 'Blotter')

        # Getting Sender side values
        sender_side_cfi = self.sender.deal_details_control(sender_dvh, 'LFDT', 'DF Reporting', 'CFI').v
        self.assertEqual(cfi_value_expected, sender_side_cfi)

        result = self.receiver.blotter_search('Trade ID|is|{t}'.format(t=trade_id))
        receiver_dvh = result.rows[0].dvh

        self.receiver.get_deal_details(receiver_dvh, 'Blotter')

        receiver_side = self.receiver.deal_details_control(receiver_dvh, 'LFDT', 'DF Reporting', 'CFI').v
        self.assertEqual(cfi_value_expected, receiver_side)

        # check the swml values for both the sides
        sender_swml = str(self.sender._get_trade_dvh_swml(sender_dvh, params={'download': 'false'}).text)

        receiver_swml = str(self.receiver._get_trade_dvh_swml(receiver_dvh, params={'download': 'false'}).text)


        self.assertEqual(GetValue(sender_swml,'//swml:swTradeEventReportingDetails/swml:swReportableProduct/swml:swProductId[2]'), cfi_value_expected)
        self.assertEqual(GetValue(receiver_swml,'//swml:swTradeEventReportingDetails/swml:swReportableProduct/swml:swProductId[2]'), cfi_value_expected)

    @regime_tag('ESMA')
    @user_type_tag('Dealer')
    @interface_tag('TC_Web')
    @keyword_tag('CFI Defaulting')
    @specid_tag('RM-1687')
    @gen_curried_tests(case=[('test/trades/FFS.txt', 'rates', 'true', 'decrease', 'Amendment', '8M', 'SRDDSC'),
                            ('test/trades/IRS_ZC_Fixed.txt', 'rates', 'true', 'same', 'Error Correction', '6M', 'SRZCSC'),
                            ('test/trades/FFS.txt', 'rates', 'true', 'same', 'Error Correction', '9M', 'SRDCSC')
                            ])
    def test_d2d_cfi_released_tradeamortising_true_decrease_biamend_workflow(self, case):
        '''MWDEV-56202 CFI - Amortising TRUE for Post trade events'''

        trade, asset_class, amortising, workflow, amendment_type, accreting_notional, expected_cfi_value = case
        sender_le, receiver_le = self.get_les_for_asset_class(asset_class)

        accreting_notional = "1:3:" + accreting_notional

        trade = AddressedTrade(trade, sender_le, receiver_le)

        # Updating tenor as 2 yrs
        trade.update('Template Selection', 'Main', 'Tenor', '2y')

        trade_id = released_trade_id('direct', self.sender, self.receiver, trade.json())

        # Required Changes For Mortising Biamend
        if "Fixed Fixed Swap" == trade.product():
            values = [{'page': 'Amortising/Accreting', 'field': 'Amortising', 'value': amortising},
                     {'page': 'Amortising/Accreting', 'field': 'Fixed Grid', 'value': accreting_notional},
                     {'page': 'Amortising/Accreting', 'field': 'Copy Fixed 1 to Fixed 2', 'value':'true'}
                  ]
        else:
            values = [{'page': 'Amortising/Accreting', 'field': 'Amortising', 'value': amortising}
                      ]

        released_biamended_deal(self.sender, self.receiver, trade_id, 1, amendment_type, values)
        results = self.sender.blotter_search('Trade ID|is|{t}'.format(t=trade_id))
        row = results.get_rows_by_trade_id(trade_id)
        self.assertEqual(row.values['Contract State'], 'Amended')
        self.assertEqual(row.values['Booking State'], 'Released')

        # Asserting carried forward CFI value after performing Amortising as Biamend
        self.assertEqual(self.sender.compose_window_control(row.dvh, 'LFDT', 'DF Reporting', 'CFI').v, expected_cfi_value)
        self.assertEqual(self.sender.compose_window_control(row.dvh, 'LFDT', 'DF Reporting', 'CFI').e,False)


if __name__ == '__main__':
    TestProgramEx()
