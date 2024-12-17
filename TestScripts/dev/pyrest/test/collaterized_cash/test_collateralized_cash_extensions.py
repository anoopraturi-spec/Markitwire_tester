from test_common import gen_curried_tests
from pyrest.trade_data import AddressedTrade, AddressedBrokerTrade
from pyrest.api import TestCase, released_trade_id, composed_trade_id, released_biamended_deal
from test_common import TestProgramEx, user_type_tag, product_tag, interface_tag, regime_tag, workflow_tag, specid_tag
from pyrest.tc_web_client.row import Row, New, Allocated, SubmittedBroker, PickedUp, Submitted, NewBroker, \
     AcceptAffirmed, CounterpartiesAccepted


class TestCollaterizedCash(TestCase):
    community_id = 910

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
                    'participant_attributes': {'Trade.Strategy': 'T', 'Receive.Strategy': 'T'},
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

    @regime_tag('ESMA')
    @user_type_tag('Dealer')
    @interface_tag('TC_Web')
    @workflow_tag('Affirmation')
    @specid_tag('RM-1760')
    @gen_curried_tests(case=[('test/trades/IRS.txt'),
                             ('test/trades/OIS.txt'),
                             ('test/trades/CCIRS_FRI.txt'),
                             ('test/trades/Swaption.txt')
                             ])
    def test_the_break_settlement_field_correctly_populates_in_ui_when_trade_is_released_by_both_sides(
            self, case):

        trade = case
        # After pickup by receiver, direction should be changed by receiver, so buyer seller values will be changed

        trade = AddressedTrade(trade, self.sender.le.name, self.receiver.le.name)
        trade.update('Template Selection', 'Main', 'Currency', 'USD')
        trade.append('LFDT', 'Break', 'Have Break', 'true')
        trade.append('LFDT', 'Break', 'Break 1st Date Tenor', '1d')
        trade.append('LFDT', 'Break(2)', 'Break Settlement', 'Collateralized Cash Price')

        if trade.product() == 'Cross Currency IRS':
            trade.append("LFDT", "Main", "Initial Notional 2", "8M")
            trade.append('LFDT', 'Break(2)', 'Break Source', 'Reference Banks')

        trade_id = released_trade_id('direct', self.sender, self.receiver, trade.json())
        result = self.sender.blotter_search('Trade ID|is|{t}'.format(t=trade_id))
        sender_dvh = result.rows[0].dvh

        self.sender.get_deal_details(sender_dvh, 'Blotter')

        self.assertEqual(self.sender.deal_details_control(sender_dvh, 'LFDT', 'Break', 'Have Break').v, 'true')
        sender_side = self.sender.deal_details_control(sender_dvh, 'LFDT', 'Break(2)', 'Break Settlement').v
        self.assertEqual(sender_side, 'Collateralized Cash Price')

    @regime_tag('MiFID')
    @user_type_tag('Broker')
    @interface_tag('TC_Web')
    @workflow_tag('Broker')
    @specid_tag('RM-1760')
    @gen_curried_tests(case=[('test/trades/IRS_Broker.txt'),
                             ('test/trades/OIS_Broker.txt'),
                             ('test/trades/CCIRS_Broker_AUD.txt')
                             ])
    def test_the_break_settlement_field_correctly_populates_for_broker_initiated_trade(self, case):
        trade = case

        trade = AddressedBrokerTrade(trade, self.receiver.le.name, self.sender.le.name)
        broker_id = trade.get_broker_internal_trade_id()

        trade.update('Template Selection', 'Main', 'Currency', 'USD')
        trade.append('LFDT', 'Break', 'Have Break', 'true')
        trade.append('LFDT', 'Break', 'Break 1st Date Tenor', '1d')
        trade.append('LFDT', 'Break(2)', 'Break Settlement', 'Collateralized Cash Price')

        if trade.product() == 'Cross Currency IRS':
            trade.append("LFDT", "Main", "Initial Notional 2", "8M")
            trade.append('LFDT', 'Break(2)', 'Break Source', 'Reference Banks')

        self.broker.composed_brokered_trade_dvh('direct',
                                                self.sender.participant.name,
                                                self.sender.user.long_name,
                                                self.receiver.participant.name,
                                                self.receiver.user.long_name,
                                                trade.json())

        broker_row = self.broker.wait_for_row('Active Deals', SubmittedBroker(broker_id))
        broker_trade_id = broker_row.trade_id()
        broker_dvh = broker_row.dvh

        self.broker.get_deal_details(broker_dvh, 'Active Deals')

        sender_row = self.sender.wait_for_row('Brokered Deals', NewBroker(broker_id))
        receiver_row = self.receiver.wait_for_row('Brokered Deals', NewBroker(broker_id))

        self.sender.get_deal_details(sender_row.dvh, 'Brokered Deals')

        sender_side = self.sender.deal_details_control(sender_row.dvh, 'LFDT', 'Break(2)', 'Break Settlement').v
        self.assertEqual(sender_side, 'Collateralized Cash Price')

        self.receiver.get_deal_details(receiver_row.dvh, 'Brokered Deals')

        receiver_side = self.receiver.deal_details_control(receiver_row.dvh, 'LFDT', 'Break(2)',
                                                           'Break Settlement').v
        self.assertEqual(receiver_side, 'Collateralized Cash Price')

        self.receiver._post_actions_acceptaffirm_dvh(receiver_row.dvh)
        self.receiver.wait_for_row('Active Deals', AcceptAffirmed(broker_id))

        self.sender._post_actions_acceptaffirm_dvh(sender_row.dvh)

        self.broker.wait_for_row('Active Deals', CounterpartiesAccepted(broker_id))

        self.receiver.release_broker_id(broker_id)
        self.sender.release_broker_id(broker_id)

        # Verify the fields after Deal is Released
        broker_results = self.broker.blotter_search('Deal ID|MarkitWire ID|{t}'.format(t=broker_trade_id))
        broker_released_dvh = broker_results.rows[0].dvh

        self.broker.get_deal_details(broker_released_dvh, 'Results')

        results1 = self.sender.blotter_search('Broker Id|{t}'.format(t=broker_id))

        self.assertEqual(len(results1.rows), 1)
        self.assertEqual(results1.rows[0].values['Booking State'], 'Released')
        self.assertEqual(results1.rows[0].values['Contract State'], 'New')

        sender_dvh = results1.rows[0].dvh
        self.sender.get_deal_details(sender_dvh, 'Blotter')
        self.assertEqual(self.sender.deal_details_control(sender_dvh, 'LFDT', 'Break', 'Have Break').v, 'true')
        sender_side_released = self.sender.deal_details_control(sender_dvh, 'LFDT', 'Break(2)', 'Break Settlement').v
        self.assertEqual(sender_side_released, 'Collateralized Cash Price')

        results2 = self.receiver.blotter_search('Broker Id|{t}'.format(t=broker_id))
        self.assertEqual(len(results2.rows), 1)
        self.assertEqual(results2.rows[0].values['Booking State'], 'Released')
        self.assertEqual(results2.rows[0].values['Contract State'], 'New')

        receiver_dvh = results2.rows[0].dvh
        self.receiver.get_deal_details(receiver_dvh, 'Blotter')

        receiver_side_released = self.receiver.deal_details_control(receiver_dvh, 'LFDT', 'Break(2)',
                                                                    'Break Settlement').v
        self.assertEqual(receiver_side_released, 'Collateralized Cash Price')


    @regime_tag('MiFID')
    @user_type_tag('Dealer')
    @interface_tag('TC_Web')
    @workflow_tag('Allocation')
    @specid_tag('RM-1760')
    def test_the_break_settlement_field_correctly_carried_forward_to_child_allocations_ui(self):

        trade = AddressedTrade('test/trades/IRS.txt', self.sender.le.name, self.receiver.le.name)

        trade.update('Template Selection', 'Main', 'Currency', 'USD')
        trade.update('Template Selection', 'Main', 'Tenor', '10y')
        trade.append('LFDT', 'Break', 'Have Break', 'true')
        trade.append('LFDT', 'Break', 'Break 1st Date Tenor', '1d')
        trade.append('LFDT', 'Break(2)', 'Break Settlement', 'Collateralized Cash Price')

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

        sender_side = self.sender.deal_details_control(sender_dvh, 'LFDT', 'Break(2)', 'Break Settlement').v

        self.assertEqual(sender_side, 'Collateralized Cash Price')

        results = self.receiver.wait_for_blotter_search(search, Allocated(trade_id))

        receiver_dvh = results.rows[0].dvh
        self.receiver.get_deal_details(receiver_dvh, 'Blotter')

        receiver_side = self.receiver.deal_details_control(receiver_dvh, 'LFDT', 'Break(2)', 'Break Settlement').v

        self.assertEqual(receiver_side, 'Collateralized Cash Price')

        receiver_allocation_ids = self.receiver.get_released_allocation_ids(trade_id, 2)
        result = self.receiver.blotter_search('Trade ID|is|{t}'.format(t=receiver_allocation_ids[0]))
        child_1_dvh = result.rows[0].dvh
        result = self.receiver.blotter_search('Trade ID|is|{t}'.format(t=receiver_allocation_ids[1]))
        child_2_dvh = result.rows[0].dvh

        self.receiver.get_deal_details(child_1_dvh, 'Blotter')
        self.assertEqual(self.receiver.deal_details_control(child_1_dvh, 'LFDT', 'Break', 'Have Break').v, 'true')
        receiver_side_child1 = self.receiver.deal_details_control(child_1_dvh, 'LFDT', 'Break(2)', 'Break Settlement').v
        self.assertEqual(receiver_side_child1, 'Collateralized Cash Price')

        self.receiver.get_deal_details(child_2_dvh, 'Blotter')
        self.assertEqual(self.receiver.deal_details_control(child_2_dvh, 'LFDT', 'Break', 'Have Break').v, 'true')
        receiver_side_child2 = self.receiver.deal_details_control(child_2_dvh, 'LFDT', 'Break(2)', 'Break Settlement').v
        self.assertEqual(receiver_side_child2, 'Collateralized Cash Price')



    @regime_tag('MiFID')
    @user_type_tag('Dealer')
    @interface_tag('TC_Web')
    @workflow_tag('Biamend')
    @specid_tag('RM-1687')
    def test_the_break_settlement_field_correctly_populates_for_biamend_in_ui(self):

        trade = AddressedTrade('test/trades/IRS.txt', self.sender.le.name, self.receiver.le.name)

        trade.update('Template Selection', 'Main', 'Currency', 'USD')
        trade.append('LFDT', 'Break', 'Have Break', 'true')
        trade.append('LFDT', 'Break', 'Break 1st Date Tenor', '1d')
        trade.append('LFDT', 'Break(2)', 'Break Settlement', 'Collateralized Cash Price')

        trade_id = released_trade_id('direct', self.sender, self.receiver, trade.json())
        results1 = self.sender.blotter_search('Trade ID|is|{t}'.format(t=trade_id))
        sender_row = results1.get_rows_by_trade_id(trade_id)
        sender_dvh = sender_row.dvh
        self.sender.get_deal_details(sender_dvh, 'Blotter')
        sender_side = self.sender.deal_details_control(sender_dvh, 'LFDT', 'Break(2)', 'Break Settlement').v
        self.assertEqual(sender_side, 'Collateralized Cash Price')

        results2 = self.receiver.blotter_search('Trade ID|is|{t}'.format(t=trade_id))
        receiver_row = results2.get_rows_by_trade_id(trade_id)
        receiver_dvh = receiver_row.dvh
        self.receiver.get_deal_details(receiver_dvh, 'Blotter')
        receiver_side = self.receiver.deal_details_control(receiver_dvh, 'LFDT', 'Break(2)', 'Break Settlement').v
        self.assertEqual(receiver_side, 'Collateralized Cash Price')

        # Perform Biamend on Released Trade
        values = [{'page': 'Main', 'field': 'Direction Combo A', 'value': 'Rec'}]

        released_biamended_deal(self.sender, self.receiver, trade_id, 1, 'Amendment', values)

        results = self.receiver.blotter_search('Trade ID|is|{t}'.format(t=trade_id))
        receiver_released_row = results.get_rows_by_trade_id_and_version(trade_id, 2)
        self.assertEqual(receiver_released_row.values['Booking State'], 'Released')
        self.assertEqual(receiver_released_row.values['Contract State'], 'Amended')
        self.assertEqual(self.receiver.compose_window_control(receiver_released_row.dvh, 'LFDT', 'Break', 'Have Break').v, 'true')
        self.assertEqual(
            self.receiver.compose_window_control(receiver_released_row.dvh, 'LFDT', 'Break(2)', 'Break Settlement').v,
            'Collateralized Cash Price')

        results = self.sender.blotter_search('Trade ID|is|{t}'.format(t=trade_id))
        sender_released_row = results.get_rows_by_trade_id_and_version(trade_id, 2)
        self.assertEqual(sender_released_row.values['Booking State'], 'Released')
        self.assertEqual(sender_released_row.values['Contract State'], 'Amended')
        self.assertEqual(self.sender.compose_window_control(sender_released_row.dvh, 'LFDT', 'Break', 'Have Break').v, 'true')
        self.assertEqual(
            self.sender.compose_window_control(sender_released_row.dvh, 'LFDT', 'Break(2)', 'Break Settlement').v,
            'Collateralized Cash Price')

    @regime_tag('MiFID')
    @user_type_tag('Dealer')
    @interface_tag('TC_Web')
    @workflow_tag('Biamend', 'Partial Termination')
    @specid_tag('RM-1760')
    def test_the_break_settlement_field_correctly_populates_for_partial_termination_workflow(self):

        trade = AddressedTrade('test/trades/IRS.txt', self.sender.le.name, self.receiver.le.name)

        trade.update('Template Selection', 'Main', 'Currency', 'USD')
        trade.append('LFDT', 'Break', 'Have Break', 'true')
        trade.append('LFDT', 'Break', 'Break 1st Date Tenor', '1d')
        trade.append('LFDT', 'Break(2)', 'Break Settlement', 'Collateralized Cash Price')

        trade_id = released_trade_id('direct', self.sender, self.receiver, trade.json())

        results1 = self.sender.blotter_search('Trade ID|is|{t}'.format(t=trade_id))
        sender_row = results1.get_rows_by_trade_id(trade_id)
        sender_dvh = sender_row.dvh
        self.sender.get_deal_details(sender_dvh, 'Blotter')
        sender_side = self.sender.deal_details_control(sender_dvh, 'LFDT', 'Break(2)', 'Break Settlement').v
        self.assertEqual(sender_side, 'Collateralized Cash Price')

        results2 = self.receiver.blotter_search('Trade ID|is|{t}'.format(t=trade_id))
        receiver_row = results2.get_rows_by_trade_id(trade_id)
        receiver_dvh = receiver_row.dvh
        self.receiver.get_deal_details(receiver_dvh, 'Blotter')
        receiver_side = self.receiver.deal_details_control(receiver_dvh, 'LFDT', 'Break(2)', 'Break Settlement').v
        self.assertEqual(receiver_side, 'Collateralized Cash Price')

        # perform Partial Termination on Released Trade

        values = [
            {'page': 'Main', 'field': "Notional", 'value': "500,000.00"}
        ]

        released_biamended_deal(self.sender, self.receiver, trade_id, 1, 'Partial Termination', values)

        results = self.sender.blotter_search('Trade ID|is|{t}'.format(t=trade_id))
        sender_row = results.get_rows_by_trade_id_and_version(trade_id, 2)
        self.assertEqual(sender_row.values['Contract State'], 'Amended')
        self.assertEqual(self.sender.compose_window_control(sender_row.dvh, 'LFDT', 'Main', 'Notional').v,
                         '500,000.00')
        self.assertEqual(self.sender.compose_window_control(sender_row.dvh, 'LFDT', 'Break', 'Have Break').v, 'true')
        self.assertEqual(self.sender.compose_window_control(sender_row.dvh, 'LFDT', 'Break(2)', 'Break Settlement').v,
                         'Collateralized Cash Price')

        results = self.receiver.blotter_search('Trade ID|is|{t}'.format(t=trade_id))
        receiver_row = results.get_rows_by_trade_id_and_version(trade_id, 2)
        self.assertEqual(receiver_row.values['Contract State'], 'Amended')
        self.assertEqual(self.receiver.compose_window_control(receiver_row.dvh, 'LFDT', 'Main', 'Notional').v,
                         '500,000.00')
        self.assertEqual(self.receiver.compose_window_control(receiver_row.dvh, 'LFDT', 'Break', 'Have Break').v, 'true')
        self.assertEqual(
            self.receiver.compose_window_control(receiver_row.dvh, 'LFDT', 'Break(2)', 'Break Settlement').v,
            'Collateralized Cash Price')

    @regime_tag('MiFID')
    @user_type_tag('Dealer')
    @interface_tag('TC_Web')
    @workflow_tag('Biamend', 'Exit')
    @specid_tag('RM-1760')
    def test_the_break_settlement_field_correctly_populates_for_exit_in_ui(self):

        trade = AddressedTrade('test/trades/IRS.txt', self.sender.le.name, self.receiver.le.name)
        trade.update('Template Selection', 'Main', 'Currency', 'USD')
        trade.append('LFDT', 'Break', 'Have Break', 'true')
        trade.append('LFDT', 'Break', 'Break 1st Date Tenor', '1d')
        trade.append('LFDT', 'Break(2)', 'Break Settlement', 'Collateralized Cash Price')

        trade_id = released_trade_id('direct', self.sender, self.receiver, trade.json())

        results1 = self.sender.blotter_search('Trade ID|is|{t}'.format(t=trade_id))
        sender_row = results1.get_rows_by_trade_id(trade_id)
        sender_dvh = sender_row.dvh
        self.sender.get_deal_details(sender_dvh, 'Blotter')
        sender_side = self.sender.deal_details_control(sender_dvh, 'LFDT', 'Break(2)', 'Break Settlement').v
        self.assertEqual(sender_side, 'Collateralized Cash Price')

        results2 = self.receiver.blotter_search('Trade ID|is|{t}'.format(t=trade_id))
        receiver_row = results2.get_rows_by_trade_id(trade_id)
        receiver_dvh = receiver_row.dvh
        self.receiver.get_deal_details(receiver_dvh, 'Blotter')
        receiver_side = self.receiver.deal_details_control(receiver_dvh, 'LFDT', 'Break(2)', 'Break Settlement').v
        self.assertEqual(receiver_side, 'Collateralized Cash Price')

        ##Exit Workflow
        values = [
            {'page': "Processing", 'field': "Exit Reason", 'value': "exit reason please"}
        ]

        released_biamended_deal(self.sender, self.receiver, trade_id, 1, 'Exit', values)

        results = self.sender.blotter_search('Trade ID|is|{t}'.format(t=trade_id))
        row = results.get_rows_by_trade_id(trade_id)
        self.assertEqual(row.values['Contract State'], 'Exit')

        self.assertEqual(self.sender.compose_window_control(row.dvh, 'LFDT', 'Processing', 'Exit Reason').v,
                         'exit reason please')

        results = self.sender.blotter_search('Trade ID|is|{t}'.format(t=trade_id))
        sender_released_row = results.get_rows_by_trade_id_and_version(trade_id, 2)
        self.assertEqual(sender_released_row.values['Booking State'], 'Released')
        self.assertEqual(sender_released_row.values['Contract State'], 'Exit')
        self.assertEqual(self.sender.deal_details_control(sender_released_row.dvh, 'LFDT', 'Break', 'Have Break').v, 'true')
        self.assertEqual(
            self.sender.compose_window_control(sender_released_row.dvh, 'LFDT', 'Break(2)', 'Break Settlement').v,
            'Collateralized Cash Price')

        results = self.receiver.blotter_search('Trade ID|is|{t}'.format(t=trade_id))
        receiver_released_row = results.get_rows_by_trade_id_and_version(trade_id, 2)
        self.assertEqual(receiver_released_row.values['Booking State'], 'Released')
        self.assertEqual(receiver_released_row.values['Contract State'], 'Exit')
        self.assertEqual(self.receiver.deal_details_control(receiver_released_row.dvh, 'LFDT', 'Break', 'Have Break').v, 'true')
        self.assertEqual(
            self.receiver.compose_window_control(receiver_released_row.dvh, 'LFDT', 'Break(2)', 'Break Settlement').v,
            'Collateralized Cash Price')


if __name__ == '__main__':
    TestProgramEx()
