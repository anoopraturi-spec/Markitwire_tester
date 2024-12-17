from pyrest.api import TestCase, released_trade_id, composed_trade_id, released_biamended_deal, \
    released_brokered_broker_id, released_cancelled_deal
from test_common import *
from pyrest.trade_data import AddressedPrimeBrokerTrade, AddressedTrade,create_two_nearly_matching_trades, \
    AddressedBrokerTrade
from pyrest.tc_web_client.row import Row, DoneNew, NewMatchPending,DoneSingleSided, NewMatchReleased,\
NewMatchNotPickedUp,PendingAmended, AmendedWithNewTradeIDSender,AmendedNewTradeID, SubmittedExit, Exit,\
PendingCancelMatch, CancelledNewTradeID, CancelledWithNewTradeIDSender, PickedUpAmended, DoneAmended
from pyapi.swxml import  GetValue
import random
import os
import csv
from pyrest.tc_web_client.row import NewNovated, Novated, CancelledReleased,Amended, DoneNewPrimeBrokered,\
SubmittedNewPrimeBrokered, PrimeBrokered, AgreedPrimeBrokered, AmendedPick, DoneAmended, Exercised, ReleaseExercised,\
Allocated, SubmittedPrimeBrokered, SubmittedBroker,NewBroker,AcceptAffirmed
from datetime import datetime, timedelta, date

class TestThirdPartyViewerReporting(TestCase):
    community_id = 861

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
                                    'OneStepPhysicalExercise', 'ReceivePrimeBrokered', 'Trade.PrimeBroker',
                                    'ViewPrimeBrokered', 'Trade.Allocate'],
                    'permissions_roles': ['MatchingSubRole'],
                    'attributes': {'IndependentAmount': 'T'},
                    'bics': ['_FRS'],
                    'participant_attributes': {'Trade.Strategy': 'T', 'Receive.Strategy': 'T'},
                    'users_permissions': {'sender': ['ViewReportMessageContents'],
                                          'receiver': ['ViewReportMessageContents'],}

                    }
    sender_le = '0861BKA_FRS'
    receiver_le = '0861BKB_FRS'
    incoming_le = '0861BKC_FRS'
    row = []
    row_1 = []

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
        self.receiver.add_columns_to_folder('Blotter', 'Trade ID', 'Matching Trade ID', 'Number Of Shares',
                                            'Broker Trade ID')
        self.receiver_match.add_columns_to_folder('Blotter', 'Matching Trade ID', 'Number Of Shares')
        self.receiver_match.add_columns_to_folder('Unmatched', 'Suggest Match With', 'Booking State')
        self.receiver_match.add_columns_to_folder('Suggested Matches', 'Suggest Match With')
        self.receiver_ss = self.single_sided_user(self.users['receiver_ss'])
        self.broker = self.tc_web_logged_on(self.users['broker'])
        self.broker.add_columns_to_folder('Active Deals', 'Broker ID')
        self.broker.add_columns_to_folder('Results', 'Trade ID', 'Contract State', 'Deal Date', 'Deal Status')
        self.incoming = self.tc_web_logged_on(self.users['incoming'])

    def csv_writer(self, row, row_1=None):
        # To write to CSV file
        filename = os.path.abspath('fca_regime.csv')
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


    @gen_curried_tests(trade=['test/trades/IRS.txt',
                              'test/trades/GP.txt',
                              'test/trades/CDSMaster.txt'
                              ])
    def test_directdeal_workflow(self, trade):
        """Test for new deal workflow for Brexit E2E workflow'"""

        trade = AddressedTrade(trade, self.sender_le, self.receiver_le)

        if trade.trade_data['product'] == 'Generic Product':
            trade.append("LFDT", "Main", "Reportable Price Type", "Price")
            trade.append("LFDT", "Main", "Reportable Price", "10000")
            trade.append("LFDT", "Main", "Product ID Combo", "Credit:Index:CDX:CDXEmergingMarkets")
        trade_id = released_trade_id('direct', self.sender, self.receiver, trade.json())

        results = self.sender.blotter_search('Trade ID|is|{t}'.format(t=trade_id))
        self.assertEqual(len(results.rows), 1)
        self.assertEqual(results.rows[0].values['Booking State'], 'Released')
        self.assertEqual(results.rows[0].values['Contract State'], 'New')

        results = self.receiver.blotter_search('Trade ID|is|{t}'.format(t=trade_id))
        self.assertEqual(len(results.rows), 1)
        self.assertEqual(results.rows[0].values['Booking State'], 'Released')
        self.assertEqual(results.rows[0].values['Contract State'], 'New')

        self.row = ['ESMA|FCA', 'Direct Dealer', trade.trade_data['product'], self.sender.username,
                    self.receiver.username, trade_id, 'NA']



    @gen_curried_tests(trade=['test/trades/CCIRS_Broker.txt',
                              'test/trades/CDSIndex_RedID_Broker.txt'])
    def test_brokerdeal_workflow(self, trade):
        """Test for Broker deal workflow for Brexit E2E workflow"""

        trade = AddressedBrokerTrade(trade, self.sender_le, self.receiver_le)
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

        self.row = ['ESMA|FCA', 'Broker', trade.trade_data['product'], self.sender.username, self.receiver.username,
                    trade_id, broker_id]


    def test_compose_prime_broker_deal(self):
        """Prime Broker workflow for Brexit E2E workflow"""

        trade = AddressedPrimeBrokerTrade('test/trades/BasicSwap_PB_GBP.txt', self.sender_le, self.receiver_le,
                                          self.incoming_le, self.incoming_le)
        trade.update("Template Selection", "Main", "Currency", "USD")
        trade_id = self.sender.composed_prime_brokered_trade_id(self.receiver, self.incoming, trade.json())

        row = self.receiver.wait_for_row('Intermediated Deals', PrimeBrokered(trade_id))
        self.receiver._post_actions_affirm_dvh(row.dvh)

        row = self.incoming.wait_for_row('Intermediated Deals', AgreedPrimeBrokered(trade_id))
        self.incoming._post_actions_acceptaffirm_dvh(row.dvh)

        results = self.incoming.blotter_search('Trade ID|is|{t}'.format(t=trade_id))

        self.assertEqual(len(results.rows), 1)
        self.assertEqual(results.rows[0].values['Booking State'], 'Released')
        self.assertEqual(results.rows[0].values['Contract State'], 'PrimeBrokered')

        # incoming gets notification for
        # Sender to incoming
        # incoming to Receiver
        expected = DoneNewPrimeBrokered(trade_id, self.receiver.participant.short_name)
        row = self.incoming.wait_for_row('Active Deals', expected)
        incoming_receiver_dvh = row.dvh
        receiver_trade_id = row.trade_id()

        expected = DoneNewPrimeBrokered(trade_id, self.sender.participant.short_name)
        row = self.incoming.wait_for_row('Active Deals', expected)
        incoming_sender_dvh = row.dvh
        sender_trade_id = row.trade_id()

        # Sender gets notification for the Sender to incoming trade
        expected = DoneNewPrimeBrokered(trade_id, self.incoming.participant.short_name)
        row = self.sender.wait_for_row('Active Deals', expected)
        sender_dvh = row.dvh

        # Receiver gets notification for the incoming to Receiver trade
        expected = DoneNewPrimeBrokered(trade_id, self.incoming.participant.short_name)
        row = self.receiver.wait_for_row('Active Deals', expected)
        receiver_dvh = row.dvh

        self.sender._post_actions_release_dvh(sender_dvh)
        self.incoming._post_actions_release_dvh(incoming_sender_dvh)

        self.receiver._post_actions_release_dvh(receiver_dvh)
        self.incoming._post_actions_release_dvh(incoming_receiver_dvh)

        results = self.incoming.blotter_search('Trade ID|is|{t}'.format(t=sender_trade_id))

        self.assertEqual(len(results.rows), 1)
        self.assertEqual(results.rows[0].values['Booking State'], 'Released')
        self.assertEqual(results.rows[0].values['Contract State'], 'New-PrimeBrokered')

        results = self.incoming.blotter_search('Trade ID|is|{t}'.format(t=receiver_trade_id))

        self.assertEqual(len(results.rows), 1)
        self.assertEqual(results.rows[0].values['Booking State'], 'Released')
        self.assertEqual(results.rows[0].values['Contract State'], 'New-PrimeBrokered')

        self.row = ['ESMA|FCA', 'Prime Broker', trade.trade_data['product'], self.sender.username,
                    self.receiver.username, trade_id, 'NA']



    @gen_curried_tests(trade=['test/trades/Generic_Rates.txt',
                              'test/trades/OIS.txt'
                              ])
    def test_onestep_allocation(self, trade):
        """Test 1 step allocation workflow for Brexit E2E workflow """

        trade = AddressedTrade(trade, self.sender_le, self.receiver_le)
        if trade.product()== 'Generic Product':
            trade.append("LFDT", "Main", "Reportable Price Type", "Price")
            trade.append("LFDT", "Main", "Reportable Price", "10000")
        # Adding allocation values
        trade.append("LFDT", 'Allocation', "Allocated", "true")
        trade.append("LFDT", 'Allocation', "Add Row", "_button_clicked_")
        trade.append("LFDT", 'Allocation', "Allocation Grid A", "2:1:40")

        trade_id = released_trade_id('direct', self.sender, self.receiver, trade.json())
        allocation_ids = self.sender.get_released_allocation_ids(trade_id, 2)
        results = self.receiver.blotter_search('Trade ID|is Allocation ID|{t}'.format(t=trade_id))
        self.assertEqual(len(results.rows), 2)
        self.assertEqual(results.rows[0].values['Booking State'], 'Released')
        self.assertEqual(results.rows[0].values['Contract State'], 'New-Allocation')

        self.row = ['ESMA|FCA', '1 step allocation', trade.trade_data['product'], self.sender.username,
                    self.receiver.username, trade_id, str(allocation_ids)]


    @gen_curried_tests(trade=['test/trades/FFS.txt',
                              'test/trades/Equity_Decumulator.txt',
                              'test/trades/Index_Dividend_Swap.txt',
                              'test/trades/GP_Equity.txt'
                              ])
    def test_biamend_workflow(self,trade):
        """Test Biamend workflow for Brexit E2E workflow'"""

        trade = AddressedTrade(trade, self.sender_le, self.receiver_le)
        if trade.product()== 'Generic Product':
            trade.append("LFDT", "Main", "Reportable Price Type", "Price")
            trade.append("LFDT", "Main", "Reportable Price", "10000")
            trade.append("LFDT", "Main", "Product ID Combo", "Equity:Forward:PriceReturnBasicPerformance:Basket")
        trade_id = released_trade_id('direct', self.sender, self.receiver, trade.json())

        released_biamended_deal(self.sender, self.receiver, trade_id, 1, 'Amendment', [])

        results_send = self.sender.blotter_search('Trade ID|is|{t}'.format(t=trade_id))
        results_rec = self.receiver.blotter_search('Trade ID|is|{t}'.format(t=trade_id))

        biamended_row_send = results_send.get_rows_by_trade_id(trade_id)
        biamended_row_recv = results_rec.get_rows_by_trade_id(trade_id)

        self.assertEqual(biamended_row_send.values['Contract State'], 'Amended')
        self.assertEqual(biamended_row_recv.values['Contract State'], 'Amended')

        self.row = ['ESMA|FCA', 'Biamend', trade.trade_data['product'], self.sender.username, self.receiver.username,
                    trade_id, 'NA']


    @gen_curried_tests(trade=['test/trades/CCBS.txt',
                              'test/trades/Equity_Index_Volatility_Swap.txt'
                              ])
    def testBiAmendPartialTermination(self, trade):
        """Partial Termination workflow for Brexit E2E workflow"""

        trade = AddressedTrade(trade, self.sender_le, self.receiver_le)

        trade_id = released_trade_id('direct', self.sender, self.receiver, trade.json())
        values = [
            {'page': 'Main', 'field': "Notional", 'value': "2000,000.00"}
        ]
        if trade.trade_data['product'] == 'Equity Index Volatility Swap':
            results = self.sender.blotter_search('Trade ID|is|{t}'.format(t=trade_id))
            row = results.get_rows_by_trade_id(trade_id)
            dvh = self.sender.compose_pte_dvh_action(row.dvh, 'biamend')
            self.sender.patch_trade_control(dvh, 'Amendment', 'Main', 'Amendment Reason', 'Termination')
            self.sender.patch_trade_control(dvh, 'Amendment', 'Main', 'Termination Type', 'Partial')
            self.sender.patch_trade_control(dvh, 'Amendment', 'Main', 'OK', '_button_clicked_')
            self.sender.patch_trade_control(dvh, "LFDT", "Termination", "Termination Vega Decrease", "20")
            self.sender.patch_trade_control(dvh, "LFDT", "Termination", "Termination Direction A", "Pay")
            self.sender.patch_trade_control(dvh, "LFDT", "Termination", "Termination Premium", "100")
            self.sender.compose_trade_action_affirm(dvh)
            self.receiver.affirm_amended_trade_id(trade_id)
            self.sender.release_amended_trade_id(trade_id)
            self.receiver.release_amended_trade_id(trade_id)
            results = self.sender.blotter_search('Trade ID|is|{t}'.format(t=trade_id))
            row = results.get_rows_by_trade_id(trade_id)
            self.assertEqual(row.values['Contract State'], 'Amended')
            self.assertEqual(self.sender.compose_window_control(row.dvh, 'LFDT', 'Main', 'Vega Notional').v, '3.00')
        else:
            released_biamended_deal(self.sender, self.receiver, trade_id, 1, 'Partial Termination', values)

            results = self.sender.blotter_search('Trade ID|is|{t}'.format(t=trade_id))
            row = results.get_rows_by_trade_id(trade_id)
            self.assertEqual(row.values['Contract State'], 'Amended')
            self.assertEqual(self.sender.compose_window_control(row.dvh, 'LFDT', 'Main', 'Notional').v, '2M')

        self.row = ['ESMA|FCA', 'Partial Termination', trade.trade_data['product'], self.sender.username,
                    self.receiver.username, trade_id, 'NA']


    def test_error_correction(self):
        """Test Error correction workflow for Brexit E2E workflow"""

        trade = AddressedTrade('test/trades/ZCInflationSwap.txt', self.sender_le, self.receiver_le)
        trade.update('Template Selection', 'Main', 'Currency', 'USD')

        trade_id = released_trade_id('direct', self.sender, self.receiver, trade.json())

        released_biamended_deal(self.sender, self.receiver, trade_id, 1, 'Error Correction', [])

        results_send = self.sender.blotter_search('Trade ID|is|{t}'.format(t=trade_id))
        results_rec = self.receiver.blotter_search('Trade ID|is|{t}'.format(t=trade_id))

        biamended_row_send = results_send.get_rows_by_trade_id(trade_id)
        biamended_row_recv = results_rec.get_rows_by_trade_id(trade_id)

        self.assertEqual(biamended_row_send.values['Contract State'], 'Amended')
        self.assertEqual(biamended_row_recv.values['Contract State'], 'Amended')

        self.row = ['ESMA|FCA', 'Error Correction', trade.trade_data['product'], self.sender.username, self.receiver.username,
                    trade_id, 'NA']


    def test_exercise_swaption_physical(self):
        """Swaption Physical Exercise for Brexit E2E workflow"""

        trade = AddressedTrade('test/trades/Swaption.txt', self.sender_le, self.receiver_le)
        trade.update('Template Selection', 'Main', 'Currency', 'USD')
        # update trade to physical auto
        trade.update("LFDT", "Main", "Option Settlement", "Physical")
        trade.update("LFDT", "Option Exercise", "Option Automatic Exercise", "true")
        trade_id = released_trade_id('direct', self.sender, self.receiver, trade.json())
        dvh = self.sender.compose_pte_exercise(trade_id, self.receiver, [])
        self.sender.compose_trade_action_affirm(dvh)
        self.receiver.pickup_exercised_physical_trade_id(trade_id)

        self.receiver.affirm_picked_up_exercised_physical_trade_id(trade_id)
        self.receiver.release_exercised_physical_trade_id(trade_id)
        self.sender.release_exercised_physical_trade_id(trade_id)

        # get and check new IRS trade
        self.sender.get_notifications()
        results = self.sender.blotter_search('Activity Date|today~' +
                                             'Contract State|New~' +
                                             'Product Type|IRS~' +
                                             'Trader|{trader}'.format(trader=self.sender.user.long_name))
        found_trades = [row['Trade ID'] for row in results.get_rows() if row['Trade ID'] > trade_id]
        assert len(found_trades) == 1
        row = results.get_rows_by_trade_id(found_trades[0])
        self.assertEqual(self.sender.compose_window_control(row.dvh, 'LFDT', 'Processing', 'Parent Application ID').v,
                         trade_id)
        self.assertEqual(row.values['Booking State'], 'Released')

        self.row = ['ESMA|FCA', 'Swaption Exercise Physical', trade.trade_data['product'], self.sender.username, self.receiver.username, trade_id,
                    str(found_trades[0])]



    def test_partial_outgoing_novation_can_be_performed_on_released_trade(self):
        # Partial Novation workflow for Brexit E2E workflow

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

        self.row = ['ESMA|FCA', 'Partial Novation', trade.trade_data['product'], self.sender.username, self.receiver.username,
                    trade_id, new_novation_deal_id]


    def test_biamend_exit_workflow(self):
        """biamend exit workflow for Brexit E2E workflow"""

        trade = AddressedTrade('test/trades/CapFloor.txt', self.sender_le, self.receiver_le)
        trade.update("Template Selection", "Main", "Currency", "USD")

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

        self.row = ['ESMA|FCA', 'Exit', trade.trade_data['product'], self.sender.username, self.receiver.username,
                    trade_id, 'NA']



    def test_trader_cancel_workflow_booked_in_error(self):
        """Cancel Book in Error workflow for Brexit E2E workflow"""

        trade = AddressedTrade('test/trades/IRS.txt', self.sender_le, self.receiver_le)
        trade.update('Template Selection', 'Main', 'Currency', 'USD')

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

        self.row = ['ESMA|FCA', 'Booked in Error', trade.trade_data['product'], self.sender.username, self.receiver.username,
                    trade_id, 'NA']


    def test_trade_Inc_PTE_Amendment(self):
        """Increase PTE  and Increase Amendment workflow for Brexit E2E workflow """

        trade = AddressedTrade('test/trades/EIS.txt', self.sender_le, self.receiver_le)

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

        self.row_1 = ['ESMA', 'Increase', trade.trade_data['product'], self.sender.username, self.receiver.username,
                      trade_id,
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

        self.row = ['ESMA|FCA', 'Increase Amendment', trade.trade_data['product'], self.sender.username,
                    self.receiver.username, trade_id,
                    new_trade_id]


    def test_bilateral_amendment_corporate_action_workflow(self):
        """"Corporate Action and Corporate Action Amendment workflows for Brexit E2E workflow"""

        trade = AddressedTrade('test/trades/ESS.txt', self.sender_le, self.receiver_le)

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
        self.row_1 = ['ESMA', 'Corporate Action', trade.trade_data['product'], self.sender.username,
                      self.receiver.username,
                      trade_id, new_trade_id]
        # Corporate Biamend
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
        self.assertEqual(
            self.sender.compose_window_control(row1.dvh, 'LFDT', 'Amendment History', 'CorpAct Number Of Shares').v,
            '20')
        self.sender.release_amended_trade_id(new_trade_id)
        self.receiver.release_amended_trade_id(new_trade_id)

        self.row = ['ESMA|FCA', 'Corporate Action Amendment', trade.trade_data['product'], self.sender.username,
                    self.receiver.username, trade_id, new_trade_id]


    def test_partial_exercise(self):
        """Partial Exercise Workflow for Brexit E2E workflow"""

        trade = AddressedTrade('test/trades/EIO_Europe.txt', self.sender_le, self.receiver_le)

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

        self.row = ['ESMA|FCA', 'Partial Exercise', trade.trade_data['product'], self.sender.username, self.receiver.username,
                    trade_id, 'NA']



    def test_trader_exercise_full_eso_american(self):
        # Full exercise workflow for Brexit E2E workflow

        trade = AddressedTrade('test/trades/ESO_American.txt', self.sender_le, self.receiver_le)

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

        self.assertEqual(self.receiver.compose_window_control(row.dvh, 'LFDT', 'Exercise', 'Exercise Price').v,
                         '200.00'
                         )
        self.assertEqual(
            self.receiver.compose_window_control(row.dvh, 'LFDT', 'Exercise', 'Exercise Price Currency').v,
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

        self.row = ['ESMA|FCA', 'Full Exercise', trade.trade_data['product'], self.sender.username, self.receiver.username,
                    trade_id, 'NA']



    def test_KnockIn_EIO_BarrierOption(self):
        """Test Knock In EIO Barrier Option for Brexit E2E workflow"""

        trade = AddressedTrade('test/trades/EIO.txt', self.sender_le, self.receiver_le).json()

        # Start composing a new trade
        dvh = self.sender.compose_type('direct')
        dvh = self.sender.compose_address(dvh, 'sideA', self.receiver.participant.name,
                                          self.receiver.user.long_name)
        dvh = self.sender.compose_trade_product(dvh, trade['product'])
        self.sender.patch_trade_controls(dvh, 'Template Selection', trade)
        dvh = self.sender.compose_trade_action_next(dvh)

        self.sender.patch_trade_controls(dvh, 'LFDT', trade)
        self.sender.patch_trade_control(dvh, 'LFDT', 'Barrier Option', 'Barrier Type', 'Knock In')
        self.sender.patch_trade_control(dvh, 'LFDT', 'Barrier Option', 'Knock In Event', 'Standard')
        self.sender.patch_trade_control(dvh, 'LFDT', 'Barrier Option', 'Knock In Price', '550')
        self.sender.patch_trade_control(dvh, 'LFDT', 'Barrier Option', 'Knock In Valuation Time',
                                        'Continuous Observation')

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
        self.sender.patch_trade_control(dvh, 'Amendment', 'Main', 'Amendment Reason', 'Knock In')
        self.sender.patch_trade_control(dvh, 'Amendment', 'Main', 'OK', '_button_clicked_')
        self.sender.patch_trade_control(dvh, 'LFDT', 'Barrier Option', 'Knock In Observation Date',
                                        self.extended_date(1))
        self.sender.compose_trade_action_affirm(dvh)
        # self.sender.wait_for_row('Active Deals', DoneAmended(trade_id))
        self.sender.release_amended_trade_id(trade_id)

        results = self.sender.blotter_search('Trade ID|is|{t}'.format(t=trade_id))
        row = results.get_rows_by_trade_id_and_version(trade_id, 2)
        self.assertEqual(row.values['Contract State'], 'Amended')
        self.assertEqual(row.values['Booking State'], 'Released')
        self.sender.get_deal_details(row.dvh, 'Blotter')
        self.assertEqual(self.sender.deal_details_control(row.dvh, 'LFDT', 'Barrier Option', 'Knock In Observation Date').v,
                        self.extended_date(1))

        self.row = ['ESMA|FCA', 'KnockIn', trade['product'], self.sender.username, self.receiver.username, trade_id,
                    'NA']



    def test_KnockOut_ESO_BarrierOption(self):
        """Knock Out workflow for Brexit E2E workflow"""

        trade = AddressedTrade('test/trades/ESO.txt', self.sender_le, self.receiver_le).json()

        # Start composing a new trade
        dvh = self.sender.compose_type('direct')
        dvh = self.sender.compose_address(dvh, 'sideA', self.receiver.participant.name,
                                          self.receiver.user.long_name)
        dvh = self.sender.compose_trade_product(dvh, trade['product'])
        self.sender.patch_trade_controls(dvh, 'Template Selection', trade)
        dvh = self.sender.compose_trade_action_next(dvh)

        self.sender.patch_trade_controls(dvh, 'LFDT', trade)
        self.sender.patch_trade_control(dvh, 'LFDT', 'Barrier Option', 'Barrier Type', 'Knock Out')
        self.sender.patch_trade_control(dvh, 'LFDT', 'Barrier Option', 'KO Event', 'Standard')
        self.sender.patch_trade_control(dvh, 'LFDT', 'Barrier Option', 'Knock Out Price', '500')
        self.sender.patch_trade_control(dvh, 'LFDT', 'Barrier Option', 'Knock Out Valuation Time',
                                        'Continuous Observation')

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
        self.assertEqual(
            self.sender.deal_details_control(row.dvh, 'LFDT', 'Barrier Option', 'Knock Out Observation Date').v,
            self.extended_date(1))

        self.row = ['ESMA|FCA', 'KnockOut', trade['product'], self.sender.username, self.receiver.username, trade_id,
                    'NA']



    def test_KnockOut_Accumulator(self):
        """KnockOut Accumulator workflow for Brexit E2E workflow"""

        trade = AddressedTrade('test/trades/Equity_Accumulator.txt', self.sender_le, self.receiver_le)
        trade.update('Template Selection', 'Main', 'Equity Panel:Main|Equity Name', 'ex')
        trade.append('LFDT', 'Main', 'Knock Out Commencement Date', self.extended_date(0))

        trade_id = released_trade_id('direct', self.sender, self.receiver, trade.json())

        # Perform Knock-Out
        results = self.sender.blotter_search('Trade ID|is|{t}'.format(t=trade_id))
        row = results.get_rows_by_trade_id(trade_id)
        dvh = self.sender.compose_pte_dvh_action(row.dvh, 'knockout')
        self.sender.patch_trade_control(dvh, 'LFDT', 'Knock Out', 'Total Number of Shares', '25')
        self.sender.compose_trade_action_affirm(dvh)
        self.sender.release_cancelled_trade_id(trade_id)
        results = self.sender.blotter_search('Trade ID|is|{t}'.format(t=trade_id))
        row = results.get_rows_by_trade_id_and_version(trade_id, 2)
        self.assertEqual(row.values['Contract State'], 'Cancelled')
        self.assertEqual(row.values['Booking State'], 'Released')
        self.sender.get_deal_details(row.dvh, 'Blotter')
        self.assertEqual(self.sender.deal_details_control(row.dvh, 'LFDT', 'Knock Out', 'Total Number of Shares').v,
                         '25')

        self.row = ['ESMA|FCA', 'KnockOut', trade.trade_data['product'], self.sender.username, self.receiver.username,
                    trade_id, 'NA']


    def test_matchertomatcher_workflow(self):
        """Matching workflow for Brexit E2E workflow"""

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

        self.row = ['ESMA|FCA', 'Matching', trade1.trade_data['product'], self.sender.username, self.receiver.username,
                    trade_id_1, 'NA']



    def test_cancellation(self):
        """Test cancellation workflow for Brexit E2E workflow"""

        trade = AddressedTrade('test/trades/Equity_Share_Variance_Swap.txt', self.sender_le, self.receiver_le).json()
        trade_id = released_trade_id('direct', self.sender, self.receiver, trade)

        released_cancelled_deal(self.sender, self.receiver, trade_id, 1, "")
        results = self.sender.blotter_search('Trade ID|is|{t}'.format(t=trade_id))
        row = results.get_rows_by_trade_id_and_version(trade_id, 2)

        self.assertEqual(row.values['Contract State'], 'Cancelled')
        self.assertEqual(row.values['Booking State'], 'Released')

        self.row = ['ESMA|FCA', 'Cancellation', trade['product'], self.sender.username, self.receiver.username, trade_id,
                    'NA']


    def test_bilateral_amendment_termination_workflow(self):
        """Full Termination workflow for Brexit E2E workflow"""

        trade = AddressedTrade('test/trades/ESVS_direct.txt', self.sender_le, self.receiver_le).json()
        trade_id = released_trade_id('direct', self.sender, self.receiver, trade)

        results = self.sender.blotter_search('Trade ID|is|{t}'.format(t=trade_id))
        row = results.get_rows_by_trade_id(trade_id)
        dvh = self.sender.compose_pte_dvh_action(row.dvh, 'biamend')

        self.sender.patch_trade_control(dvh, 'Amendment', 'Main', 'Amendment Reason', 'Termination')
        self.sender.patch_trade_control(dvh, 'Amendment', 'Main', 'Termination Type', 'Full')
        self.sender.patch_trade_control(dvh, 'Amendment', 'Main', 'OK', '_button_clicked_')
        self.sender.patch_trade_control(dvh, 'LFDT', 'Termination', 'Termination Direction A', 'Pay')
        self.sender.patch_trade_control(dvh, 'LFDT', 'Termination', 'Termination Premium', '100')
        self.sender.compose_trade_action_affirm(dvh)

        self.receiver.affirm_cancelled_trade_id(trade_id)
        self.sender.release_cancelled_trade_id(trade_id)
        self.receiver.release_cancelled_trade_id(trade_id)
        results = self.sender.blotter_search('Trade ID|is|{t}'.format(t=trade_id))
        row = results.get_rows_by_trade_id_and_version(trade_id, 2)
        self.assertEqual(row.values['Booking State'], 'Released')
        self.assertEqual(row.values['Contract State'], 'Cancelled')
        self.row = ['ESMA|FCA', 'Full Termination', trade['product'], self.sender.username, self.receiver.username,
                    trade_id, 'NA']



    def test_full_novation(self):
        """Test Novation workflow for Brexit E2E workflow'"""

        trade = AddressedTrade('test/trades/EIVS.txt', self.sender_le, self.receiver_le)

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

        self.row = ['ESMA|FCA', 'Novation', trade.trade_data['product'], self.sender.username, self.receiver.username,
                    trade_id, new_novation_deal_id]


    def test_2step_allocations(self):
        """Test 2 step allocation for Brexit E2E workflow"""

        trade = AddressedTrade('test/trades/FFS.txt', self.sender_le, self.receiver_le)
        trade.update("Template Selection", "Main", "Currency", "USD")
        trade.append("Template Selection", "Main", "Currency 2", "EUR")
        trade.remove("LFDT", "Main", "Notional 2", "5M")
        trade_id = released_trade_id('direct', self.sender, self.receiver, trade.json())
        print trade_id
        dvh = self.sender.compose_post_trade_event(trade_id,
                                                   1,
                                                   'biamend',
                                                   'Amendment',
                                                   self.receiver.participant.name,
                                                   self.receiver.user.long_name,
                                                   [])

        self.sender.allocation_allocated_true(dvh)
        self.sender.allocation_add_row(dvh)
        self.sender.allocation_set_value(dvh, 'A', 1, "Not'l %", 40)

        self.sender.compose_trade_action_affirm(dvh)

        self.receiver.affirm_amended_trade_id(trade_id)
        self.sender.release_amended_trade_id(trade_id)
        self.receiver.release_amended_trade_id(trade_id)

        search = 'Trade ID|is in the list|{t}~Contract State|Allocated~Booking State|is|Released'.format(t=trade_id)

        results = self.sender.wait_for_blotter_search(search, Allocated(trade_id))

        grid = self.sender.compose_window_grid(results.rows[0].dvh, 'LFDT', 'Allocation', 'Allocation Grid A')
        self.assertEqual(grid.displayed_value(0, 'Notional 1'), '5400000')
        self.assertEqual(grid.displayed_value(1, 'Notional 1'), '3600000')

        self.row = ['ESMA|FCA', 'Allocation', trade.trade_data['product'], self.sender.username, self.receiver.username, trade_id,
                    'NA']



    def test_pb_2_step_workflow(self):
        """Test 2 step PB for Brexit E2E workflow"""

        trade = AddressedTrade('test/trades/FRA.txt', self.sender_le, self.receiver_le)
        trade.update("Template Selection", "Main", "Currency", "USD")

        trade_id = released_trade_id('direct', self.sender, self.receiver, trade.json())
        results = self.sender.blotter_search('Trade ID|is|{t}'.format(t=trade_id))
        row = results.get_rows_by_trade_id(trade_id)
        dvh = self.sender.compose_pte_prime_brokered(row.dvh, self.receiver.participant.name,
                                                     self.receiver.user.long_name,
                                                     self.incoming.participant.name,
                                                     self.incoming.user.long_name,
                                                     self.incoming_le, self.incoming_le)
        self.sender.compose_trade_action_affirm(dvh)
        row = self.sender.wait_for_row('Active Deals', SubmittedPrimeBrokered(trade_id))

        row = self.receiver.wait_for_row('Intermediated Deals', PrimeBrokered(trade_id))
        self.receiver._post_actions_affirm_dvh(row.dvh)

        row = self.incoming.wait_for_row('Intermediated Deals', AgreedPrimeBrokered(trade_id))
        self.incoming._post_actions_acceptaffirm_dvh(row.dvh)

        sender_row = DoneNewPrimeBrokered(trade_id, self.incoming.participant.short_name)
        row = self.sender.wait_for_row('Active Deals', sender_row)
        sender_dvh = row.dvh
        self.sender._post_actions_release_dvh(sender_dvh)

        receiver_row = DoneNewPrimeBrokered(trade_id, self.incoming.participant.short_name)
        row = self.receiver.wait_for_row('Active Deals', receiver_row)
        receiver_dvh = row.dvh
        self.receiver._post_actions_release_dvh(receiver_dvh)

        # Sender Releasing New-PrimeBrokered deal
        incoming_sender_row = DoneNewPrimeBrokered(trade_id, self.sender.participant.short_name)
        row = self.incoming.wait_for_row('Active Deals', incoming_sender_row)
        incoming_sender_dvh = row.dvh

        self.incoming._post_actions_release_dvh(incoming_sender_dvh)
        incoming_sender_trade_id = row.trade_id()

        # Receiver Releasing New-PrimeBrokered deal
        incoming_receiver_row = DoneNewPrimeBrokered(trade_id, self.receiver.participant.short_name)
        row = self.incoming.wait_for_row('Active Deals', incoming_receiver_row)
        incoming_receiver_dvh = row.dvh
        self.incoming._post_actions_release_dvh(incoming_receiver_dvh)
        incoming_receiver_trade_id = row.trade_id()

        # Checking the Contract and Booking States
        results = self.incoming.blotter_search('Trade ID|is|{t}'.format(t=trade_id))
        self.assertEqual(results.rows[0].values['Booking State'], 'Released')
        self.assertEqual(results.rows[0].values['Contract State'], 'PrimeBrokered')

        results = self.incoming.blotter_search('Trade ID|is|{t}'.format(t=incoming_sender_trade_id))
        self.assertEqual(results.rows[0].values['Booking State'], 'Released')
        self.assertEqual(results.rows[0].values['Contract State'], 'New-PrimeBrokered')

        self.row = ['ESMA|FCA', '2 step PB', trade.trade_data['product'], self.sender.username, self.receiver.username, trade_id,
                    incoming_receiver_trade_id]




    def testBiAmendPartialDecrease(self):
        """ Decrease Partial Deal for Brexit E2E workflow"""

        trade = AddressedTrade('test/trades/ESDS_new.txt', self.sender_le, self.receiver_le)
        trade.update("Template Selection", "Main", "Equity Panel:Main|Equity RIC", "SPDV.N")
        trade_id = released_trade_id('direct', self.sender, self.receiver, trade.json())

        results = self.sender.blotter_search('Activity Date|today')
        row = results.get_rows_by_trade_id(trade_id)
        self.assertEqual(row.values['Contract State'], 'New')

        # Setting new and decreased Option Quantity and Premium
        original_quantity = trade.get('LFDT', 'Main', 'Option Quantity')
        decreased_quantity = str(int(original_quantity) / 2)

        values = [
            {"page": "Decrease", "field": "Inc/Dec Quantity", "value": decreased_quantity}
        ]

        dvh = self.sender.compose_decrease(trade_id, 1, 'Partial', self.receiver.participant.name,
                                           self.receiver.user.long_name, values)

        self.sender.compose_trade_action_affirm(dvh)
        self.receiver.affirm_amended_trade_id(trade_id)
        self.sender.release_amended_trade_id(trade_id)
        self.receiver.release_amended_trade_id(trade_id)
        results = self.sender.blotter_search('Trade ID|is|{t}'.format(t=trade_id))
        row = results.get_rows_by_trade_id(trade_id)
        self.assertEqual(row.values['Contract State'], 'Amended')
        self.assertEqual(self.sender.compose_window_control(row.dvh, 'LFDT', 'Main', 'Option Quantity').v, '5')

        self.row = ['ESMA|FCA', 'Partial Decrease', trade.trade_data['product'], self.sender.username, self.receiver.username,
                    trade_id, 'NA']



    """*******************Uniamend Workflows****************************************************************"""


    @gen_curried_tests(trade=['test/trades/CDSIndexSwaption.txt',
                              'test/trades/CDSMatrix.txt'])
    def test_uniamend_workflow(self, trade):
        """Test Uniamned workflow for Brexit E2E workflow"""

        trade = AddressedTrade(trade, self.sender_le, self.receiver_le).json()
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
        self.assertEqual(
            self.sender.deal_details_control(uniamended_row_send.dvh, 'LFDT', 'DF Reporting', 'Trader Location').v,
            'BRA; SGP')
        self.assertEqual(
            self.sender.deal_details_control(uniamended_row_send.dvh, 'LFDT', 'DF Reporting', 'Desk Location').v,
            'BRA; SGP')

        self.row = ['ESMA|FCA', 'Uniamend', trade['product'], self.sender.username, self.receiver.username, trade_id,
                    'NA']


    def test_uniamend_beneficiaryID_workflow(self):
        """Test Uniamned for updating beneficiary ID workflow for Brexit E2E workflow"""

        trade = AddressedTrade('test/trades/IRS.txt', self.sender_le, self.receiver_le)
        trade.update("Template Selection", "Main", "Currency", "USD")
        trade_id = released_trade_id('direct', self.sender, self.receiver, trade.json())

        sender_value = [
            {"page": "DF Reporting", "field": "Beneficiary ID Prefix", "value": 'LEI'},
            {"page": "DF Reporting", "field": "Beneficiary ID Value", "value": 'MSERVREGTESTCICI0136'}
        ]

        # Uniamend the deal by providing the locations
        self.sender.compose_pte_uniamend(trade_id, sender_value)
        results_send = self.sender.blotter_search('Trade ID|is|{t}'.format(t=trade_id))

        uniamended_row_send = results_send.get_rows_by_trade_id(trade_id)
        self.sender.get_deal_details(uniamended_row_send.dvh, 'Blotter')
        self.assertEqual(self.sender.deal_details_control(uniamended_row_send.dvh, 'LFDT', 'DF Reporting', 'Beneficiary ID Prefix').v,
                        'LEI')
        self.assertEqual(self.sender.deal_details_control(uniamended_row_send.dvh, 'LFDT', 'DF Reporting', 'Beneficiary ID Value').v,
                        'MSERVREGTESTCICI0136')

        self.row = ['ESMA|FCA', 'Uniamend Beneficary ID Prefix', trade.trade_data['product'], self.sender.username, self.receiver.username, trade_id,
                    'NA']




    def test_uniamend_Block_UTI_workflow(self):
        """Test Uniamned for updating Block UTI workflow for Brexit E2E workflow"""

        trade = AddressedTrade('test/trades/CDSMatrix.txt', self.sender_le, self.receiver_le).json()
        trade_id = released_trade_id('direct', self.sender, self.receiver, trade)
        USIDisp = random.randint(1, 100000) * 5
        sender_value = [
            {"page": "DF Reporting", "field": "Current Jurisdiction", "value": 'FCA (*)'},
            {"page": "DF Reporting", "field": "FCA UTI Display NS", "value": '117TESTACT'},
            {"page": "DF Reporting", "field": "FCA UTI Display Value", "value": 'test' + str(USIDisp)}
        ]

        # Uniamend the deal by providing the locations
        self.sender.compose_pte_uniamend(trade_id, sender_value)
        results_send = self.sender.blotter_search('Trade ID|is|{t}'.format(t=trade_id))

        uniamended_row_send = results_send.get_rows_by_trade_id(trade_id)
        self.sender.get_deal_details(uniamended_row_send.dvh, 'Blotter')
        self.assertEqual(self.sender.deal_details_control(uniamended_row_send.dvh, 'LFDT', 'DF Reporting', 'FCA UTI Display NS').v,
                        '117TESTACT')
        self.assertEqual(self.sender.deal_details_control(uniamended_row_send.dvh, 'LFDT', 'DF Reporting', 'FCA UTI Display Value').v,
                         'TEST' + str(USIDisp))

        self.row_1 = ['ESMA|FCA', 'Uniamend Block UTI Workflows', trade['product'], self.sender.username, self.receiver.username, trade_id,
                      'NA']



    def test_uniamend_branch_location_workflow(self):
        """Test Uniamned for updating branch loaction workflow for Brexit E2E workflow"""

        trade = AddressedTrade('test/trades/FRA.txt', self.sender_le, self.receiver_le)
        trade.update("Template Selection", "Main", "Currency", "USD")
        trade_id = released_trade_id('direct', self.sender, self.receiver, trade.json())

        sender_value = [
            {"page": "DF Reporting", "field": "Branch Location", "value": 'ATF'}
        ]

        # Uniamend the deal by providing the locations
        self.sender.compose_pte_uniamend(trade_id, sender_value)
        results_send = self.sender.blotter_search('Trade ID|is|{t}'.format(t=trade_id))

        uniamended_row_send = results_send.get_rows_by_trade_id(trade_id)
        self.sender.get_deal_details(uniamended_row_send.dvh, 'Blotter')
        self.assertEqual(self.sender.deal_details_control(uniamended_row_send.dvh, 'LFDT', 'DF Reporting', 'Branch Location').v,
                        'ATF')

        self.row = ['ESMA|FCA', 'Uniamend Branch location', trade.trade_data['product'], self.sender.username, self.receiver.username, trade_id,
                    'NA']




    def test_uniamend_broker_location_workflow(self):
        """Test Uniamned for updating broker location workflow for Brexit E2E workflow"""

        trade = AddressedTrade('test/trades/ESDS_new.txt', self.sender_le, self.receiver_le)
        trade.update("Template Selection", "Main", "Equity Panel:Main|Equity RIC", "SPDV.N")
        trade_id = released_trade_id('direct', self.sender, self.receiver, trade.json())

        sender_value = [
            {"page": "DF Reporting", "field": "Broker Location", "value": 'JPN'}
        ]

        # Uniamend the deal by providing the locations
        self.sender.compose_pte_uniamend(trade_id, sender_value)
        results_send = self.sender.blotter_search('Trade ID|is|{t}'.format(t=trade_id))

        uniamended_row_send = results_send.get_rows_by_trade_id(trade_id)
        self.sender.get_deal_details(uniamended_row_send.dvh, 'Blotter')
        self.assertEqual(self.sender.deal_details_control(uniamended_row_send.dvh, 'LFDT', 'DF Reporting', 'Broker Location').v,
                        'JPN')

        self.row = ['ESMA|FCA', 'Uniamend Broker location', trade.trade_data['product'], self.sender.username, self.receiver.username, trade_id,
                    'NA']



    def test_uniamend_commercial_activity_workflow(self):
        """Test Uniamned for updating commercial activity workflow for Brexit E2E workflow"""

        trade = AddressedTrade('test/trades/EIVS.txt', self.sender_le, self.receiver_le)
        trade_id = released_trade_id('direct', self.sender, self.receiver, trade.json())

        sender_value = [
            {"page": "DF Reporting", "field": "Commercial Activity", "value": 'true'}
        ]

        # Uniamend the deal by providing the locations
        self.sender.compose_pte_uniamend(trade_id, sender_value)
        results_send = self.sender.blotter_search('Trade ID|is|{t}'.format(t=trade_id))

        uniamended_row_send = results_send.get_rows_by_trade_id(trade_id)
        self.sender.get_deal_details(uniamended_row_send.dvh, 'Blotter')
        self.assertEqual(self.sender.deal_details_control(uniamended_row_send.dvh, 'LFDT', 'DF Reporting', 'Commercial Activity').v,
                        'true')

        self.row = ['ESMA|FCA', 'Uniamend Commercial Activity', trade.trade_data['product'], self.sender.username, self.receiver.username, trade_id,
                    'NA']


    def test_uniamend_compression_workflow(self):
        """Test Uniamned for updating compression field for Brexit E2E workflow"""

        trade = AddressedTrade('test/trades/ESO_American.txt', self.sender_le, self.receiver_le)
        trade_id = released_trade_id('direct', self.sender, self.receiver, trade.json())

        sender_value = [
            {"page": "DF Reporting", "field": "Compression", "value": 'true'}
        ]

        # Uniamend the deal by providing the locations
        self.sender.compose_pte_uniamend(trade_id, sender_value)
        results_send = self.sender.blotter_search('Trade ID|is|{t}'.format(t=trade_id))

        uniamended_row_send = results_send.get_rows_by_trade_id(trade_id)
        self.sender.get_deal_details(uniamended_row_send.dvh, 'Blotter')
        self.assertEqual(self.sender.deal_details_control(uniamended_row_send.dvh, 'LFDT', 'DF Reporting', 'Compression').v,
                        'true')

        self.row = ['ESMA|FCA', 'Uniamend Compression', trade.trade_data['product'], self.sender.username, self.receiver.username, trade_id,
                    'NA']



    def test_uniamend_bulk_eventID_workflow(self):
        """Test Uniamned for updating bulk event ID for Brexit E2E workflow"""

        trade = AddressedTrade('test/trades/CDSMaster.txt', self.sender_le, self.receiver_le)
        trade_id = released_trade_id('direct', self.sender, self.receiver, trade.json())

        sender_value = [
            {"page": "DF Reporting", "field": "Bulk Event ID", "value": 'abcd123'}
        ]

        # Uniamend the deal by providing the locations
        self.sender.compose_pte_uniamend(trade_id, sender_value)
        results_send = self.sender.blotter_search('Trade ID|is|{t}'.format(t=trade_id))

        uniamended_row_send = results_send.get_rows_by_trade_id(trade_id)
        self.sender.get_deal_details(uniamended_row_send.dvh, 'Blotter')
        self.assertEqual(self.sender.deal_details_control(uniamended_row_send.dvh, 'LFDT', 'DF Reporting', 'Bulk Event ID').v,
                        'abcd123')

        self.row = ['ESMA|FCA', 'Uniamend Bulk Event ID', trade.trade_data['product'], self.sender.username, self.receiver.username, trade_id,
                    'NA']



    def test_uniamend_collateral_port_code_workflow(self):
        """Test Uniamned for updating collateral port code for Brexit E2E workflow"""

        trade = AddressedTrade('test/trades/Generic_Rates.txt', self.sender_le, self.receiver_le)
        if trade.product() == 'Generic Product':
            trade.append("LFDT", "Main", "Reportable Price Type", "Price")
            trade.append("LFDT", "Main", "Reportable Price", "10000")
            trade.update("LFDT", "Main", "Currency", "USD")
        trade_id = released_trade_id('direct', self.sender, self.receiver, trade.json())

        sender_value = [
            {"page": "DF Reporting", "field": "Collateral Portfolio Code", "value": '3456'}
        ]

        # Uniamend the deal by providing the locations
        self.sender.compose_pte_uniamend(trade_id, sender_value)
        results_send = self.sender.blotter_search('Trade ID|is|{t}'.format(t=trade_id))

        uniamended_row_send = results_send.get_rows_by_trade_id(trade_id)
        self.sender.get_deal_details(uniamended_row_send.dvh, 'Blotter')
        self.assertEqual(self.sender.deal_details_control(uniamended_row_send.dvh, 'LFDT', 'DF Reporting', 'Collateral Portfolio Code').v,
                        '3456')

        self.row = ['ESMA|FCA', 'Uniamend Collateral Portfolio Code', trade.trade_data['product'], self.sender.username, self.receiver.username, trade_id,
                    'NA']



    def test_uniamend_df_collateralised_workflow(self):
        """Test Uniamned for updating df collateralised for Brexit E2E workflow"""

        trade = AddressedTrade('test/trades/OIS.txt', self.sender_le, self.receiver_le)

        trade_id = released_trade_id('direct', self.sender, self.receiver, trade.json())

        sender_value = [
            {"page": "DF Reporting", "field": "DF Collateralized", "value": 'Partially'}
        ]

        # Uniamend the deal by providing the locations
        self.sender.compose_pte_uniamend(trade_id, sender_value)
        results_send = self.sender.blotter_search('Trade ID|is|{t}'.format(t=trade_id))

        uniamended_row_send = results_send.get_rows_by_trade_id(trade_id)
        self.sender.get_deal_details(uniamended_row_send.dvh, 'Blotter')
        self.assertEqual(self.sender.deal_details_control(uniamended_row_send.dvh, 'LFDT', 'DF Reporting', 'DF Collateralized').v,
                        'Partially')

        self.row = ['ESMA|FCA', 'Uniamend DF Collateralised', trade.trade_data['product'], self.sender.username, self.receiver.username, trade_id,
                    'NA']



    def test_uniamend_conf_report_workflow(self):
        """Test Uniamned for updating conf report for Brexit E2E workflow"""

        trade = AddressedTrade('test/trades/Equity_Decumulator.txt', self.sender_le, self.receiver_le)

        trade_id = released_trade_id('direct', self.sender, self.receiver, trade.json())

        sender_value = [
            {"page": "DF Reporting", "field": "Current Jurisdiction", "value": 'FCA (*)'},
            {"page": "DF Reporting", "field": "FCA Report CONF", "value": 'Do Not Report'}
        ]

        # Uniamend the deal by providing the locations
        self.sender.compose_pte_uniamend(trade_id, sender_value)
        results_send = self.sender.blotter_search('Trade ID|is|{t}'.format(t=trade_id))

        uniamended_row_send = results_send.get_rows_by_trade_id(trade_id)
        self.sender.get_deal_details(uniamended_row_send.dvh, 'Blotter')
        self.assertEqual(self.sender.deal_details_control(uniamended_row_send.dvh, 'LFDT', 'DF Reporting', 'FCA Report CONF').v,
                        'Do Not Report')

        self.row = ['ESMA|FCA', 'Uniamend CONF Report', trade.trade_data['product'], self.sender.username, self.receiver.username, trade_id,
                    'NA']


    def test_uniamend_ptc_report_workflow(self):
        """Test Uniamned for updating ptc reporting field for Brexit E2E workflow"""

        trade = AddressedTrade('test/trades/FFS.txt', self.sender_le, self.receiver_le)
        trade.update("Template Selection", "Main", "Currency", "USD")
        trade_id = released_trade_id('direct', self.sender, self.receiver, trade.json())

        sender_value = [
            {"page": "DF Reporting", "field": "Current Jurisdiction", "value": 'FCA (*)'},
            {"page": "DF Reporting", "field": "FCA Report PTC", "value": 'Do Not Report'}
        ]

        # Uniamend the deal by providing the locations
        self.sender.compose_pte_uniamend(trade_id, sender_value)
        results_send = self.sender.blotter_search('Trade ID|is|{t}'.format(t=trade_id))

        uniamended_row_send = results_send.get_rows_by_trade_id(trade_id)
        self.sender.get_deal_details(uniamended_row_send.dvh, 'Blotter')
        self.assertEqual(self.sender.deal_details_control(uniamended_row_send.dvh, 'LFDT', 'DF Reporting', 'FCA Report PTC').v,
                        'Do Not Report')

        self.row = ['ESMA|FCA', 'Uniamend PTC Report', trade.trade_data['product'], self.sender.username, self.receiver.username, trade_id,
                    'NA']


    def test_uniamend_execution_time_workflow(self):
        """Test Uniamned for updating execution time for Brexit E2E workflow"""

        trade = AddressedTrade('test/trades/CapFloor.txt', self.sender_le, self.receiver_le)
        trade.update("Template Selection", "Main", "Currency", "USD")
        trade_id = released_trade_id('direct', self.sender, self.receiver, trade.json())
        yes_date = self.extended_date(-1)
        sender_value = [
            {"page": "DF Reporting", "field": "Execution DateOnly", "value": yes_date}
        ]

        # Uniamend the deal by providing the locations
        self.sender.compose_pte_uniamend(trade_id, sender_value)
        results_send = self.sender.blotter_search('Trade ID|is|{t}'.format(t=trade_id))

        uniamended_row_send = results_send.get_rows_by_trade_id(trade_id)
        self.sender.get_deal_details(uniamended_row_send.dvh, 'Blotter')
        self.assertEqual(self.sender.deal_details_control(uniamended_row_send.dvh, 'LFDT', 'DF Reporting', 'Execution DateOnly').v,
                        yes_date)

        self.row = ['ESMA|FCA', 'Uniamend Execution Time', trade.trade_data['product'], self.sender.username, self.receiver.username, trade_id,
                    'NA']



    def test_uniamend_execution_venue_workflow(self):
        """Test Uniamned for updating execution venue for Brexit E2E workflow"""

        trade = AddressedTrade('test/trades/ESS.txt', self.sender_le, self.receiver_le)

        trade_id = released_trade_id('direct', self.sender, self.receiver, trade.json())

        sender_value = [
            {"page": "DF Reporting", "field": "Execution Venue", "value": 'OTF'}
        ]

        # Uniamend the deal by providing the locations
        self.sender.compose_pte_uniamend(trade_id, sender_value)
        results_send = self.sender.blotter_search('Trade ID|is|{t}'.format(t=trade_id))

        uniamended_row_send = results_send.get_rows_by_trade_id(trade_id)
        self.sender.get_deal_details(uniamended_row_send.dvh, 'Blotter')
        self.assertEqual(self.sender.deal_details_control(uniamended_row_send.dvh, 'LFDT', 'DF Reporting', 'Execution Venue').v,
                         'OTF')

        self.row = ['ESMA|FCA', 'Uniamend Execution Venue', trade.trade_data['product'], self.sender.username, self.receiver.username, trade_id,
                    'NA']


    def test_uniamend_lifecycle_event_workflow(self):
        """Test Uniamned for updating lifecycle event workflow for Brexit E2E workflow"""

        trade = AddressedTrade('test/trades/EIO_Europe.txt', self.sender_le, self.receiver_le)

        trade_id = released_trade_id('direct', self.sender, self.receiver, trade.json())

        sender_value = [
            {"page": "DF Reporting", "field": "Lifecycle Event", "value": 'Error'}
        ]

        # Uniamend the deal by providing the locations
        self.sender.compose_pte_uniamend(trade_id, sender_value)
        results_send = self.sender.blotter_search('Trade ID|is|{t}'.format(t=trade_id))

        uniamended_row_send = results_send.get_rows_by_trade_id(trade_id)
        self.sender.get_deal_details(uniamended_row_send.dvh, 'Blotter')
        self.assertEqual(self.sender.deal_details_control(uniamended_row_send.dvh, 'LFDT', 'DF Reporting', 'Lifecycle Event').v,
                         'Error')

        self.row = ['ESMA|FCA', 'Uniamend Lifecycle Event', trade.trade_data['product'], self.sender.username, self.receiver.username, trade_id,
                    'NA']


    def test_uniamend_offplatform_verified_workflow(self):
        """Test Uniamned for updating off platform verified for Brexit E2E workflow"""

        trade = AddressedTrade('test/trades/EIS.txt', self.sender_le, self.receiver_le)

        trade_id = released_trade_id('direct', self.sender, self.receiver, trade.json())

        sender_value = [
            {"page": "DF Reporting", "field": "Off Platform Verified", "value": 'Electronic'}
        ]

        # Uniamend the deal by providing the locations
        self.sender.compose_pte_uniamend(trade_id, sender_value)
        results_send = self.sender.blotter_search('Trade ID|is|{t}'.format(t=trade_id))

        uniamended_row_send = results_send.get_rows_by_trade_id(trade_id)
        self.sender.get_deal_details(uniamended_row_send.dvh, 'Blotter')
        self.assertEqual(self.sender.deal_details_control(uniamended_row_send.dvh, 'LFDT', 'DF Reporting', 'Off Platform Verified').v,
                         'Electronic')

        self.row = ['ESMA|FCA', 'Uniamend Off Platform Verified', trade.trade_data['product'], self.sender.username, self.receiver.username, trade_id,
                    'NA']



    def test_uniamend_prior_uti_workflow(self):
        """Test Uniamned for updating prior uti filed for Brexit E2E workflow"""

        trade = AddressedTrade('test/trades/GP.txt', self.sender_le, self.receiver_le)
        if trade.trade_data['product'] == 'Generic Product':
            trade.append("LFDT", "Main", "Reportable Price Type", "Price")
            trade.append("LFDT", "Main", "Reportable Price", "10000")
            trade.append("LFDT", "Main", "Product ID Combo", "Credit:Index:CDX:CDXEmergingMarkets")
            trade.update("LFDT", "Main", "Currency", "USD")
        trade_id = released_trade_id('direct', self.sender, self.receiver, trade.json())

        sender_value = [
            {"page": "DF Reporting", "field": "Current Jurisdiction", "value": 'FCA (*)'},
            {"page": "DF Reporting", "field": "FCA Prior UTI Namespace", "value": '3474784'},
            {"page": "DF Reporting", "field": "FCA Prior UTI", "value": 'ABCDJFDF234783874'}
        ]

        # Uniamend the deal by providing the locations
        self.sender.compose_pte_uniamend(trade_id, sender_value)
        results_send = self.sender.blotter_search('Trade ID|is|{t}'.format(t=trade_id))

        uniamended_row_send = results_send.get_rows_by_trade_id(trade_id)
        self.sender.get_deal_details(uniamended_row_send.dvh, 'Blotter')
        self.assertEqual(self.sender.deal_details_control(uniamended_row_send.dvh, 'LFDT', 'DF Reporting', 'FCA Prior UTI Namespace').v,
                         '3474784')
        self.assertEqual(self.sender.deal_details_control(uniamended_row_send.dvh, 'LFDT', 'DF Reporting','FCA Prior UTI').v,
                         'ABCDJFDF234783874')

        self.row = ['ESMA|FCA', 'Uniamend Prior UTI', trade.trade_data['product'], self.sender.username, self.receiver.username, trade_id,
                    'NA']



    def test_uniamend_internal_id_workflow(self):
        """Test Uniamned for updating internal id field for Brexit E2E workflow"""

        trade = AddressedTrade('test/trades/Equity_Share_Variance_Swap.txt', self.sender_le, self.receiver_le)

        trade_id = released_trade_id('direct', self.sender, self.receiver, trade.json())

        sender_value = [
            {"page": "Internal Data", "field": "Private Internal Trade ID", "value": '564328'}
        ]

        # Uniamend the deal by providing the locations
        self.sender.compose_pte_uniamend(trade_id, sender_value)
        results_send = self.sender.blotter_search('Trade ID|is|{t}'.format(t=trade_id))

        uniamended_row_send = results_send.get_rows_by_trade_id(trade_id)
        self.sender.get_deal_details(uniamended_row_send.dvh, 'Blotter')
        self.assertEqual(self.sender.deal_details_control(uniamended_row_send.dvh, 'LFDT', 'Internal Data', 'Private Internal Trade ID').v,
                         '564328')

        self.row = ['ESMA|FCA', 'Uniamend Internal Trade ID', trade.trade_data['product'], self.sender.username, self.receiver.username, trade_id,
                    'NA']


    def test_uniamend_sales_location_workflow(self):
        """Test Uniamned for updating sales loaction field value for Brexit E2E workflow"""

        trade = AddressedTrade('test/trades/Equity_Accumulator.txt', self.sender_le, self.receiver_le)

        trade_id = released_trade_id('direct', self.sender, self.receiver, trade.json())

        sender_value = [
            {"page": "DF Reporting", "field": "Sales Location", "value": 'Singapore,Brazil'}
        ]

        # Uniamend the deal by providing the locations
        self.sender.compose_pte_uniamend(trade_id, sender_value)
        results_send = self.sender.blotter_search('Trade ID|is|{t}'.format(t=trade_id))

        uniamended_row_send = results_send.get_rows_by_trade_id(trade_id)
        self.sender.get_deal_details(uniamended_row_send.dvh, 'Blotter')
        self.assertEqual(self.sender.deal_details_control(uniamended_row_send.dvh, 'LFDT', 'DF Reporting', 'Sales Location').v,
                         'BRA; SGP')

        self.row = ['ESMA|FCA', 'Uniamend Sales Location', trade.trade_data['product'], self.sender.username, self.receiver.username, trade_id,
                    'NA']


    def test_uniamend_trading_capacity_workflow(self):
        """Test Uniamned for updating trading capacity field value for Brexit E2E workflow"""

        trade = AddressedTrade('test/trades/EIO.txt', self.sender_le, self.receiver_le)

        trade_id = released_trade_id('direct', self.sender, self.receiver, trade.json())

        sender_value = [
            {"page": "DF Reporting", "field": "Trading Capacity", "value": 'Agent'}
        ]

        # Uniamend the deal by providing the locations
        self.sender.compose_pte_uniamend(trade_id, sender_value)
        results_send = self.sender.blotter_search('Trade ID|is|{t}'.format(t=trade_id))

        uniamended_row_send = results_send.get_rows_by_trade_id(trade_id)
        self.sender.get_deal_details(uniamended_row_send.dvh, 'Blotter')
        self.assertEqual(self.sender.deal_details_control(uniamended_row_send.dvh, 'LFDT', 'DF Reporting', 'Trading Capacity').v,
                         'Agent')

        self.row = ['ESMA|FCA', 'Uniamend Trading Capacity', trade.trade_data['product'], self.sender.username, self.receiver.username, trade_id,
                    'NA']


    def test_uniamend_branch_bic_workflow(self):
        """Test Uniamned for updating branch bic value for Brexit E2E workflow"""

        trade = AddressedTrade('test/trades/ZCInflationSwap.txt', self.sender_le, self.receiver_le)
        trade.update("Template Selection", "Main", "Currency", "USD")

        trade_id = released_trade_id('direct', self.sender, self.receiver, trade.json())

        sender_value = [
            {"page": "DF Reporting", "field": "Branch BIC Prefix", "value": 'SWIFT BIC'},
            {"page": "DF Reporting", "field": "Branch BIC", "value": '0000Z378'}
        ]

        # Uniamend the deal by providing the locations
        self.sender.compose_pte_uniamend(trade_id, sender_value)
        results_send = self.sender.blotter_search('Trade ID|is|{t}'.format(t=trade_id))

        uniamended_row_send = results_send.get_rows_by_trade_id(trade_id)
        self.sender.get_deal_details(uniamended_row_send.dvh, 'Blotter')
        self.assertEqual(self.sender.deal_details_control(uniamended_row_send.dvh, 'LFDT', 'DF Reporting', 'Branch BIC').v,
                         '0000Z378')

        self.row = ['ESMA|FCA', 'Uniamend Branch BIC', trade.trade_data['product'], self.sender.username, self.receiver.username, trade_id,
                    'NA']


    def test_uniamend_fca_wj_workflow(self):
        """Test Uniamned for updating within juristiction value for Brexit E2E workflow"""

        trade = AddressedTrade('test/trades/IRS.txt', self.sender_le, self.receiver_le)
        trade.update("Template Selection", "Main", "Currency", "USD")
        trade_id = released_trade_id('direct', self.sender, self.receiver, trade.json())

        sender_value = [
            {"page": "DF Reporting", "field": "Current Jurisdiction", "value": 'FCA (*)'},
            {"page": "DF Reporting", "field": "FCA Within Jurisdiction", "value": 'false'}
        ]

        # Uniamend the deal by providing the locations
        self.sender.compose_pte_uniamend(trade_id, sender_value)
        results_send = self.sender.blotter_search('Trade ID|is|{t}'.format(t=trade_id))

        uniamended_row_send = results_send.get_rows_by_trade_id(trade_id)
        self.sender.get_deal_details(uniamended_row_send.dvh, 'Blotter')
        self.assertEqual(self.sender.deal_details_control(uniamended_row_send.dvh, 'LFDT', 'DF Reporting', 'FCA Within Jurisdiction').v,
                         'false')

        self.row = ['ESMA|FCA', 'Uniamend FCA WJ', trade.trade_data['product'], self.sender.username, self.receiver.username, trade_id,
                    'NA']



    def test_uniamend_notional_legs_workflow(self):
        """Test Uniamned for updating notional legs values for Brexit E2E workflow"""


        trade = AddressedTrade('test/trades/CCIRS.txt', self.sender_le, self.receiver_le)
        trade.update("Template Selection", "Main", "Currency", "USD")
        trade.update("Template Selection", "Main", "Currency 2", "EUR")
        trade.remove("LFDT", "Main", "Notional 2", "1200000")
        trade_id = released_trade_id('direct', self.sender, self.receiver, trade.json())
        sender_value = [
            {"page": "Exchanges", "field": "Current Notional Leg 1", "value": '2m'},
            {"page": "Exchanges", "field": "Current Notional Leg 2", "value": '3m'}
        ]

        # Uniamend the deal by providing the locations
        self.sender.compose_pte_uniamend(trade_id, sender_value)
        results_send = self.sender.blotter_search('Trade ID|is|{t}'.format(t=trade_id))

        uniamended_row_send = results_send.get_rows_by_trade_id(trade_id)
        self.sender.get_deal_details(uniamended_row_send.dvh, 'Blotter')
        self.assertEqual(self.sender.deal_details_control(uniamended_row_send.dvh, 'LFDT', 'Exchanges', 'Current Notional Leg 1').v,
                         '2M')
        self.assertEqual(self.sender.deal_details_control(uniamended_row_send.dvh, 'LFDT', 'Exchanges', 'Current Notional Leg 2').v,
            '3M')

        self.row = ['ESMA|FCA', 'Uniamend Notional Legs', trade.trade_data['product'], self.sender.username, self.receiver.username, trade_id,
                    'NA']



    def test_uniamend_execution_venuelei_workflow(self):
        """Test Uniamned for updating execution venue lei values for Brexit E2E workflow"""

        trade = AddressedTrade('test/trades/CCBS.txt', self.sender_le, self.receiver_le)

        trade_id = released_trade_id('direct', self.sender, self.receiver, trade.json())

        sender_value = [
            {"page": "DF Reporting", "field": "Current Jurisdiction", "value": 'FCA (*)'},
            {"page": "DF Reporting", "field": "Execution Venue LEI", "value": 'MSERVREGTESTCICI0427'}
        ]

        # Uniamend the deal by providing the locations
        self.sender.compose_pte_uniamend(trade_id, sender_value)
        results_send = self.sender.blotter_search('Trade ID|is|{t}'.format(t=trade_id))

        uniamended_row_send = results_send.get_rows_by_trade_id(trade_id)
        self.sender.get_deal_details(uniamended_row_send.dvh, 'Blotter')
        self.assertEqual(self.sender.deal_details_control(uniamended_row_send.dvh, 'LFDT', 'DF Reporting', 'Execution Venue LEI').v,
                         'MSERVREGTESTCICI0427')

        self.row = ['ESMA|FCA', 'Uniamend Execution Venue LEI', trade.trade_data['product'], self.sender.username, self.receiver.username, trade_id,
                    'NA']

    def test_uniamend_complex_price_workflow(self):
        """Test Uniamned for updating complex price values for Brexit E2E workflow"""

        trade = AddressedTrade('test/trades/Equity_Index_Volatility_Swap.txt', self.sender_le, self.receiver_le)

        trade_id = released_trade_id('direct', self.sender, self.receiver, trade.json())

        sender_value = [
            {"page": "DF Reporting", "field": "Current Jurisdiction", "value": 'FCA (*)'},
            {"page": "DF Reporting", "field": "Complex Price Nota", "value": 'Price'},
            {"page": "DF Reporting", "field": "Complex Price", "value": '35'},
            {"page": "DF Reporting", "field": "Complex Price CCY", "value": 'GBP'}
        ]

        # Uniamend the deal by providing the locations
        self.sender.compose_pte_uniamend(trade_id, sender_value)
        results_send = self.sender.blotter_search('Trade ID|is|{t}'.format(t=trade_id))

        uniamended_row_send = results_send.get_rows_by_trade_id(trade_id)
        self.sender.get_deal_details(uniamended_row_send.dvh, 'Blotter')
        self.assertEqual(self.sender.deal_details_control(uniamended_row_send.dvh, 'LFDT', 'DF Reporting', 'Complex Price Nota').v,
            'Price')
        self.assertEqual(self.sender.deal_details_control(uniamended_row_send.dvh, 'LFDT', 'DF Reporting', 'Complex Price').v,
            '35.000000')
        self.assertEqual(self.sender.deal_details_control(uniamended_row_send.dvh, 'LFDT', 'DF Reporting', 'Complex Price CCY').v,
            'GBP')

        self.row = ['ESMA|FCA', 'Uniamend Complex Price', trade.trade_data['product'], self.sender.username,
                    self.receiver.username, trade_id, 'NA']


    def test_uniamend_complex_tradeid_workflow(self):
        """Test Uniamned for updating complex trade ids for Brexit E2E workflow"""


        trade = AddressedTrade('test/trades/GP_Equity.txt', self.sender_le, self.receiver_le)

        trade.append("LFDT", "Main", "Reportable Price Type", "Price")
        trade.append("LFDT", "Main", "Reportable Price", "10000")
        trade.append("LFDT", "Main", "Product ID Combo", "Equity:Forward:PriceReturnBasicPerformance:Basket")
        trade.update("LFDT", "Main", "Currency", "USD")

        trade_id = released_trade_id('direct', self.sender, self.receiver, trade.json())
        sender_value = [
            {"page": "DF Reporting", "field": "Complex Trade ID", "value": '482154'}
        ]

        # Uniamend the deal by providing the locations
        self.sender.compose_pte_uniamend(trade_id, sender_value)
        results_send = self.sender.blotter_search('Trade ID|is|{t}'.format(t=trade_id))

        uniamended_row_send = results_send.get_rows_by_trade_id(trade_id)
        self.sender.get_deal_details(uniamended_row_send.dvh, 'Blotter')
        self.assertEqual(self.sender.deal_details_control(uniamended_row_send.dvh, 'LFDT', 'DF Reporting', 'Complex Trade ID').v,
                         '482154')

        self.row = ['ESMA|FCA', 'Uniamend Complex Trade ID', trade.trade_data['product'], self.sender.username, self.receiver.username, trade_id,
                    'NA']


    def test_off_platform_confirm_workflow(self):
        """Test to create single sided deal and uniamend off platform confirm value for Brexit E2E workflow"""

        trade = AddressedTrade('test/trades/Index_Dividend_Swap.txt', self.sender_le, self.receiver_ss.le.name).json()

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

        sender_value = [
            {"page": "DF Reporting", "field": "Off Platform Confirmed", "value": 'Electronic'}
        ]
        # Uniamend the deal by providing the locations
        self.sender.compose_pte_uniamend(trade_id, sender_value)
        results_send = self.sender.blotter_search('Trade ID|is|{t}'.format(t=trade_id))

        uniamended_row_send = results_send.get_rows_by_trade_id(trade_id)
        self.sender.get_deal_details(uniamended_row_send.dvh, 'Blotter')
        self.assertEqual(self.sender.deal_details_control(uniamended_row_send.dvh, 'LFDT', 'DF Reporting', 'Off Platform Confirmed').v,
            'Electronic')
        self.row = ['ESMA|FCA', 'Uniamend OPC', trade['product'], self.sender.username, self.receiver.username, trade_id, 'NA']

    def test_uniamend_private_clearing_broker_workflow(self):
        """Test Uniamned for updating private clearing broker value for Brexit E2E workflow"""

        trade = AddressedTrade('test/trades/IRS.txt', self.sender_le, self.receiver_le)
        trade.update('Template Selection', 'Main', 'Currency', 'USD')
        trade_id = released_trade_id('direct', self.sender, self.receiver, trade.json())
        sender_value = [
            {"page": "Clearing", "field": "Private Clearing House", "value": 'LCH.Clearnet Limited'}
        ]

        # Uniamend the deal by providing the locations
        self.sender.compose_pte_uniamend(trade_id, sender_value)
        results_send = self.sender.blotter_search('Trade ID|is|{t}'.format(t=trade_id))

        uniamended_row_send = results_send.get_rows_by_trade_id(trade_id)
        self.sender.get_deal_details(uniamended_row_send.dvh, 'Blotter')
        self.assertEqual(self.sender.deal_details_control(uniamended_row_send.dvh, 'LFDT', 'Clearing', 'Private Clearing House').v,
            'LCHLGB22XXX')

        self.row = ['ESMA|FCA', 'Uniamend Private Clearing Broker', trade.trade_data['product'], self.sender.username,
                    self.receiver.username, trade_id, 'NA']


    def test_uniamend_eventid_workflow(self):
        """Test to uniamend event id value for Brexit E2E workflow'"""

        trade = AddressedTrade('test/trades/OIS.txt', self.sender_le, self.receiver_le)

        trade_id = released_trade_id('direct', self.sender, self.receiver, trade.json())

        released_biamended_deal(self.sender, self.receiver, trade_id, 1, 'Amendment', [])

        results_send = self.sender.blotter_search('Trade ID|is|{t}'.format(t=trade_id))
        results_rec = self.receiver.blotter_search('Trade ID|is|{t}'.format(t=trade_id))

        biamended_row_send = results_send.get_rows_by_trade_id(trade_id)
        biamended_row_recv = results_rec.get_rows_by_trade_id(trade_id)

        self.assertEqual(biamended_row_send.values['Contract State'], 'Amended')
        self.assertEqual(biamended_row_recv.values['Contract State'], 'Amended')

        sender_value = [
            {"page": "DF Reporting", "field": "Event ID", "value": 'MWMV3'}
        ]
        # Uniamend the deal by providing the locations
        self.sender.compose_pte_uniamend(trade_id, sender_value)
        results_send = self.sender.blotter_search('Trade ID|is|{t}'.format(t=trade_id))

        uniamended_row_send = results_send.get_rows_by_trade_id(trade_id)
        self.sender.get_deal_details(uniamended_row_send.dvh, 'Blotter')
        self.assertEqual(self.sender.deal_details_control(uniamended_row_send.dvh, 'LFDT', 'DF Reporting', 'Event ID').v,
            'MWMV3')
        self.row = ['ESMA|FCA', 'Uniamend Event ID', trade.trade_data['product'], self.sender.username, self.receiver.username,
                    trade_id, 'NA']


    """*******************Single Sided Workflows****************************************************************"""




    @gen_curried_tests(trade=['test/trades/IRS.txt',
                              'test/trades/GP.txt',
                              'test/trades/CDSMaster.txt',
                              'test/trades/GP_Equity.txt',
                              'test/trades/Generic_Rates.txt',
                              'test/trades/EIVS.txt'
                              ])
    def test_01_ssp_newdeal(self, trade):
        """Single sided new deal workflow for FCA regime"""

        case = trade
        trade = AddressedTrade(trade, self.sender_le, self.receiver_ss.le.name)
        if trade.trade_data['product'] == 'Generic Product':
            trade.append("LFDT", "Main", "Reportable Price Type", "Price")
            trade.append("LFDT", "Main", "Reportable Price", "10000")
        if case == 'test/trades/GP_Equity.txt':
            trade.append("LFDT", "Main", "Product ID Combo", "Equity:Forward:PriceReturnBasicPerformance:Basket")
        elif case == 'test/trades/GP.txt':
            trade.append("LFDT", "Main", "Product ID Combo", "Credit:Index:CDX:CDXEmergingMarkets")
        trade.append('LFDT', 'DF Reporting', 'Off Platform Confirmed', 'Electronic')
        trade_id = self.sender.composed_single_sided_trade_id('direct',
                                                              self.receiver_ss.participant.name,
                                                              self.receiver_ss.user.long_name,
                                                              trade.json())

        row = self.sender.wait_for_row('Active Deals', DoneSingleSided(trade_id))
        dvh = row.dvh
        self.sender._post_actions_release_dvh(dvh)
        self.sender.wait_until_row_is_removed('Active Deals', Row(dvh=dvh))
        sender_results = self.sender.blotter_search('Trade ID|is|{t}'.format(t=trade_id))

        self.assertEqual(len(sender_results.rows), 1)
        self.assertEqual(sender_results.rows[0].values['Booking State'], 'Released')
        self.assertEqual(sender_results.rows[0].values['Contract State'], 'New')

        self.row = ['FCA', 'Single Sided Direct Deal', trade.trade_data['product'], self.sender.username, self.receiver_ss.user.username,
                    trade_id, 'NA']


    def test_ssp_brokerdeal_workflow(self):
        """Test for Single Sided Broker deal workflow for Brexit E2E workflow"""

        trade = AddressedBrokerTrade('test/trades/CCIRS_Broker.txt', self.receiver_ss.le.name, self.sender_le)
        broker_id = trade.get_broker_internal_trade_id()
        trade.append('LFDT', 'DF Reporting', 'Off Platform Confirmed', 'Electronic')
        self.broker.composed_brokered_trade_dvh('direct',self.sender.participant.name,self.sender.user.long_name,
                                                self.receiver_ss.participant.name,self.receiver_ss.user.long_name,
                                                trade.json())
        self.broker.wait_for_row('Active Deals', SubmittedBroker(broker_id))
        row = self.sender.wait_for_row('Brokered Deals', NewBroker(broker_id))
        self.sender._post_actions_acceptaffirm_dvh(row.dvh)
        dvh = row.dvh
        self.sender._post_actions_release_dvh(dvh)
        self.sender.wait_until_row_is_removed('Active Deals', Row(dvh=dvh))

        results = self.sender.blotter_search('Broker Id|{t}'.format(t=broker_id))
        self.assertEqual(len(results.rows), 1)
        self.assertEqual(results.rows[0].values['Broker Trade ID'], broker_id)
        self.assertEqual(results.rows[0].values['Booking State'], 'Released')
        self.assertEqual(results.rows[0].values['Contract State'], 'New')

        trade_id = results.rows[0].values['Trade ID']

        self.row = ['FCA', 'Broker Single Sided workflow', trade.trade_data['product'], self.sender.username, self.receiver_ss.user.username,
                    trade_id, broker_id]



    def test_ssp_onestep_allocation(self):
        """Test Single Sided, 1-step allocation workflow for Brexit E2E workflow """

        trade = AddressedTrade('test/trades/OIS.txt', self.sender_le, self.receiver_ss.le.name)
        # Adding allocation values
        trade.append("LFDT", 'Allocation', "Allocated", "true")
        trade.append("LFDT", 'Allocation', "Add Row", "_button_clicked_")
        trade.append("LFDT", 'Allocation', "Allocation Grid A", "2:1:40")
        trade.append('LFDT', 'DF Reporting', 'Off Platform Confirmed', 'Electronic')
        trade_id = self.sender.composed_single_sided_trade_id('direct',self.receiver_ss.participant.name,
                              self.receiver_ss.user.long_name, trade.json())
        row = self.sender.wait_for_row('Active Deals', DoneSingleSided(trade_id))
        dvh = row.dvh
        self.sender._post_actions_release_dvh(dvh)
        self.sender.wait_until_row_is_removed('Active Deals', Row(dvh=dvh))
        allocation_ids = self.sender.get_released_allocation_ids(trade_id, 2)
        results = self.sender.blotter_search('Trade ID|is Allocation ID|{t}'.format(t=trade_id))
        self.assertEqual(len(results.rows), 2)
        self.assertEqual(results.rows[0].values['Booking State'], 'Released')
        self.assertEqual(results.rows[0].values['Contract State'], 'New-Allocation')

        self.row = ['FCA', '1 step allocation Single Sided workflow', trade.trade_data['product'], self.sender.username,
                    self.receiver_ss.user.username, trade_id, str(allocation_ids)]



    @gen_curried_tests(trade=['test/trades/FFS.txt',
                              'test/trades/Equity_Decumulator.txt',
                              'test/trades/Index_Dividend_Swap.txt'
                            ])
    def test_ssp_biamend_workflow(self,trade):
        """Test Single Sided Biamend workflow for Brexit E2E workflow'"""

        trade = AddressedTrade(trade, self.sender_le, self.receiver_ss.le.name)
        trade.append('LFDT', 'DF Reporting', 'Off Platform Confirmed', 'Electronic')
        trade_id = self.sender.composed_single_sided_trade_id('direct', self.receiver_ss.participant.name,
                                                              self.receiver_ss.user.long_name, trade.json())

        results = self.sender.blotter_search('Trade ID|is|{t}'.format(t=trade_id))

        self.assertEqual(len(results.rows), 1)
        self.assertEqual(results.rows[0].values['Trade ID'], trade_id)
        self.assertEqual(results.rows[0].values['Booking State'], 'Done')
        self.assertEqual(results.rows[0].values['Contract State'], 'New')

        self.sender.release_single_sided_trade_id(trade_id)

        dvh = self.sender.compose_post_trade_event(trade_id, 1, 'biamend', 'Amendment', self.receiver_ss.participant.name,
                                                   self.receiver_ss.user.long_name, [])
        self.sender.compose_trade_action_affirm(dvh)

        self.sender.release_single_sided_trade_id(trade_id)

        results_send = self.sender.blotter_search('Trade ID|is|{t}'.format(t=trade_id))
        biamended_row_send = results_send.get_rows_by_trade_id(trade_id)
        self.assertEqual(biamended_row_send.values['Contract State'], 'Amended')

        self.row = ['FCA', 'Biamend Single Sided workflow', trade.trade_data['product'], self.sender.username,
                    self.receiver_ss.user.username, trade_id, 'NA']



    def test_ssp_biamend_partialtermination(self):
        """Single Sided Partial Termination workflow for Brexit E2E workflow"""

        trade = AddressedTrade('test/trades/CCBS.txt', self.sender_le, self.receiver_ss.le.name)
        trade.append('LFDT', 'DF Reporting', 'Off Platform Confirmed', 'Electronic')
        trade_id = self.sender.composed_single_sided_trade_id('direct', self.receiver_ss.participant.name,
                                                              self.receiver_ss.user.long_name, trade.json())

        results = self.sender.blotter_search('Trade ID|is|{t}'.format(t=trade_id))

        self.assertEqual(len(results.rows), 1)
        self.assertEqual(results.rows[0].values['Trade ID'], trade_id)
        self.assertEqual(results.rows[0].values['Booking State'], 'Done')
        self.assertEqual(results.rows[0].values['Contract State'], 'New')

        self.sender.release_single_sided_trade_id(trade_id)
        values = [
            {'page': 'Main', 'field': "Notional", 'value': "2000,000.00"}
        ]
        dvh = self.sender.compose_post_trade_event(trade_id, 1, 'biamend', 'Partial Termination',
                                                   self.receiver_ss.participant.name, self.receiver_ss.user.long_name, values)
        self.sender.compose_trade_action_affirm(dvh)
        self.sender.release_single_sided_trade_id(trade_id)

        results = self.sender.blotter_search('Trade ID|is|{t}'.format(t=trade_id))
        row = results.get_rows_by_trade_id(trade_id)
        self.assertEqual(row.values['Contract State'], 'Amended')
        self.assertEqual(self.sender.compose_window_control(row.dvh, 'LFDT', 'Main', 'Notional').v, '2M')

        self.row = ['FCA', 'Partial Termination Single Sided workflow', trade.trade_data['product'], self.sender.username,
                    self.receiver_ss.user.username, trade_id, 'NA']


    def test_ssp_error_correction(self):
        """Test Error correction workflow for Brexit E2E workflow"""

        trade = AddressedTrade('test/trades/ZCInflationSwap.txt', self.sender_le, self.receiver_ss.le.name)
        trade.update('Template Selection', 'Main', 'Currency', 'USD')
        trade.append('LFDT', 'DF Reporting', 'Off Platform Confirmed', 'Electronic')

        trade_id = self.sender.composed_single_sided_trade_id('direct', self.receiver_ss.participant.name,
                                                              self.receiver_ss.user.long_name, trade.json())

        results = self.sender.blotter_search('Trade ID|is|{t}'.format(t=trade_id))

        self.assertEqual(len(results.rows), 1)
        self.assertEqual(results.rows[0].values['Trade ID'], trade_id)
        self.assertEqual(results.rows[0].values['Booking State'], 'Done')
        self.assertEqual(results.rows[0].values['Contract State'], 'New')

        self.sender.release_single_sided_trade_id(trade_id)

        dvh = self.sender.compose_post_trade_event(trade_id, 1, 'biamend', 'Error Correction', self.receiver_ss.participant.name,
                                                   self.receiver_ss.user.long_name, [])
        self.sender.compose_trade_action_affirm(dvh)
        self.sender.release_single_sided_trade_id(trade_id)

        results_send = self.sender.blotter_search('Trade ID|is|{t}'.format(t=trade_id))
        biamended_row_send = results_send.get_rows_by_trade_id(trade_id)
        self.assertEqual(biamended_row_send.values['Contract State'], 'Amended')

        self.row = ['FCA', 'Error Correction Single Sided workflow', trade.trade_data['product'], self.sender.username,
                    self.receiver_ss.user.username, trade_id, 'NA']



    @gen_curried_tests(trade=['test/trades/CDSIndexSwaption.txt',
                              'test/trades/CDSMatrix.txt'])
    def test_ssp_uniamend(self, trade):
        """Test to create single sided deal and uniamend off platform confirm value for Brexit E2E workflow"""

        trade = AddressedTrade(trade, self.sender_le, self.receiver_ss.le.name)
        trade.append('LFDT', 'DF Reporting', 'Off Platform Confirmed', 'Electronic')
        trade = trade.json()
        # Start composing a new direct trade
        dvh = self.sender.compose_type('direct')
        dvh = self.sender.compose_address(dvh, 'sideA', self.receiver_ss.participant.name, self.receiver_ss.user.long_name)
        dvh = self.sender.compose_trade_product(dvh, trade['product'])
        self.sender.patch_trade_controls(dvh, 'Template Selection', trade)
        dvh = self.sender.compose_trade_action_next(dvh)
        self.sender.patch_trade_controls(dvh, 'LFDT', trade)

        # Taking the deal to released
        self.sender.compose_trade_action_affirm(dvh)
        trade_id = self.sender.compose_window_control(dvh, 'LFDT', 'Internal Data', 'Private Deal ID').v.split('/')[0]
        row = self.sender.wait_for_row('Active Deals', DoneSingleSided(trade_id))
        self.sender._post_actions_release_dvh(row.dvh)

        sender_value = [
            {"page": "DF Reporting", "field": "Off Platform Confirmed", "value": 'Electronic'}
        ]
        # Uniamend the deal by providing the locations
        self.sender.compose_pte_uniamend(trade_id, sender_value)
        results_send = self.sender.blotter_search('Trade ID|is|{t}'.format(t=trade_id))

        uniamended_row_send = results_send.get_rows_by_trade_id(trade_id)
        self.sender.get_deal_details(uniamended_row_send.dvh, 'Blotter')
        self.assertEqual(self.sender.deal_details_control(uniamended_row_send.dvh, 'LFDT', 'DF Reporting',
                                                          'Off Platform Confirmed').v, 'Electronic')
        self.row = ['FCA', 'Uniamend Single Sided workflow', trade['product'], self.sender.username, self.receiver_ss.user.username,
                    trade_id, 'NA']



    def test_ssp_biamend_exit_workflow(self):
        """Single Sided Biamend exit workflow for Brexit E2E workflow"""

        trade = AddressedTrade('test/trades/CapFloor.txt', self.sender_le, self.receiver_ss.le.name)
        trade.update("Template Selection", "Main", "Currency", "USD")
        trade.append('LFDT', 'DF Reporting', 'Off Platform Confirmed', 'Electronic')

        trade_id = self.sender.composed_single_sided_trade_id('direct', self.receiver_ss.participant.name,
                                                              self.receiver_ss.user.long_name, trade.json())

        results = self.sender.blotter_search('Trade ID|is|{t}'.format(t=trade_id))

        self.assertEqual(len(results.rows), 1)
        self.assertEqual(results.rows[0].values['Trade ID'], trade_id)
        self.assertEqual(results.rows[0].values['Booking State'], 'Done')
        self.assertEqual(results.rows[0].values['Contract State'], 'New')

        self.sender.release_single_sided_trade_id(trade_id)

        values = [
            {'page': "Processing", 'field': "Exit Reason", 'value': "exit reason please"}
        ]
        dvh = self.sender.compose_post_trade_event(trade_id, 1, 'biamend', 'Exit', self.receiver_ss.participant.name,
                                                   self.receiver_ss.user.long_name, values)
        self.sender.compose_trade_action_affirm(dvh)
        self.sender.release_single_sided_trade_id(trade_id)

        results = self.sender.blotter_search('Trade ID|is|{t}'.format(t=trade_id))
        row = results.get_rows_by_trade_id(trade_id)
        self.assertEqual(row.values['Contract State'], 'Exit')

        self.assertEqual(self.sender.compose_window_control(row.dvh, 'LFDT', 'Processing', 'Exit Reason').v,
                         'exit reason please')

        self.row = ['FCA', 'Exit Single Sided workflow', trade.trade_data['product'], self.sender.username, self.receiver_ss.user.username,
                    trade_id, 'NA']



    def test_ssp_booked_in_error(self):
        """Single Sided Cancel Book in Error workflow for Brexit E2E workflow"""

        trade = AddressedTrade('test/trades/BasisSwap.txt', self.sender_le, self.receiver_ss.le.name)
        trade.update('Template Selection', 'Main', 'Currency', 'USD')
        trade.append('LFDT', 'DF Reporting', 'Off Platform Confirmed', 'Electronic')

        trade_id = self.sender.composed_single_sided_trade_id('direct', self.receiver_ss.participant.name,
                                                              self.receiver_ss.user.long_name, trade.json())

        results = self.sender.blotter_search('Trade ID|is|{t}'.format(t=trade_id))

        self.assertEqual(len(results.rows), 1)
        self.assertEqual(results.rows[0].values['Trade ID'], trade_id)
        self.assertEqual(results.rows[0].values['Booking State'], 'Done')
        self.assertEqual(results.rows[0].values['Contract State'], 'New')

        self.sender.release_single_sided_trade_id(trade_id)
        values = [
            {
                "page": "Processing", "field": "Cancellation Reason", "value": "Booked in Error"
            }
        ]
        self.sender.compose_pte_cancel(trade_id, 1, self.receiver_ss.participant.name, self.receiver_ss.user.long_name, values)
        self.sender.release_single_sided_trade_id(trade_id)
        results = self.sender.blotter_search('Trade ID|is|{t}'.format(t=trade_id))
        row = results.get_rows_by_trade_id_and_version(trade_id, 2)
        self.assertEqual(row.values['Contract State'], 'Cancelled')
        self.assertEqual(row.values['Booking State'], 'Released')

        self.row = ['FCA', 'Booked in Error Single Sided workflow', trade.trade_data['product'], self.sender.username,
                    self.receiver_ss.user.username, trade_id, 'NA']



    def test_ssp_cancellation(self):
        """Test cancellation workflow for Brexit E2E workflow"""

        trade = AddressedTrade('test/trades/Equity_Share_Variance_Swap.txt', self.sender_le, self.receiver_ss.le.name)
        trade.append('LFDT', 'DF Reporting', 'Off Platform Confirmed', 'Electronic')
        trade_id = self.sender.composed_single_sided_trade_id('direct', self.receiver_ss.participant.name,
                                                              self.receiver_ss.user.long_name, trade.json())

        results = self.sender.blotter_search('Trade ID|is|{t}'.format(t=trade_id))

        self.assertEqual(len(results.rows), 1)
        self.assertEqual(results.rows[0].values['Trade ID'], trade_id)
        self.assertEqual(results.rows[0].values['Booking State'], 'Done')
        self.assertEqual(results.rows[0].values['Contract State'], 'New')

        self.sender.release_single_sided_trade_id(trade_id)

        self.sender.compose_pte_cancel(trade_id, 1, self.receiver_ss.participant.name, self.receiver_ss.user.long_name,
                                       "")
        self.sender.release_single_sided_trade_id(trade_id)

        results = self.sender.blotter_search('Trade ID|is|{t}'.format(t=trade_id))
        row = results.get_rows_by_trade_id_and_version(trade_id, 2)

        self.assertEqual(row.values['Contract State'], 'Cancelled')
        self.assertEqual(row.values['Booking State'], 'Released')

        self.row = ['FCA', 'Cancellation Single Sided workflow', trade.trade_data['product'], self.sender.username,
                    self.receiver_ss.user.username, trade_id, 'NA']



    def test_ssp_KnockOut_Accumulator(self):
        """KnockOut Single Sided Accumulator workflow for Brexit E2E workflow"""

        trade = AddressedTrade('test/trades/Equity_Accumulator.txt', self.sender_le, self.receiver_ss.le.name)
        trade.update('Template Selection', 'Main', 'Equity Panel:Main|Equity Name', 'ex')
        trade.append('LFDT', 'Main', 'Knock Out Commencement Date', self.extended_date(0))
        trade.append('LFDT', 'DF Reporting', 'Off Platform Confirmed', 'Electronic')

        trade_id = self.sender.composed_single_sided_trade_id('direct', self.receiver_ss.participant.name,
                                                              self.receiver_ss.user.long_name, trade.json())

        results = self.sender.blotter_search('Trade ID|is|{t}'.format(t=trade_id))

        self.assertEqual(len(results.rows), 1)
        self.assertEqual(results.rows[0].values['Trade ID'], trade_id)
        self.assertEqual(results.rows[0].values['Booking State'], 'Done')
        self.assertEqual(results.rows[0].values['Contract State'], 'New')

        self.sender.release_single_sided_trade_id(trade_id)

        # Perform Knock-Out
        results = self.sender.blotter_search('Trade ID|is|{t}'.format(t=trade_id))
        row = results.get_rows_by_trade_id(trade_id)
        dvh = self.sender.compose_pte_dvh_action(row.dvh, 'knockout')
        self.sender.patch_trade_control(dvh, 'LFDT', 'Knock Out', 'Total Number of Shares', '25')
        self.sender.compose_trade_action_affirm(dvh)
        self.sender.release_single_sided_trade_id(trade_id)
        results = self.sender.blotter_search('Trade ID|is|{t}'.format(t=trade_id))
        row = results.get_rows_by_trade_id_and_version(trade_id, 2)
        self.assertEqual(row.values['Contract State'], 'Cancelled')
        self.assertEqual(row.values['Booking State'], 'Released')
        self.sender.get_deal_details(row.dvh, 'Blotter')
        self.assertEqual(self.sender.deal_details_control(row.dvh, 'LFDT', 'Knock Out', 'Total Number of Shares').v,
                         '25')

        self.row = ['FCA', 'KnockOut Single Sided', trade.trade_data['product'], self.sender.username, self.receiver_ss.user.username,
                    trade_id, 'NA']


    def test_ssp_exercise_swaption_physical(self):
        """Swaption Physical Exercise Single Sided for Brexit E2E workflow"""

        trade = AddressedTrade('test/trades/Swaption.txt', self.sender_le, self.receiver_ss.le.name)
        trade.update('Template Selection', 'Main', 'Currency', 'USD')
        # update trade to physical auto
        trade.update("LFDT", "Main", "Option Settlement", "Physical")
        trade.update("LFDT", "Option Exercise", "Option Automatic Exercise", "true")
        trade.append('LFDT', 'DF Reporting', 'Off Platform Confirmed', 'Electronic')

        trade_id = self.sender.composed_single_sided_trade_id('direct', self.receiver_ss.participant.name,
                                                              self.receiver_ss.user.long_name, trade.json())

        results = self.sender.blotter_search('Trade ID|is|{t}'.format(t=trade_id))

        self.assertEqual(len(results.rows), 1)
        self.assertEqual(results.rows[0].values['Trade ID'], trade_id)
        self.assertEqual(results.rows[0].values['Booking State'], 'Done')
        self.assertEqual(results.rows[0].values['Contract State'], 'New')

        self.sender.release_single_sided_trade_id(trade_id)

        dvh = self.sender.compose_pte_exercise(trade_id, self.receiver_ss, [])
        self.sender.compose_trade_action_affirm(dvh)
        self.sender.release_single_sided_trade_id(trade_id)

        # get and check new IRS trade
        self.sender.get_notifications()
        results = self.sender.blotter_search('Activity Date|today~' +
                                             'Contract State|New~' +
                                             'Product Type|IRS~' +
                                             'Trader|{trader}'.format(trader=self.sender.user.long_name))
        found_trades = [row['Trade ID'] for row in results.get_rows() if row['Trade ID'] > trade_id]
        assert len(found_trades) == 1
        row = results.get_rows_by_trade_id(found_trades[0])
        self.assertEqual(self.sender.compose_window_control(row.dvh, 'LFDT', 'Processing', 'Parent Application ID').v,
                         trade_id)
        self.assertEqual(row.values['Booking State'], 'Released')

        self.row = ['FCA', 'Swaption Exercise Physical Single Sided', trade.trade_data['product'], self.sender.username,
                    self.receiver_ss.user.username, trade_id, str(found_trades[0])]



    def test_ssp_2step_allocations(self):
        """Test 2 step allocation Single Sided workflow for Brexit E2E workflow"""

        trade = AddressedTrade('test/trades/FRA.txt', self.sender_le, self.receiver_ss.le.name)
        trade.update("Template Selection", "Main", "Currency", "USD")
        trade.append('LFDT', 'DF Reporting', 'Off Platform Confirmed', 'Electronic')

        trade_id = self.sender.composed_single_sided_trade_id('direct', self.receiver_ss.participant.name,
                                                              self.receiver_ss.user.long_name, trade.json())

        results = self.sender.blotter_search('Trade ID|is|{t}'.format(t=trade_id))

        self.assertEqual(len(results.rows), 1)
        self.assertEqual(results.rows[0].values['Trade ID'], trade_id)
        self.assertEqual(results.rows[0].values['Booking State'], 'Done')
        self.assertEqual(results.rows[0].values['Contract State'], 'New')

        self.sender.release_single_sided_trade_id(trade_id)

        dvh = self.sender.compose_post_trade_event(trade_id,1,'biamend','Amendment',self.receiver_ss.participant.name,
                                                   self.receiver_ss.user.long_name,[])

        self.sender.allocation_allocated_true(dvh)
        self.sender.allocation_add_row(dvh)
        self.sender.allocation_set_value(dvh, 'A', 1, "Not'l %", 40)

        self.sender.compose_trade_action_affirm(dvh)
        self.sender.release_single_sided_trade_id(trade_id)

        search = 'Trade ID|is in the list|{t}~Contract State|Allocated~Booking State|is|Released'.format(t=trade_id)

        results = self.sender.wait_for_blotter_search(search, Allocated(trade_id))

        grid = self.sender.compose_window_grid(results.rows[0].dvh, 'LFDT', 'Allocation', 'Allocation Grid A')
        self.assertEqual(grid.displayed_value(0, 'Notional'), '5853807.46')
        self.assertEqual(grid.displayed_value(1, 'Notional'), '3902538.31')

        self.row = ['FCA', '2 Step Allocation Single Sided ', trade.trade_data['product'], self.sender.username,
                    self.receiver_ss.user.username, trade_id, 'NA']


    def test_ssp_partial_exercise(self):
        """Partial Exercise Single Sided Workflow for Brexit E2E workflow"""

        trade = AddressedTrade('test/trades/EIO_Europe.txt', self.sender_le, self.receiver_ss.le.name)
        trade.append('LFDT', 'DF Reporting', 'Off Platform Confirmed', 'Electronic')

        trade_id = self.sender.composed_single_sided_trade_id('direct', self.receiver_ss.participant.name,
                                                              self.receiver_ss.user.long_name, trade.json())

        results = self.sender.blotter_search('Trade ID|is|{t}'.format(t=trade_id))

        self.assertEqual(len(results.rows), 1)
        self.assertEqual(results.rows[0].values['Trade ID'], trade_id)
        self.assertEqual(results.rows[0].values['Booking State'], 'Done')
        self.assertEqual(results.rows[0].values['Contract State'], 'New')

        self.sender.release_single_sided_trade_id(trade_id)

        values = [
            {'page': 'Exercise', 'field': 'Exercise Price', 'value': '1000'},
            {'page': 'Exercise', 'field': 'Exercise Price Currency', 'value': 'EUR'},
            {'page': 'Exercise', 'field': 'Exercise Quantity', 'value': '1'}
        ]
        exercise_type = 'Partial'
        dvh = self.sender.compose_pte_exercise_option(trade_id, self.receiver_ss, values, exercise_type)
        self.sender.compose_trade_action_affirm(dvh)
        self.sender.release_single_sided_trade_id(trade_id)
        results = self.sender.blotter_search('Trade ID|is|{t}'.format(t=trade_id))
        row = results.get_rows_by_trade_id(trade_id)
        self.assertEqual(row.values['Contract State'], 'Amended')
        self.assertEqual(row.values['Booking State'], 'Released')

        self.row = ['FCA', 'Partial Exercise Single Sided', trade.trade_data['product'], self.sender.username,
                    self.receiver_ss.user.username, trade_id, 'NA']



    def test_ssp_exercise_full_eso_american(self):
        # Full exercise workflow for Brexit E2E workflow

        trade = AddressedTrade('test/trades/ESO_American.txt', self.sender_le, self.receiver_ss.le.name)
        trade.append('LFDT', 'DF Reporting', 'Off Platform Confirmed', 'Electronic')
        trade_id = self.sender.composed_single_sided_trade_id('direct', self.receiver_ss.participant.name,
                                                             self.receiver_ss.user.long_name, trade.json())

        results = self.sender.blotter_search('Trade ID|is|{t}'.format(t=trade_id))

        self.assertEqual(len(results.rows), 1)
        self.assertEqual(results.rows[0].values['Trade ID'], trade_id)
        self.assertEqual(results.rows[0].values['Booking State'], 'Done')
        self.assertEqual(results.rows[0].values['Contract State'], 'New')

        self.sender.release_single_sided_trade_id(trade_id)


        values = [
            {'page': 'Exercise', 'field': 'Exercise Price', 'value': '200'},
            {'page': 'Exercise', 'field': 'Exercise Price Currency', 'value': 'EUR'}
        ]
        exercise_type = 'Full'

        sender_dvh = self.sender.compose_pte_exercise_option(trade_id, self.receiver_ss, values, exercise_type)

        self.sender.compose_trade_action_affirm(sender_dvh)

        results = self.sender.blotter_search('Trade ID|is|{}'.format(trade_id))
        row = results.get_rows_by_trade_id(trade_id)
        sender_dvh = row.dvh

        self.sender._post_actions_release_dvh(sender_dvh)

        results = self.sender.blotter_search('Trade ID|is|{}'.format(trade_id))
        sender_row = results.get_rows_by_trade_id(trade_id)
        self.assertEqual(sender_row.values['Version'], '2')
        self.assertEqual(sender_row.values['Booking State'], 'Released')
        self.assertEqual(sender_row.values['Contract State'], 'Exercised')

        self.row = ['FCA', 'Full Exercise Single Sided', trade.trade_data['product'], self.sender.username,
                    self.receiver_ss.user.username, trade_id, 'NA']



    def test_ssp_full_termination_workflow(self):
        """Full Termination Single Sided workflow for Brexit E2E workflow"""

        trade = AddressedTrade('test/trades/ESVS_direct.txt', self.sender_le, self.receiver_ss.le.name)
        trade.append('LFDT', 'DF Reporting', 'Off Platform Confirmed', 'Electronic')
        trade_id = self.sender.composed_single_sided_trade_id('direct', self.receiver_ss.participant.name,
                                                              self.receiver_ss.user.long_name, trade.json())

        results = self.sender.blotter_search('Trade ID|is|{t}'.format(t=trade_id))

        self.assertEqual(len(results.rows), 1)
        self.assertEqual(results.rows[0].values['Trade ID'], trade_id)
        self.assertEqual(results.rows[0].values['Booking State'], 'Done')
        self.assertEqual(results.rows[0].values['Contract State'], 'New')

        self.sender.release_single_sided_trade_id(trade_id)

        results = self.sender.blotter_search('Trade ID|is|{t}'.format(t=trade_id))
        row = results.get_rows_by_trade_id(trade_id)
        dvh = self.sender.compose_pte_dvh_action(row.dvh, 'biamend')

        self.sender.patch_trade_control(dvh, 'Amendment', 'Main', 'Amendment Reason', 'Termination')
        self.sender.patch_trade_control(dvh, 'Amendment', 'Main', 'Termination Type', 'Full')
        self.sender.patch_trade_control(dvh, 'Amendment', 'Main', 'OK', '_button_clicked_')
        self.sender.patch_trade_control(dvh, 'LFDT', 'Termination', 'Termination Direction A', 'Pay')
        self.sender.patch_trade_control(dvh, 'LFDT', 'Termination', 'Termination Premium', '100')
        self.sender.compose_trade_action_affirm(dvh)
        self.sender.release_single_sided_trade_id(trade_id)

        results = self.sender.blotter_search('Trade ID|is|{t}'.format(t=trade_id))
        row = results.get_rows_by_trade_id_and_version(trade_id, 2)
        self.assertEqual(row.values['Booking State'], 'Released')
        self.assertEqual(row.values['Contract State'], 'Cancelled')

        self.row = ['FCA', 'Full Termination Single Sided', trade.trade_data['product'], self.sender.username, self.receiver_ss.user.username,
                    trade_id, 'NA']



    def test_ssp_PartialDecrease(self):
        """ Decrease Partial Deal for Brexit E2E workflow"""

        trade = AddressedTrade('test/trades/ESDS_new.txt', self.sender_le, self.receiver_ss.le.name)
        trade.update("Template Selection", "Main", "Equity Panel:Main|Equity RIC", "SPDV.N")
        trade.append('LFDT', 'DF Reporting', 'Off Platform Confirmed', 'Electronic')
        trade_id = self.sender.composed_single_sided_trade_id('direct', self.receiver_ss.participant.name,
                                                              self.receiver_ss.user.long_name, trade.json())

        results = self.sender.blotter_search('Trade ID|is|{t}'.format(t=trade_id))

        self.assertEqual(len(results.rows), 1)
        self.assertEqual(results.rows[0].values['Trade ID'], trade_id)
        self.assertEqual(results.rows[0].values['Booking State'], 'Done')
        self.assertEqual(results.rows[0].values['Contract State'], 'New')

        self.sender.release_single_sided_trade_id(trade_id)

        results = self.sender.blotter_search('Activity Date|today')
        row = results.get_rows_by_trade_id(trade_id)
        self.assertEqual(row.values['Contract State'], 'New')

        # Setting new and decreased Option Quantity and Premium
        original_quantity = trade.get('LFDT', 'Main', 'Option Quantity')
        decreased_quantity = str(int(original_quantity) / 2)

        values = [
            {"page": "Decrease", "field": "Inc/Dec Quantity", "value": decreased_quantity}
        ]

        dvh = self.sender.compose_decrease(trade_id, 1, 'Partial', self.receiver_ss.participant.name,
                                           self.receiver_ss.user.long_name, values)

        self.sender.compose_trade_action_affirm(dvh)
        self.sender.release_single_sided_trade_id(trade_id)

        results = self.sender.blotter_search('Trade ID|is|{t}'.format(t=trade_id))
        row = results.get_rows_by_trade_id(trade_id)
        self.assertEqual(row.values['Contract State'], 'Amended')
        self.assertEqual(self.sender.compose_window_control(row.dvh, 'LFDT', 'Main', 'Option Quantity').v, '5')

        self.row = ['FCA', 'Partial Decrease Single Sided', trade.trade_data['product'], self.sender.username,
                    self.receiver_ss.user.username, trade_id, 'NA']



    def test_ssp_KnockIn_EIO_BarrierOption(self):
        """Test Single Sided Knock In EIO Barrier Option for Brexit E2E workflow"""

        trade = AddressedTrade('test/trades/EIO.txt', self.sender_le, self.receiver_ss.le.name).json()

        # Start composing a new trade
        dvh = self.sender.compose_type('direct')
        dvh = self.sender.compose_address(dvh, 'sideA', self.receiver_ss.participant.name, self.receiver_ss.user.long_name)
        dvh = self.sender.compose_trade_product(dvh, trade['product'])
        self.sender.patch_trade_controls(dvh, 'Template Selection', trade)
        dvh = self.sender.compose_trade_action_next(dvh)

        self.sender.patch_trade_controls(dvh, 'LFDT', trade)
        self.sender.patch_trade_control(dvh, 'LFDT', 'Barrier Option', 'Barrier Type', 'Knock In')
        self.sender.patch_trade_control(dvh, 'LFDT', 'Barrier Option', 'Knock In Event', 'Standard')
        self.sender.patch_trade_control(dvh, 'LFDT', 'Barrier Option', 'Knock In Price', '550')
        self.sender.patch_trade_control(dvh, 'LFDT', 'Barrier Option', 'Knock In Valuation Time',
                                        'Continuous Observation')

        # Taking te deal to released state from both sides
        self.sender.compose_trade_action_affirm(dvh)
        trade_id = self.sender.compose_window_control(dvh, 'LFDT', 'Internal Data', 'Private Deal ID').v.split('/')[0]
        row = self.sender.wait_for_row('Active Deals', DoneSingleSided(trade_id))
        self.sender._post_actions_release_dvh(row.dvh)

        # Perform Knock-In PTE
        results = self.sender.blotter_search('Trade ID|is|{t}'.format(t=trade_id))
        row = results.get_rows_by_trade_id(trade_id)
        dvh = self.sender.compose_pte_dvh_action(row.dvh, 'biamend')
        self.sender.patch_trade_control(dvh, 'Amendment', 'Main', 'Amendment Reason', 'Knock In')
        self.sender.patch_trade_control(dvh, 'Amendment', 'Main', 'OK', '_button_clicked_')
        self.sender.patch_trade_control(dvh, 'LFDT', 'Barrier Option', 'Knock In Observation Date',
                                        self.extended_date(1))
        self.sender.compose_trade_action_affirm(dvh)
        results = self.sender.blotter_search('Trade ID|is|{t}'.format(t=trade_id))
        row = results.get_rows_by_trade_id_and_version(trade_id, 2)

        self.sender._post_actions_release_dvh(row.dvh)
        self.sender.wait_until_row_is_removed('Active Deals', Row(dvh=dvh))

        results = self.sender.blotter_search('Trade ID|is|{t}'.format(t=trade_id))
        row = results.get_rows_by_trade_id_and_version(trade_id, 2)
        self.assertEqual(row.values['Contract State'], 'Amended')
        self.assertEqual(row.values['Booking State'], 'Released')
        self.sender.get_deal_details(row.dvh, 'Blotter')
        self.assertEqual(self.sender.deal_details_control(row.dvh, 'LFDT', 'Barrier Option', 'Knock In Observation Date').v,
                         self.extended_date(1))

        self.row = ['FCA', 'KnockIn Single Sided workflow', trade['product'], self.sender.username, self.receiver_ss.user.username,
                    trade_id, 'NA']


    def test_ssp_KnockOut_ESO_BarrierOption(self):
        """Knock Out workflow for Brexit E2E workflow"""

        trade = AddressedTrade('test/trades/ESO.txt', self.sender_le, self.receiver_ss.le.name).json()

        # Start composing a new trade
        dvh = self.sender.compose_type('direct')
        dvh = self.sender.compose_address(dvh, 'sideA', self.receiver_ss.participant.name,
                                          self.receiver_ss.user.long_name)
        dvh = self.sender.compose_trade_product(dvh, trade['product'])
        self.sender.patch_trade_controls(dvh, 'Template Selection', trade)
        dvh = self.sender.compose_trade_action_next(dvh)

        self.sender.patch_trade_controls(dvh, 'LFDT', trade)
        self.sender.patch_trade_control(dvh, 'LFDT', 'Barrier Option', 'Barrier Type', 'Knock Out')
        self.sender.patch_trade_control(dvh, 'LFDT', 'Barrier Option', 'KO Event', 'Standard')
        self.sender.patch_trade_control(dvh, 'LFDT', 'Barrier Option', 'Knock Out Price', '500')
        self.sender.patch_trade_control(dvh, 'LFDT', 'Barrier Option', 'Knock Out Valuation Time',
                                        'Continuous Observation')

        # Taking te deal to released state from both sides
        self.sender.compose_trade_action_affirm(dvh)
        trade_id = self.sender.compose_window_control(dvh, 'LFDT', 'Internal Data', 'Private Deal ID').v.split('/')[0]
        row = self.sender.wait_for_row('Active Deals', DoneSingleSided(trade_id))
        self.sender._post_actions_release_dvh(row.dvh)

        # Perform Knock-In PTE
        results = self.sender.blotter_search('Trade ID|is|{t}'.format(t=trade_id))
        row = results.get_rows_by_trade_id(trade_id)
        dvh = self.sender.compose_pte_dvh_action(row.dvh, 'biamend')
        self.sender.patch_trade_control(dvh, 'Amendment', 'Main', 'Amendment Reason', 'Knock Out')
        self.sender.patch_trade_control(dvh, 'Amendment', 'Main', 'OK', '_button_clicked_')
        self.sender.patch_trade_control(dvh, 'LFDT', 'Barrier Option', 'Knock Out Observation Date',
                                        self.extended_date(1))
        self.sender.compose_trade_action_affirm(dvh)
        results = self.sender.blotter_search('Trade ID|is|{t}'.format(t=trade_id))
        row = results.get_rows_by_trade_id_and_version(trade_id, 2)

        self.sender._post_actions_release_dvh(row.dvh)

        results = self.sender.blotter_search('Trade ID|is|{t}'.format(t=trade_id))
        row = results.get_rows_by_trade_id_and_version(trade_id, 2)
        self.assertEqual(row.values['Contract State'], 'Cancelled')
        self.assertEqual(row.values['Booking State'], 'Released')
        self.sender.get_deal_details(row.dvh, 'Blotter')
        self.assertEqual( self.sender.deal_details_control(row.dvh, 'LFDT', 'Barrier Option', 'Knock Out Observation Date').v,
            self.extended_date(1))

        self.row = ['FCA', 'KnockOut Single Sided workflow', trade['product'], self.sender.username, self.receiver_ss.user.username,
                    trade_id, 'NA']



    def test_ssp_Inc_PTE_Amendment(self):
        """Increase PTE  and Increase Amendment workflow for Brexit E2E workflow """

        trade = AddressedTrade('test/trades/EIS.txt', self.sender_le, self.receiver_ss.le.name).json()

        trade_id = self.sender.composed_single_sided_trade_id('direct', self.receiver_ss.participant.name,
                                                              self.receiver_ss.user.long_name, trade)

        results = self.sender.blotter_search('Trade ID|is|{t}'.format(t=trade_id))

        self.assertEqual(len(results.rows), 1)
        self.assertEqual(results.rows[0].values['Trade ID'], trade_id)
        self.assertEqual(results.rows[0].values['Booking State'], 'Done')
        self.assertEqual(results.rows[0].values['Contract State'], 'New')

        self.sender.release_single_sided_trade_id(trade_id)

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

        new_trade_id = results.rows[0].values['Trade ID']
        self.sender.release_single_sided_trade_id(new_trade_id)
        time.sleep(10)
        results = self.sender.blotter_search('Trade ID|is|{t}'.format(t=trade_id))
        self.assertEqual(len(results.rows), 2)
        row = results.get_rows_by_trade_id_and_version(trade_id, 2)
        self.sender.get_deal_details(row.dvh, 'Blotter')
        self.assertEqual(self.sender.compose_window_control(row.dvh, 'LFDT', 'Main', 'Number Of Shares').v, '504')

        self.assertEqual(row.values['Booking State'], 'Released')
        self.assertEqual(row.values['Contract State'], 'Amended')

        self.row_1 = ['FCA', 'Increase Single Sided Worklfow', trade['product'], self.sender.username, self.receiver_ss.user.username,
                      trade_id, new_trade_id]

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

        new_trade_id = results.rows[1].values['Trade ID']
        self.sender.release_single_sided_trade_id(new_trade_id)
        time.sleep(20)
        results = self.sender.blotter_search('Trade ID|is|{t}'.format(t=trade_id))
        self.assertEqual(len(results.rows), 3)
        row1 = results.get_rows_by_trade_id_and_version(trade_id, 3)
        self.sender.get_deal_details(row.dvh, 'Blotter')
        self.assertEqual(self.sender.compose_window_control(row1.dvh, 'LFDT', 'Main', 'Number Of Shares').v, '505')

        self.assertEqual(row1.values['Booking State'], 'Released')
        self.assertEqual(row1.values['Contract State'], 'Amended')

        self.row = ['ESMA', 'Increase Amendment Single Sided', trade['product'], self.sender.username, self.receiver_ss.user.username,
                    trade_id, new_trade_id]



if __name__ == '__main__':
    TestProgramEx()