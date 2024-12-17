from pyrest.api import TestCase, released_trade_id, composed_trade_id, released_biamended_deal, \
    released_brokered_broker_id, released_cancelled_deal
from datetime import datetime, timedelta, date
from test_common import *
from pyrest.trade_data import AddressedTrade,TradeData
from test_common import TestProgramEx,gen_curried_tests
from pyrest.trade_data import AddressedPrimeBrokerTrade, AddressedTrade,create_two_nearly_matching_trades, \
    AddressedBrokerTrade


from pyrest.tc_web_client.row import Row, DoneNew, NewMatchPending,DoneSingleSided, NewMatchReleased,\
NewMatchNotPickedUp,PendingAmended, AmendedWithNewTradeIDSender,AmendedNewTradeID, SubmittedExit, Exit, AmendedWithNewTradeIDSender_new,AmendedNewTradeID_new, PulledRevise,\
DealPulled, PulledReviseReceiver, Connected
from pyapi.swxml import  GetValue
import random
import os
import csv
from pyrest.tc_web_client.row import NewNovated, Novated, CancelledReleased,Amended,AmendedE,ReleaseAmendedE,AmendedPickE, DoneNewPrimeBrokered,\
SubmittedNewPrimeBrokered, PrimeBrokered, AgreedPrimeBrokered, AmendedPick, DoneAmended, Exercised, ReleaseExercised, Allocated, SubmittedAmended, PullAmended,\
    PickedUpAmended, Amended, AmendedClose, AmendedWithdrawn, New, RejectByDealer, Withdraw, Submitted,\
SubmittedNewPrimeBrokered, SubmittedPrimeBrokered, PulledPrimeBrokered, PickedUpPrimeBrokered, \
    PickedUp, DoneNew, NewAllocation, DoneNew, NewMatchPending,DoneSingleSided, NewMatchReleased,\
NewMatchNotPickedUp, PendingCancelMatch, CancelledNewTradeID, CancelledWithNewTradeIDSender, CancelledNewTradeID_new, CancelledWithNewTradeIDSender_new, PickedUpAmended
from test_common import TestProgramEx,gen_curried_tests,currency_tag, user_type_tag, product_tag, interface_tag, workflow_tag,\
regime_tag, specid_tag


class TestMasEquitiesReporting(TestCase):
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
                    'bics': ['_ESRS', '_ESRS1'],
                    'participant_attributes': {'Trade.Strategy': 'T', 'Receive.Strategy': 'T'},
                    'users_permissions': {'sender': ['ViewReportMessageContents'],
                                          'receiver': ['ViewReportMessageContents'],}

                    }

    sender_le = '0859bklegalentityA1'
    receiver_le = '0859bklegalentityB1'
    incoming_le = '0859bklegalentityC1'
    row = []
    row_1 = []
    def setUp(self):
        self.sender = self.tc_web_logged_on(self.users['sender'])
        self.sender_match = self.tc_web_logged_on(self.users['sender_match'])
        self.sender.add_columns_to_folder('Active Deals', 'Contract State', 'Message', 'Broker ID')
        self.sender.add_columns_to_folder('Blotter', 'Matching Trade ID', 'Number Of Shares', 'Broker Trade ID')
        self.sender.add_columns_to_folder('Brokered Deals', 'Broker ID')
        self.sender_match.add_columns_to_folder('Blotter', 'Matching Trade ID', 'Number Of Shares')
        #self.sender_match.add_columns_to_folder('Unmatched', 'Booking State', 'Suggest Match With')

        self.receiver_match = self.tc_web_logged_on(self.users['receiver_match'])
        self.receiver = self.tc_web_logged_on(self.users['receiver'])
        self.receiver.add_columns_to_folder('Direct Deals', 'Contract State')
        self.receiver.add_columns_to_folder('Active Deals', 'Contract State', 'Message', 'Broker ID')
        self.receiver.add_columns_to_folder('Brokered Deals', 'Broker ID')
        self.receiver.add_columns_to_folder('Blotter', 'Trade ID', 'Matching Trade ID', 'Number Of Shares', 'Broker Trade ID')
        self.receiver_match.add_columns_to_folder('Blotter', 'Matching Trade ID', 'Number Of Shares')
        #self.receiver_match.add_columns_to_folder('Unmatched', 'Booking State', 'Suggest Match With')
#        self.receiver_match.add_columns_to_folder('Suggested Matches', 'Suggest Match With')
        self.receiver_ss = self.single_sided_user(self.users['receiver_ss'])
        self.broker = self.tc_web_logged_on(self.users['broker'])
        self.broker.add_columns_to_folder('Active Deals', 'Broker ID')
        self.broker.add_columns_to_folder('Results', 'Trade ID', 'Contract State', 'Deal Date', 'Deal Status')
        self.incoming = self.tc_web_logged_on(self.users['incoming'])

    # @staticmethod
    # def define_BK_LEs(community, participant):
    #     """Providing reporting ESMA permissions to LEs"""
    #
    #     le_maseq = participant.defined_LEs['_ESRS']
    #     le_maseq.add_identifier('LEI', '549300FSLUWD8ETI2P24', '')
    #     le_maseq.add_rep_type_prefs('EMIR', 'Interest Rate Products', 'CONF', 'SSD', 'Full', 'Yes if ESMA')
    #     le_maseq.add_rep_type_prefs('EMIR', 'Interest Rate Products', 'CCP Leg', 'SSD', 'Full', 'Yes if ESMA')
    #     le_maseq.add_rep_type_prefs('EMIR', 'Interest Rate Products', 'CCP Leg', 'DSD', 'Full', 'Yes if ESMA')
    #     le_maseq.add_rep_type_prefs('EMIR', 'Interest Rate Products', 'PTC', '', '', 'Yes if ESMA')
    #     #For Equity
    #     le_maseq.add_rep_type_prefs('EMIR', 'Equity Derivatives', 'CONF', 'SSD', 'Full', 'Yes if ESMA')
    #     le_maseq.add_rep_type_prefs('EMIR', 'Equity Derivatives', 'CONF', 'DSD', 'Full', 'Yes if ESMA')
    #     le_maseq.add_rep_type_prefs('EMIR', 'Equity Derivatives', 'CCP Leg', 'SSD', 'Full', 'Yes if ESMA')
    #     le_maseq.add_rep_type_prefs('EMIR', 'Equity Derivatives', 'CCP Leg', 'DSD', 'Full', 'Yes if ESMA')
    #     le_maseq.add_rep_type_prefs('EMIR', 'Equity Derivatives', 'PTC', '', '', 'Yes if ESMA')
    #     #For Credits
    #     le_maseq.add_rep_type_prefs('EMIR', 'Credit Derivatives', 'PTC', '', '', 'Yes if ESMA')
    #     #Setting Product group preference
    #     le_maseq.add_rep_product_group_prefs('EMIR', 'EMIR', 'Interest Rate Products', 'T', 'F', 'ETR', 'T', 'F')
    #     le_maseq.add_rep_product_group_prefs('EMIR', 'EMIR', 'Equity Derivatives', 'T', 'F', 'ETR', 'T', 'F')
    #     pgp_tdrp = le_maseq.add_rep_product_group_prefs('EMIR',
    #  'EMIR', 'Credit Derivatives', 'T', 'F', 'ETR', 'T', 'F')
    #     pgp_tdrp.determine_jurisdiction = 'T'
    #     # Setting Reporting Classification
    #     le_maseq_A = participant.define_LE('_ESRS1')
    #     le_maseq_A.add_identifier('LEI', '549300V2LQD6SX1WIG70', '')

    def csv_writer(self, row):
        #To write to CSV file
        filename = os.path.abspath('CFTC+CAN_traderig5_7nov23ds.csv')
        with open(filename, 'ab') as f:
            write = csv.writer(f)
            write.writerow(row)
            f.close()

    def tearDown(self):
        self.csv_writer(self.row)

    def extended_date(self, time_delta):
            extended_date = date.today() + timedelta(days=time_delta)
            return datetime.strftime(extended_date, '%Y/%m/%d')

    @workflow_tag('Affirmation')
    @user_type_tag("Dealer")
    @interface_tag("TC_Web")
    @product_tag("CDS Matrix", "CDS Index")
    @regime_tag("CFTC")
    @specid_tag("RM-1964", "MWDEV-58291")
    @gen_curried_tests(trade=['test/trades/IRS_EUR_UPI.txt',
                              'test/trades/CDSIndex_UPI.txt',
                              'test/trades/GP_new1.txt',
                              'test/trades/CDSMaster_UPI.txt'

                              ])
    def testaadirectdeal_workflownoa_1(self, trade):
        """Test for new deal workflow for CFTC regime"""

        trade = AddressedTrade(trade, self.sender_le, self.receiver_le).json()
        trade_id = released_trade_id('direct', self.sender, self.receiver, trade)

        results = self.sender.blotter_search('Trade ID|is|{t}'.format(t=trade_id))
        self.assertEqual(len(results.rows), 1)
        self.assertEqual(results.rows[0].values['Booking State'], 'Released')
        self.assertEqual(results.rows[0].values['Contract State'], 'New')

        results = self.receiver.blotter_search('Trade ID|is|{t}'.format(t=trade_id))
        self.assertEqual(len(results.rows), 1)
        self.assertEqual(results.rows[0].values['Booking State'], 'Released')
        self.assertEqual(results.rows[0].values['Contract State'], 'New')

        self.row = ['Direct Dealer', trade['product'], self.sender.username, self.receiver.username, trade_id, 'NA']



   # @gen_curried_tests(trade=['test/trades/CDSMaster.txt',
   #
   #                                          ])
   #  def test_directdealwithBacklodingtrue_workflow3(self, trade):
   #                      """Test for new deal workflow for CFTC regime"""
   #
   #                      trade = AddressedTrade(trade, self.sender_le, self.receiver_le).json()
   #                      trade_id = released_trade_id('direct', self.sender, self.receiver, trade)
   #
   #                      results = self.sender.blotter_search('Trade ID|is|{t}'.format(t=trade_id))
   #                      self.assertEqual(len(results.rows), 1)
   #                      self.assertEqual(results.rows[0].values['Booking State'], 'Released')
   #                      self.assertEqual(results.rows[0].values['Contract State'], 'New')
   #
   #                      results = self.receiver.blotter_search('Trade ID|is|{t}'.format(t=trade_id))
   #                      self.assertEqual(len(results.rows), 1)
   #                      self.assertEqual(results.rows[0].values['Booking State'], 'Released')
   #                      self.assertEqual(results.rows[0].values['Contract State'], 'New')
   #
   #                      self.row = ['Direct Dealer ', trade['product'], self.sender.username, self.receiver.username, trade_id, 'NA']






    @workflow_tag('Affirmation')
    @user_type_tag("Dealer", "Single Sided")
    @interface_tag("TC_Web")
    @product_tag("Equity Index Swap", "Equity Share Option", "Equity Accumulator", "Equity Index Dividend Swap",
                 "Equity Share Volatility Swap", "Equity Share Swap", "Equity Share Variance Swap",
                 "Single Currency Interest Rate Swap", "Single Currency Basis Swap", "Swaption",
                 "Cross Currency Basis Swap", "FRA", "ZC Inflation Swap", "Generic Product")
    @regime_tag("CFTC")
    @specid_tag("RM-1964","MWDEV-58291")
    @gen_curried_tests(trade=['test/trades/EIS_new2.txt',
                              'test/trades/IRS_EUR_UPI.txt',
                              'test/trades/CDSIndex_UPI.txt',
                              'test/trades/GP_new1.txt',
                              'test/trades/IRS_EUR_ZeroCoupon.txt'
                              ])
    def test_singlesided_workflow9(self, trade):
        """Test to create single sided deal for different products and reportable to CFTC"""

        trade = AddressedTrade(trade, self.sender_le, self.receiver_ss.le.name)
        if trade.trade_data['product']== 'Generic Product':
            trade.append("LFDT", "Main", "Reportable Price Type", "BasisPoints")
            trade.append("LFDT", "Main", "Reportable Price", "1000")
        trade.append("LFDT", "DF Reporting", "Off Platform Verified", "Electronic")
        trade.append("LFDT", "DF Reporting", "Off Platform Confirmed", "Electronic")
        trade = trade.json()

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


        results = self.sender.blotter_search('Trade ID|is|{t}'.format(t=trade_id))
        row = results.get_rows_by_trade_id(trade_id)
        sender_dvh = row.dvh
        self.assertEqual(row.values['Booking State'], 'Released')
        self.sender.get_deal_details(sender_dvh, 'Blotter')

        self.row = ['Single Sided Deal', trade['product'], self.sender.username, self.receiver.username, trade_id, 'NA']

    @workflow_tag('Matching')
    @user_type_tag("Dealer")
    @interface_tag("TC_Web")
    @product_tag("Equity Index Swap",'Equity Share Swap','Single Currency Interest Rate Swap')
    @regime_tag("ESMA")
    @specid_tag("RM-1964", "MWDEV-58291")
    @gen_curried_tests(trade=['test/trades/EIS_new2.txt',
                              'test/trades/ESS_new.txt',
                              'test/trades/IRS_EUR_UPI.txt'
                              ])
    def test_matchertomatcher_workflow10(self, trade):
        """Matching workflow , reportable to ESMA regime"""

        trade1, trade2 = create_two_nearly_matching_trades(trade, self.sender_le, self.receiver_le)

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

        self.row = ['Matching', trade1.trade_data['product'], self.sender.username, self.receiver.username, trade_id_1, 'NA']


    @workflow_tag('Uniamend')
    @user_type_tag("Dealer")
    @interface_tag("TC_Web")
    @product_tag("Equity Index Swap", "Equity Share Option", "Equity Accumulator", "Equity Index Dividend Swap",
                 "Single Currency Interest Rate Swap", "Single Currency Basis Swap", "Swaption",
                 "Cross Currency Basis Swap", "FRA", "ZC Inflation Swap")
    @regime_tag("ESMA")

    @specid_tag("RM-1964", "MWDEV-58291")
    @gen_curried_tests(trade=['test/trades/CDSMatrix_UPI.txt',
                              'test/trades/CDSIndexSwaption_UPI.txt',
                              'test/trades/FRA_UPI.txt'
                              ])
    def test_uniamend_workflow11(self, trade):
        # Test to Uniamned a deal by providing the PLI value at sener end and verifying the same
        # along with MAS equity deatils

        trade = AddressedTrade(trade, self.sender_le, self.receiver_le).json()
        trade_id = released_trade_id('direct', self.sender, self.receiver, trade)

        sender_value = [
            {"page": "Internal Data", "field": "Private Internal Trade ID", "value": "123456789"}
        ]
        self.sender.compose_pte_uniamend(trade_id, sender_value)

        results = self.sender.blotter_search('Trade ID|is|{t}'.format(t=trade_id))
        uniamended_row = results.get_rows_by_trade_id(trade_id)

        self.assertEqual(self.sender.compose_window_control(uniamended_row.dvh, 'LFDT', 'Internal Data',
                                                            'Private Internal Trade ID').v, '123456789')

        self.row = ['Uniamend', trade['product'], self.sender.username, self.receiver.username, trade_id, 'NA']


    @workflow_tag('Broker')
    @user_type_tag("Dealer", "Broker")
    @interface_tag("TC_Web")
    @product_tag("Equity Index Dividend Swap", "Equity Share Volatility Swap", "Equity Share Swap",
                 "Equity Share Variance Swap", "Single Currency Interest Rate Swap", "Single Currency Basis Swap",
                 "Swaption", "Cross Currency Basis Swap", "FRA", "ZC Inflation Swap", "CDS Matrix", "CDS Index")
    @regime_tag("CFTC")
    @specid_tag("RM-1964", "MWDEV-58291")
    @gen_curried_tests(trade=['test/trades/CCIRS_Broker_EUR1.txt',
                               'test/trades/CDSIndex_Broker_UPI.txt'


                                  ])
    def test_broker_workflow12(self, trade):
        """Test to ensure ESMA reports are successfully acknowledged for Broker workflow"""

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
        self.row = ['Broker', trade.trade_data['product'], self.sender.username, self.receiver.username, trade_id,
                    broker_id]



    @workflow_tag('Exit')
    @user_type_tag("Dealer")
    @interface_tag("TC_Web")
    @product_tag("Equity Share Option","Equity Index Swap","Equity Accumulator", "Equity Index Dividend Swap",
                 "Single Currency Interest Rate Swap", "Single Currency Basis Swap",
                 "Swaption", "Cross Currency Basis Swap", "FRA", "ZC Inflation Swap")
    @regime_tag("ESMA")
    @specid_tag("RM-1964", "MWDEV-58291")
    @gen_curried_tests(trade=['test/trades/CapFloor_UPI.txt',

                              ])
    def test_exit_workflow13(self, trade):
        """Test ESMA reporting details for EXIT workflow"""

        new_trade_id = 'NA'
        trade = AddressedTrade(trade, self.sender_le, self.receiver_le).json()
        trade_id = released_trade_id('direct', self.sender, self.receiver, trade)

        values = [
            {'page': "Processing", 'field': "Exit Reason", 'value': "exit reason please"}
        ]
        # For EIS new trade id is created
        if trade['product'] == 'Equity Index Swap':
            dvh = self.sender.compose_post_trade_event(trade_id, 1, 'biamend', 'Exit',
                                                       self.receiver.participant.name,
                                                       self.receiver.user.long_name, values)
            self.sender.compose_trade_action_affirm(dvh)
            results = self.sender.blotter_search('Trade ID|is Base Trade ID|{t}'.format(t=trade_id))
            new_trade_id = results.rows[0].values['Trade ID']
            row = self.receiver.wait_for_row('Amendments', Exit(new_trade_id))
            self.sender.wait_for_row('Active Deals', SubmittedExit(new_trade_id))
            self.receiver._post_actions_affirm_dvh(row.dvh)
            self.receiver.wait_until_row_is_removed('Amendments', Exit(new_trade_id))
            self.sender.release_exit_trade_id(new_trade_id)
            self.receiver.release_exit_trade_id(new_trade_id)

        else:
            released_biamended_deal(self.sender, self.receiver, trade_id, 1, 'Exit', values)

        self.sender.get_notifications()
        results_send = self.sender.blotter_search('Trade ID|is|{t}'.format(t=trade_id))
        results_rec = self.receiver.blotter_search('Trade ID|is|{t}'.format(t=trade_id))
        exit_row_send = results_send.get_rows_by_trade_id(trade_id)
        exit_row_recv = results_rec.get_rows_by_trade_id(trade_id)

        self.assertEqual(exit_row_send.values['Contract State'], 'Exit')
        self.assertEqual(exit_row_send.values['Booking State'], 'Released')
        self.assertEqual(exit_row_recv.values['Booking State'], 'Released')
        self.assertEqual(self.sender.compose_window_control(exit_row_send.dvh, 'LFDT', 'Processing', 'Exit Reason').v,
                         'exit reason please')

        self.row = ['Exit', trade['product'], self.sender.username, self.receiver.username, trade_id, new_trade_id]


    @workflow_tag('Biamend')
    @user_type_tag("Dealer")
    @interface_tag("TC_Web")
    @product_tag("Equity Share Option", "Equity Index Swap", "Equity Accumulator", "Equity Index Dividend Swap",
                "Single Currency Interest Rate Swap","Single Currency Basis Swap","Swaption", "Cross Currency Basis Swap",
                 "FRA", "ZC Inflation Swap", "Generic Product")
    @regime_tag("CFTC")
    @specid_tag("RM-1964", "MWDEV-58291")
    @gen_curried_tests(trade=['test/trades/FFS_UPI.txt',
                              'test/trades/Index_Dividend_Swap_UPI.txt',


                              ])
    def test_biamend_workflow14(self, trade):
        """Test Biamend workflow for CFTC regime"""

        new_trade_id = 'NA'
        trade = AddressedTrade(trade, self.sender_le, self.receiver_le)

        if trade.trade_data['product'] == 'Generic Product':
            trade.append("LFDT", "Main", "Reportable Price Type", "BasisPoints")
            trade.append("LFDT", "Main", "Reportable Price", "1000")

        trade_id = released_trade_id('direct', self.sender, self.receiver, trade.json())

        # For EIS new trade id is created
        if trade.trade_data['product'] == 'Equity Index Swap':
            dvh = self.sender.compose_post_trade_event(trade_id, 1, 'biamend', 'Amendment',
                                                       self.receiver.participant.name,
                                                       self.receiver.user.long_name, [])
            self.sender.compose_trade_action_affirm(dvh)
            results = self.sender.blotter_search('Trade ID|is Base Trade ID|{t}'.format(t=trade_id))

            row1 = results.get_row(PendingAmended())
            new_trade_id = row1.values['Trade ID']
            row = self.receiver.wait_for_row('Amendments', AmendedNewTradeID(new_trade_id))

            self.sender.wait_for_row('Active Deals', AmendedWithNewTradeIDSender(new_trade_id))
            self.receiver._post_actions_affirm_dvh(row.dvh)
            self.receiver.wait_until_row_is_removed('Amendments', AmendedNewTradeID(new_trade_id))
            self.sender.release_amended_trade_id(new_trade_id)
            self.receiver.release_amended_trade_id(new_trade_id)
            results_send = self.sender.blotter_search('Trade ID|is|{t}'.format(t=new_trade_id))
            results_rec = self.receiver.blotter_search('Trade ID|is|{t}'.format(t=new_trade_id))

            biamended_row_send = results_send.get_rows_by_trade_id_and_version(new_trade_id, 1)
            biamended_row_recv = results_rec.get_rows_by_trade_id_and_version(new_trade_id, 1)

        else:
            released_biamended_deal(self.sender, self.receiver, trade_id, 1, 'Amendment', [])

            results_send = self.sender.blotter_search('Trade ID|is|{t}'.format(t=trade_id))
            results_rec = self.receiver.blotter_search('Trade ID|is|{t}'.format(t=trade_id))

            biamended_row_send = results_send.get_rows_by_trade_id(trade_id)
            biamended_row_recv = results_rec.get_rows_by_trade_id(trade_id)

        self.assertEqual(biamended_row_send.values['Contract State'], 'Amended')
        self.assertEqual(biamended_row_recv.values['Contract State'], 'Amended')

        self.row = ['Biamend', trade.trade_data['product'], self.sender.username, self.receiver.username, trade_id, new_trade_id]

    @workflow_tag('Biamend')
    @user_type_tag("Dealer")
    @interface_tag("TC_Web")
    @product_tag("Equity Share Option", "Equity Index Swap", "Equity Accumulator", "Equity Index Dividend Swap",
                 "Single Currency Interest Rate Swap", "Single Currency Basis Swap", "Swaption",
                 "Cross Currency Basis Swap",
                 "FRA", "ZC Inflation Swap", "Generic Product")
    @regime_tag("CFTC")
    @specid_tag("RM-1964", "MWDEV-58291")
    @gen_curried_tests(trade=[
                              'test/trades/Equity_Decumulator1.txt',
                              ])
    def test_biamend_workflow15(self, trade):
        """Test Biamend workflow for ESMA regime"""

        new_trade_id = 'NA'
        trade = AddressedTrade(trade, self.sender_le, self.receiver_le)

        if trade.trade_data['product'] == 'Generic Product':
            trade.append("LFDT", "Main", "Reportable Price Type", "BasisPoints")
            trade.append("LFDT", "Main", "Reportable Price", "1000")

        trade_id = released_trade_id('direct', self.sender, self.receiver, trade.json())

        # For EIS new trade id is created
        if trade.trade_data['product'] == 'Equity Index Swap':
            dvh = self.sender.compose_post_trade_event(trade_id, 1, 'biamend', 'Amendment',
                                                       self.receiver.participant.name,
                                                       self.receiver.user.long_name, [])
            self.sender.compose_trade_action_affirm(dvh)
            results = self.sender.blotter_search('Trade ID|is Base Trade ID|{t}'.format(t=trade_id))

            row1 = results.get_row(PendingAmended())
            new_trade_id = row1.values['Trade ID']
            row = self.receiver.wait_for_row('Amendments', AmendedNewTradeID(new_trade_id))

            self.sender.wait_for_row('Active Deals', AmendedWithNewTradeIDSender(new_trade_id))
            self.receiver._post_actions_affirm_dvh(row.dvh)
            self.receiver.wait_until_row_is_removed('Amendments', AmendedNewTradeID(new_trade_id))
            self.sender.release_amended_trade_id(new_trade_id)
            self.receiver.release_amended_trade_id(new_trade_id)
            results_send = self.sender.blotter_search('Trade ID|is|{t}'.format(t=new_trade_id))
            results_rec = self.receiver.blotter_search('Trade ID|is|{t}'.format(t=new_trade_id))

            biamended_row_send = results_send.get_rows_by_trade_id_and_version(new_trade_id, 1)
            biamended_row_recv = results_rec.get_rows_by_trade_id_and_version(new_trade_id, 1)

        else:
            released_biamended_deal(self.sender, self.receiver, trade_id, 1, 'Amendment', [])

            results_send = self.sender.blotter_search('Trade ID|is|{t}'.format(t=trade_id))
            results_rec = self.receiver.blotter_search('Trade ID|is|{t}'.format(t=trade_id))

            biamended_row_send = results_send.get_rows_by_trade_id(trade_id)
            biamended_row_recv = results_rec.get_rows_by_trade_id(trade_id)

        self.assertEqual(biamended_row_send.values['Contract State'], 'Amended')
        self.assertEqual(biamended_row_recv.values['Contract State'], 'Amended')

        self.row = ['Biamend', trade.trade_data['product'], self.sender.username, self.receiver.username, trade_id,
                    new_trade_id]


    @workflow_tag('1 step allocation', 'Allocation')
    @user_type_tag("Dealer")
    @interface_tag("TC_Web")
    @product_tag("Equity Index Dividend Swap", "Equity Share Volatility Swap", "Equity Share Swap",
                 "Equity Share Variance Swap", "Single Currency Interest Rate Swap","Single Currency Basis Swap",
                 "Swaption", "Cross Currency Basis Swap", "FRA", "ZC Inflation Swap")
    @regime_tag("CFTC")
    @specid_tag("RM-1964", "MWDEV-58291")
    @gen_curried_tests(trade=[
                              'test/trades/OIS_UPI.txt',
                                        ])
    def test_onestep_allocation_OIS16(self, trade):
        """Test 1 step allocation workflow for ESMA regime """

        trade = AddressedTrade(trade, self.sender_le, self.receiver_le)
        page = "Allocation"
        if trade.trade_data['product'] in ('Equity Share Swap', 'Equity Share Volatility Swap', 'Share Variance Swap'):
            page = "Independent Amount / Allocation"
        # Adding allocation values
        trade.append("LFDT", page, "Allocated", "true")
        trade.append("LFDT", page, "Add Row", "_button_clicked_")
        trade.append("LFDT", page, "Allocation Grid A", "2:1:40")

        trade_id = released_trade_id('direct', self.sender, self.receiver, trade.json())
        allocation_ids = self.sender.get_released_allocation_ids(trade_id, 2)


        self.row = ['1 step allocation', trade.trade_data['product'], self.sender.username, self.receiver.username,
                    trade_id, str(allocation_ids)]

    @workflow_tag('1 step allocation', 'Allocation')
    @user_type_tag("Dealer")
    @interface_tag("TC_Web")
    @product_tag("Equity Index Dividend Swap", "Equity Share Volatility Swap", "Equity Share Swap",
                     "Equity Share Variance Swap", "Single Currency Interest Rate Swap", "Single Currency Basis Swap",
                     "Swaption", "Cross Currency Basis Swap", "FRA", "ZC Inflation Swap")
    @regime_tag("CFTC")
    @specid_tag("RM-1964", "MWDEV-58291")
    @gen_curried_tests(trade=['test/trades/GP_rates1.txt',

                                  ])
    def test_onestep_allocation17(self, trade):
            """Test 1 step allocation workflow for ESMA regime """

            trade = AddressedTrade(trade, self.sender_le, self.receiver_le)
            page = "Allocation"
            if trade.trade_data['product'] == 'Generic Product':
                trade.append("LFDT", "Main", "Reportable Price Type", "BasisPoints")
                trade.append("LFDT", "Main", "Reportable Price", "1000")
                #Adding allocation values
                trade.append("LFDT", page, "Allocated", "true")
                trade.append("LFDT", page, "Add Row", "_button_clicked_")
                trade.append("LFDT", page, "Allocation Grid A", "2:1:40")

            trade_id = released_trade_id('direct', self.sender, self.receiver, trade.json())
            allocation_ids = self.sender.get_released_allocation_ids(trade_id, 2)
            results = self.receiver.blotter_search('Trade ID|is Allocation ID|{t}'.format(t=trade_id))
            self.assertEqual(len(results.rows), 2)
            self.assertEqual(results.rows[0].values['Booking State'], 'Released')
            self.assertEqual(results.rows[0].values['Contract State'], 'New-Allocation')

            self.row = ['1 step allocation', trade.trade_data['product'], self.sender.username, self.receiver.username,
                        trade_id
                    ]


    @workflow_tag('Biamend', 'Error Correction')
    @user_type_tag("Dealer")
    @interface_tag("TC_Web")
    @product_tag("Equity Index Dividend Swap", "Equity Share Volatility Swap", "Equity Share Swap",
                 "Equity Share Variance Swap", "Single Currency Interest Rate Swap","Single Currency Basis Swap",
                 "Swaption", "Cross Currency Basis Swap", "FRA", "ZC Inflation Swap", "Generic Product")
    @specid_tag("RM-1964", "MWDEV-58291")
    @regime_tag("CFTC")
    @gen_curried_tests(trade=[

                              'test/trades/ZCInflationSwap_UPI.txt',

                              ])
    def test_error_correction18(self, trade):
        """Test Error correction workflow for ESMA regime"""

        new_trade_id = 'NA'
        trade = AddressedTrade(trade, self.sender_le, self.receiver_le)

        if trade.trade_data['product'] == 'Generic Product':
            trade.append("LFDT", "Main", "Reportable Price Type", "BasisPoints")
            trade.append("LFDT", "Main", "Reportable Price", "1000")

        trade_id = released_trade_id('direct', self.sender, self.receiver, trade.json())

        # For ESS new trade id is created
        if trade.trade_data['product'] == 'Equity Share Swap':
            dvh = self.sender.compose_post_trade_event(trade_id, 1, 'biamend', 'Error Correction',
                                                       self.receiver.participant.name,
                                                       self.receiver.user.long_name, [])
            self.sender.compose_trade_action_affirm(dvh)
            results = self.sender.blotter_search('Trade ID|is Base Trade ID|{t}'.format(t=trade_id))

            row1 = results.get_row(PendingAmended())
            new_trade_id = row1.values['Trade ID']
            row = self.receiver.wait_for_row('Amendments', AmendedNewTradeID(new_trade_id))

            self.sender.wait_for_row('Active Deals', AmendedWithNewTradeIDSender(new_trade_id))
            self.receiver._post_actions_affirm_dvh(row.dvh)
            self.receiver.wait_until_row_is_removed('Amendments', AmendedNewTradeID(new_trade_id))
            self.sender.release_amended_trade_id(new_trade_id)
            self.receiver.release_amended_trade_id(new_trade_id)
            results_send = self.sender.blotter_search('Trade ID|is|{t}'.format(t=new_trade_id))
            results_rec = self.receiver.blotter_search('Trade ID|is|{t}'.format(t=new_trade_id))

            biamended_row_send = results_send.get_rows_by_trade_id_and_version(new_trade_id, 1)
            biamended_row_recv = results_rec.get_rows_by_trade_id_and_version(new_trade_id, 1)

        else:
            released_biamended_deal(self.sender, self.receiver, trade_id, 1, 'Error Correction', [])

            results_send = self.sender.blotter_search('Trade ID|is|{t}'.format(t=trade_id))
            results_rec = self.receiver.blotter_search('Trade ID|is|{t}'.format(t=trade_id))

            biamended_row_send = results_send.get_rows_by_trade_id(trade_id)
            biamended_row_recv = results_rec.get_rows_by_trade_id(trade_id)

        self.assertEqual(biamended_row_send.values['Contract State'], 'Amended')
        self.assertEqual(biamended_row_recv.values['Contract State'], 'Amended')

        self.row = ['Error Correction', trade.trade_data['product'], self.sender.username, self.receiver.username, trade_id,
                    new_trade_id]


    @workflow_tag('Novation')
    @user_type_tag("Dealer")
    @interface_tag("TC_Web")
    @product_tag("Equity Index Dividend Swap", "Equity Share Volatility Swap", "Equity Share Swap",
                 "Equity Share Variance Swap", "Single Currency Interest Rate Swap","Single Currency Basis Swap",
                 "Swaption", "Cross Currency Basis Swap", "FRA", "ZC Inflation Swap")
    @specid_tag("RM-1964", "MWDEV-58291")
    @regime_tag("CFTC")
    @gen_curried_tests(trade=['test/trades/EIVS_new.txt',
                                          ])
    def test_full_novation19(self, trade):
        """Test Novation workflow for ESMA regime"""

        trade = AddressedTrade(trade, self.sender_le, self.receiver_le).json()

        trade_id = released_trade_id('direct', self.sender, self.receiver, trade)

        nov_deal_id = self.sender.novate_outgoing_deal_id(trade_id, 1, 'Full', self.incoming.participant.name,
                                                          self.incoming.user.long_name,
                                                          self.incoming.le.name,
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

        self.row = ['Full Novation', trade['product'], self.sender.username, self.receiver.username, trade_id,
                    new_novation_deal_id]




    @workflow_tag('Cancellation')
    @user_type_tag("Dealer")
    @interface_tag("TC_Web")
    @product_tag("Equity Index Dividend Swap", "Equity Share Volatility Swap", "Equity Share Swap",
                 "Equity Share Variance Swap","Single Currency Interest Rate Swap","Single Currency Basis Swap",
                 "Swaption", "Cross Currency Basis Swap", "FRA", "ZC Inflation Swap")
    @specid_tag("RM-1964", "MWDEV-58291")
    @regime_tag("CFTC")
    @gen_curried_tests(trade=[
                              'test/trades/Equity_Share_Volatility_Swap1_new.txt',
                              'test/trades/OIS_UPI.txt'

                              ])
    def test_cancellation21(self, trade):
        """Test cancellation workflow for CFTC regime"""

        receiver_trade = 'NA'
        trade = AddressedTrade(trade, self.sender_le, self.receiver_le).json()
        trade_id = released_trade_id('direct', self.sender, self.receiver, trade)
        if trade['product'] == 'Equity Share Swap':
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
        else:
            released_cancelled_deal(self.sender, self.receiver, trade_id, 1, "")
            results = self.sender.blotter_search('Trade ID|is|{t}'.format(t=trade_id))
            row = results.get_rows_by_trade_id_and_version(trade_id, 2)

        self.assertEqual(row.values['Contract State'], 'Cancelled')
        self.assertEqual(row.values['Booking State'], 'Released')

        self.row = ['Cancellation', trade['product'], self.sender.username, self.receiver.username, trade_id,
                    receiver_trade]

    @product_tag("Swaption")
    @interface_tag("TC_Web")
    @workflow_tag('Swaption Exercise Physical', 'Exercise')
    @user_type_tag("Dealer")
    @currency_tag('CAD')
    @specid_tag("RM-1964", "MWDEV-58291")
    @regime_tag("CFTC")
    def test_exercise_swaption_physical22(self):
        """Swaption Physical Exercise for ESMA regime"""

        trade = AddressedTrade('test/trades/Swaption_UPI.txt', self.sender_le, self.receiver_le)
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



        self.row = ['Swaption Exercise Physical', trade.trade_data['product'], self.sender.username, self.receiver.username, trade_id,
                    ]

    @product_tag("Swaption")
    @interface_tag("TC_Web")
    @workflow_tag('Swaption Exercise Physical', 'Exercise')
    @user_type_tag("Dealer")
    @currency_tag('CAD')
    @specid_tag("RM-1964", "MWDEV-58291")
    @regime_tag("CFTC")
    def test_exercise_swaption_physical23(self):
        """Swaption Physical Exercise for ESMA regime"""

        trade = AddressedTrade('test/trades/Swaption_UPI.txt', self.sender_le, self.receiver_le)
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


        self.row = ['Swaption Exercise Physical', trade.trade_data['product'], self.sender.username,
                    self.receiver.username, trade_id,
                    ]





    def test_trader_exercise_full_eso_american24(self):
            # Full exercise workflow for FCA regime seeding

            trade = AddressedTrade('test/trades/ESO_Americas_2004s.txt', self.sender_le, self.receiver_le)

            trade_id = released_trade_id('direct', self.sender, self.receiver, trade.json())

            results = self.sender.blotter_search('Trade ID|is|{t}'.format(t=trade_id))
            row = results.get_rows_by_trade_id(trade_id)

            dvh = self.sender.compose_pte_dvh_action(row.dvh, 'exercise')

            self.sender.patch_trade_control(dvh, 'Exercise', 'Main', 'Exercise Type', 'Full')

            self.sender.patch_trade_control(dvh, 'Exercise', 'Main', 'OK', '_button_clicked_')


            self.sender.compose_trade_action_affirm(dvh)
            row = self.receiver.wait_for_row('Exercise', Exercised(trade_id))
            receiver_dvh = row.dvh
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

            self.row = ['Full Exercise', trade.trade_data['product'], self.sender.username, self.receiver.username,
                        trade_id, 'NA']


    @product_tag("Single Currency Interest Rate Swap")
    @interface_tag("TC_Web")
    @workflow_tag('2 step allocation', 'Allocation', 'Biamend')
    @user_type_tag("Dealer")
    @currency_tag('AUD')

    def test_allocations_in_post_trade_event_receiver_rejects25(self):
        trade = AddressedTrade('test/trades/FFS_UPI.txt', self.sender.le.name, self.receiver.le.name).json()

        trade_id = released_trade_id('direct', self.sender, self.receiver, trade)
        # compose PTE allocation from sender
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
        results = self.sender.blotter_search('Trade ID|is|{t}'.format(t=trade_id))
        amended_row = results.get_rows_by_trade_id_and_version(trade_id, 2)
        self.assertEqual(amended_row.values['Booking State'], 'Pending')
        self.assertEqual(amended_row.values['Contract State'], 'Amended')

        row = self.receiver.wait_for_row('Amendments', Amended(trade_id))

        dvh1 = self.receiver.pickup_amended_trade_id(trade_id)
        row = self.receiver.wait_for_row('Active Deals', AmendedPick(trade_id))
        dvh = row.dvh

        self.receiver.patch_trade_control(dvh, 'LFDT', 'Allocation', 'Add Row', '_button_clicked_')
        self.receiver.patch_trade_control(dvh, 'LFDT', 'Allocation', 'Allocation Grid B', '2:2:20')
        self.receiver._post_actions_affirm_dvh(dvh)
        self.receiver.wait_until_row_is_removed('Amendments', AmendedNewTradeID(trade_id))

        results = self.sender.blotter_search('Trade ID|is|{t}'.format(t=trade_id))
        row = results.get_rows_by_trade_id(trade_id)
        sender_dvh = row.dvh
        self.assertEqual(row.values['Booking State'], 'Pending')
        self.sender._post_actions_affirm_dvh(sender_dvh)

        self.sender.release_amended_trade_id(trade_id)
        self.receiver.release_amended_trade_id(trade_id)

        results = self.sender.blotter_search('Trade ID|is|{t}'.format(t=trade_id))
        # self.assertEqual(len(results.rows), 2)
        # self.assertEqual(results.rows[0].values['Booking State'], 'Released')
        # self.assertEqual(results.rows[0].values['Contract State'], 'Amended')


        self.row = ['2 step Allocation', trade['product'], self.sender.username, self.receiver.username,
                             trade_id, 'NA']


    def testBiAmendPartialTermination26(self):
        """Partial Termination workflow for CFTC"""

        trade = AddressedTrade('test/trades/CCBS_1.txt', self.sender_le, self.receiver_le)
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

        self.row = ['Partial Termination', trade.trade_data['product'], self.sender.username,
                    self.receiver.username, trade_id, 'NA']

    @gen_curried_tests(trade=['test/trades/GP_rates1.txt',

                                   ])
    def testBiAmendPartialTermination27(self, trade):
                """Partial Termination workflow for CFTC"""

                trade = AddressedTrade(trade, self.sender_le, self.receiver_le)

                if trade.trade_data['product'] == 'Generic Product':
                            trade.append("LFDT", "Main", "Reportable Price Type", "BasisPoints")
                            trade.append("LFDT", "Main", "Reportable Price", "1000")


                trade_id = released_trade_id('direct', self.sender, self.receiver, trade.json())

                values = [
                    {'page': 'Main', 'field': "Notional", 'value': "500,000.00"}
                ]

                released_biamended_deal(self.sender, self.receiver, trade_id, 1, 'Partial Termination', values)

                results = self.sender.blotter_search('Trade ID|is|{t}'.format(t=trade_id))
                row = results.get_rows_by_trade_id(trade_id)
                self.assertEqual(row.values['Contract State'], 'Amended')

                self.assertEqual(self.sender.compose_window_control(row.dvh, 'LFDT', 'Main', 'Notional').v, '500,000.00')

                self.row = ['Partial Termination', trade.trade_data['product'], self.sender.username,
                            self.receiver.username, trade_id, 'NA']


    @workflow_tag('Novation')
    @currency_tag('EUR')
    @user_type_tag("Dealer")
    @interface_tag("TC_Web")
    @product_tag("Equity Index Dividend Swap", "Equity Share Volatility Swap", "Equity Share Swap",
                 "Equity Share Variance Swap")

    @regime_tag("CFTC")
    @specid_tag("RM-1848", "MWDEV-58069")
    @gen_curried_tests(trade=['test/trades/IRS_EUR_UPI.txt',

                              ])
    def test_partial_novation_mas_reporting28(self, trade):
        """Test to ensure MAS equity reports are successfully acknowledged for partial novation workflow"""

        trade = AddressedTrade(trade, self.sender_le, self.receiver_le).json()

        if trade['product'] == 'Equity Share Swap':
            values = [{'page': 'Novation Confirmation', 'field': 'Party B', 'value': self.incoming_le},
                      {'page': 'Novation Confirmation', 'field': "Number Of Shares", 'value': "550"}
                      ]
        elif trade['product'] == 'Index Dividend Swap':
            values = [{'page': 'Novation Confirmation', 'field': 'Party B', 'value': self.incoming_le},
                      {'page': 'Novation Confirmation', 'field': "Option Quantity", 'value': "200"}
                      ]
        else:
            values = [
                {'page': 'Novation Confirmation', 'field': 'Party B', 'value': self.incoming_le},
                {'page': 'Novation Confirmation', 'field': 'Notional', 'value': '20'}
            ]

        trade_id = released_trade_id('direct', self.sender, self.receiver, trade)

        nov_deal_id = self.sender.novate_outgoing_deal_id(trade_id, 1, 'Partial', self.incoming.participant.name,
                                                          self.incoming.user.long_name,
                                                          self.incoming.le.name,
                                                          self.receiver.participant.name,
                                                          self.receiver.user.long_name,
                                                          values)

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

        self.row = ['Partial Novation', trade['product'], self.sender.username, self.receiver.username, trade_id,
                    new_novation_deal_id]

    def test_bilateral_amendment_corporate_action_workflow29(self):
        """"Corporate Action and Corporate Action Amendment workflows for CFTC Multiple Corporate Sector"""

        trade = AddressedTrade('test/trades/ESS_new.txt', self.sender_le, self.receiver_le)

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

        self.row = ['CFTC+CAN', 'Corporate Action', trade.trade_data['product'], self.sender.username,
                      self.receiver.username,
                      trade_id, new_trade_id]

    @workflow_tag('Biamend', 'Decrease')
    @currency_tag('USD')
    @user_type_tag("Dealer")
    @interface_tag("TC_Web")
    @product_tag("Equity Share Dividend Swap")

    def testPTE_D2D_EIDS_Part_Decrease_2013_Interdealer_API30(self):
        '''MWDEV 58356 AUTO_TEST - [1]032_PTE_D2D_EIDS_Part_Decrease_2013_Interdealer_API'''

        # User A : Select a released ESDS deal from Blotter.
        trade = AddressedTrade('test/trades/ESDS_novation_new1.txt', self.sender_le, self.receiver_le).json()
        trade_id = released_trade_id('direct', self.sender, self.receiver, trade)

        # User A :Click Update > Biamend > Decrease
        results = self.sender.blotter_search('Trade ID|is|{t}'.format(t=trade_id))
        row = results.get_rows_by_trade_id(trade_id)
        dvh = self.sender.compose_pte_dvh_action(row.dvh, 'biamend')

        self.sender.patch_trade_control(dvh, 'Amendment', 'Main', 'Amendment Reason', 'Decrease')
        self.sender.patch_trade_control(dvh, 'Amendment', 'Main', 'Decrease Type', 'Partial')
        self.sender.patch_trade_control(dvh, 'Amendment', 'Main', 'OK', '_button_clicked_')
        self.sender.patch_trade_control(dvh, 'LFDT', 'Decrease', 'Inc/Dec Quantity', '8')
        self.sender.compose_trade_action_affirm(dvh)
        results = self.sender.blotter_search('Trade ID|is|{t}'.format(t=trade_id))
        row = results.get_rows_by_trade_id(trade_id)
        self.assertEqual(row.values['Contract State'], 'Amended')
        self.assertEqual(row.values['Booking State'], 'Pending')
        row1 = results.get_row(PendingAmended())
        new_trade_id = row1.values['Trade ID']
        row = self.receiver.wait_for_row('Amendments', Amended(trade_id))
        self.receiver._post_actions_pickup_dvh(row.dvh)
        row = self.receiver.wait_for_row('Active Deals', AmendedPick(trade_id))
        self.receiver._post_actions_affirm_dvh(row.dvh)
        self.receiver.wait_until_row_is_removed('Amendments', AmendedNewTradeID(new_trade_id))

        # User check deal details
        self.assertEqual(self.sender.compose_window_control(row1.dvh, 'LFDT', 'Main', 'Option Quantity').v, '2')
        self.assertEqual(self.sender.compose_window_control(row1.dvh, 'LFDT', 'Decrease', 'Inc/Dec Quantity').v, '8')
        self.sender.release_amended_trade_id(new_trade_id)
        self.receiver.release_amended_trade_id(new_trade_id)
        results = self.sender.blotter_search('Trade ID|is|{t}'.format(t=new_trade_id))

        self.row = ['Decrease Amendment', trade['product'], self.sender.username, self.receiver.username,
                trade_id, new_trade_id]

    def test_bilateral_amendment_termination_workflow31(self):
        """Full Termination workflow for CFTC Multiple Corporate Sector"""

        trade = AddressedTrade('test/trades/Equity_Share_Volatility_Swap1_new.txt', self.sender_le, self.receiver_le).json()
        trade_id = released_trade_id('direct', self.sender, self.receiver, trade)

        results = self.sender.blotter_search('Trade ID|is|{t}'.format(t=trade_id))
        row = results.get_rows_by_trade_id(trade_id)

        dvh = self.sender.compose_pte_dvh_action(row.dvh, 'biamend')

        self.sender.patch_trade_control(dvh, 'Amendment', 'Main', 'Amendment Reason', 'Termination')
        self.sender.patch_trade_control(dvh, 'Amendment', 'Main', 'Termination Type', 'Full')
        self.sender.patch_trade_control(dvh, 'Amendment', 'Main', 'OK', '_button_clicked_')

        self.sender.patch_trade_control(dvh, 'LFDT', 'Termination', 'Termination Direction A', 'Pay')

        self.sender.patch_trade_control(dvh, 'LFDT', 'Termination', 'Termination Premium', '13.00')

        self.sender.compose_trade_action_affirm(dvh)

        results = self.sender.blotter_search('Trade ID|is|{t}'.format(t=trade_id))
        row = results.get_rows_by_trade_id(trade_id)

        self.assertEqual(row.values['Contract State'], 'Cancelled')
        self.assertEqual(row.values['Booking State'], 'Pending')
        results = self.sender.blotter_search('Trade ID|is Base Trade ID|{t}'.format(t=trade_id))

        row1 = results.get_row(PendingCancelMatch())

        row = self.receiver.wait_for_row('Cancellations', CancelledNewTradeID_new(trade_id))

        self.sender.wait_for_row('Active Deals', CancelledWithNewTradeIDSender_new(trade_id))
        self.receiver._post_actions_affirm_dvh(row.dvh)
        self.receiver.wait_until_row_is_removed('Cancellations', CancelledNewTradeID_new(trade_id))

        self.sender.release_cancelled_trade_id(trade_id)
        self.receiver.release_cancelled_trade_id(trade_id)

        self.row = ['Full Termination', trade['product'], self.sender.username, self.receiver.username,
                    trade_id]

    def test_matchertomatcher_workflow32(self):
            """Matching workflow for CFTC Multiple Corporate Sector"""

            trade1, trade2 = create_two_nearly_matching_trades('test/trades/EIS_new2.txt', self.sender_le, self.receiver_le)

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

            self.row = ['Matching', trade1.trade_data['product'], self.sender.username, self.receiver.username,
                        trade_id_1, 'NA']


    def test_KnockIn_EIO_BarrierOption33(self):
        """Test Knock In EIO Barrier Option for CFTC  Multiple Corporate Sector """

        trade = AddressedTrade('test/trades/EIO_new.txt', self.sender_le, self.receiver_le).json()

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
        self.assertEqual(
            self.sender.deal_details_control(row.dvh, 'LFDT', 'Barrier Option', 'Knock In Observation Date').v,
            self.extended_date(1))

        self.row = ['KnockIn', trade['product'], self.sender.username, self.receiver.username, trade_id,
                    'NA']

    def test_KnockOut_ESO_BarrierOption34(self):
            """Knock Out workflow for CFTC Multiple Corporate Sector"""

            trade = AddressedTrade('test/trades/ESO_new.txt', self.sender_le, self.receiver_le).json()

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

            self.row = ['KnockOut', trade['product'], self.sender.username, self.receiver.username, trade_id,
                        'NA']

    def test_KnockOut_Accumulator35(self):
            """KnockOut Accumulator workflow for CFTC Multiple Corporate Sector"""

            trade = AddressedTrade('test/trades/Equity_Accumulator1.txt', self.sender_le, self.receiver_le)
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

            self.row = ['KnockOut', trade.trade_data['product'], self.sender.username, self.receiver.username,
                       trade_id, 'NA']


    def test_trade_Inc_PTE_Amendments36(self):
        """Increase PTE  and Increase Amendment workflow for ESMA Multiple Corporate Sector """

        trade = AddressedTrade('test/trades/EIS_new2.txt', self.sender_le, self.receiver_le)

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
        # self.assertEqual(len(results.rows), 1)
        #
        # self.assertEqual(results.rows[0].values['Booking State'], 'Released')
        # self.assertEqual(results.rows[0].values['Contract State'], 'Amended')

        self.row = ['CFTC+CAN', 'Increase', trade.trade_data['product'], self.sender.username, self.receiver.username,
                      trade_id,
                      new_trade_id]

    def test_trade_DecreaseESDS_PTE_AmendmentNOA36(self):
        """Increase PTE  and Increase Amendment workflow for ESMA Multiple Corporate Sector """

        trade = AddressedTrade('test/trades/ESDS_new.txt', self.sender_le, self.receiver_le)

        trade_id = released_trade_id('direct', self.sender, self.receiver, trade.json())
        results = self.sender.blotter_search('Trade ID|is|{t}'.format(t=trade_id))
        row = results.get_rows_by_trade_id(trade_id)
        dvh = self.sender.compose_pte_dvh_action(row.dvh, 'biamend')

        # amendment as Decrease
        self.sender.patch_trade_control(dvh, 'Amendment', 'Main', 'Amendment Reason', 'Decrease')
        self.sender.patch_trade_control(dvh, 'Amendment', 'Main', 'Decrease Type', 'Partial')
        self.sender.patch_trade_control(dvh, 'Amendment', 'Main', 'OK', '_button_clicked_')

        previous_quantity = int(self.sender.compose_window_control(row.dvh, 'LFDT', 'Main', 'Option Quantity').v)
        decreased_quantity = str(previous_quantity / 2)
        self.sender.patch_trade_control(dvh, 'LFDT', 'Decrease', 'Inc/Dec Quantity', '5')
        self.sender.compose_trade_action_affirm(dvh)
        results = self.sender.blotter_search('Trade ID|is|{t}'.format(t=trade_id))
        row = results.get_rows_by_trade_id_and_version(trade_id, 2)

        self.assertEqual(row.values['Contract State'], 'Amended')
        self.assertEqual(row.values['Booking State'], 'Pending')
        self.assertEqual(self.sender.compose_window_control(row.dvh, 'LFDT', 'Main', 'Option Quantity').v,
                         str(int(decreased_quantity)))

        row = self.receiver.wait_for_row('Amendments', Amended(trade_id))
        self.receiver._post_actions_pickup_dvh(row.dvh)
        row = self.receiver.wait_for_row('Active Deals', AmendedPick(trade_id))
        self.receiver._post_actions_affirm_dvh(row.dvh)
        self.receiver.release_trade_id(trade_id, 'Amended')
        self.sender.release_trade_id(trade_id, 'Amended')

        results = self.sender.blotter_search('Trade ID|is|{t}'.format(t=trade_id))
        released_row = results.get_rows_by_trade_id_and_version(trade_id, 2)
        self.assertEqual(released_row.values['Booking State'], 'Released')
        self.assertEqual(released_row.values['Contract State'], 'Amended')

        results = self.receiver.blotter_search('Trade ID|is|{t}'.format(t=trade_id))
        released_row = results.get_rows_by_trade_id_and_version(trade_id, 2)
        self.assertEqual(released_row.values['Booking State'], 'Released')
        self.assertEqual(released_row.values['Contract State'], 'Amended')

        self.row = ['CFTC+CAN', 'Decrease', trade.trade_data['product'], self.sender.username, self.receiver.username,
                    trade_id]


    @workflow_tag('Biamend', 'Decrease')
    @user_type_tag("Dealer")
    @interface_tag("TC_Web")
    @product_tag("Equity Index Option")

    def test_bilateral_amendment_decrease_workflowNOA_137(self):
        """MWDEV-53634: Add the test bilateral amendment decrease to cover EIO"""
        trade = AddressedTrade('test/trades/EIO_UPI.txt', self.sender.le.name, self.receiver.le.name).json()
        trade_id = released_trade_id('direct', self.sender, self.receiver, trade)

        results = self.sender.blotter_search('Trade ID|is|{t}'.format(t=trade_id))
        row = results.get_rows_by_trade_id(trade_id)
        dvh = self.sender.compose_pte_dvh_action(row.dvh, 'biamend')

        self.sender.patch_trade_control(dvh, 'Amendment', 'Main', 'Amendment Reason', 'Decrease')
        self.sender.patch_trade_control(dvh, 'Amendment', 'Main', 'Decrease Type', 'Partial')
        self.sender.patch_trade_control(dvh, 'Amendment', 'Main', 'OK', '_button_clicked_')

        previous_quantity = int(self.sender.compose_window_control(row.dvh, 'LFDT', 'Main', 'Option Quantity').v)
        decreased_quantity = str(previous_quantity / 2)

        self.sender.patch_trade_control(dvh, 'LFDT', 'Increase/Decrease', 'Inc/Dec Quantity', decreased_quantity)
        self.sender.patch_trade_control(dvh, 'LFDT', 'Increase/Decrease', 'Inc/Dec Premium', '53')
        self.sender.compose_trade_action_affirm(dvh)

        results = self.sender.blotter_search('Trade ID|is|{t}'.format(t=trade_id))
        row = results.get_rows_by_trade_id_and_version(trade_id, 2)

        self.assertEqual(row.values['Contract State'], 'Amended')
        self.assertEqual(row.values['Booking State'], 'Pending')
        self.assertEqual(self.sender.compose_window_control(row.dvh, 'LFDT', 'Main', 'Option Quantity').v,
                         str(int(decreased_quantity)))

        row = self.receiver.wait_for_row('Amendments', Amended(trade_id))
        self.receiver._post_actions_pickup_dvh(row.dvh)
        row = self.receiver.wait_for_row('Active Deals', AmendedPick(trade_id))
        self.receiver._post_actions_affirm_dvh(row.dvh)
        self.receiver.release_trade_id(trade_id, 'Amended')
        self.sender.release_trade_id(trade_id, 'Amended')

        results = self.sender.blotter_search('Trade ID|is|{t}'.format(t=trade_id))
        released_row = results.get_rows_by_trade_id_and_version(trade_id, 2)
        self.assertEqual(released_row.values['Booking State'], 'Released')
        self.assertEqual(released_row.values['Contract State'], 'Amended')

        results = self.receiver.blotter_search('Trade ID|is|{t}'.format(t=trade_id))
        released_row = results.get_rows_by_trade_id_and_version(trade_id, 2)
        self.assertEqual(released_row.values['Booking State'], 'Released')
        self.assertEqual(released_row.values['Contract State'], 'Amended')

        self.row = ['CFTC+CAN', 'Decrease', trade['product'], self.sender.username, self.receiver.username,
                    trade_id]



    def test_trade_Inc_PTE_AmendmentNOA136(self):
        """Increase PTE  and Increase Amendment workflow for ESMA Multiple Corporate Sector """

        trade = AddressedTrade('test/trades/ESS_new.txt', self.sender_le, self.receiver_le)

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
        self.assertEqual(row.values['Contract State'], 'New')
        self.assertEqual(row.values['Booking State'], 'Released')
        results = self.sender.blotter_search('Trade ID|is Base Trade ID|{t}'.format(t=trade_id))

        row1 = results.get_row(PendingAmended())
        new_trade_id = row1.values['Trade ID']
        row = self.receiver.wait_for_row('Amendments', AmendedNewTradeID(new_trade_id))

        self.sender.wait_for_row('Active Deals', AmendedWithNewTradeIDSender(new_trade_id))
        self.receiver._post_actions_affirm_dvh(row.dvh)
        self.receiver.wait_until_row_is_removed('Amendments', AmendedNewTradeID(new_trade_id))
        #self.assertEqual(self.sender.compose_window_control(row1.dvh, 'LFDT', 'Main', 'Number Of Shares').v, '1,004')
        self.sender.release_amended_trade_id(new_trade_id)
        self.receiver.release_amended_trade_id(new_trade_id)
        results = self.sender.blotter_search('Trade ID|is|{t}'.format(t=new_trade_id))
        # increase amendment

        results = self.sender.wait_for_blotter_search('Trade ID|is|{t}'.format(t=trade_id),
                                                      Row(values={'Version': '2'}))
        row = results.get_rows_by_trade_id_and_version(trade_id, 2)
        dvh = self.sender.compose_pte_dvh_action(row.dvh, 'biamend')
        self.sender.patch_trade_control(dvh, 'Amendment', 'Main', 'Amendment Reason', 'Position Change Amendment')
        self.sender.patch_trade_control(dvh, 'Amendment', 'Main', 'OK', '_button_clicked_')
        self.sender.patch_trade_control(dvh, "LFDT", "Amendment History", "PCH Edit", "_button_clicked_")
        self.sender.patch_trade_control(dvh, 'LFDT', 'Amendment History', 'IncTerm Number Of Shares', '9')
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
        self.assertEqual(self.sender.compose_window_control(row1.dvh, 'LFDT', 'Main', 'Number Of Shares').v, '1,009')

        self.sender.release_trade_id(new_trade_id, 'Amended')
        self.receiver.release_trade_id(new_trade_id, 'Amended')

        self.row = ['CFTC+CAN', 'Increase_Amendment', trade.trade_data['product'], self.sender.username, self.receiver.username,
                    trade_id,
                    new_trade_id]

    def test_trade_Decrease_amendment_PTEIDS_AmendmentNOA136(self):
        """Increase PTE  and Increase Amendment workflow for ESMA Multiple Corporate Sector """

        trade = AddressedTrade('test/trades/IDS_new.txt', self.sender_le, self.receiver_le)

        trade_id = released_trade_id('direct', self.sender, self.receiver, trade.json())
        results = self.sender.blotter_search('Trade ID|is|{t}'.format(t=trade_id))
        row = results.get_rows_by_trade_id(trade_id)
        dvh = self.sender.compose_pte_dvh_action(row.dvh, 'biamend')
         # amendment as Decrease
        self.sender.patch_trade_control(dvh, 'Amendment', 'Main', 'Amendment Reason', 'Decrease')
        self.sender.patch_trade_control(dvh, 'Amendment', 'Main', 'Decrease Type', 'Partial')
        self.sender.patch_trade_control(dvh, 'Amendment', 'Main', 'OK', '_button_clicked_')

        previous_quantity = int(self.sender.compose_window_control(row.dvh, 'LFDT', 'Main', 'Option Quantity').v)
        decreased_quantity = str(previous_quantity / 2)
        self.sender.patch_trade_control(dvh, 'LFDT', 'Decrease', 'Inc/Dec Quantity', '5')
        self.sender.compose_trade_action_affirm(dvh)
        results = self.sender.blotter_search('Trade ID|is|{t}'.format(t=trade_id))
        row = results.get_rows_by_trade_id_and_version(trade_id, 2)

        self.assertEqual(row.values['Contract State'], 'Amended')
        self.assertEqual(row.values['Booking State'], 'Pending')
        # self.assertEqual(self.sender.compose_window_control(row.dvh, 'LFDT', 'Main', 'Option Quantity').v,
        #                  str(int(decreased_quantity)))

        row = self.receiver.wait_for_row('Amendments', Amended(trade_id))
        self.receiver._post_actions_pickup_dvh(row.dvh)
        row = self.receiver.wait_for_row('Active Deals', AmendedPick(trade_id))
        self.receiver._post_actions_affirm_dvh(row.dvh)
        self.receiver.release_trade_id(trade_id, 'Amended')
        self.sender.release_trade_id(trade_id, 'Amended')

        results = self.sender.blotter_search('Trade ID|is|{t}'.format(t=trade_id))
        released_row = results.get_rows_by_trade_id_and_version(trade_id, 2)
        self.assertEqual(released_row.values['Booking State'], 'Released')
        self.assertEqual(released_row.values['Contract State'], 'Amended')

        results = self.receiver.blotter_search('Trade ID|is|{t}'.format(t=trade_id))
        released_row = results.get_rows_by_trade_id_and_version(trade_id, 2)
        self.assertEqual(released_row.values['Booking State'], 'Released')
        self.assertEqual(released_row.values['Contract State'], 'Amended')
        # decrease amendment

        results = self.sender.wait_for_blotter_search('Trade ID|is|{t}'.format(t=trade_id),
                                                      Row(values={'Version': '2'}))
        row = results.get_rows_by_trade_id_and_version(trade_id, 2)
        dvh = self.sender.compose_pte_dvh_action(row.dvh, 'biamend')
        self.sender.patch_trade_control(dvh, 'Amendment', 'Main', 'Amendment Reason', 'Decrease Amendment')
        self.sender.patch_trade_control(dvh, 'Amendment', 'Main', 'OK', '_button_clicked_')
        self.sender.patch_trade_control(dvh, "LFDT", "Decrease", "Inc/Dec Quantity", "2")
        self.sender.compose_trade_action_affirm(dvh)
        results = self.sender.blotter_search('Trade ID|is|{t}'.format(t=trade_id))
        row = results.get_rows_by_trade_id(trade_id)
        self.assertEqual(row.values['Contract State'], 'Amended')
        results = self.sender.blotter_search('Trade ID|is Base Trade ID|{t}'.format(t=trade_id))
        row = self.receiver.wait_for_row('Amendments', Amended(trade_id))
        self.receiver._post_actions_pickup_dvh(row.dvh)
        row = self.receiver.wait_for_row('Active Deals', AmendedPick(trade_id))
        self.receiver._post_actions_affirm_dvh(row.dvh)
        self.receiver.release_trade_id(trade_id, 'Amended')
        self.sender.release_trade_id(trade_id, 'Amended')

        self.row = ['CFTC+CAN', 'Decrease_Amendment', trade.trade_data['product'], self.sender.username,
                    self.receiver.username,
                    trade_id]


    def test_trade_DecESO_PTE_AmendmentNOA138(self):
        """Increase PTE  and Increase Amendment workflow for ESMA Multiple Corporate Sector """

        trade = AddressedTrade('test/trades/ESO_Americas_2004s.txt', self.sender_le, self.receiver_le)

        trade_id = released_trade_id('direct', self.sender, self.receiver, trade.json())
        results = self.sender.blotter_search('Trade ID|is|{t}'.format(t=trade_id))
        row = results.get_rows_by_trade_id(trade_id)
        dvh = self.sender.compose_pte_dvh_action(row.dvh, 'biamend')
        self.sender.patch_trade_control(dvh, 'Amendment', 'Main', 'Amendment Reason', 'Increase')

        # Performing decrease
        self.sender.patch_trade_control(dvh, 'Amendment', 'Main', 'Amendment Reason', 'Decrease')
        self.sender.patch_trade_control(dvh, 'Amendment', 'Main', 'Decrease Type', 'Partial')
        self.sender.patch_trade_control(dvh, 'Amendment', 'Main', 'OK', '_button_clicked_')

        previous_quantity = int(self.sender.compose_window_control(row.dvh, 'LFDT', 'Main', 'Option Quantity').v)
        decreased_quantity = str(previous_quantity / 2)

        self.sender.patch_trade_control(dvh, 'LFDT', 'Increase/Decrease', 'Inc/Dec Quantity', decreased_quantity)
        self.sender.patch_trade_control(dvh, 'LFDT', 'Increase/Decrease', 'Inc/Dec Premium', '53')
        self.sender.compose_trade_action_affirm(dvh)

        results = self.sender.blotter_search('Trade ID|is|{t}'.format(t=trade_id))
        row = results.get_rows_by_trade_id_and_version(trade_id, 2)

        self.assertEqual(row.values['Contract State'], 'Amended')
        self.assertEqual(row.values['Booking State'], 'Pending')
        self.assertEqual(self.sender.compose_window_control(row.dvh, 'LFDT', 'Main', 'Option Quantity').v,
                         str(int(decreased_quantity)))

        row = self.receiver.wait_for_row('Amendments', Amended(trade_id))
        self.receiver._post_actions_pickup_dvh(row.dvh)
        row = self.receiver.wait_for_row('Active Deals', AmendedPick(trade_id))
        self.receiver._post_actions_affirm_dvh(row.dvh)
        self.receiver.release_trade_id(trade_id, 'Amended')
        self.sender.release_trade_id(trade_id, 'Amended')

        results = self.sender.blotter_search('Trade ID|is|{t}'.format(t=trade_id))
        released_row = results.get_rows_by_trade_id_and_version(trade_id, 2)
        self.assertEqual(released_row.values['Booking State'], 'Released')
        self.assertEqual(released_row.values['Contract State'], 'Amended')

        results = self.receiver.blotter_search('Trade ID|is|{t}'.format(t=trade_id))
        released_row = results.get_rows_by_trade_id_and_version(trade_id, 2)
        self.assertEqual(released_row.values['Booking State'], 'Released')
        self.assertEqual(released_row.values['Contract State'], 'Amended')
        # decrease amendment

        results = self.sender.wait_for_blotter_search('Trade ID|is|{t}'.format(t=trade_id),
                                                      Row(values={'Version': '2'}))
        row = results.get_rows_by_trade_id_and_version(trade_id, 2)
        dvh = self.sender.compose_pte_dvh_action(row.dvh, 'biamend')
        self.sender.patch_trade_control(dvh, 'Amendment', 'Main', 'Amendment Reason', 'Decrease Amendment')
        self.sender.patch_trade_control(dvh, 'Amendment', 'Main', 'OK', '_button_clicked_')
        self.sender.patch_trade_control(dvh, "LFDT", "Increase/Decrease", "Inc/Dec Quantity", "23")
        self.sender.compose_trade_action_affirm(dvh)
        results = self.sender.blotter_search('Trade ID|is|{t}'.format(t=trade_id))
        row = results.get_rows_by_trade_id(trade_id)
        self.assertEqual(row.values['Contract State'], 'Amended')
        results = self.sender.blotter_search('Trade ID|is Base Trade ID|{t}'.format(t=trade_id))
        row = self.receiver.wait_for_row('Amendments', Amended(trade_id))
        self.receiver._post_actions_pickup_dvh(row.dvh)
        row = self.receiver.wait_for_row('Active Deals', AmendedPick(trade_id))
        self.receiver._post_actions_affirm_dvh(row.dvh)
        self.receiver.release_trade_id(trade_id, 'Amended')
        self.sender.release_trade_id(trade_id, 'Amended')

        self.row = ['CFTC+CAN', 'Decrease_Amendment', trade.trade_data['product'], self.sender.username,
                    self.receiver.username,
                    trade_id]

    def test_trade_Inc_PTE_Amendment37(self):
            """Increase PTE  and Increase Amendment workflow for ESMA Multiple Corporate Sector """

            trade = AddressedTrade('test/trades/GP_Equity1.txt', self.sender_le, self.receiver_le)

            trade_id = released_trade_id('direct', self.sender, self.receiver, trade.json())
            results = self.sender.blotter_search('Trade ID|is|{t}'.format(t=trade_id))
            row = results.get_rows_by_trade_id(trade_id)
            dvh = self.sender.compose_pte_dvh_action(row.dvh, 'biamend')
            self.sender.patch_trade_control(dvh, 'Amendment', 'Main', 'Amendment Reason', 'Increase')

            # Performing Increase
            self.sender.patch_trade_control(dvh, 'Amendment', 'Main', 'OK', '_button_clicked_')
            self.sender.patch_trade_control(dvh, 'LFDT', 'Main', 'Notional', '100M')
            # self.sender.patch_trade_control(dvh, 'LFDT', 'Increase/Termination', 'IncTerm Initial Price', '5155')
            self.sender.compose_trade_action_affirm(dvh)
            results = self.sender.blotter_search('Trade ID|is|{t}'.format(t=trade_id))
            row = results.get_rows_by_trade_id(trade_id)
            self.assertEqual(row.values['Contract State'], 'Amended')
            self.assertEqual(row.values['Booking State'], 'Pending')
            results = self.sender.blotter_search('Trade ID|is Base Trade ID|{t}'.format(t=trade_id))

            row1 = results.get_row(PendingAmended())

            trade_id = row.trade_id()

            row = self.receiver.wait_for_row('Amendments', AmendedNewTradeID_new(trade_id))

            self.sender.wait_for_row('Active Deals', AmendedWithNewTradeIDSender_new(trade_id))
            self.receiver._post_actions_affirm_dvh(row.dvh)
            self.receiver.wait_until_row_is_removed('Amendments', AmendedNewTradeID_new(trade_id))

            self.sender.release_amended_trade_id(trade_id)
            self.receiver.release_amended_trade_id(trade_id)
            results = self.sender.blotter_search('Trade ID|is|{t}'.format(t=trade_id))


            self.assertEqual(results.rows[0].values['Booking State'], 'Released')
            self.assertEqual(results.rows[0].values['Contract State'], 'Amended')

            self.row = ['CFTC+CAN', 'Increase', trade.trade_data['product'], self.sender.username, self.receiver.username,
                          trade_id,
                          ]


    def test_trade_Amendmnet_PTE_Amendment38(self):
                    """Amendment PTE for FSS phase 2 CFTC/CAN """

                    trade = AddressedTrade('test/trades/FFS_EUR.txt', self.sender_le, self.receiver_le)

                    trade_id = released_trade_id('direct', self.sender, self.receiver, trade.json())
                    results = self.sender.blotter_search('Trade ID|is|{t}'.format(t=trade_id))
                    row = results.get_rows_by_trade_id(trade_id)
                    dvh = self.sender.compose_pte_dvh_action(row.dvh, 'biamend')
                    self.sender.patch_trade_control(dvh, 'Amendment', 'Main', 'Amendment Reason', 'Amendment')

                    # Performing Increase
                    self.sender.patch_trade_control(dvh, 'Amendment', 'Main', 'OK', '_button_clicked_')
                    self.sender.patch_trade_control(dvh, 'LFDT', 'Main', 'Notional', '100M')
                    # self.sender.patch_trade_control(dvh, 'LFDT', 'Increase/Termination', 'IncTerm Initial Price', '5155')
                    self.sender.compose_trade_action_affirm(dvh)
                    results = self.sender.blotter_search('Trade ID|is|{t}'.format(t=trade_id))
                    row = results.get_rows_by_trade_id(trade_id)
                    self.assertEqual(row.values['Contract State'], 'Amended')
                    self.assertEqual(row.values['Booking State'], 'Pending')
                    results = self.sender.blotter_search('Trade ID|is Base Trade ID|{t}'.format(t=trade_id))

                    row1 = results.get_row(PendingAmended())

                    trade_id = row.trade_id()

                    row = self.receiver.wait_for_row('Amendments', AmendedNewTradeID_new(trade_id))

                    self.sender.wait_for_row('Active Deals', AmendedWithNewTradeIDSender_new(trade_id))
                    self.receiver._post_actions_affirm_dvh(row.dvh)
                    self.receiver.wait_until_row_is_removed('Amendments', AmendedNewTradeID_new(trade_id))

                    self.sender.release_amended_trade_id(trade_id)
                    self.receiver.release_amended_trade_id(trade_id)
                    results = self.sender.blotter_search('Trade ID|is|{t}'.format(t=trade_id))


                    self.assertEqual(results.rows[0].values['Booking State'], 'Released')
                    self.assertEqual(results.rows[0].values['Contract State'], 'Amended')

                    self.row = ['CFTC+CAN', 'Amendment', trade.trade_data['product'], self.sender.username, self.receiver.username,
                                  trade_id,
                                  ]

    def test_compose_prime_broker_deal39(self):
        """Prime Broker workflow for ESMA Multiple Corporate Sector"""

        trade = AddressedPrimeBrokerTrade('test/trades/BasicSwap_PB_EUR_new.txt', self.sender_le, self.receiver_le,
                                          self.incoming.le.name,
                                          self.incoming.le.name)

        #trade.update('LFDT', 'Clearing', 'Mandatory Clearing View_PB', 'CFTC')

        trade_id = self.sender.composed_prime_brokered_trade_id(self.receiver, self.incoming, trade.json())

        row = self.receiver.wait_for_row('Intermediated Deals', PrimeBrokered(trade_id))
        self.receiver._post_actions_affirm_dvh(row.dvh)

        row = self.incoming.wait_for_row('Intermediated Deals', AgreedPrimeBrokered(trade_id))
        self.incoming._post_actions_acceptaffirm_dvh(row.dvh)

        results = self.incoming.blotter_search('Trade ID|is|{t}'.format(t=trade_id))

        self.assertEqual(len(results.rows), 1)
        self.assertEqual(results.rows[0].values['Booking State'], 'Released')
        self.assertEqual(results.rows[0].values['Contract State'], 'PrimeBrokered')


        expected = DoneNewPrimeBrokered(trade_id, self.receiver.participant.short_name)
        row = self.incoming.wait_for_row('Active Deals', expected)
        intermediary_receiver_dvh = row.dvh
        receiver_trade_id = row.trade_id()

        expected = DoneNewPrimeBrokered(trade_id, self.sender.participant.short_name)
        row = self.incoming.wait_for_row('Active Deals', expected)
        intermediary_sender_dvh = row.dvh
        sender_trade_id = row.trade_id()


        expected = DoneNewPrimeBrokered(trade_id, self.incoming.participant.short_name)
        row = self.sender.wait_for_row('Active Deals', expected)
        sender_dvh = row.dvh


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

        self.row = ['CFTC+CAN', 'Prime Broker', trade.trade_data['product'], self.sender.username,
                    self.receiver.username, trade_id, 'NA']

    @workflow_tag('Prime Broker', 'Allocation')
    @currency_tag('AUD')
    @user_type_tag("Dealer")
    @interface_tag("TC_Web")
    @product_tag("Single Currency Interest Rate Swap")

    def test_pb_2_step_different_display_value_workflow40(self):
        ''' step PB'''

        trade = AddressedTrade('test/trades/FRA_PB_new.txt', self.sender_le, self.receiver_le)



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
        intermediary_sender_row = DoneNewPrimeBrokered(trade_id, self.sender.participant.short_name)
        row = self.incoming.wait_for_row('Active Deals', intermediary_sender_row)
        intermediary_sender_dvh = row.dvh

        self.incoming._post_actions_release_dvh(intermediary_sender_dvh)
        intermediary_sender_trade_id = row.trade_id()

        # Receiver Releasing New-PrimeBrokered deal
        intermediary_receiver_row = DoneNewPrimeBrokered(trade_id, self.receiver.participant.short_name)
        row = self.incoming.wait_for_row('Active Deals', intermediary_receiver_row)
        intermediary_receiver_dvh = row.dvh
        self.incoming._post_actions_release_dvh(intermediary_receiver_dvh)
        intermediary_receiver_trade_id = row.trade_id()

        # Checking the Contract and Booking States
        results = self.incoming.blotter_search('Trade ID|is|{t}'.format(t=trade_id))
        self.assertEqual(results.rows[0].values['Booking State'], 'Released')
        self.assertEqual(results.rows[0].values['Contract State'], 'PrimeBrokered')

        results = self.incoming.blotter_search('Trade ID|is|{t}'.format(t=intermediary_sender_trade_id))
        self.assertEqual(results.rows[0].values['Booking State'], 'Released')
        self.assertEqual(results.rows[0].values['Contract State'], 'New-PrimeBrokered')



        results = self.incoming.blotter_search('Trade ID|is|{t}'.format(t=intermediary_receiver_trade_id))
        self.assertEqual(results.rows[0].values['Booking State'], 'Released')
        self.assertEqual(results.rows[0].values['Contract State'], 'New-PrimeBrokered')


        results = self.receiver.blotter_search('Trade ID|is|{t}'.format(t=intermediary_receiver_trade_id))
        self.assertEqual(results.rows[0].values['Booking State'], 'Released')
        self.assertEqual(results.rows[0].values['Contract State'], 'New-PrimeBrokered')


        self.row = ['CFTC+CAN', ' 2 step Prime Broker', trade.trade_data['product'], self.sender.username,
                         self.receiver.username, trade_id, intermediary_receiver_trade_id,  'NA']

    def test_compose_prime_broker_deal41(self):
        """Prime Broker workflow for ESMA Multiple Corporate Sector"""

        trade = AddressedPrimeBrokerTrade('test/trades/FRA_PB_UPI.txt', self.sender_le, self.receiver_le,
                                          self.incoming.le.name,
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

        self.row = ['CFTC+CAN', 'Prime Broker', trade.trade_data['product'], self.sender.username,
                    self.receiver.username, trade_id, receiver_trade_id,  'NA']

    def test_trader_cancel_workflow_booked_in_error42(self):
            """Cancel Book in Error workflow for ESMA Multiple Corporate Sector"""

            trade = AddressedTrade('test/trades/IRS_EUR_UPI.txt', self.sender_le, self.receiver_le)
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

            self.row = ['CFTC+CAN', 'Booked in Error', trade.trade_data['product'], self.sender.username,
                        self.receiver.username,
                        trade_id, 'NA']

    def test_trader_cancel_workflow_booked_in_error43(self):
            """Cancel Book in Error workflow for ESMA Multiple Corporate Sector"""

            trade = AddressedTrade('test/trades/CapFloor_UPI.txt', self.sender_le, self.receiver_le)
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

            self.row = ['CFTC+CAN', 'Booked in Error', trade.trade_data['product'], self.sender.username,
                        self.receiver.username,
                        trade_id, 'NA']






    @product_tag("Swaption")
    @interface_tag("TC_Web")
    @workflow_tag('Swaption Exercise Cash', 'Exercise')
    @user_type_tag("Dealer")
    @currency_tag('CAD')
    @mca_tag()
    def test_exercise_swaption_cash_auto(self):
        """MWDEV-45218 Cash Exercise a released swaption deal with auto create"""
        trade = AddressedTrade('test/trades/Swaption_UPI.txt', self.sender.le.name, self.receiver.le.name)
        trade.update("LFDT", "Option Exercise", "Option Automatic Exercise", "true")
        trade_id = released_trade_id('direct', self.sender, self.receiver, trade.json())
        values = [
            {
                'page': 'Cash Exercise',
                'field': 'Cash Exercise Pyt Amount',
                'value': '1000'
            }
        ]
        dvh = self.sender.compose_pte_exercise(trade_id, self.receiver, values)
        self.sender.compose_trade_action_affirm(dvh)
        self.receiver.pickup_exercised_cash_trade_id(trade_id)

        self.receiver.affirm_picked_up_exercised_cash_trade_id(trade_id)
        self.receiver.release_exercised_cash_trade_id(trade_id)
        self.sender.release_exercised_cash_trade_id(trade_id)
        self.row = ['Swaption Exercise cash'
                    , trade.trade_data['product'], self.sender.username, self.receiver.username, trade_id]

    @product_tag("Equity Index Option")
    @interface_tag("TC_Web")
    @workflow_tag('Exercise')
    @user_type_tag("Dealer")

    def test_partial_exercise_eio_european_option(self):
        trade = AddressedTrade('test/trades//EIO_Europe.txt', self.sender.le.name, self.receiver.le.name)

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

        self.row = ['EIO Exercise Partial'
                     , trade.trade_data['product'], self.sender.username, self.receiver.username, trade_id]

    @workflow_tag('Biamend', 'Decrease')
    @user_type_tag("Dealer")
    @interface_tag("TC_Web")
    @product_tag("Equity Index Option")
    @field_validation_tag()
    @mca_tag()
    def test_bilateral_amendment_decrease_workflow(self):
        """MWDEV-53634: Add the test bilateral amendment decrease to cover EIO"""
        trade = AddressedTrade('test/trades/EIVS_new.txt', self.sender.le.name, self.receiver.le.name).json()
        trade_id = released_trade_id('direct', self.sender, self.receiver, trade)

        results = self.sender.blotter_search('Trade ID|is|{t}'.format(t=trade_id))
        row = results.get_rows_by_trade_id(trade_id)
        """Partial_termination"""
        dvh = self.sender.compose_pte_dvh_action(row.dvh, 'biamend')
        self.sender.patch_trade_control(dvh, 'Amendment', 'Main', 'Amendment Reason', 'Termination')
        self.sender.patch_trade_control(dvh, 'Amendment', 'Main', 'Termination Type', 'Partial'
                                                                                      '')
        self.sender.patch_trade_control(dvh, 'Amendment', 'Main', 'OK', '_button_clicked_')
        self.sender.patch_trade_control(dvh, "LFDT", "Termination", "Termination Vega Decrease", "1000")
        self.sender.patch_trade_control(dvh, "LFDT", "Termination", "Termination Direction A", "Pay")
        self.sender.patch_trade_control(dvh, "LFDT", "Termination", "Termination Premium", "500")
        self.sender.compose_trade_action_affirm(dvh)
        results = self.sender.blotter_search('Trade ID|is|{t}'.format(t=trade_id))
        row = results.get_rows_by_trade_id(trade_id)
        self.assertEqual(row.values['Contract State'], 'Amended')
        self.assertEqual(row.values['Booking State'], 'Pending')
        row = self.receiver.wait_for_row('Amendments', Amended(trade_id))
        self.receiver._post_actions_affirm_dvh(row.dvh)
        self.receiver.wait_until_row_is_removed('Amendments', AmendedNewTradeID(trade_id))
        self.sender.release_amended_trade_id(trade_id)
        self.receiver.release_amended_trade_id(trade_id)
        results = self.receiver.blotter_search('Trade ID|is|{t}'.format(t=trade_id))
        row1 = results.get_rows_by_trade_id(trade_id)
        self.receiver.get_blotter_deal_details(row1.dvh)

        self.row = ['Partial decrease'
           , trade['product'], self.sender.username, self.receiver.username, trade_id]

    @workflow_tag("Novation")
    @currency_tag('USD')
    @user_type_tag("Dealer")
    @interface_tag("TC_Web")
    @product_tag("Equity Share Dividend Swap")
    @mca_tag()
    def test_PTE_D2D_ESDS_Novation_3W_Partial_GUI(self):
        """MWDEV 58359 033_PTE_D2D_ESDS_Novation_3W_Partial_GUI"""

        # create new deal and do partial novation
        trade = AddressedTrade('test/trades/EIVS_new.txt', self.sender.le.name, self.receiver.le.name).json()
        trade_id = released_trade_id('direct', self.sender, self.receiver, trade)

        values = [{'page': 'Novation Confirmation', 'field': 'Vega Notional', 'value': '1000000'}]

        nov_deal_id = self.sender.novate_outgoing_deal_id(trade_id, 1, 'Partial', self.incoming.participant.name,
                                                          self.incoming.user.long_name,
                                                          self.incoming.le.name,
                                                          self.receiver.participant.name,
                                                          self.receiver.user.long_name, values)

        new_novation_deal_id = self.incoming.get_new_novated_deal_id(nov_deal_id)

        self.receiver.pickup_new_novated_trade_id(new_novation_deal_id)
        self.incoming.pickup_new_novated_trade_id(new_novation_deal_id)

        self.receiver.affirm_picked_up_new_novated_trade_id(new_novation_deal_id)
        self.incoming.affirm_picked_up_new_novated_trade_id(new_novation_deal_id, goes_to_done=True)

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



        self.row = ['Partial Novation'
           , trade['product'], self.sender.username, self.receiver.username, trade_id, new_novation_deal_id]

    @workflow_tag('Biamend', 'Partial Termination')
    @user_type_tag("Dealer")
    @interface_tag("TC_Web")
    @product_tag("Equity Index Swap")

    def test_bilateral_amendment_termination_workflow_NOA139(self):
        """MWDEV-53633 Add the test bilateral_amendment_termination_to_cover_EIS"""

        trade = AddressedTrade('test/trades/EIS_UPI.txt', self.sender.le.name, self.receiver.le.name)
        trade.append('LFDT', 'Index/Settlement', 'Calculation Method', 'Averaging')
        trade = trade.json()
        trade_id = released_trade_id('direct', self.sender, self.receiver, trade)

        results = self.sender.blotter_search('Trade ID|is|{t}'.format(t=trade_id))
        row = results.get_rows_by_trade_id(trade_id)

        dvh = self.sender.compose_pte_dvh_action(row.dvh, 'biamend')

        self.sender.patch_trade_control(dvh, 'Amendment', 'Main', 'Amendment Reason', 'Termination')
        self.sender.patch_trade_control(dvh, 'Amendment', 'Main', 'Termination Type', 'Partial')
        self.sender.patch_trade_control(dvh, 'Amendment', 'Main', 'OK', '_button_clicked_')
        self.sender.patch_trade_control(dvh, 'LFDT', 'Increase/Termination', 'IncTerm Number Of Shares', '1')
        self.sender.patch_trade_control(dvh, 'LFDT', 'Increase/Termination', 'IncTerm Initial Price', '55')
        self.sender.compose_trade_action_affirm(dvh)
        row = self.receiver.wait_for_row('Amendments', AmendedE(trade_id))
        self.receiver._post_actions_pickup_dvh(row.dvh)
        row = self.receiver.wait_for_row('Active Deals', AmendedPickE(trade_id))
        self.receiver._post_actions_affirm_dvh(row.dvh)
        row = self.receiver.wait_for_row('Active Deals', ReleaseAmendedE(trade_id))
        self.receiver._post_actions_release_dvh(row.dvh)
        row1 = self.sender.wait_for_row('Active Deals', ReleaseAmendedE(trade_id))
        self.sender._post_actions_release_dvh(row1.dvh)

        self.row = ['CFTC+CAN', 'Partial_Termination', trade['product'], self.sender.username, self.receiver.username,
                    trade_id]

    @workflow_tag('Biamend', 'Partial Termination')
    @user_type_tag("Dealer")
    @interface_tag("TC_Web")
    @product_tag("Equity Share Swap")

    def test_bilateral_amendment_terminations_workflow_NOA140(self):
        """MWDEV-53633 Add the test bilateral_amendment_termination_to_cover_EIS"""

        trade = AddressedTrade('test/trades/ESS_new.txt', self.sender.le.name, self.receiver.le.name)
        trade = trade.json()
        trade_id = released_trade_id('direct', self.sender, self.receiver, trade)
        results = self.sender.blotter_search('Trade ID|is|{t}'.format(t=trade_id))
        row = results.get_rows_by_trade_id(trade_id)

        dvh = self.sender.compose_pte_dvh_action(row.dvh, 'biamend')

        self.sender.patch_trade_control(dvh, 'Amendment', 'Main', 'Amendment Reason', 'Termination')
        self.sender.patch_trade_control(dvh, 'Amendment', 'Main', 'Termination Type', 'Partial')
        self.sender.patch_trade_control(dvh, 'Amendment', 'Main', 'OK', '_button_clicked_')
        self.sender.patch_trade_control(dvh, 'LFDT', 'Increase/Termination', 'IncTerm Number Of Shares', '1')
        self.sender.patch_trade_control(dvh, 'LFDT', 'Increase/Termination', 'IncTerm Initial Price', '55')
        self.sender.compose_trade_action_affirm(dvh)
        row = self.receiver.wait_for_row('Amendments', AmendedE(trade_id))
        self.receiver._post_actions_pickup_dvh(row.dvh)
        row = self.receiver.wait_for_row('Active Deals', AmendedPickE(trade_id))
        self.receiver._post_actions_affirm_dvh(row.dvh)
        row = self.receiver.wait_for_row('Active Deals', ReleaseAmendedE(trade_id))
        self.receiver._post_actions_release_dvh(row.dvh)
        row1 = self.sender.wait_for_row('Active Deals', ReleaseAmendedE(trade_id))
        self.sender._post_actions_release_dvh(row1.dvh)
        self.row = ['CFTC+CAN', 'PartialTermination', trade['product'], self.sender.username, self.receiver.username,
                    trade_id]

   #  @workflow_tag('Biamend', 'Partial Termination')
   #  @user_type_tag("Dealer")
   #  @interface_tag("TC_Web")
   #
   #  def test_bilateral_amendment_terminationd_workflow_NOA141(self):
   #      """MWDEV-53633 Add the test bilateral_amendment_termination_to_cover_EIS"""
   #
   #      trade = AddressedTrade('test/trades/EIO_Europe2004.txt', self.sender.le.name, self.receiver.le.name)
   #      trade = trade.json()
   #      trade_id = released_trade_id('direct', self.sender, self.receiver, trade)
   #      results = self.sender.blotter_search('Trade ID|is|{t}'.format(t=trade_id))
   #      row = results.get_rows_by_trade_id(trade_id)
   #
   #      dvh = self.sender.compose_pte_dvh_action(row.dvh, 'biamend')
   #
   #      self.sender.patch_trade_control(dvh, 'Amendment', 'Main', 'Amendment Reason', 'Decrease')
   #      self.sender.patch_trade_control(dvh, 'Amendment', 'Main', 'Decrease Type', 'Partial')
   #      self.sender.patch_trade_control(dvh, 'Amendment', 'Main', 'OK', '_button_clicked_')
   #      self.sender.patch_trade_control(dvh, 'LFDT', 'Increase/Decrease', 'Inc/Dec Quantity', '12')
   #      self.sender.patch_trade_control(dvh, 'LFDT', 'Increase/Decrease', 'Inc/Dec Premium', '55')
   #      self.sender.compose_trade_action_affirm(dvh)
   #      results = self.sender.blotter_search('Trade ID|is|{t}'.format(t=trade_id))
   #      row = results.get_rows_by_trade_id(trade_id)
   #      self.assertEqual(row.values['Contract State'], 'Amended')
   #      results = self.sender.blotter_search('Trade ID|is Base Trade ID|{t}'.format(t=trade_id))
   #      row = self.receiver.wait_for_row('Amendments', Amended(trade_id))
   #      self.receiver._post_actions_pickup_dvh(row.dvh)
   #      row = self.receiver.wait_for_row('Active Deals', AmendedPick(trade_id))
   #      self.receiver._post_actions_affirm_dvh(row.dvh)
   #      self.receiver.release_trade_id(trade_id, 'Amended')
   #      self.sender.release_trade_id(trade_id, 'Amended')
   #      results = self.sender.blotter_search('Trade ID|is Base Trade ID|{t}'.format(t=trade_id))
   #      self.row = ['CFTC+CAN', 'Partial_Decrease', trade['product'], self.sender.username, self.receiver.username,
   #                  trade_id]
   #
   #
   #
   #  @workflow_tag('Biamend', 'Partial Termination')
   #  @user_type_tag("Dealer")
   #  @interface_tag("TC_Web")
   #  def test_bilateral_amendment_Partial_terminationkESO_workflow_NOA142(self):
   #      """MWDEV-53633 Add the test bilateral_amendment_termination_to_cover_EIS"""
   #
   #      trade = AddressedTrade('test/trades/ESO_Americas_2004s.txt', self.sender.le.name, self.receiver.le.name)
   #      trade = trade.json()
   #      trade_id = released_trade_id('direct', self.sender, self.receiver, trade)
   #      results = self.sender.blotter_search('Trade ID|is|{t}'.format(t=trade_id))
   #      row = results.get_rows_by_trade_id(trade_id)
   #
   #      dvh = self.sender.compose_pte_dvh_action(row.dvh, 'biamend')
   #      # partial Decrease
   #
   #      self.sender.patch_trade_control(dvh, 'Amendment', 'Main', 'Amendment Reason', 'Decrease')
   #      self.sender.patch_trade_control(dvh, 'Amendment', 'Main', 'Decrease Type', 'Partial')
   #      self.sender.patch_trade_control(dvh, 'Amendment', 'Main', 'OK', '_button_clicked_')
   #      self.sender.patch_trade_control(dvh, 'LFDT', 'Increase/Decrease', 'Inc/Dec Quantity', '12')
   #      self.sender.patch_trade_control(dvh, 'LFDT', 'Increase/Decrease', 'Inc/Dec Premium', '55')
   #      self.sender.compose_trade_action_affirm(dvh)
   #      results = self.sender.blotter_search('Trade ID|is|{t}'.format(t=trade_id))
   #      row = results.get_rows_by_trade_id(trade_id)
   #      self.assertEqual(row.values['Contract State'], 'Amended')
   #      results = self.sender.blotter_search('Trade ID|is Base Trade ID|{t}'.format(t=trade_id))
   #      row = self.receiver.wait_for_row('Amendments', Amended(trade_id))
   #      self.receiver._post_actions_pickup_dvh(row.dvh)
   #      row = self.receiver.wait_for_row('Active Deals', AmendedPick(trade_id))
   #      self.receiver._post_actions_affirm_dvh(row.dvh)
   #      self.receiver.release_trade_id(trade_id, 'Amended')
   #      self.sender.release_trade_id(trade_id, 'Amended')
   #
        # #partial decrease amendment
        # results = self.sender.blotter_search('Trade ID|is Base Trade ID|{t}'.format(t=trade_id))
        # results = self.sender.wait_for_blotter_search('Trade ID|is|{t}'.format(t=trade_id),
        #                                               Row(values={'Version': '2'}))
        # row = results.get_rows_by_trade_id_and_version(trade_id, 2)
        # dvh = self.sender.compose_pte_dvh_action(row.dvh, 'biamend')
        # self.sender.patch_trade_control(dvh, 'Amendment', 'Main', 'Amendment Reason', 'Decrease Amendment')
        # self.sender.patch_trade_control(dvh, 'Amendment', 'Main', 'OK', '_button_clicked_')
        # #self.sender.patch_trade_control(dvh, "LFDT", "Increase/Decrease", "OK", "_button_clicked_")
        # self.sender.patch_trade_control(dvh, 'LFDT', 'Increase/Decrease', 'Inc/Dec Quantity', '10')
        # self.sender.patch_trade_control(dvh, 'LFDT', 'Increase/Decrease', 'Inc/Dec Premium', '44')
        # self.sender.compose_trade_action_affirm(dvh)
        # results = self.sender.blotter_search('Trade ID|is|{t}'.format(t=trade_id))
        # row = results.get_rows_by_trade_id(trade_id)
        # self.assertEqual(row.values['Contract State'], 'Amended')
        # results = self.sender.blotter_search('Trade ID|is Base Trade ID|{t}'.format(t=trade_id))
        # row = self.receiver.wait_for_row('Amendments', Amended(trade_id))
        # self.receiver._post_actions_pickup_dvh(row.dvh)
        # row = self.receiver.wait_for_row('Active Deals', AmendedPick(trade_id))
        # self.receiver._post_actions_affirm_dvh(row.dvh)
        # self.receiver.release_trade_id(trade_id, 'Amended')
        # self.sender.release_trade_id(trade_id, 'Amended')

   #      self.row = ['CFTC+CAN', 'Partial_DecreaseAmendment', trade['product'], self.sender.username, self.receiver.username,
   #                  trade_id]
   #

    def test_trade_PartialDecreaseEIDS_rPTE_AmendmentNOA144(self):


        trade = AddressedTrade('test/trades/IDS_new.txt', self.sender_le, self.receiver_le)

        trade_id = released_trade_id('direct', self.sender, self.receiver, trade.json())
        results = self.sender.blotter_search('Trade ID|is|{t}'.format(t=trade_id))
        row = results.get_rows_by_trade_id(trade_id)
        dvh = self.sender.compose_pte_dvh_action(row.dvh, 'biamend')

        # amendment as Decrease
        self.sender.patch_trade_control(dvh, 'Amendment', 'Main', 'Amendment Reason', 'Decrease')
        self.sender.patch_trade_control(dvh, 'Amendment', 'Main', 'Decrease Type', 'Partial')
        self.sender.patch_trade_control(dvh, 'Amendment', 'Main', 'OK', '_button_clicked_')

        previous_quantity = int(self.sender.compose_window_control(row.dvh, 'LFDT', 'Main', 'Option Quantity').v)
        decreased_quantity = str(previous_quantity / 2)
        self.sender.patch_trade_control(dvh, 'LFDT', 'Decrease', 'Inc/Dec Quantity', '5')
        self.sender.compose_trade_action_affirm(dvh)
        results = self.sender.blotter_search('Trade ID|is|{t}'.format(t=trade_id))
        row = results.get_rows_by_trade_id_and_version(trade_id, 2)

        self.assertEqual(row.values['Contract State'], 'Amended')
        self.assertEqual(row.values['Booking State'], 'Pending')


        row = self.receiver.wait_for_row('Amendments', Amended(trade_id))
        self.receiver._post_actions_pickup_dvh(row.dvh)
        row = self.receiver.wait_for_row('Active Deals', AmendedPick(trade_id))
        self.receiver._post_actions_affirm_dvh(row.dvh)
        self.receiver.release_trade_id(trade_id, 'Amended')
        self.sender.release_trade_id(trade_id, 'Amended')

        results = self.sender.blotter_search('Trade ID|is|{t}'.format(t=trade_id))
        released_row = results.get_rows_by_trade_id_and_version(trade_id, 2)
        self.assertEqual(released_row.values['Booking State'], 'Released')
        self.assertEqual(released_row.values['Contract State'], 'Amended')

        results = self.receiver.blotter_search('Trade ID|is|{t}'.format(t=trade_id))
        released_row = results.get_rows_by_trade_id_and_version(trade_id, 2)
        self.assertEqual(released_row.values['Booking State'], 'Released')
        self.assertEqual(released_row.values['Contract State'], 'Amended')

        self.row = ['CFTC+CAN', 'Partial Decrease', trade.trade_data['product'], self.sender.username, self.receiver.username,
                    trade_id]

    def test_trade_partialDecreaseamendmentESDS_PTE_AmendmentNOA146(self):
        """Increase PTE  and Increase Amendment workflow for ESMA Multiple Corporate Sector """

        trade = AddressedTrade('test/trades/ESDS_new.txt', self.sender_le, self.receiver_le)

        trade_id = released_trade_id('direct', self.sender, self.receiver, trade.json())
        results = self.sender.blotter_search('Trade ID|is|{t}'.format(t=trade_id))
        row = results.get_rows_by_trade_id(trade_id)
        dvh = self.sender.compose_pte_dvh_action(row.dvh, 'biamend')

        # amendment as Decrease
        self.sender.patch_trade_control(dvh, 'Amendment', 'Main', 'Amendment Reason', 'Decrease')
        self.sender.patch_trade_control(dvh, 'Amendment', 'Main', 'Decrease Type', 'Partial')
        self.sender.patch_trade_control(dvh, 'Amendment', 'Main', 'OK', '_button_clicked_')

        previous_quantity = int(self.sender.compose_window_control(row.dvh, 'LFDT', 'Main', 'Option Quantity').v)
        decreased_quantity = str(previous_quantity / 2)
        self.sender.patch_trade_control(dvh, 'LFDT', 'Decrease', 'Inc/Dec Quantity', '5')
        self.sender.compose_trade_action_affirm(dvh)
        results = self.sender.blotter_search('Trade ID|is|{t}'.format(t=trade_id))
        row = results.get_rows_by_trade_id_and_version(trade_id, 2)

        self.assertEqual(row.values['Contract State'], 'Amended')
        self.assertEqual(row.values['Booking State'], 'Pending')
        self.assertEqual(self.sender.compose_window_control(row.dvh, 'LFDT', 'Main', 'Option Quantity').v,
                         str(int(decreased_quantity)))

        row = self.receiver.wait_for_row('Amendments', Amended(trade_id))
        self.receiver._post_actions_pickup_dvh(row.dvh)
        row = self.receiver.wait_for_row('Active Deals', AmendedPick(trade_id))
        self.receiver._post_actions_affirm_dvh(row.dvh)
        self.receiver.release_trade_id(trade_id, 'Amended')
        self.sender.release_trade_id(trade_id, 'Amended')

        results = self.sender.blotter_search('Trade ID|is|{t}'.format(t=trade_id))
        released_row = results.get_rows_by_trade_id_and_version(trade_id, 2)
        self.assertEqual(released_row.values['Booking State'], 'Released')
        self.assertEqual(released_row.values['Contract State'], 'Amended')

        results = self.receiver.blotter_search('Trade ID|is|{t}'.format(t=trade_id))
        released_row = results.get_rows_by_trade_id_and_version(trade_id, 2)
        self.assertEqual(released_row.values['Booking State'], 'Released')
        self.assertEqual(released_row.values['Contract State'], 'Amended')

        # partial decrease amendment
        results = self.sender.blotter_search('Trade ID|is Base Trade ID|{t}'.format(t=trade_id))
        results = self.sender.wait_for_blotter_search('Trade ID|is|{t}'.format(t=trade_id),
                                                      Row(values={'Version': '2'}))
        row = results.get_rows_by_trade_id_and_version(trade_id, 2)
        dvh = self.sender.compose_pte_dvh_action(row.dvh, 'biamend')
        self.sender.patch_trade_control(dvh, 'Amendment', 'Main', 'Amendment Reason', 'Decrease Amendment')
        self.sender.patch_trade_control(dvh, 'Amendment', 'Main', 'OK', '_button_clicked_')
        # self.sender.patch_trade_control(dvh, "LFDT", "Increase/Decrease", "OK", "_button_clicked_")
        self.sender.patch_trade_control(dvh, 'LFDT', 'Decrease', 'Inc/Dec Quantity', '2')
        self.sender.compose_trade_action_affirm(dvh)
        results = self.sender.blotter_search('Trade ID|is|{t}'.format(t=trade_id))
        row = results.get_rows_by_trade_id(trade_id)
        self.assertEqual(row.values['Contract State'], 'Amended')
        results = self.sender.blotter_search('Trade ID|is Base Trade ID|{t}'.format(t=trade_id))
        row = self.receiver.wait_for_row('Amendments', Amended(trade_id))
        self.receiver._post_actions_pickup_dvh(row.dvh)
        row = self.receiver.wait_for_row('Active Deals', AmendedPick(trade_id))
        self.receiver._post_actions_affirm_dvh(row.dvh)
        self.receiver.release_trade_id(trade_id, 'Amended')
        self.sender.release_trade_id(trade_id, 'Amended')

        self.row = ['CFTC+CAN', 'Decrease_Amendment', trade.trade_data['product'], self.sender.username, self.receiver.username,
                    trade_id]

    @workflow_tag('Biamend', 'Partial Termination')
    @user_type_tag("Dealer")
    @interface_tag("TC_Web")
    def test_bilateral_amendment_Partial_termination_volatilityswap_workflowNOA147(self):
        """MWDEV-53633 Add the test bilateral_amendment_termination_to_cover_EIS"""

        trade = AddressedTrade('test/trades/Equity_Share_Volatility_Swap1_new.txt', self.sender.le.name, self.receiver.le.name)
        trade = trade.json()
        trade_id = released_trade_id('direct', self.sender, self.receiver, trade)

        results = self.sender.blotter_search('Trade ID|is|{t}'.format(t=trade_id))
        row = results.get_rows_by_trade_id(trade_id)

        dvh = self.sender.compose_pte_dvh_action(row.dvh, 'biamend')

        self.sender.patch_trade_control(dvh, 'Amendment', 'Main', 'Amendment Reason', 'Termination')
        self.sender.patch_trade_control(dvh, 'Amendment', 'Main', 'Termination Type', 'Partial')
        self.sender.patch_trade_control(dvh, 'Amendment', 'Main', 'OK', '_button_clicked_')
        self.sender.patch_trade_control(dvh, 'LFDT', 'Termination', 'Termination Vega Decrease', '12')
        self.sender.patch_trade_control(dvh, 'LFDT', 'Termination', 'Termination Direction A', 'Pay')
        self.sender.patch_trade_control(dvh, 'LFDT', 'Termination', 'Termination Premium', '2')
        self.sender.compose_trade_action_affirm(dvh)
        results = self.sender.blotter_search('Trade ID|is|{t}'.format(t=trade_id))
        row = results.get_rows_by_trade_id(trade_id)
        self.assertEqual(row.values['Contract State'], 'Amended')
        results = self.sender.blotter_search('Trade ID|is Base Trade ID|{t}'.format(t=trade_id))
        row = self.receiver.wait_for_row('Amendments', Amended(trade_id))
        self.receiver._post_actions_pickup_dvh(row.dvh)
        row = self.receiver.wait_for_row('Active Deals', AmendedPick(trade_id))
        self.receiver._post_actions_affirm_dvh(row.dvh)
        self.receiver.release_trade_id(trade_id, 'Amended')
        self.sender.release_trade_id(trade_id, 'Amended')

        self.row = ['CFTC+CAN', 'Partial_termination', trade['product'], self.sender.username, self.receiver.username,
                    trade_id]

    @workflow_tag('Biamend', 'Partial Termination')
    @user_type_tag("Dealer")
    @interface_tag("TC_Web")
    def test_bilateral_amendment_Partial_termination_volatilityswap_workflowNOA148(self):
        """MWDEV-53633 Add the test bilateral_amendment_termination_to_cover_EIS"""

        trade = AddressedTrade('test/trades/Equity_Index_Volatility_Swap_UPI.txt', self.sender.le.name,
                               self.receiver.le.name)
        trade = trade.json()
        trade_id = released_trade_id('direct', self.sender, self.receiver, trade)

        results = self.sender.blotter_search('Trade ID|is|{t}'.format(t=trade_id))
        row = results.get_rows_by_trade_id(trade_id)

        dvh = self.sender.compose_pte_dvh_action(row.dvh, 'biamend')

        self.sender.patch_trade_control(dvh, 'Amendment', 'Main', 'Amendment Reason', 'Termination')
        self.sender.patch_trade_control(dvh, 'Amendment', 'Main', 'Termination Type', 'Partial')
        self.sender.patch_trade_control(dvh, 'Amendment', 'Main', 'OK', '_button_clicked_')
        self.sender.patch_trade_control(dvh, 'LFDT', 'Termination', 'Termination Vega Decrease', '12')
        self.sender.patch_trade_control(dvh, 'LFDT', 'Termination', 'Termination Direction A', 'Pay')
        self.sender.patch_trade_control(dvh, 'LFDT', 'Termination', 'Termination Premium', '2')
        self.sender.compose_trade_action_affirm(dvh)
        results = self.sender.blotter_search('Trade ID|is|{t}'.format(t=trade_id))
        row = results.get_rows_by_trade_id(trade_id)
        self.assertEqual(row.values['Contract State'], 'Amended')
        results = self.sender.blotter_search('Trade ID|is Base Trade ID|{t}'.format(t=trade_id))
        row = self.receiver.wait_for_row('Amendments', Amended(trade_id))
        self.receiver._post_actions_pickup_dvh(row.dvh)
        row = self.receiver.wait_for_row('Active Deals', AmendedPick(trade_id))
        self.receiver._post_actions_affirm_dvh(row.dvh)
        self.receiver.release_trade_id(trade_id, 'Amended')
        self.sender.release_trade_id(trade_id, 'Amended')

        self.row = ['CFTC+CAN', 'Partial_termination', trade['product'], self.sender.username, self.receiver.username,
                    trade_id]

    @workflow_tag('Biamend', 'Partial Termination')
    @user_type_tag("Dealer")
    @interface_tag("TC_Web")
    def test_bilateral_amendment_Partial_termination_varianceswap_workflowNOA149(self):
        """MWDEV-53633 Add the test bilateral_amendment_termination_to_cover_EIS"""

        trade = AddressedTrade('test/trades/EIVS_new.txt', self.sender.le.name,
                               self.receiver.le.name)
        trade = trade.json()
        trade_id = released_trade_id('direct', self.sender, self.receiver, trade)

        results = self.sender.blotter_search('Trade ID|is|{t}'.format(t=trade_id))
        row = results.get_rows_by_trade_id(trade_id)

        dvh = self.sender.compose_pte_dvh_action(row.dvh, 'biamend')

        self.sender.patch_trade_control(dvh, 'Amendment', 'Main', 'Amendment Reason', 'Termination')
        self.sender.patch_trade_control(dvh, 'Amendment', 'Main', 'Termination Type', 'Partial')
        self.sender.patch_trade_control(dvh, 'Amendment', 'Main', 'OK', '_button_clicked_')
        self.sender.patch_trade_control(dvh, 'LFDT', 'Termination', 'Termination Vega Decrease', '12')
        self.sender.patch_trade_control(dvh, 'LFDT', 'Termination', 'Termination Direction A', 'Pay')
        self.sender.patch_trade_control(dvh, 'LFDT', 'Termination', 'Termination Premium', '2')
        self.sender.compose_trade_action_affirm(dvh)
        results = self.sender.blotter_search('Trade ID|is|{t}'.format(t=trade_id))
        row = results.get_rows_by_trade_id(trade_id)
        self.assertEqual(row.values['Contract State'], 'Amended')
        results = self.sender.blotter_search('Trade ID|is Base Trade ID|{t}'.format(t=trade_id))
        row = self.receiver.wait_for_row('Amendments', Amended(trade_id))
        self.receiver._post_actions_pickup_dvh(row.dvh)
        row = self.receiver.wait_for_row('Active Deals', AmendedPick(trade_id))
        self.receiver._post_actions_affirm_dvh(row.dvh)
        self.receiver.release_trade_id(trade_id, 'Amended')
        self.sender.release_trade_id(trade_id, 'Amended')

        self.row = ['CFTC+CAN', 'Partial_termination', trade['product'], self.sender.username, self.receiver.username,
                    trade_id]

    @workflow_tag('Biamend', 'Partial Termination')
    @user_type_tag("Dealer")
    @interface_tag("TC_Web")
    def test_bilateral_amendment_Partial_termination_Sharevarianceswap_workflowNOA150(self):
        """MWDEV-53633 Add the test bilateral_amendment_termination_to_cover_EIS"""

        trade = AddressedTrade('test/trades/Equity_Share_Variance_Swap1.txt', self.sender.le.name,
                               self.receiver.le.name)
        trade = trade.json()
        trade_id = released_trade_id('direct', self.sender, self.receiver, trade)

        results = self.sender.blotter_search('Trade ID|is|{t}'.format(t=trade_id))
        row = results.get_rows_by_trade_id(trade_id)

        dvh = self.sender.compose_pte_dvh_action(row.dvh, 'biamend')

        self.sender.patch_trade_control(dvh, 'Amendment', 'Main', 'Amendment Reason', 'Termination')
        self.sender.patch_trade_control(dvh, 'Amendment', 'Main', 'Termination Type', 'Partial')
        self.sender.patch_trade_control(dvh, 'Amendment', 'Main', 'OK', '_button_clicked_')
        self.sender.patch_trade_control(dvh, 'LFDT', 'Termination', 'Termination Vega Decrease', '12')
        self.sender.patch_trade_control(dvh, 'LFDT', 'Termination', 'Termination Direction A', 'Pay')
        self.sender.patch_trade_control(dvh, 'LFDT', 'Termination', 'Termination Premium', '2')
        self.sender.compose_trade_action_affirm(dvh)
        results = self.sender.blotter_search('Trade ID|is|{t}'.format(t=trade_id))
        row = results.get_rows_by_trade_id(trade_id)
        self.assertEqual(row.values['Contract State'], 'Amended')
        results = self.sender.blotter_search('Trade ID|is Base Trade ID|{t}'.format(t=trade_id))
        row = self.receiver.wait_for_row('Amendments', Amended(trade_id))
        self.receiver._post_actions_pickup_dvh(row.dvh)
        row = self.receiver.wait_for_row('Active Deals', AmendedPick(trade_id))
        self.receiver._post_actions_affirm_dvh(row.dvh)
        self.receiver.release_trade_id(trade_id, 'Amended')
        self.sender.release_trade_id(trade_id, 'Amended')

        self.row = ['CFTC+CAN', 'Partial_termination', trade['product'], self.sender.username, self.receiver.username,
                    trade_id]


    if __name__ == '__main__':


        TestProgramEx()