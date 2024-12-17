from pyrest.api import TestCase, released_trade_id, composed_trade_id, released_biamended_deal, \
    released_brokered_broker_id, released_cancelled_deal
from test_common import TestProgramEx,gen_curried_tests
from pyrest.trade_data import AddressedPrimeBrokerTrade, AddressedTrade,create_two_nearly_matching_trades, \
    AddressedBrokerTrade
from pyrest.tc_web_client.row import Row, DoneNew, NewMatchPending,DoneSingleSided, NewMatchReleased,\
NewMatchNotPickedUp,PendingAmended, AmendedWithNewTradeIDSender,AmendedNewTradeID, SubmittedExit, Exit
from pyapi.swxml import  GetValue
import random
import os
import csv
from pyrest.tc_web_client.row import NewNovated, Novated, CancelledReleased,Amended, DoneNewPrimeBrokered,\
SubmittedNewPrimeBrokered, PrimeBrokered, AgreedPrimeBrokered, AmendedPick, DoneAmended, Exercised, ReleaseExercised
from test_common import TestProgramEx,gen_curried_tests,currency_tag, user_type_tag, product_tag, interface_tag, workflow_tag,\
regime_tag, specid_tag


class TestEMIRValidation(TestCase):
    community_id = 855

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

    sender_le = '0855BKA_ESRS'
    receiver_le = '0855BKB_ESRS1'
    row = []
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

    @staticmethod
    def define_BK_LEs(community, participant):
        """Providing reporting ESMA permissions to LEs"""

        le_maseq = participant.defined_LEs['_ESRS']
        le_maseq.add_identifier('LEI', '549300FSLUWD8ETI2P24', '')
        le_maseq.add_rep_type_prefs('EMIR', 'Interest Rate Products', 'CONF', 'SSD', 'Full', 'Yes if ESMA')
        le_maseq.add_rep_type_prefs('EMIR', 'Interest Rate Products', 'CCP Leg', 'SSD', 'Full', 'Yes if ESMA')
        le_maseq.add_rep_type_prefs('EMIR', 'Interest Rate Products', 'CCP Leg', 'DSD', 'Full', 'Yes if ESMA')
        le_maseq.add_rep_type_prefs('EMIR', 'Interest Rate Products', 'PTC', '', '', 'Yes if ESMA')
        #For Equity
        le_maseq.add_rep_type_prefs('EMIR', 'Equity Derivatives', 'CONF', 'SSD', 'Full', 'Yes if ESMA')
        le_maseq.add_rep_type_prefs('EMIR', 'Equity Derivatives', 'CONF', 'DSD', 'Full', 'Yes if ESMA')
        le_maseq.add_rep_type_prefs('EMIR', 'Equity Derivatives', 'CCP Leg', 'SSD', 'Full', 'Yes if ESMA')
        le_maseq.add_rep_type_prefs('EMIR', 'Equity Derivatives', 'CCP Leg', 'DSD', 'Full', 'Yes if ESMA')
        le_maseq.add_rep_type_prefs('EMIR', 'Equity Derivatives', 'PTC', '', '', 'Yes if ESMA')
        #For Credits
        le_maseq.add_rep_type_prefs('EMIR', 'Credit Derivatives', 'PTC', '', '', 'Yes if ESMA')
        #Setting Product group preference
        le_maseq.add_rep_product_group_prefs('EMIR', 'EMIR', 'Interest Rate Products', 'T', 'F', 'ETR', 'T', 'F')
        le_maseq.add_rep_product_group_prefs('EMIR', 'EMIR', 'Equity Derivatives', 'T', 'F', 'ETR', 'T', 'F')
        pgp_tdrp = le_maseq.add_rep_product_group_prefs('EMIR', 'EMIR', 'Credit Derivatives', 'T', 'F', 'ETR', 'T', 'F')
        pgp_tdrp.determine_jurisdiction = 'T'
        # Setting Reporting Classification
        le_maseq_A = participant.define_LE('_ESRS1')
        le_maseq_A.add_identifier('LEI', '549300V2LQD6SX1WIG70', '')

    def csv_writer(self, row):
        #To write to CSV file
        filename = os.path.abspath('emir_upcomingchanges_trade_ids.csv')
        with open(filename, 'ab') as f:
            write = csv.writer(f)
            write.writerow(row)
            f.close()

    def tearDown(self):
        self.csv_writer(self.row)

    @workflow_tag('Affirmation')
    @user_type_tag("Dealer")
    @interface_tag("TC_Web")
    @product_tag("CDS Matrix", "CDS Index")
    @regime_tag("ESMA")
    @specid_tag("RM-1964", "MWDEV-58291")
    @gen_curried_tests(trade=['test/trades/CDSMatrix.txt',
                              'test/trades/CDSIndex.txt'
                              ])
    def test_directdeal_workflow(self, trade):
        """Test for new deal workflow for ESMA regime"""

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


    @workflow_tag('Affirmation')
    @user_type_tag("Dealer", "Single Sided")
    @interface_tag("TC_Web")
    @product_tag("Equity Index Swap", "Equity Share Option", "Equity Accumulator", "Equity Index Dividend Swap",
                 "Equity Share Volatility Swap", "Equity Share Swap", "Equity Share Variance Swap",
                 "Single Currency Interest Rate Swap", "Single Currency Basis Swap", "Swaption",
                 "Cross Currency Basis Swap", "FRA", "ZC Inflation Swap", "Generic Product")
    @regime_tag("ESMA")
    @specid_tag("RM-1964","MWDEV-58291")
    @gen_curried_tests(trade=['test/trades/EIS.txt',
                              'test/trades/ESO.txt',
                              'test/trades/Equity_Accumulator.txt',
                              'test/trades/Index_Dividend_Swap.txt',
                              'test/trades/ESVS_direct.txt',
                              'test/trades/ESS.txt',
                              'test/trades/Equity_Share_Variance_Swap.txt',
                              'test/trades/IRS.txt',
                              'test/trades/CCBS.txt',
                              'test/trades/Swaption.txt',
                              'test/trades/BasisSwap.txt',
                              'test/trades/FRA.txt',
                              'test/trades/ZCInflationSwap.txt',
                              'test/trades/GP_rates.txt'
                              ])
    def test_singlesided_workflow(self, trade):
        """Test to create single sided deal for different products and reportable to ESMA"""

        trade = AddressedTrade(trade, self.sender_le, self.receiver_ss.le.name)
        if trade.trade_data['product']== 'Generic Product':
            trade.append("LFDT", "Main", "Reportable Price Type", "BasisPoints")
            trade.append("LFDT", "Main", "Reportable Price", "1000")
        trade = trade.json()

        # Start composing a new direct trade
        dvh = self.sender.compose_type('direct')
        dvh = self.sender.compose_address(dvh, 'sideA', self.receiver_ss.participant.name,
                                          self.receiver_ss.user.long_name)
        dvh = self.sender.compose_trade_product(dvh, trade['product'])
        self.sender.patch_trade_controls(dvh, 'Template Selection', trade)
        dvh = self.sender.compose_trade_action_next(dvh)
        self.sender.patch_trade_controls(dvh, 'LFDT', trade)

        # Providing desk and Trade location in ESMA tab
        self.sender.patch_trade_control(dvh, 'LFDT', 'DF Reporting', 'Current Jurisdiction', 'ESMA (*)')
        # For CONF reports
        self.sender.patch_trade_control(dvh, 'LFDT', 'DF Reporting', 'Off Platform Confirmed', 'Electronic')

        # Taking the deal to released
        self.sender.compose_trade_action_affirm(dvh)
        trade_id = self.sender.compose_window_control(dvh, 'LFDT', 'Internal Data', 'Private Deal ID').v.split('/')[0]
        row = self.sender.wait_for_row('Active Deals', DoneSingleSided(trade_id))
        self.sender._post_actions_release_dvh(row.dvh)

        # Verifying the values on sender side by searching in blotter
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
    @gen_curried_tests(trade=['test/trades/EIS.txt',
                              'test/trades/ESS.txt',
                              'test/trades/IRS.txt'
                              ])
    def test_matchertomatcher_workflow(self, trade):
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
    @gen_curried_tests(trade=['test/trades/EIS.txt',
                              'test/trades/ESO.txt',
                              'test/trades/Equity_Accumulator.txt',
                              'test/trades/Index_Dividend_Swap.txt',
                              'test/trades/IRS.txt',
                              'test/trades/CCBS.txt',
                              'test/trades/Swaption.txt',
                              'test/trades/BasisSwap.txt',
                              'test/trades/FRA.txt',
                              'test/trades/ZCInflationSwap.txt'
                              ])
    def test_uniamend_workflow(self, trade):
        # Test to Uniamned a deal by providing the PLI value at sener end and verifying the same
        # along with MAS equity deatils

        trade = AddressedTrade(trade, self.sender_le, self.receiver_le).json()
        trade_id = released_trade_id('direct', self.sender, self.receiver, trade)

        sender_value = [
            {"page": "DF Reporting", "field": "Current Jurisdiction", "value": 'ESMA (*)'},
            {"page": "DF Reporting", "field": "Trader Location", "value": 'Singapore,Brazil'},
            {"page": "DF Reporting", "field": "Desk Location", "value": 'Singapore,Brazil'}
        ]

        # Uniamend the deal by providing the locations
        self.sender.compose_pte_uniamend(trade_id, sender_value)

        results_send = self.sender.blotter_search('Trade ID|is|{t}'.format(t=trade_id))

        uniamended_row_send = results_send.get_rows_by_trade_id(trade_id)
        self.sender.patch_trade_control(uniamended_row_send.dvh, 'LFDT', 'DF Reporting', 'Current Jurisdiction', 'MAS (*)')
        self.sender.get_deal_details(uniamended_row_send.dvh, 'Blotter')
        self.assertEqual(self.sender.deal_details_control(uniamended_row_send.dvh, 'LFDT', 'DF Reporting', 'Trader Location').v,
                         'BRA; SGP')

        self.row = ['Uniamend', trade['product'], self.sender.username, self.receiver.username, trade_id, 'NA']


    @workflow_tag('Broker')
    @user_type_tag("Dealer", "Broker")
    @interface_tag("TC_Web")
    @product_tag("Equity Index Dividend Swap", "Equity Share Volatility Swap", "Equity Share Swap",
                 "Equity Share Variance Swap", "Single Currency Interest Rate Swap", "Single Currency Basis Swap",
                 "Swaption", "Cross Currency Basis Swap", "FRA", "ZC Inflation Swap", "CDS Matrix", "CDS Index")
    @regime_tag("ESMA")
    @specid_tag("RM-1964", "MWDEV-58291")
    @gen_curried_tests(trade=['test/trades/Index_Dividend_Swap_Broker.txt',
                              'test/trades/Equity_Share_Volatility_Swap_Broker.txt',
                              'test/trades/ESS_Europe_Broker.txt',
                              'test/trades/Share_Variance_Swap_Broker.txt',
                              'test/trades/IRS_Broker.txt',
                              'test/trades/CCBS_Broker.txt',
                              'test/trades/Swaption_Broker.txt',
                              'test/trades/BasisSwap_broker.txt',
                              'test/trades/FRA_Broker.txt',
                              'test/trades/ZCInflationSwap_broker.txt',
                              'test/trades/CDSIndex_Broker.txt',
                              'test/trades/CDSMatrix_Broker.txt'
                              ])
    def test_broker_workflow(self, trade):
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
    @gen_curried_tests(trade=['test/trades/EIS.txt',
                              'test/trades/ESO.txt',
                              'test/trades/Equity_Accumulator.txt',
                              'test/trades/Index_Dividend_Swap.txt',
                              'test/trades/IRS.txt',
                              'test/trades/CCBS.txt',
                              'test/trades/Swaption.txt',
                              'test/trades/BasisSwap.txt',
                              'test/trades/FRA.txt',
                              'test/trades/ZCInflationSwap.txt'
                              ])
    def test_exit_workflow(self, trade):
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
    @regime_tag("ESMA")
    @specid_tag("RM-1964", "MWDEV-58291")
    @gen_curried_tests(trade=['test/trades/EIS.txt',
                              'test/trades/ESO.txt',
                              'test/trades/Equity_Accumulator.txt',
                              'test/trades/Index_Dividend_Swap.txt',
                              'test/trades/IRS.txt',
                              'test/trades/CCBS.txt',
                              'test/trades/Swaption.txt',
                              'test/trades/BasisSwap.txt',
                              'test/trades/FRA.txt',
                              'test/trades/ZCInflationSwap.txt',
                              'test/trades/GP_rates.txt'
                              ])
    def test_biamend_workflow(self, trade):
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

        self.row = ['Biamend', trade.trade_data['product'], self.sender.username, self.receiver.username, trade_id, new_trade_id]


    @workflow_tag('1 step allocation', 'Allocation')
    @user_type_tag("Dealer")
    @interface_tag("TC_Web")
    @product_tag("Equity Index Dividend Swap", "Equity Share Volatility Swap", "Equity Share Swap",
                 "Equity Share Variance Swap", "Single Currency Interest Rate Swap","Single Currency Basis Swap",
                 "Swaption", "Cross Currency Basis Swap", "FRA", "ZC Inflation Swap")
    @regime_tag("ESMA")
    @specid_tag("RM-1964", "MWDEV-58291")
    @gen_curried_tests(trade=['test/trades/Index_Dividend_Swap.txt',
                              'test/trades/ESVS_direct.txt',
                              'test/trades/ESS.txt',
                              'test/trades/Equity_Share_Variance_Swap.txt',
                              'test/trades/IRS.txt',
                              'test/trades/CCBS.txt',
                              'test/trades/Swaption.txt',
                              'test/trades/BasisSwap.txt',
                              'test/trades/FRA.txt',
                              'test/trades/ZCInflationSwap.txt',
                              ])
    def test_onestep_allocation(self, trade):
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
        results = self.receiver.blotter_search('Trade ID|is Allocation ID|{t}'.format(t=trade_id))
        self.assertEqual(len(results.rows), 2)
        self.assertEqual(results.rows[0].values['Booking State'], 'Released')
        self.assertEqual(results.rows[0].values['Contract State'], 'New-Allocation')

        self.row = ['1 step allocation', trade.trade_data['product'], self.sender.username, self.receiver.username,
                    trade_id, str(allocation_ids)]


    @workflow_tag('Biamend', 'Error Correction')
    @user_type_tag("Dealer")
    @interface_tag("TC_Web")
    @product_tag("Equity Index Dividend Swap", "Equity Share Volatility Swap", "Equity Share Swap",
                 "Equity Share Variance Swap", "Single Currency Interest Rate Swap","Single Currency Basis Swap",
                 "Swaption", "Cross Currency Basis Swap", "FRA", "ZC Inflation Swap", "Generic Product")
    @specid_tag("RM-1964", "MWDEV-58291")
    @regime_tag("ESMA")
    @gen_curried_tests(trade=['test/trades/Index_Dividend_Swap.txt',
                              'test/trades/ESVS_direct.txt',
                              'test/trades/ESS.txt',
                              'test/trades/Equity_Share_Variance_Swap.txt',
                              'test/trades/IRS.txt',
                              'test/trades/CCBS.txt',
                              'test/trades/Swaption.txt',
                              'test/trades/BasisSwap.txt',
                              'test/trades/FRA.txt',
                              'test/trades/ZCInflationSwap.txt',
                              'test/trades/GP_rates.txt'
                              ])
    def test_error_correction(self, trade):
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
    @regime_tag("ESMA")
    @gen_curried_tests(trade=['test/trades/Index_Dividend_Swap.txt',
                              'test/trades/ESVS_direct.txt',
                              'test/trades/ESS.txt',
                              'test/trades/Equity_Share_Variance_Swap.txt',
                              'test/trades/IRS.txt',
                              'test/trades/CCBS.txt',
                              'test/trades/Swaption.txt',
                              'test/trades/BasisSwap.txt',
                              'test/trades/FRA.txt',
                              'test/trades/ZCInflationSwap.txt'
                              ])
    def test_full_novation(self, trade):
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

        self.row = ['Novation', trade['product'], self.sender.username, self.receiver.username, trade_id,
                    new_novation_deal_id]


    @workflow_tag('Cancellation')
    @user_type_tag("Dealer")
    @interface_tag("TC_Web")
    @product_tag("Equity Index Dividend Swap", "Equity Share Volatility Swap", "Equity Share Swap",
                 "Equity Share Variance Swap","Single Currency Interest Rate Swap","Single Currency Basis Swap",
                 "Swaption", "Cross Currency Basis Swap", "FRA", "ZC Inflation Swap")
    @specid_tag("RM-1964", "MWDEV-58291")
    @regime_tag("ESMA")
    @gen_curried_tests(trade=['test/trades/Index_Dividend_Swap.txt',
                              'test/trades/ESVS_direct.txt',
                              'test/trades/ESS.txt',
                              'test/trades/Equity_Share_Variance_Swap.txt',
                              'test/trades/IRS.txt',
                              'test/trades/CCBS.txt',
                              'test/trades/Swaption.txt',
                              'test/trades/BasisSwap.txt',
                              'test/trades/FRA.txt',
                              'test/trades/ZCInflationSwap.txt'
                              ])
    def test_cancellation(self, trade):
        """Test cancellation workflow for ESMA regime"""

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


    @gen_curried_tests(trade=['test/trades/ESS_PrimeBroker.txt',
                              'test/trades/IRSPrimeBroker.txt'
                              ])
    @workflow_tag("Prime Broker")
    @user_type_tag("Dealer")
    @interface_tag("TC_Web")
    @product_tag("Equity Share Swap", "Single Currency Interest Rate Swap")
    @specid_tag("RM-1964", "MWDEV-58291")
    @regime_tag("ESMA")
    def test_compose_prime_broker_deal(self, trade):
        """Prime Broker workflow for ESMA regime"""

        trade = AddressedPrimeBrokerTrade(trade,self.sender_le, self.receiver_le, self.incoming.le.name,
                                          self.incoming.le.name).json()

        trade_id = self.sender.composed_prime_brokered_trade_id(self.receiver, self.incoming, trade)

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

        self.row = ['Prime Broker', trade['product'], self.sender.username, self.receiver.username, trade_id]


    @workflow_tag('Biamend', 'Increase')
    @user_type_tag("Dealer")
    @interface_tag("TC_Web")
    @product_tag("Generic Product")
    @specid_tag("RM-1964", "MWDEV-58291")
    @regime_tag("ESMA")
    def test_bilateral_amendment_increase(self):
        """Increace event for ESMA regime"""
        trade = AddressedTrade('test/trades/GP_rates.txt', self.sender_le, self.receiver_le)
        trade.append("LFDT", "Main", "Reportable Price Type", "BasisPoints")
        trade.append("LFDT", "Main", "Reportable Price", "1000")
        trade_id = released_trade_id('direct', self.sender, self.receiver, trade.json())

        results = self.sender.blotter_search('Trade ID|is|{t}'.format(t=trade_id))
        row = results.get_rows_by_trade_id(trade_id)
        dvh = self.sender.compose_pte_dvh_action(row.dvh, 'biamend')

        self.sender.patch_trade_control(dvh, 'Amendment', 'Main', 'Amendment Reason', 'Increase')
        self.sender.patch_trade_control(dvh, 'Amendment', 'Main', 'OK', '_button_clicked_')

        self.sender.patch_trade_control(dvh, 'LFDT', 'Main', 'Notional', '3m')
        self.sender.compose_trade_action_affirm(dvh)

        results = self.sender.blotter_search('Trade ID|is|{t}'.format(t=trade_id))
        row = results.get_rows_by_trade_id_and_version(trade_id, 2)

        self.assertEqual(row.values['Contract State'], 'Amended')
        self.assertEqual(row.values['Booking State'], 'Pending')
        self.assertEqual(self.sender.compose_window_control(row.dvh, 'LFDT', 'Main', 'Notional').v,'3M')

        row = self.receiver.wait_for_row('Amendments', Amended(trade_id))
        self.receiver._post_actions_pickup_dvh(row.dvh)
        row = self.receiver.wait_for_row('Active Deals', AmendedPick(trade_id))
        self.receiver._post_actions_affirm_dvh(row.dvh)
        self.receiver.release_amended_trade_id(trade_id)

        self.sender.wait_for_row('Active Deals', DoneAmended(trade_id))
        self.sender.release_amended_trade_id(trade_id)

        results = self.sender.blotter_search('Trade ID|is|{t}'.format(t=trade_id))
        released_row = results.get_rows_by_trade_id_and_version(trade_id, 2)
        self.assertEqual(released_row.values['Booking State'], 'Released')
        self.assertEqual(released_row.values['Contract State'], 'Amended')

        results = self.receiver.blotter_search('Trade ID|is|{t}'.format(t=trade_id))
        released_row = results.get_rows_by_trade_id_and_version(trade_id, 2)
        self.assertEqual(released_row.values['Booking State'], 'Released')
        self.assertEqual(released_row.values['Contract State'], 'Amended')

        self.row = ['Increase', trade.trade_data['product'], self.sender.username, self.receiver.username, trade_id]


    @product_tag("Swaption")
    @interface_tag("TC_Web")
    @workflow_tag('Swaption Exercise Physical', 'Exercise')
    @user_type_tag("Dealer")
    @currency_tag('CAD')
    @specid_tag("RM-1964", "MWDEV-58291")
    @regime_tag("ESMA")
    def test_exercise_swaption_physical(self):
        """Swaption Physical Exercise for ESMA regime"""

        trade = AddressedTrade('test/trades/Swaption.txt', self.sender_le, self.receiver_le)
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

        self.row = ['Swaption Exercise Physical', trade.trade_data['product'], self.sender.username, self.receiver.username, trade_id,
                    str(found_trades[0])]


    @product_tag("Equity Index Option")
    @interface_tag("TC_Web")
    @workflow_tag('Exercise')
    @user_type_tag("Dealer")
    @specid_tag("RM-1964", "MWDEV-58291")
    @regime_tag("ESMA")
    def test_exercise_eio(self):
        """Test for Exercise Full workflow EMSA reportable"""

        trade = AddressedTrade('test/trades/EIO_AEJ.txt', self.sender_le, self.receiver_le)
        trade_id = released_trade_id('direct', self.sender, self.receiver, trade.json())
        exercise_type = 'Full'
        dvh = self.sender.compose_pte_exercise_option(trade_id, self.receiver, [], exercise_type)
        self.sender.compose_trade_action_affirm(dvh)
        row = self.receiver.wait_for_row('Exercise', Exercised(trade_id))
        new_dvh = row.dvh
        self.receiver._post_actions_affirm_dvh(new_dvh)
        row = self.receiver.wait_for_row('Active Deals', ReleaseExercised(trade_id))
        self.receiver._post_actions_release_dvh(row.dvh)
        row = self.sender.wait_for_row('Active Deals', ReleaseExercised(trade_id))
        self.sender._post_actions_release_dvh(row.dvh)
        results = self.sender.blotter_search('Trade ID|is|{t}'.format(t=trade_id))
        self.assertTrue(results.all_rows_have_value('Trade ID', trade_id))
        self.assertTrue(results.all_rows_have_value('Booking State', 'Released'))
        self.assertEqual(results.rows[0].values['Contract State'], 'Exercised')
        self.assertEqual(results.rows[1].values['Contract State'], 'New')

        self.row = ['Exercise Full', trade.trade_data['product'], self.sender.username, self.receiver.username, trade_id]



    if __name__ == '__main__':
        TestProgramEx()