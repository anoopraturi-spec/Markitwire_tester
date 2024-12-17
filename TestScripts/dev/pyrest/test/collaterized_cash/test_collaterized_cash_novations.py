from test_common import gen_curried_tests
from pyrest.trade_data import AddressedTrade, AddressedBrokerTrade, AddressedPrimeBrokerTrade
from pyrest.api import TestCase, released_trade_id, composed_trade_id
from test_common import TestProgramEx, user_type_tag, product_tag, interface_tag, regime_tag, workflow_tag, specid_tag, \
    keyword_tag, currency_tag
from pyrest.tc_web_client.row import Row,Novated, NewNovated


class TestBuyerSellerDirections(TestCase):
    community_id = 915

    users = {
        'sender'  : 'bankAdapi1',
        'receiver': 'bankBdapi1',
        'incoming': 'bankCdapi1',
        'broker'  : 'brokerAbr1'
    }

    users_config = {'mcas': ['All'],
                    'permissions': ['BreakOverride.Enter', 'NonDeliverable', 'Trade.AffirmAllocations',
                                    'Trade.ZeroCouponIRS', 'Publish', 'SingleSidedDeal.Trade',
                                    'Trade.OutsideNovate', 'Trade.PartialNovate', 'Trade.AffirmNovations'],
                    'attributes': {'IndependentAmount': 'T', 'PreserveBreaks': 'T'},
                    'bics': ['_CRES', '_EQES', '_ESRS'], #for ESMA reeporting across rates credits and equities
                    'participant_attributes': {'Trade.Strategy': 'T', 'Receive.Strategy': 'T'},
                    'users_permissions': {'sender': ['ViewReportMessageContents'],
                                          'receiver': ['ViewReportMessageContents'],}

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

    @regime_tag('MiFID')
    @user_type_tag('Dealer')
    @interface_tag('TC_Web')
    @currency_tag('AUD', 'USD', 'CAD')
    @gen_curried_tests(trade=['test/trades/OIS.txt',
                             'test/trades/IRS.txt',
                             'test/trades/Swaption.txt'
                             ])
    def test_novations_collaterized_cash_value_workflow(self, trade):
        # trade = 'test/trades/OIS.txt'
        trade = AddressedTrade(trade, self.sender.le.name, self.receiver.le.name)

        # Adding Collaterized Cash values
        trade.append('LFDT', 'Break', 'Have Break', 'true')
        trade.append('LFDT', 'Break', 'Break 1st Date Tenor', '1d')
        trade.append('LFDT', 'Break(2)', 'Break Settlement', 'Collateralized Cash Price')

        trade_id = released_trade_id('direct', self.sender, self.receiver, trade.json())

        values = [
            {'page': 'Novation Confirmation', 'field': 'Preserve Breaks', 'value': 'true'}
        ]
        nov_deal_id = self.sender.novate_outgoing_deal_id(trade_id,
                                                          1,
                                                          'Full',
                                                          self.incoming.participant.name,
                                                          self.incoming.user.long_name,
                                                          self.incoming.le.name,
                                                          self.receiver.participant.name,
                                                          self.receiver.user.long_name,
                                                          values)

        row = self.sender.wait_for_row('Novations', Novated(trade_id))
        new_novation_deal_id = self.incoming.get_new_novated_deal_id(nov_deal_id)

        self.incoming.wait_for_row("Novations", NewNovated(new_novation_deal_id))
        self.receiver.wait_for_row("Novations", NewNovated(new_novation_deal_id))

        self.receiver.pickup_new_novated_trade_id(new_novation_deal_id)
        self.incoming.pickup_new_novated_trade_id(new_novation_deal_id)

        self.receiver.affirm_picked_up_new_novated_trade_id(new_novation_deal_id)
        self.incoming.affirm_picked_up_new_novated_trade_id(new_novation_deal_id)
        self.incoming.release_affirmed_new_novated_trade_id(new_novation_deal_id)
        self.receiver.release_affirmed_new_novated_trade_id(new_novation_deal_id)

        self.sender.release_affirmed_novated_trade_id(trade_id)

        results = self.sender.wait_for_blotter_search('Trade ID|is|{t}'.format(t=trade_id),
                                                      Row(values={'Version': '2'}))

        self.assertEqual(len(results.rows), 2)
        self.assertEqual(results.rows[0].values['Version'], '2')
        self.assertEqual(results.rows[0].values['Booking State'], 'Released')
        self.assertEqual(results.rows[0].values['Contract State'], 'Novated')
        self.assertEqual(results.rows[1].values['Version'], '1')
        self.assertEqual(results.rows[1].values['Booking State'], 'Released')
        self.assertEqual(results.rows[1].values['Contract State'], 'New')

        results = self.receiver.wait_for_blotter_search('Trade ID|is|{t}'.format(t=trade_id),
                                                        Row(values={'Version': '2'}))

        self.assertEqual(len(results.rows), 2)
        self.assertEqual(results.rows[0].values['Version'], '2')
        self.assertEqual(results.rows[0].values['Booking State'], 'Released')
        self.assertEqual(results.rows[0].values['Contract State'], 'Novated')
        self.assertEqual(results.rows[1].values['Version'], '1')
        self.assertEqual(results.rows[1].values['Booking State'], 'Released')
        self.assertEqual(results.rows[1].values['Contract State'], 'New')

        result = self.incoming.blotter_search('Trade ID|is|{t}'.format(t=new_novation_deal_id))
        incoming_dvh = result.rows[0].dvh

        self.incoming.get_deal_details(incoming_dvh, 'Blotter')
        self.assertEqual(self.incoming.deal_details_control(incoming_dvh, 'LFDT', 'New Break', 'Have Break').v, 'true')
        collaterized_cash = self.incoming.deal_details_control(incoming_dvh, 'LFDT', 'New Break(2)', 'Break Settlement').v
        self.assertEqual(collaterized_cash, 'Collateralized Cash Price')

        result = self.receiver.blotter_search('Trade ID|is|{t}'.format(t=new_novation_deal_id))
        receiver_dvh = result.rows[0].dvh

        self.receiver.get_deal_details(receiver_dvh, 'Blotter')
        self.assertEqual(self.receiver.deal_details_control(receiver_dvh, 'LFDT', 'New Break', 'Have Break').v, 'true')
        collaterized_cash = self.receiver.deal_details_control(receiver_dvh, 'LFDT', 'New Break(2)', 'Break Settlement').v
        self.assertEqual(collaterized_cash, 'Collateralized Cash Price')


if __name__ == '__main__':
    TestProgramEx()




