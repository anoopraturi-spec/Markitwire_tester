from pyrest.api import TestCase, released_trade_id, composed_trade_id, released_biamended_deal, \
    released_brokered_broker_id, released_cancelled_deal
from test_common import *
from pyrest.trade_data import AddressedPrimeBrokerTrade, AddressedTrade,create_two_nearly_matching_trades, \
    AddressedBrokerTrade
from pyrest.tc_web_client.row import Row, DoneNew, NewMatchPending,DoneSingleSided, NewMatchReleased,\
NewMatchNotPickedUp,PendingAmended, AmendedWithNewTradeIDSender,AmendedNewTradeID, SubmittedExit, Exit,\
PendingCancelMatch, CancelledNewTradeID, CancelledWithNewTradeIDSender, PickedUpAmended
from pyapi.swxml import  GetValue
import random
import os
import csv
from pyrest.tc_web_client.row import NewNovated, Novated, CancelledReleased,Amended, DoneNewPrimeBrokered,\
SubmittedNewPrimeBrokered, PrimeBrokered, AgreedPrimeBrokered, AmendedPick, DoneAmended, Exercised, ReleaseExercised
from datetime import datetime, timedelta, date


cases = make_test_cases(
    fields= ['Regime', 'Sender_LE', 'Receiver_LE', 'Incoming_LE'],
    cases= [('EMIR', '0859BKA_ESRS', '0859BKB_ESRS', '0859BKC_ESRS'),
            ('Others', '0859BKA2_REP', '0859BKB2_REP', '0859BKC2_REP')]
)
class TestEMIRValidation(TestCase):
    community_id = 859

    users = {
        'sender'  : 'bankAdapi1',
        'receiver': 'bankBdapi1',
        'incoming': 'bankCdapi1',
        'broker'  : 'brokerAbr1',
        'receiver_ss' : 'singlesidedAssu1',
        'sender_match' : 'bankAdapi2',
        'receiver_match': 'bankBdapi2'
    }

    users_config = {'mcas': ['All'],
                    'ai_users': ['sender_match', 'receiver_match'],
                    'permissions': ['BreakOverride.Enter', 'NonDeliverable', 'Trade.AffirmAllocations',
                                    'Trade.ZeroCouponIRS', 'Publish', 'SingleSidedDeal.Trade',
                                    'Trade.OutsideNovate', 'Trade.PartialNovate', 'Trade.AffirmNovations',
                                    'ReceiveAllocation', 'ViewAllocation', 'Trade.Novate', 'Trade.Exercise',
                                    'OneStepPhysicalExercise'],
                    'permissions_roles': ['MatchingSubRole'],
                    'attributes': {'IndependentAmount': 'T'},
                    'bics': ['_ESRS', '2_REP'],
                    'participant_attributes': {'Trade.Strategy': 'T', 'Receive.Strategy': 'T'},
                    'users_permissions': {'sender': ['ViewReportMessageContents'],
                                          'receiver': ['ViewReportMessageContents'],}

                    }

    row = []
    row_1= []
    def setUp(self):
        self.sender = self.tc_web_logged_on(self.users['sender'])
        self.sender_match = self.tc_web_logged_on(self.users['sender_match'])
        self.sender.add_columns_to_folder('Active Deals', 'Contract State', 'Message', 'Broker ID')
        self.sender.add_columns_to_folder('Blotter', 'Matching Trade ID', 'Number Of Shares', 'Broker Trade ID')
        self.sender.add_columns_to_folder('Brokered Deals', 'Broker ID')
        self.sender_match.add_columns_to_folder('Blotter', 'Matching Trade ID', 'Number Of Shares')
        self.sender_match.add_columns_to_folder('Unmatched', 'Booking State', 'Suggest Match With')

        self.receiver_match = self.tc_web_logged_on(self.users['receiver_match'])
        self.receiver = self.tc_web_logged_on(self.users['receiver'])
        self.receiver.add_columns_to_folder('Direct Deals', 'Contract State')
        self.receiver.add_columns_to_folder('Active Deals', 'Contract State', 'Message', 'Broker ID')
        self.receiver.add_columns_to_folder('Brokered Deals', 'Broker ID')
        self.receiver.add_columns_to_folder('Blotter', 'Trade ID', 'Matching Trade ID', 'Number Of Shares', 'Broker Trade ID')
        self.receiver_match.add_columns_to_folder('Blotter', 'Matching Trade ID', 'Number Of Shares')
        self.receiver_match.add_columns_to_folder('Unmatched', 'Suggest Match With', 'Booking State')
        self.receiver_match.add_columns_to_folder('Suggested Matches', 'Suggest Match With')
        self.receiver_ss = self.single_sided_user(self.users['receiver_ss'])
        self.broker = self.tc_web_logged_on(self.users['broker'])
        self.broker.add_columns_to_folder('Active Deals', 'Broker ID')
        self.broker.add_columns_to_folder('Results', 'Trade ID', 'Contract State', 'Deal Date', 'Deal Status')
        self.incoming = self.tc_web_logged_on(self.users['incoming'])

    def csv_writer(self, row, row_1=None):
        #To write to CSV file
        filename = os.path.abspath('third_party_viewer_tradeids.csv')
        with open(filename, 'ab') as f:
            if row_1:
                write = csv.writer(f)
                write.writerow(row_1)
            write = csv.writer(f)
            write.writerow(row)
            f.close()

    def tearDown(self):
        self.csv_writer(self.row, self.row_1)

    def extended_date(self, time_delta):
        extended_date = date.today() + timedelta(days=time_delta)
        return datetime.strftime(extended_date, '%Y/%m/%d')

    @gen_curried_tests(case =cases)
    def test_directdeal_workflow(self, case):
        """Test for new deal workflow for ESMA+CFTC+HKMA+JFSA+CAN+ASIC+MAS regime"""

        regime, self.sender_le, self.receiver_le, self.incoming_le = case

        trade = AddressedTrade('test/trades/IRS.txt', self.sender_le, self.receiver_le)
        trade.update('Template Selection', 'Main', 'Currency', 'USD')
        trade_id = released_trade_id('direct', self.sender, self.receiver, trade.json())

        results = self.sender.blotter_search('Trade ID|is|{t}'.format(t=trade_id))
        self.assertEqual(len(results.rows), 1)
        self.assertEqual(results.rows[0].values['Booking State'], 'Released')
        self.assertEqual(results.rows[0].values['Contract State'], 'New')

        results = self.receiver.blotter_search('Trade ID|is|{t}'.format(t=trade_id))
        self.assertEqual(len(results.rows), 1)
        self.assertEqual(results.rows[0].values['Booking State'], 'Released')
        self.assertEqual(results.rows[0].values['Contract State'], 'New')

        self.row = [regime, 'Direct Dealer', trade.trade_data['product'], self.sender.username, self.receiver.username, trade_id, 'NA']

    @gen_curried_tests(case=cases)
    def test_brokerdeal_workflow(self, case):
        """Test for Broker deal workflow for CFTC+EMIR regime"""

        regime, self.sender_le, self.receiver_le, self.incoming_le = case
        trade = AddressedBrokerTrade('test/trades/CDSIndex_RedID_Broker.txt', self.sender_le, self.receiver_le)
        broker_id = trade.get_broker_internal_trade_id()

        released_brokered_broker_id('direct', self.broker, self.receiver, self.sender, trade, broker_id)

        results = self.sender.blotter_search('Broker Id|{t}'.format(t=broker_id))
        self.assertEqual(len(results.rows), 1)
        self.assertEqual(results.rows[0].values['Broker Trade ID'], broker_id)
        self.assertEqual(results.rows[0].values['Booking State'], 'Released')
        self.assertEqual(results.rows[0].values['Contract State'], 'New')

        results = self.receiver.blotter_search('Broker Id|{t}'.format(t=broker_id))
        self.assertEqual(len(results.rows), 1)
        self.assertEqual(results.rows[0].values['Broker Trade ID'], broker_id)
        self.assertEqual(results.rows[0].values['Booking State'], 'Released')
        self.assertEqual(results.rows[0].values['Contract State'], 'New')
        trade_id = results.rows[0].values['Trade ID']

        self.row = [regime, 'Broker', trade.trade_data['product'], self.sender.username, self.receiver.username, trade_id,
                    broker_id]

    @gen_curried_tests(case=cases)
    def test_singlesided_workflow(self, case):
        """Test to create single sided deal reportable to CFTC+ASIC+MAS+EMIR"""

        regime, self.sender_le, self.receiver_le, self.incoming_le = case
        trade = AddressedTrade('test/trades/EIS.txt', self.sender_le, self.receiver_ss.le.name).json()

        # Start composing a new direct trade
        dvh = self.sender.compose_type('direct')
        dvh = self.sender.compose_address(dvh, 'sideA', self.receiver_ss.participant.name,
                                          self.receiver_ss.user.long_name)
        dvh = self.sender.compose_trade_product(dvh, trade['product'])
        self.sender.patch_trade_controls(dvh, 'Template Selection', trade)
        dvh = self.sender.compose_trade_action_next(dvh)
        self.sender.patch_trade_controls(dvh, 'LFDT', trade)

        # Taking the deal to released
        self.sender.compose_trade_action_affirm(dvh)
        trade_id = self.sender.compose_window_control(dvh, 'LFDT', 'Internal Data', 'Private Deal ID').v.split('/')[0]
        row = self.sender.wait_for_row('Active Deals', DoneSingleSided(trade_id))
        self.sender._post_actions_release_dvh(row.dvh)

        # Verifying the values on sender side by searching in blotter
        results = self.sender.blotter_search('Trade ID|is|{t}'.format(t=trade_id))
        row = results.get_rows_by_trade_id(trade_id)
        self.assertEqual(row.values['Booking State'], 'Released')

        self.row = [regime, 'Single Sided Deal', trade['product'], self.sender.username, self.receiver.username, trade_id, 'NA']


    @gen_curried_tests(case=cases)
    def test_compose_prime_broker_deal(self, case):
        """Prime Broker workflow for CFTC+HKMA+JFSA+CAN+ASIC+MAS+EMIR regimeS"""

        regime, self.sender_le, self.receiver_le, self.incoming_le = case
        trade = AddressedPrimeBrokerTrade('test/trades/IRSPrimeBroker.txt',self.sender_le, self.receiver_le, self.incoming.le.name,
                                          self.incoming.le.name)

        trade.update('Template Selection', 'Main', 'Currency', 'USD')

        trade_id = self.sender.composed_prime_brokered_trade_id(self.receiver, self.incoming, trade.json())

        row = self.receiver.wait_for_row('Intermediated Deals', PrimeBrokered(trade_id))
        self.receiver._post_actions_affirm_dvh(row.dvh)

        row = self.incoming.wait_for_row('Intermediated Deals', AgreedPrimeBrokered(trade_id))
        self.incoming._post_actions_acceptaffirm_dvh(row.dvh)

        results = self.incoming.blotter_search('Trade ID|is|{t}'.format(t=trade_id))

        self.assertEqual(len(results.rows), 1)
        self.assertEqual(results.rows[0].values['Booking State'], 'Released')
        self.assertEqual(results.rows[0].values['Contract State'], 'PrimeBrokered')

        # Intermediary gets notification for
        # Sender to Intermediary
        # Intermediary to Receiver
        expected = DoneNewPrimeBrokered(trade_id, self.receiver.participant.short_name)
        row = self.incoming.wait_for_row('Active Deals', expected)
        intermediary_receiver_dvh = row.dvh
        receiver_trade_id = row.trade_id()

        expected = DoneNewPrimeBrokered(trade_id, self.sender.participant.short_name)
        row = self.incoming.wait_for_row('Active Deals', expected)
        intermediary_sender_dvh = row.dvh
        sender_trade_id = row.trade_id()

        # Sender gets notification for the Sender to Intermediary trade
        expected = DoneNewPrimeBrokered(trade_id, self.incoming.participant.short_name)
        row = self.sender.wait_for_row('Active Deals', expected)
        sender_dvh = row.dvh

        # Receiver gets notification for the Intermediary to Receiver trade
        expected = DoneNewPrimeBrokered(trade_id, self.incoming.participant.short_name)
        row = self.receiver.wait_for_row('Active Deals', expected)
        receiver_dvh = row.dvh

        self.sender._post_actions_release_dvh(sender_dvh)
        self.incoming._post_actions_release_dvh(intermediary_sender_dvh)

        self.receiver._post_actions_release_dvh(receiver_dvh)
        self.incoming._post_actions_release_dvh(intermediary_receiver_dvh)

        results = self.incoming.blotter_search('Trade ID|is|{t}'.format(t=sender_trade_id))

        self.assertEqual(len(results.rows), 1)
        self.assertEqual(results.rows[0].values['Booking State'], 'Released')
        self.assertEqual(results.rows[0].values['Contract State'], 'New-PrimeBrokered')

        results = self.incoming.blotter_search('Trade ID|is|{t}'.format(t=receiver_trade_id))

        self.assertEqual(len(results.rows), 1)
        self.assertEqual(results.rows[0].values['Booking State'], 'Released')
        self.assertEqual(results.rows[0].values['Contract State'], 'New-PrimeBrokered')

        self.row = [regime, 'Prime Broker', trade.trade_data['product'], self.sender.username, self.receiver.username, trade_id, 'NA']


    @gen_curried_tests(case=cases)
    def test_biamend_workflow(self, case):
        """Test Biamend workflow for CFTC+ASIC+MAS+EMIR regime"""

        regime, self.sender_le, self.receiver_le, self.incoming_le = case
        trade = AddressedTrade('test/trades/ESO.txt', self.sender_le, self.receiver_le)
        if regime == 'Others':
            trade.append("LFDT", "DF Reporting", "DF Within Jurisdiction", "true")
        trade_id = released_trade_id('direct', self.sender, self.receiver, trade.json())

        released_biamended_deal(self.sender, self.receiver, trade_id, 1, 'Amendment', [])

        results_send = self.sender.blotter_search('Trade ID|is|{t}'.format(t=trade_id))
        results_rec = self.receiver.blotter_search('Trade ID|is|{t}'.format(t=trade_id))

        biamended_row_send = results_send.get_rows_by_trade_id(trade_id)
        biamended_row_recv = results_rec.get_rows_by_trade_id(trade_id)

        self.assertEqual(biamended_row_send.values['Contract State'], 'Amended')
        self.assertEqual(biamended_row_recv.values['Contract State'], 'Amended')

        self.row = [regime, 'Biamend', trade.trade_data['product'], self.sender.username, self.receiver.username, trade_id, 'NA']

    @gen_curried_tests(case=cases)
    def test_trader_cancel_workflow_booked_in_error(self, case):
        """Cancel Book in Error workflow for CFTC+HKMA+JFSA+CAN+ASIC+MAS+EMIR regimes """

        regime, self.sender_le, self.receiver_le, self.incoming_le = case
        trade = AddressedTrade('test/trades/IRS.txt', self.sender_le, self.receiver_le)
        trade.update('Template Selection', 'Main', 'Currency', 'USD')
        if regime == 'Others':
            trade.append("LFDT", "DF Reporting", "DF Within Jurisdiction", "true")
        trade_id = released_trade_id('direct', self.sender, self.receiver, trade.json())
        values = [
            {
                "page": "Processing", "field": "Cancellation Reason", "value": "Booked in Error"
            }
        ]
        released_cancelled_deal(self.sender, self.receiver, trade_id, 1, values)
        results = self.sender.blotter_search('Trade ID|is|{t}'.format(t=trade_id))
        row = results.get_rows_by_trade_id_and_version(trade_id, 2)
        self.assertEqual(row.values['Contract State'], 'Cancelled')
        self.assertEqual(row.values['Booking State'], 'Released')

        self.row = [regime, 'Booked in Error', trade.trade_data['product'], self.sender.username, self.receiver.username,
                    trade_id, 'NA']


    @gen_curried_tests(case=cases)
    def test_trader_cancel_workflow_spread_options(self, case):
        """Cancellation workflow for CFTC+ASIC+MAS+EMIR regimes """

        regime, self.sender_le, self.receiver_le, self.incoming_le = case
        trade = AddressedTrade('test/trades/ESS.txt', self.sender_le, self.receiver_le)
        if regime == 'Others':
            trade.append("LFDT", "DF Reporting", "DF Within Jurisdiction", "true")
        trade_id = released_trade_id('direct', self.sender, self.receiver, trade.json())

        sender_results = self.sender.blotter_search('Trade ID|is|{t}'.format(t=trade_id))
        sender_row = sender_results.get_rows_by_trade_id(trade_id)
        dvh = self.sender.compose_pte_dvh_action(sender_row.dvh, 'cancel')
        dvh = self.sender.compose_address(dvh, 'sideA', self.receiver.participant.name,
                                          self.receiver.user.long_name)
        self.sender.compose_trade_action_affirm(dvh)

        receiver_results = self.receiver.blotter_search('Trade ID|is Base Trade ID|{t}'.format(t=trade_id))
        receiver_trade = [row['Trade ID'] for row in receiver_results.get_rows() if
                          row['Booking State'] == 'Not Picked Up'][0]

        self.receiver.affirm_cancelled_trade_id(receiver_trade)
        self.receiver.release_cancelled_trade_id(receiver_trade)
        self.sender.release_cancelled_trade_id(receiver_trade)
        results = self.sender.wait_for_blotter_search('Trade ID|is|{t}'.format(t=trade_id),
                                                      CancelledReleased(trade_id))
        row = results.get_rows_by_trade_id_and_version(trade_id, 2)
        self.assertEqual(row.values['Contract State'], 'Cancelled')
        self.assertEqual(row.values['Booking State'], 'Released')

        self.row = [regime, 'Cancellation', trade.trade_data['product'], self.sender.username, self.receiver.username, trade_id,
                    str(receiver_trade)]

    @gen_curried_tests(case=cases)
    def test_full_novation(self, case):
        """Test Novation workflow for CFTC+ASIC+MAS+EMIR regime"""

        regime, self.sender_le, self.receiver_le, self.incoming_le = case
        trade = AddressedTrade('test/trades/EIO.txt', self.sender_le, self.receiver_le)
        if regime == 'Others':
            trade.append("LFDT", "DF Reporting", "DF Within Jurisdiction", "true")

        trade_id = released_trade_id('direct', self.sender, self.receiver, trade.json())

        nov_deal_id = self.sender.novate_outgoing_deal_id(trade_id, 1, 'Full', self.incoming.participant.name,
                                                          self.incoming.user.long_name,
                                                          self.incoming_le,
                                                          self.receiver.participant.name,
                                                          self.receiver.user.long_name,
                                                          [])

        new_novation_deal_id = self.incoming.get_new_novated_deal_id(nov_deal_id)

        self.receiver.pickup_new_novated_trade_id(new_novation_deal_id)
        self.incoming.pickup_new_novated_trade_id(new_novation_deal_id)

        self.receiver.affirm_picked_up_new_novated_trade_id(new_novation_deal_id)
        self.incoming.affirm_picked_up_new_novated_trade_id(new_novation_deal_id)

        self.incoming.release_affirmed_new_novated_trade_id(new_novation_deal_id)
        self.receiver.release_affirmed_new_novated_trade_id(new_novation_deal_id)
        self.sender.release_affirmed_novated_trade_id(trade_id)

        results = self.sender.blotter_search("Trade ID|is|{t}".format(t=new_novation_deal_id))
        self.assertEqual(len(results.rows), 0)

        results = self.sender.wait_for_blotter_search('Trade ID|is|{t}'.format(t=trade_id),
                                                      Row(values={'Version': '2'}))

        self.assertEqual(len(results.rows), 2)
        self.assertEqual(results.rows[0].values['Version'], '2')
        self.assertEqual(results.rows[0].values['Booking State'], 'Released')
        self.assertEqual(results.rows[0].values['Contract State'], 'Novated')
        self.assertEqual(results.rows[1].values['Version'], '1')
        self.assertEqual(results.rows[1].values['Booking State'], 'Released')
        self.assertEqual(results.rows[1].values['Contract State'], 'New')

        self.row = [regime, 'Novation', trade.trade_data['product'], self.sender.username, self.receiver.username, trade_id,
                    new_novation_deal_id]

    @gen_curried_tests(case=cases)
    def test_matchertomatcher_workflow(self, case):
        """Matching workflow for CFTC+ASIC+MAS+EMIR regimes"""

        regime, self.sender_le, self.receiver_le, self.incoming_le = case
        trade1, trade2 = create_two_nearly_matching_trades('test/trades/EIS.txt', self.sender_le, self.receiver_le)

        trade_id_1 = composed_trade_id('direct', self.sender_match, self.receiver_match, trade1.json())
        trade_id_2 = composed_trade_id('direct', self.receiver_match, self.sender_match, trade2.json())

        self.receiver_match.wait_for_row('Unmatched', NewMatchPending(trade_id_2))
        self.receiver_match.wait_for_row('Unmatched', NewMatchNotPickedUp(trade_id_1))

        sender_row_trade_1 = self.sender_match.wait_for_row('Unmatched', NewMatchPending(trade_id_1))
        sender_row_trade_2 = self.sender_match.wait_for_row('Unmatched', NewMatchNotPickedUp(trade_id_2))

        response = self.sender_match.compare_match(sender_row_trade_1.dvh, sender_row_trade_2.dvh)

        self.assertEqual(response.json()['columns'], ['Field', trade_id_1, trade_id_2])

        self.sender_match.force_match(response.json()['id'], trade_id_2)

        # Once it has been force matched both trades should be removed from the Unmatched folder
        self.sender_match.wait_until_row_is_removed('Unmatched', NewMatchPending(trade_id_1))
        self.receiver_match.wait_until_row_is_removed('Unmatched', NewMatchNotPickedUp(trade_id_1))
        self.sender_match.wait_until_row_is_removed('Unmatched', NewMatchNotPickedUp(trade_id_2))
        self.receiver_match.wait_until_row_is_removed('Unmatched', NewMatchPending(trade_id_2))

        results = self.sender_match.blotter_search('Trade ID|is|{t}'.format(t=trade_id_1))
        row = results.get_rows_by_trade_id(trade_id_1)
        self.assertEqual(row.values['Trade ID'], trade_id_1)
        self.assertEqual(row.values['Matching Trade ID'], '')
        self.assertEqual(row.values['Contract State'], 'New-Match')
        self.assertEqual(row.values['Booking State'], 'Withdrawn')

        results = self.sender_match.blotter_search('Trade ID|is|{t}'.format(t=trade_id_2))
        row = results.get_rows_by_trade_id(trade_id_2)

        self.assertEqual(row.values['Trade ID'], trade_id_2)
        self.assertEqual(row.values['Matching Trade ID'], trade_id_1)
        self.assertEqual(row.values['Contract State'], 'New-Match')
        self.assertEqual(row.values['Booking State'], 'Released')

        self.row = [regime, 'Matching', trade1.trade_data['product'], self.sender.username, self.receiver.username, trade_id_1, 'NA']


    @gen_curried_tests(case=cases)
    def test_uniamend_workflow(self, case):
        """Test Uniamned workflow for CFTC+EMIR"""

        regime, self.sender_le, self.receiver_le, self.incoming_le = case
        trade = AddressedTrade('test/trades/CDSIndex_RedID.txt', self.sender_le, self.receiver_le).json()
        trade_id = released_trade_id('direct', self.sender, self.receiver, trade)

        sender_value = [
            {"page": "DF Reporting", "field": "Trader Location", "value": 'Singapore,Brazil'},
            {"page": "DF Reporting", "field": "Desk Location", "value": 'Singapore,Brazil'}
        ]

        # Uniamend the deal by providing the locations
        self.sender.compose_pte_uniamend(trade_id, sender_value)

        results_send = self.sender.blotter_search('Trade ID|is|{t}'.format(t=trade_id))

        uniamended_row_send = results_send.get_rows_by_trade_id(trade_id)
        self.sender.get_deal_details(uniamended_row_send.dvh, 'Blotter')
        self.assertEqual(self.sender.deal_details_control(uniamended_row_send.dvh, 'LFDT', 'DF Reporting', 'Trader Location').v,
                         'BRA; SGP')
        self.assertEqual(self.sender.deal_details_control(uniamended_row_send.dvh, 'LFDT', 'DF Reporting', 'Desk Location').v,
            'BRA; SGP')

        self.row = [regime, 'Uniamend', trade['product'], self.sender.username, self.receiver.username, trade_id, 'NA']


    @gen_curried_tests(case=cases)
    def testBiAmendPartialTermination(self, case):
        """Partial Termination workflow for CFTC+HKMA+JFSA+CAN+ASIC+MAS+EMIR"""

        regime, self.sender_le, self.receiver_le, self.incoming_le = case

        trade = AddressedTrade('test/trades/IRS.txt', self.sender_le, self.receiver_le)
        trade.update('Template Selection', 'Main', 'Currency', 'USD')

        trade_id = released_trade_id('direct', self.sender, self.receiver, trade.json())

        values = [
            {'page': 'Main', 'field': "Notional", 'value': "500,000.00"}
        ]

        released_biamended_deal(self.sender, self.receiver, trade_id, 1, 'Partial Termination', values)

        results = self.sender.blotter_search('Trade ID|is|{t}'.format(t=trade_id))
        row = results.get_rows_by_trade_id(trade_id)
        self.assertEqual(row.values['Contract State'], 'Amended')

        self.assertEqual(self.sender.compose_window_control(row.dvh, 'LFDT', 'Main', 'Notional').v, '500,000.00')

        self.row = [regime, 'Partial Termination', trade.trade_data['product'], self.sender.username, self.receiver.username, trade_id, 'NA']


    @gen_curried_tests(case=cases)
    def test_bilateral_amendment_termination_workflow(self, case):
        """Full Termination workflow for CFTC+ASIC+MAS+EMIR regimes"""

        regime, self.sender_le, self.receiver_le, self.incoming_le = case
        trade = AddressedTrade('test/trades/EIS.txt', self.sender_le, self.receiver_le).json()
        trade_id = released_trade_id('direct', self.sender, self.receiver, trade)

        results = self.sender.blotter_search('Trade ID|is|{t}'.format(t=trade_id))
        row = results.get_rows_by_trade_id(trade_id)

        dvh = self.sender.compose_pte_dvh_action(row.dvh, 'biamend')

        self.sender.patch_trade_control(dvh, 'Amendment', 'Main', 'Amendment Reason', 'Termination')
        self.sender.patch_trade_control(dvh, 'Amendment', 'Main', 'Termination Type', 'Full')
        self.sender.patch_trade_control(dvh, 'Amendment', 'Main', 'OK', '_button_clicked_')
        self.sender.compose_trade_action_affirm(dvh)

        results = self.sender.blotter_search('Trade ID|is|{t}'.format(t=trade_id))
        row = results.get_rows_by_trade_id(trade_id)

        self.assertEqual(row.values['Contract State'], 'New')
        self.assertEqual(row.values['Booking State'], 'Released')
        results = self.sender.blotter_search('Trade ID|is Base Trade ID|{t}'.format(t=trade_id))

        row1 = results.get_row(PendingCancelMatch())
        new_trade_id = row1.values['Trade ID']
        row = self.receiver.wait_for_row('Cancellations', CancelledNewTradeID(new_trade_id))

        self.sender.wait_for_row('Active Deals', CancelledWithNewTradeIDSender(new_trade_id))
        self.receiver._post_actions_affirm_dvh(row.dvh)
        self.receiver.wait_until_row_is_removed('Cancellations', CancelledNewTradeID(new_trade_id))

        self.sender.release_cancelled_trade_id(new_trade_id)
        self.receiver.release_cancelled_trade_id(new_trade_id)

        self.row = [regime, 'Full Termination', trade['product'], self.sender.username, self.receiver.username,
                    trade_id, new_trade_id]

    @gen_curried_tests(case=cases)
    def test_bilateral_amendment_corporate_action_workflow(self,case):
        """"Corporate Action and Corporate Action Amendment workflows for CFTC+ASIC+MAS+EMIR regimes"""

        regime, self.sender_le, self.receiver_le, self.incoming_le= case
        trade = AddressedTrade('test/trades/ESS.txt', self.sender_le, self.receiver_le)
        if regime == 'Others':
            trade.append("LFDT", "DF Reporting", "DF Within Jurisdiction", "true")
        trade_id = released_trade_id('direct', self.sender, self.receiver, trade.json())
        results = self.sender.blotter_search('Trade ID|is|{t}'.format(t=trade_id))
        row = results.get_rows_by_trade_id(trade_id)
        dvh = self.sender.compose_pte_dvh_action(row.dvh, 'biamend')

        self.sender.patch_trade_control(dvh, 'Amendment', 'Main', 'Amendment Reason', 'Corporate Action')

        self.sender.patch_trade_control(dvh, 'Amendment', 'Main', 'OK', '_button_clicked_')
        self.sender.patch_trade_control(dvh, 'LFDT', 'Main', 'Number Of Shares', "15")
        self.sender.compose_trade_action_affirm(dvh)
        results = self.sender.blotter_search('Trade ID|is|{t}'.format(t=trade_id))
        row = results.get_rows_by_trade_id(trade_id)

        self.assertEqual(row.values['Contract State'], 'New')
        self.assertEqual(row.values['Booking State'], 'Released')
        results = self.sender.blotter_search('Trade ID|is Base Trade ID|{t}'.format(t=trade_id))

        row1 = results.get_row(PendingAmended())
        new_trade_id = row1.values['Trade ID']
        row = self.receiver.wait_for_row('Amendments', AmendedNewTradeID(new_trade_id))

        self.sender.wait_for_row('Active Deals', AmendedWithNewTradeIDSender(new_trade_id))
        self.receiver._post_actions_affirm_dvh(row.dvh)
        self.receiver.wait_until_row_is_removed('Amendments', AmendedNewTradeID(new_trade_id))

        self.assertEqual(self.sender.compose_window_control(row1.dvh, 'LFDT', 'Main', 'Number Of Shares').v, '15')
        self.sender.release_amended_trade_id(new_trade_id)
        self.receiver.release_amended_trade_id(new_trade_id)
        time.sleep(20)
        self.row_1 = [regime, 'Corporate Action', trade.trade_data['product'], self.sender.username, self.receiver.username,
                      trade_id, new_trade_id]
        #Corporate Biamend
        results = self.sender.blotter_search('Trade ID|is|{t}'.format(t=trade_id))
        self.assertEqual(len(results.rows), 2)
        row = results.get_rows_by_trade_id_and_version(trade_id, 2)
        self.assertEqual(row.values['Contract State'], 'Amended')
        dvh = self.sender.compose_pte_dvh_action(row.dvh, 'biamend')

        self.sender.patch_trade_control(dvh, 'Amendment', 'Main', 'Amendment Reason', 'Corp Action Amendment')
        self.sender.patch_trade_control(dvh, 'Amendment', 'Main', 'OK', '_button_clicked_')
        self.sender.patch_trade_control(dvh, 'LFDT', 'Amendment History', 'PCH Edit', '_button_clicked_')
        self.sender.patch_trade_control(dvh, 'LFDT', 'Amendment History', 'CorpAct Number Of Shares', "20")
        self.sender.compose_trade_action_affirm(dvh)

        results = self.sender.blotter_search('Trade ID|is Base Trade ID|{t}'.format(t=trade_id))

        row1 = results.get_row(PendingAmended())
        new_trade_id = row1.values['Trade ID']
        row = self.receiver.wait_for_row('Amendments', AmendedNewTradeID(new_trade_id))

        self.sender.wait_for_row('Active Deals', AmendedWithNewTradeIDSender(new_trade_id))
        self.receiver._post_actions_affirm_dvh(row.dvh)
        self.receiver.wait_until_row_is_removed('Amendments', AmendedNewTradeID(new_trade_id))
        self.assertEqual(self.sender.compose_window_control(row1.dvh, 'LFDT', 'Amendment History', 'CorpAct Number Of Shares').v,
                         '20')
        self.sender.release_amended_trade_id(new_trade_id)
        self.receiver.release_amended_trade_id(new_trade_id)

        self.row = [regime, 'Corporate Action Amendment', trade.trade_data['product'], self.sender.username, self.receiver.username,
                    trade_id, new_trade_id]

    @gen_curried_tests(case=cases)
    def test_partial_exercise(self,case):
        """Partial Exercise Workflow for CFTC+ASIC+MAS+EMIR regimes"""

        regime, self.sender_le, self.receiver_le, self.incoming_le = case
        trade = AddressedTrade('test/trades//EIO_Europe.txt', self.sender_le, self.receiver_le)
        if regime == 'Others':
            trade.append("LFDT", "DF Reporting", "DF Within Jurisdiction", "true")

        trade_id = released_trade_id('direct', self.sender, self.receiver, trade.json())

        values = [
            {'page': 'Exercise', 'field': 'Exercise Price', 'value': '1000'},
            {'page': 'Exercise', 'field': 'Exercise Price Currency', 'value': 'EUR'},
            {'page': 'Exercise', 'field': 'Exercise Quantity', 'value': '1'}
        ]
        exercise_type = 'Partial'
        dvh = self.sender.compose_pte_exercise_option(trade_id, self.receiver, values, exercise_type)
        self.sender.compose_trade_action_affirm(dvh)
        row = self.receiver.wait_for_row('Exercise', Amended(trade_id))
        self.receiver.pickup_partial_exercise_trade_id(trade_id)
        self.receiver.wait_for_row('Active Deals', PickedUpAmended(trade_id))
        new_dvh = row.dvh
        self.receiver.patch_trade_control(dvh=new_dvh, page='Exercise', field='Exercise Price', value='1500',
                                          viewname='LFDT')
        self.assertEqual(self.receiver.compose_window_control(new_dvh, 'LFDT', 'Exercise', 'Exercise Price').v,
                         '1,500.00')
        self.receiver.affirm_partial_exercise_trade_id(trade_id)
        self.sender.affirm_sender_partial_exercise_trade_id(trade_id)
        self.receiver.release_amended_trade_id(trade_id)
        self.sender.release_amended_trade_id(trade_id)
        results = self.sender.blotter_search('Trade ID|is|{t}'.format(t=trade_id))
        row = results.get_rows_by_trade_id(trade_id)
        self.assertEqual(row.values['Contract State'], 'Amended')
        self.assertEqual(row.values['Booking State'], 'Released')

        self.row = [regime, 'Partial Exercise', trade.trade_data['product'], self.sender.username, self.receiver.username,
                    trade_id, 'NA']


    @gen_curried_tests(case=cases)
    def test_trader_exercise_full_eso_american(self, case):
        # Full exercise workflow for CFTC+ASIC+MAS+EMIR regimes

        regime, self.sender_le, self.receiver_le, self.incoming_le = case
        trade = AddressedTrade('test/trades/ESO_American.txt', self.sender_le, self.receiver_le)
        if regime == 'Others':
            trade.append("LFDT", "DF Reporting", "DF Within Jurisdiction", "true")

        trade_id = released_trade_id('direct', self.sender, self.receiver, trade.json())

        results = self.sender.blotter_search('Trade ID|is|{t}'.format(t=trade_id))
        row = results.get_rows_by_trade_id(trade_id)

        values = [
            {'page': 'Exercise', 'field': 'Exercise Price', 'value': '200'},
            {'page': 'Exercise', 'field': 'Exercise Price Currency', 'value': 'EUR'}
        ]
        exercise_type = 'Full'

        sender_dvh = self.sender.compose_pte_exercise_option(trade_id, self.receiver, values, exercise_type)

        self.sender.compose_trade_action_affirm(sender_dvh)
        row = self.receiver.wait_for_row('Exercise', Exercised(trade_id))
        receiver_dvh = row.dvh

        self.assertEqual(self.receiver.compose_window_control(row.dvh, 'LFDT', 'Exercise', 'Exercise Price').v, '200.00'
                         )
        self.assertEqual(self.receiver.compose_window_control(row.dvh, 'LFDT', 'Exercise', 'Exercise Price Currency').v,
                         'EUR')

        self.receiver._post_actions_affirm_dvh(receiver_dvh)

        results = self.sender.blotter_search('Trade ID|is|{}'.format(trade_id))
        row = results.get_rows_by_trade_id(trade_id)
        sender_dvh = row.dvh

        results = self.receiver.blotter_search('Trade ID|is|{}'.format(trade_id))
        row = results.get_rows_by_trade_id(trade_id)
        receiver_dvh = row.dvh

        self.sender._post_actions_release_dvh(sender_dvh)
        self.receiver._post_actions_release_dvh(receiver_dvh)

        results = self.sender.blotter_search('Trade ID|is|{}'.format(trade_id))
        sender_row = results.get_rows_by_trade_id(trade_id)
        self.assertEqual(sender_row.values['Version'], '2')
        self.assertEqual(sender_row.values['Booking State'], 'Released')
        self.assertEqual(sender_row.values['Contract State'], 'Exercised')

        self.row = [regime, 'Full Exercise', trade.trade_data['product'], self.sender.username, self.receiver.username,
                    trade_id, 'NA']


    @gen_curried_tests(case=cases)
    def test_partial_outgoing_novation_can_be_performed_on_released_trade(self, case):
        #Partial Novation workflow for CFTC+HKMA+JFSA+CAN+ASIC+MAS+EMIR regimes

        regime, self.sender_le, self.receiver_le, self.incoming_le= case
        trade = AddressedTrade('test/trades/IRS.txt', self.sender_le, self.receiver_le)
        trade.update('Template Selection', 'Main', 'Currency', 'USD')

        trade_id = released_trade_id('direct', self.sender, self.receiver, trade.json())

        values = [{'page': 'Novation Confirmation', 'field': 'Notional', 'value': '0.5M'}]

        nov_deal_id = self.sender.novate_outgoing_deal_id(trade_id, 1, 'Partial', self.incoming.participant.name,
                                                          self.incoming.user.long_name,
                                                          self.incoming_le,
                                                          self.receiver.participant.name,
                                                          self.receiver.user.long_name, values)

        new_novation_deal_id = self.incoming.get_new_novated_deal_id(nov_deal_id)

        self.receiver.pickup_new_novated_trade_id(new_novation_deal_id)
        self.incoming.pickup_new_novated_trade_id(new_novation_deal_id)

        self.receiver.affirm_picked_up_new_novated_trade_id(new_novation_deal_id)
        self.incoming.affirm_picked_up_new_novated_trade_id(new_novation_deal_id)

        self.incoming.release_affirmed_new_novated_trade_id(new_novation_deal_id)
        self.receiver.release_affirmed_new_novated_trade_id(new_novation_deal_id)
        self.sender.release_affirmed_novated_trade_id(trade_id)

        results = self.sender.blotter_search("Trade ID|is|{t}".format(t=new_novation_deal_id))
        self.assertEqual(len(results.rows), 0)

        results = self.sender.wait_for_blotter_search('Trade ID|is|{t}'.format(t=trade_id),
                                                      Row(values={'Version': '2'}))

        self.assertEqual(len(results.rows), 2)
        self.assertEqual(results.rows[0].values['Version'], '2')
        self.assertEqual(results.rows[0].values['Booking State'], 'Released')
        self.assertEqual(results.rows[0].values['Contract State'], 'Novated-Partial')
        self.assertEqual(results.rows[1].values['Version'], '1')
        self.assertEqual(results.rows[1].values['Booking State'], 'Released')
        self.assertEqual(results.rows[1].values['Contract State'], 'New')

        # Test for checking history of Novated Trade

        results = self.receiver.wait_for_blotter_search('Trade ID|is|{t}'.format(t=trade_id),
                                                        Row(values={'Version': '2'}))

        self.assertEqual(len(results.rows), 2)
        self.assertEqual(results.rows[0].values['Version'], '2')
        self.assertEqual(results.rows[0].values['Booking State'], 'Released')
        self.assertEqual(results.rows[0].values['Contract State'], 'Novated-Partial')
        self.assertEqual(results.rows[1].values['Version'], '1')
        self.assertEqual(results.rows[1].values['Booking State'], 'Released')
        self.assertEqual(results.rows[1].values['Contract State'], 'New')

        results = self.receiver.blotter_search("Trade ID|is|{t}".format(t=new_novation_deal_id))
        self.assertEqual(len(results.rows), 1)
        self.assertEqual(results.rows[0].values['Version'], '1')
        self.assertEqual(results.rows[0].values['Booking State'], 'Released')
        self.assertEqual(results.rows[0].values['Contract State'], 'New-Novated')

        results = self.incoming.blotter_search("Trade ID|is|{t}".format(t=new_novation_deal_id))
        self.assertEqual(len(results.rows), 1)
        self.assertEqual(results.rows[0].values['Version'], '1')
        self.assertEqual(results.rows[0].values['Booking State'], 'Released')
        self.assertEqual(results.rows[0].values['Contract State'], 'New-Novated')

        self.row = [regime, 'Partial Novation', trade.trade_data['product'], self.sender.username, self.receiver.username,
                    trade_id, new_novation_deal_id]


    @gen_curried_tests(case=cases)
    def test_onestep_allocation(self, case):
        """Test 1 step allocation workflow for CFTC+JFSA+CAN+ASIC+MAS+EMIR regimes """

        regime, self.sender_le, self.receiver_le, self.incoming_le = case
        trade = AddressedTrade('test/trades/Generic_Rates.txt', self.sender_le, self.receiver_le)
        trade.append("LFDT", "Main", "Reportable Price Type", "Price")
        trade.append("LFDT", "Main", "Reportable Price", "10000")
        # Adding allocation values
        trade.append("LFDT", 'Allocation', "Allocated", "true")
        trade.append("LFDT", 'Allocation', "Add Row", "_button_clicked_")
        trade.append("LFDT", 'Allocation', "Allocation Grid A", "2:1:40")

        if regime == 'Others':
            trade.append("LFDT", "DF Reporting", "DF Within Jurisdiction", "true")

        trade_id = released_trade_id('direct', self.sender, self.receiver, trade.json())
        allocation_ids = self.sender.get_released_allocation_ids(trade_id, 2)
        results = self.receiver.blotter_search('Trade ID|is Allocation ID|{t}'.format(t=trade_id))
        self.assertEqual(len(results.rows), 2)
        self.assertEqual(results.rows[0].values['Booking State'], 'Released')
        self.assertEqual(results.rows[0].values['Contract State'], 'New-Allocation')

        self.row = [regime, '1 step allocation', trade.trade_data['product'], self.sender.username, self.receiver.username,
                    trade_id, str(allocation_ids)]


    @gen_curried_tests(case=cases)
    def test_error_correction_for_generic_product_rates(self, case):
        #Error Correction workflow for CFTC+JFSA+CAN+ASIC+MAS+EMIR regimes

        regime, self.sender_le, self.receiver_le, self.incoming_le = case
        trade = AddressedTrade('test/trades/Generic_Rates.txt', self.sender_le, self.receiver_le)
        trade.append("LFDT", "Main", "Reportable Price Type", "Price")
        trade.append("LFDT", "Main", "Reportable Price", "10000")
        if regime == 'Others':
            trade.append("LFDT", "DF Reporting", "DF Within Jurisdiction", "true")
        trade_id = released_trade_id('direct', self.sender, self.receiver, trade.json())

        values = [{'page': 'Main', 'field': "Notional", 'value': "2000000.00"},
                  {'page': 'Main', 'field': "Termination Date", 'value': "10 Sep 2019"}
                  ]

        released_biamended_deal(self.sender, self.receiver, trade_id, 1, 'Error Correction', values)

        results = self.sender.blotter_search('Trade ID|is|{t}'.format(t=trade_id))
        row = results.get_rows_by_trade_id(trade_id)

        self.assertEqual(row.values['Contract State'], 'Amended')

        self.assertEqual(self.sender.compose_window_control(row.dvh, 'LFDT', 'Main', 'Notional').v, '2M')
        self.assertEqual(self.sender.compose_window_control(row.dvh, 'LFDT', 'Main', 'Termination Date').v, '2019/09/10')

        self.row = [regime, 'Error Correction', trade.trade_data['product'], self.sender.username,self.receiver.username,
                    trade_id, 'NA']


    @gen_curried_tests(case=cases)
    def test_biamend_exit_workflow(self, case):
        """biamend exit workflow for CFTC+JFSA+CAN+ASIC+MAS+EMIR regimes"""

        regime, self.sender_le, self.receiver_le, self.incoming_le = case
        trade = AddressedTrade('test/trades/Generic_Rates.txt', self.sender_le, self.receiver_le)
        trade.append("LFDT", "Main", "Reportable Price Type", "Price")
        trade.append("LFDT", "Main", "Reportable Price", "10000")
        if regime == 'Others':
            trade.append("LFDT", "DF Reporting", "DF Within Jurisdiction", "true")
        trade_id = released_trade_id('direct', self.sender, self.receiver, trade.json())
        values = [
            {'page': "Processing", 'field': "Exit Reason", 'value': "exit reason please"}
        ]
        released_biamended_deal(self.sender, self.receiver, trade_id, 1, 'Exit', values)

        results = self.sender.blotter_search('Trade ID|is|{t}'.format(t=trade_id))
        row = results.get_rows_by_trade_id(trade_id)
        self.assertEqual(row.values['Contract State'], 'Exit')

        self.assertEqual(self.sender.compose_window_control(row.dvh, 'LFDT', 'Processing', 'Exit Reason').v,
                         'exit reason please')

        self.row = [regime, 'Exit', trade.trade_data['product'], self.sender.username, self.receiver.username, trade_id, 'NA']


    @gen_curried_tests(case=cases)
    def test_trade_Inc_PTE_Amendment(self, case):
        """Increase PTE  and Increase Amendment workflow for CFTC+ASIC+MAS+EMIR regimes """

        regime, self.sender_le, self.receiver_le, self.incoming_le = case
        trade = AddressedTrade('test/trades/EIS.txt', self.sender_le, self.receiver_le)
        if regime == 'Others':
            trade.append("LFDT", "DF Reporting", "DF Within Jurisdiction", "true")
        trade_id = released_trade_id('direct', self.sender, self.receiver, trade.json())
        results = self.sender.blotter_search('Trade ID|is|{t}'.format(t=trade_id))
        row = results.get_rows_by_trade_id(trade_id)
        dvh = self.sender.compose_pte_dvh_action(row.dvh, 'biamend')
        self.sender.patch_trade_control(dvh, 'Amendment', 'Main', 'Amendment Reason', 'Increase')

        # Performing Increase
        self.sender.patch_trade_control(dvh, 'Amendment', 'Main', 'OK', '_button_clicked_')
        self.sender.patch_trade_control(dvh, 'LFDT', 'Increase/Termination', 'IncTerm Number Of Shares', '4')
        self.sender.patch_trade_control(dvh, 'LFDT', 'Increase/Termination', 'IncTerm Initial Price', '5155')
        self.sender.compose_trade_action_affirm(dvh)
        results = self.sender.blotter_search('Trade ID|is|{t}'.format(t=trade_id))
        row = results.get_rows_by_trade_id(trade_id)
        self.assertEqual(row.values['Contract State'], 'New')
        self.assertEqual(row.values['Booking State'], 'Released')
        results = self.sender.blotter_search('Trade ID|is Base Trade ID|{t}'.format(t=trade_id))

        row1 = results.get_row(PendingAmended())
        new_trade_id = row1.values['Trade ID']
        row = self.receiver.wait_for_row('Amendments', AmendedNewTradeID(new_trade_id))

        self.sender.wait_for_row('Active Deals', AmendedWithNewTradeIDSender(new_trade_id))
        self.receiver._post_actions_affirm_dvh(row.dvh)
        self.receiver.wait_until_row_is_removed('Amendments', AmendedNewTradeID(new_trade_id))
        self.assertEqual(self.sender.compose_window_control(row1.dvh, 'LFDT', 'Main', 'Number Of Shares').v, '504')
        self.sender.release_amended_trade_id(new_trade_id)
        self.receiver.release_amended_trade_id(new_trade_id)
        results = self.sender.blotter_search('Trade ID|is|{t}'.format(t=new_trade_id))
        self.assertEqual(len(results.rows), 1)

        self.assertEqual(results.rows[0].values['Booking State'], 'Released')
        self.assertEqual(results.rows[0].values['Contract State'], 'Amended')

        self.row_1 = [regime, 'Increase', trade.trade_data['product'], self.sender.username, self.receiver.username, trade_id,
                      new_trade_id]

        results = self.sender.blotter_search('Trade ID|is|{t}'.format(t=trade_id))
        self.assertEqual(len(results.rows), 2)
        row = results.get_rows_by_trade_id_and_version(trade_id, 2)
        self.assertEqual(row.values['Contract State'], 'Amended')
        dvh = self.sender.compose_pte_dvh_action(row.dvh, 'biamend')

        # Performing Increase Amendment
        self.sender.patch_trade_control(dvh, 'Amendment', 'Main', 'Amendment Reason', 'Position Change Amendment')
        self.sender.patch_trade_control(dvh, 'Amendment', 'Main', 'OK', '_button_clicked_')
        self.sender.patch_trade_control(dvh, 'LFDT', 'Amendment History', 'PCH Edit', '_button_clicked_')
        self.sender.patch_trade_control(dvh, 'LFDT', 'Amendment History', 'IncTerm Number Of Shares', '5')

        self.sender.compose_trade_action_affirm(dvh)
        results = self.sender.blotter_search('Trade ID|is|{t}'.format(t=trade_id))
        row = results.get_rows_by_trade_id(trade_id)
        self.assertEqual(row.values['Contract State'], 'Amended')
        self.assertEqual(row.values['Booking State'], 'Released')
        results = self.sender.blotter_search('Trade ID|is Base Trade ID|{t}'.format(t=trade_id))

        row1 = results.get_row(PendingAmended())
        new_trade_id = row1.values['Trade ID']
        row = self.receiver.wait_for_row('Amendments', AmendedNewTradeID(new_trade_id))

        self.sender.wait_for_row('Active Deals', AmendedWithNewTradeIDSender(new_trade_id))
        self.receiver._post_actions_affirm_dvh(row.dvh)
        self.receiver.wait_until_row_is_removed('Amendments', AmendedNewTradeID(new_trade_id))
        self.assertEqual(self.sender.compose_window_control(row1.dvh, 'LFDT', 'Main', 'Number Of Shares').v, '505')
        self.sender.release_amended_trade_id(new_trade_id)
        self.receiver.release_amended_trade_id(new_trade_id)
        time.sleep(30)
        results = self.sender.blotter_search('Trade ID|is|{t}'.format(t=trade_id))
        self.assertEqual(len(results.rows), 3)

        self.assertEqual(results.rows[0].values['Booking State'], 'Released')
        self.assertEqual(results.rows[0].values['Contract State'], 'Amended')

        self.row = [regime, 'Increase Amendment', trade.trade_data['product'], self.sender.username, self.receiver.username, trade_id,
                    new_trade_id]


    @gen_curried_tests(case=cases)
    def test_KnockIn_EIO_BarrierOption(self, case):
        """Test Knock In EIO Barrier Option for CFTC+ASIC+MAS+EMIR regimes """

        regime, self.sender_le, self.receiver_le, self.incoming_le = case
        trade = AddressedTrade('test/trades/EIO.txt', self.sender_le, self.receiver_le)
        if regime == 'Others':
            trade.append("LFDT", "DF Reporting", "DF Within Jurisdiction", "true")
        trade = trade.json()
        # Start composing a new trade
        dvh = self.sender.compose_type('direct')
        dvh = self.sender.compose_address(dvh, 'sideA', self.receiver.participant.name, self.receiver.user.long_name)
        dvh = self.sender.compose_trade_product(dvh, trade['product'])
        self.sender.patch_trade_controls(dvh, 'Template Selection', trade)
        dvh = self.sender.compose_trade_action_next(dvh)

        self.sender.patch_trade_controls(dvh, 'LFDT', trade)
        self.sender.patch_trade_control(dvh, 'LFDT', 'Barrier Option', 'Barrier Type', 'Knock In')
        self.sender.patch_trade_control(dvh, 'LFDT', 'Barrier Option', 'Knock In Event', 'Standard')
        self.sender.patch_trade_control(dvh, 'LFDT', 'Barrier Option', 'Knock In Price', '550')
        self.sender.patch_trade_control(dvh, 'LFDT', 'Barrier Option', 'Knock In Valuation Time', 'Continuous Observation')

        # Taking te deal to released state from both sides
        self.sender.compose_trade_action_affirm(dvh)
        row = self.sender.wait_for_row('Active Deals', Row(dvh=dvh))
        trade_id = row.trade_id()
        self.receiver.pickup_new_trade_id(trade_id)
        self.receiver.affirm_picked_up_trade_id(trade_id)
        self.receiver.release_new_trade_id(trade_id)
        self.sender.release_new_trade_id(trade_id)

        #Perform Knock-In PTE
        results = self.sender.blotter_search('Trade ID|is|{t}'.format(t=trade_id))
        row = results.get_rows_by_trade_id(trade_id)
        dvh = self.sender.compose_pte_dvh_action(row.dvh, 'biamend')
        self.sender.patch_trade_control(dvh, 'Amendment', 'Main', 'Amendment Reason', 'Knock In')
        self.sender.patch_trade_control(dvh, 'Amendment', 'Main', 'OK', '_button_clicked_')
        self.sender.patch_trade_control(dvh, 'LFDT', 'Barrier Option', 'Knock In Observation Date', self.extended_date(1))
        self.sender.compose_trade_action_affirm(dvh)
        #self.sender.wait_for_row('Active Deals', DoneAmended(trade_id))
        self.sender.release_amended_trade_id(trade_id)

        results = self.sender.blotter_search('Trade ID|is|{t}'.format(t=trade_id))
        row = results.get_rows_by_trade_id_and_version(trade_id, 2)
        self.assertEqual(row.values['Contract State'], 'Amended')
        self.assertEqual(row.values['Booking State'], 'Released')
        self.sender.get_deal_details(row.dvh, 'Blotter')
        self.assertEqual(self.sender.deal_details_control(row.dvh, 'LFDT', 'Barrier Option', 'Knock In Observation Date').v,
                         self.extended_date(1))

        self.row = [regime, 'KnockIn', trade['product'], self.sender.username, self.receiver.username, trade_id, 'NA']

    @gen_curried_tests(case=cases)
    def test_KnockOut_ESO_BarrierOption(self, case):
        """Knock Out workflow for CFTC+ASIC+MAS+EMIR regimes """

        regime, self.sender_le, self.receiver_le, self.incoming_le = case
        trade = AddressedTrade('test/trades/ESO.txt', self.sender_le, self.receiver_le)
        if regime == 'Others':
            trade.append("LFDT", "DF Reporting", "DF Within Jurisdiction", "true")
        trade = trade.json()
        # Start composing a new trade
        dvh = self.sender.compose_type('direct')
        dvh = self.sender.compose_address(dvh, 'sideA', self.receiver.participant.name, self.receiver.user.long_name)
        dvh = self.sender.compose_trade_product(dvh, trade['product'])
        self.sender.patch_trade_controls(dvh, 'Template Selection', trade)
        dvh = self.sender.compose_trade_action_next(dvh)

        self.sender.patch_trade_controls(dvh, 'LFDT', trade)
        self.sender.patch_trade_control(dvh, 'LFDT', 'Barrier Option', 'Barrier Type', 'Knock Out')
        self.sender.patch_trade_control(dvh, 'LFDT', 'Barrier Option', 'KO Event', 'Standard')
        self.sender.patch_trade_control(dvh, 'LFDT', 'Barrier Option', 'Knock Out Price', '500')
        self.sender.patch_trade_control(dvh, 'LFDT', 'Barrier Option', 'Knock Out Valuation Time', 'Continuous Observation')

        # Taking te deal to released state from both sides
        self.sender.compose_trade_action_affirm(dvh)
        row = self.sender.wait_for_row('Active Deals', Row(dvh=dvh))
        trade_id = row.trade_id()
        self.receiver.pickup_new_trade_id(trade_id)
        self.receiver.affirm_picked_up_trade_id(trade_id)
        self.receiver.release_new_trade_id(trade_id)
        self.sender.release_new_trade_id(trade_id)

        # Perform Knock-In PTE
        results = self.sender.blotter_search('Trade ID|is|{t}'.format(t=trade_id))
        row = results.get_rows_by_trade_id(trade_id)
        dvh = self.sender.compose_pte_dvh_action(row.dvh, 'biamend')
        self.sender.patch_trade_control(dvh, 'Amendment', 'Main', 'Amendment Reason', 'Knock Out')
        self.sender.patch_trade_control(dvh, 'Amendment', 'Main', 'OK', '_button_clicked_')
        self.sender.patch_trade_control(dvh, 'LFDT', 'Barrier Option', 'Knock Out Observation Date',
                                        self.extended_date(1))
        self.sender.compose_trade_action_affirm(dvh)
        self.sender.release_cancelled_trade_id(trade_id)

        results = self.sender.blotter_search('Trade ID|is|{t}'.format(t=trade_id))
        row = results.get_rows_by_trade_id_and_version(trade_id, 2)
        self.assertEqual(row.values['Contract State'], 'Cancelled')
        self.assertEqual(row.values['Booking State'], 'Released')
        self.sender.get_deal_details(row.dvh, 'Blotter')
        self.assertEqual(self.sender.deal_details_control(row.dvh, 'LFDT', 'Barrier Option', 'Knock Out Observation Date').v,
            self.extended_date(1))

        self.row = [regime, 'KnockOut', trade['product'], self.sender.username, self.receiver.username, trade_id, 'NA']


    @gen_curried_tests(case=cases)
    def test_KnockOut_Accumulator(self, case):
        """KnockOut Accumulator workflow for CFTC+ASIC+MAS+EMIR regimes"""

        regime, self.sender_le, self.receiver_le, self.incoming_le = case
        trade = AddressedTrade('test/trades/Equity_Accumulator.txt', self.sender_le, self.receiver_le)
        trade.update('Template Selection', 'Main', 'Equity Panel:Main|Equity Name', 'ex')
        trade.append('LFDT', 'Main', 'Knock Out Commencement Date', self.extended_date(0))
        if regime == 'Others':
            trade.append("LFDT", "DF Reporting", "DF Within Jurisdiction", "true")
        trade_id = released_trade_id('direct', self.sender, self.receiver, trade.json())

        #Perform Knock-Out
        results = self.sender.blotter_search('Trade ID|is|{t}'.format(t=trade_id))
        row = results.get_rows_by_trade_id(trade_id)
        dvh = self.sender.compose_pte_dvh_action(row.dvh, 'knockout')
        self.sender.patch_trade_control(dvh, 'LFDT', 'Knock Out', 'Total Number of Shares','25')
        self.sender.compose_trade_action_affirm(dvh)
        self.sender.release_cancelled_trade_id(trade_id)
        results = self.sender.blotter_search('Trade ID|is|{t}'.format(t=trade_id))
        row = results.get_rows_by_trade_id_and_version(trade_id, 2)
        self.assertEqual(row.values['Contract State'], 'Cancelled')
        self.assertEqual(row.values['Booking State'], 'Released')
        self.sender.get_deal_details(row.dvh, 'Blotter')
        self.assertEqual(self.sender.deal_details_control(row.dvh, 'LFDT', 'Knock Out', 'Total Number of Shares').v,'25')

        self.row = [regime, 'KnockOut', trade.trade_data['product'], self.sender.username, self.receiver.username, trade_id, 'NA']

if __name__ == '__main__':
    TestProgramEx()