from pyrest.api import TestCase, released_trade_id,  released_biamended_deal, released_brokered_broker_id, composed_trade_id
from pyrest.tc_web_client.row import Row, PickedUp, New, Submitted, Allocated
from test_common import TestProgramEx, gen_curried_tests, regime_tag, product_tag, currency_tag,\
    interface_tag, user_type_tag, specid_tag
from pyrest.trade_data import AddressedTrade, AddressedBrokerTrade

class TestCollatrizedCash(TestCase):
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

    @regime_tag('MiFID')
    @user_type_tag('Dealer')
    @interface_tag('TC_Web')
    @currency_tag('AUD', 'USD', 'CAD')
    @specid_tag('RM-1760')
    @gen_curried_tests(case=[('test/trades/Swaption.txt', 'Amendment'),
                             ('test/trades/OIS.txt', 'Amendment'),
                             ('test/trades/CCIRS.txt', 'Amendment'),
                             ('test/trades/Swaption.txt', 'Exit'),
                             ('test/trades/CCIRS.txt', 'Exit'),
                             ('test/trades/OIS.txt', 'Exit'),
                             ('test/trades/OIS.txt', 'Partial Termination'),
                             ('test/trades/CCIRS.txt', 'Partial Termination'),
                             ('test/trades/Swaption.txt', 'Partial Termination')
                            ])
    def test_collatrized_cash_bilateral_amendment_workflow(self, case):
        '''MWDEV-56592 RM-1760| Bilateral Amendment for Collateralized Cash || Progression Testing'''

        trade, workflow = case
        trade = AddressedTrade(trade, self.sender.le.name, self.receiver.le.name)
        trade.append('LFDT', 'Break', 'Have Break', 'true')
        trade.append('LFDT', 'Break', 'Break 1st Date Tenor', '1d')
        trade.append('LFDT', 'Break(2)', 'Break Settlement', 'Collateralized Cash Price')

        if 'Cross Currency IRS' == trade.product():
            trade.append('LFDT', 'Break(2)', 'Break Source', 'Reference Banks')
            trade.update('LFDT', 'Main', 'Notional', '4000000.00')

        trade_id = released_trade_id('direct', self.sender, self.receiver, trade.json())
        values = ''

        if 'Exit' == workflow:
            values = [
                {'page': "Processing", 'field': "Exit Reason", 'value': "exit reason please"}
            ]
        else:
            values = [{'page': 'Main', 'field': "Notional", 'value': "2000000.00"}]

        released_biamended_deal(self.sender, self.receiver, trade_id, 1, workflow, values)

        results = self.sender.blotter_search('Trade ID|is|{t}'.format(t=trade_id))
        row = results.get_rows_by_trade_id(trade_id)
        sender_dvh = row.dvh
        self.sender.get_deal_details(sender_dvh, 'Blotter')

        if 'Exit' == workflow:
            self.assertEqual(row.values['Contract State'], 'Exit')
        else:
            self.assertEqual(row.values['Contract State'], 'Amended')
            self.assertEqual(self.sender.compose_window_control(sender_dvh, 'LFDT', 'Main', 'Notional').v, '2M')

        self.assertEqual(self.sender.deal_details_control(sender_dvh, 'LFDT', 'Break', 'Have Break').v, 'true')
        collaterized_cash = self.sender.deal_details_control(sender_dvh, 'LFDT', 'Break(2)', 'Break Settlement').v
        self.assertEqual(collaterized_cash , 'Collateralized Cash Price')

    @regime_tag('MiFID')
    @user_type_tag('Broker')
    @interface_tag('TC_Web')
    @specid_tag('RM-1760')
    @currency_tag('CAD')
    def test_broker_collaterized_cash_basic_workflow_deal_released_by_sides(self):
        """RM-1073 MWDEV-45194 MWDEV-53395 Broker Basic workflow to check brokered deal is released by sides"""

        trade = AddressedBrokerTrade('test/trades/Swaption_Broker.txt', self.sender.le.name,
                                     self.receiver.le.name)
        # Adding Collaterized Cash values
        trade.append('LFDT', 'Break', 'Have Break', 'true')
        trade.append('LFDT', 'Break', 'Break 1st Date Tenor', '1d')
        trade.append('LFDT', 'Break(2)', 'Break Settlement', 'Collateralized Cash Price')

        broker_id = trade.get_broker_internal_trade_id()

        released_brokered_broker_id('direct', self.broker, self.receiver, self.sender, trade, broker_id)

        results = self.sender.blotter_search('Broker Id|{t}'.format(t=broker_id))
        self.assertEqual(len(results.rows), 1)
        self.assertEqual(results.rows[0].values['Booking State'], 'Released')
        self.assertEqual(results.rows[0].values['Contract State'], 'New')
        sender_dvh = results.rows[0].dvh
        self.sender.get_deal_details(sender_dvh, 'Blotter')
        collaterized_cash = self.sender.deal_details_control(sender_dvh, 'LFDT', 'Break(2)', 'Break Settlement').v
        self.assertEqual(collaterized_cash, 'Collateralized Cash Price')
        self.assertEqual(self.sender.deal_details_control(sender_dvh, 'LFDT', 'Break', 'Have Break').v, 'true')

        results = self.receiver.blotter_search('Broker Id|{t}'.format(t=broker_id))
        self.assertEqual(len(results.rows), 1)
        self.assertEqual(results.rows[0].values['Booking State'], 'Released')
        self.assertEqual(results.rows[0].values['Contract State'], 'New')
        receiver_dvh = results.rows[0].dvh
        self.receiver.get_deal_details(receiver_dvh, 'Blotter')
        self.assertEqual(self.receiver.deal_details_control(receiver_dvh, 'LFDT', 'Break', 'Have Break').v, 'true')
        collaterized_cash = self.receiver.deal_details_control(receiver_dvh, 'LFDT', 'Break(2)', 'Break Settlement').v
        self.assertEqual(collaterized_cash, 'Collateralized Cash Price')

    @regime_tag('MiFID')
    @user_type_tag('Dealer')
    @interface_tag('TC_Web')
    @specid_tag('RM-1760')
    @currency_tag('AUD', 'USD', 'CAD')
    @gen_curried_tests(trade=['test/trades/Swaption.txt',
                            'test/trades/OIS.txt',
                            'test/trades/IRS.txt',
                             'test/trades/CCIRS.txt'
                             ])
    def test_collaterized_cash_values_are_carried_forward_to_child_allocations(self, trade):
        '''MWDEV-56598 RM-1760| Allocations Workflow for Collateralized Cash || Progression Testing'''

        trade = AddressedTrade(trade, self.sender.le.name, self.receiver.le.name)

        # Adding Collaterized Cash values
        trade.update('Template Selection', 'Main', 'Tenor', '10y')
        trade.append('LFDT', 'Break', 'Have Break', 'true')
        trade.append('LFDT', 'Break', 'Break 1st Date Tenor', '1d')
        trade.append('LFDT', 'Break(2)', 'Break Settlement', 'Collateralized Cash Price')
        
        if 'Cross Currency IRS' == trade.product():
            trade.append('LFDT', 'Break(2)', 'Break Source', 'Reference Banks')

        trade_id = composed_trade_id('direct', self.sender, self.receiver, trade.json())

        self.sender.wait_for_row('Active Deals', Submitted(trade_id))
        self.receiver.wait_for_row('Direct Deals', New(trade_id))

        self.receiver.pickup_new_trade_id(trade_id)
        row = self.receiver.wait_for_row("Active Deals", PickedUp(trade_id))


        self.receiver.allocation_allocated_true(row.dvh)
        self.receiver.allocation_add_row(row.dvh)
        self.receiver.allocation_set_value(row.dvh, 'B', 1, "Not'l %", 40)

        self.receiver._post_actions_affirm_dvh(row.dvh)
        row = self.receiver.wait_for_row('Active Deals', Row(dvh=row.dvh))
        trade_id = row.trade_id()
        row = self.sender.wait_for_row('Active Deals', PickedUp(trade_id))

        self.sender._post_actions_affirm_dvh(row.dvh)

        self.sender.release_new_trade_id(trade_id)
        self.receiver.release_new_trade_id(trade_id)

        search = 'Trade ID|is in the list|{t}~Contract State|Allocated~Booking State|is|Released'.format(t=trade_id)
        results = self.sender.wait_for_blotter_search(search, Allocated(trade_id))

        sender_dvh = results.rows[0].dvh
        self.sender.get_deal_details(sender_dvh, 'Blotter')
        collaterized_cash = self.sender.deal_details_control(sender_dvh, 'LFDT', 'Break(2)', 'Break Settlement').v
        self.assertEqual(self.sender.deal_details_control(sender_dvh, 'LFDT', 'Break', 'Have Break').v, 'true')
        self.assertEqual(collaterized_cash, 'Collateralized Cash Price')

        results = self.receiver.wait_for_blotter_search(search, Allocated(trade_id))
        receiver_dvh = results.rows[0].dvh
        self.receiver.get_deal_details(receiver_dvh, 'Blotter')
        self.assertEqual(self.receiver.deal_details_control(receiver_dvh, 'LFDT', 'Break', 'Have Break').v, 'true')
        collaterized_cash = self.receiver.deal_details_control(receiver_dvh, 'LFDT', 'Break(2)', 'Break Settlement').v
        self.assertEqual(collaterized_cash, 'Collateralized Cash Price')

        receiver_allocation_ids = self.receiver.get_released_allocation_ids(trade_id, 2)
        result = self.receiver.blotter_search('Trade ID|is|{t}'.format(t=receiver_allocation_ids[0]))
        child_1_dvh = result.rows[0].dvh
        result = self.receiver.blotter_search('Trade ID|is|{t}'.format(t=receiver_allocation_ids[1]))
        child_2_dvh = result.rows[0].dvh

        self.receiver.get_deal_details(child_1_dvh, 'Blotter')
        collaterized_cash = self.receiver.deal_details_control(child_1_dvh, 'LFDT', 'Break(2)', 'Break Settlement').v
        self.assertEqual(self.receiver.deal_details_control(child_1_dvh, 'LFDT', 'Break', 'Have Break').v, 'true')
        self.assertEqual(collaterized_cash, 'Collateralized Cash Price')

        self.receiver.get_deal_details(child_2_dvh, 'Blotter')
        collaterized_cash = self.receiver.deal_details_control(child_2_dvh, 'LFDT', 'Break(2)', 'Break Settlement').v
        self.assertEqual(self.receiver.deal_details_control(child_2_dvh, 'LFDT', 'Break', 'Have Break').v, 'true')
        self.assertEqual(collaterized_cash, 'Collateralized Cash Price')


if __name__ == '__main__':
    TestProgramEx()
