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
from pyrest.tc_web_client.row import NewNovated, Novated, CancelledReleased,Amended, DoneNewPrimeBrokered,\
SubmittedNewPrimeBrokered, PrimeBrokered, AgreedPrimeBrokered, AmendedPick, DoneAmended, Exercised, ReleaseExercised, Allocated, SubmittedAmended, PullAmended,\
    PickedUpAmended, Amended, AmendedClose, AmendedWithdrawn, New, RejectByDealer, Withdraw, Submitted,\
SubmittedNewPrimeBrokered, SubmittedPrimeBrokered, PulledPrimeBrokered, PickedUpPrimeBrokered, \
    PickedUp, DoneNew, NewAllocation, DoneNew, NewMatchPending,DoneSingleSided, NewMatchReleased,\
NewMatchNotPickedUp, PendingCancelMatch, CancelledNewTradeID, CancelledWithNewTradeIDSender, CancelledNewTradeID_new, CancelledWithNewTradeIDSender_new, PickedUpAmended
from test_common import TestProgramEx,gen_curried_tests,currency_tag, user_type_tag, product_tag, interface_tag, workflow_tag,\
regime_tag, specid_tag


class TestDE_PTE(TestCase):
    community_id = 860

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

    sender_le = '0860bklegalentityA1'
    receiver_le = '0860bklegalentityB1'
    incoming_le = '0860bklegalentityC1'
    row = []
    row_1 = []
    def setUp(self):
        self.sender = self.tc_web_logged_on(self.users['sender'])
        self.sender_match = self.tc_web_logged_on(self.users['sender_match'])
        self.sender.add_columns_to_folder('Active Deals', 'Contract State', 'Message', 'Broker ID')
        self.sender.add_columns_to_folder('Blotter', 'Matching Trade ID', 'Number Of Shares', 'Broker Trade ID')
        self.sender.add_columns_to_folder('Brokered Deals', 'Broker ID')
        self.sender_match.add_columns_to_folder('Blotter', 'Matching Trade ID', 'Number Of Shares')
      #  self.sender_match.add_columns_to_folder('Unmatched', 'Booking State', 'Suggest Match With')

        self.receiver_match = self.tc_web_logged_on(self.users['receiver_match'])
        self.receiver = self.tc_web_logged_on(self.users['receiver'])
        self.receiver.add_columns_to_folder('Direct Deals', 'Contract State')
        self.receiver.add_columns_to_folder('Active Deals', 'Contract State', 'Message', 'Broker ID')
        self.receiver.add_columns_to_folder('Brokered Deals', 'Broker ID')
       # self.receiver.add_columns_to_folder('Blotter', 'Trade ID', 'Matching Trade ID', 'Number Of Shares', 'Broker Trade ID')
       # self.receiver_match.add_columns_to_folder('Blotter', 'Matching Trade ID', 'Number Of Shares')
       # self.receiver_match.add_columns_to_folder('Unmatched', 'Booking State', 'Suggest Match With')
        #self.receiver_match.add_columns_to_folder('Suggested Matches', 'Suggest Match With')
        self.receiver_ss = self.single_sided_user(self.users['receiver_ss'])
        self.broker = self.tc_web_logged_on(self.users['broker'])
        self.broker.add_columns_to_folder('Active Deals', 'Broker ID')
        self.broker.add_columns_to_folder('Results', 'Trade ID', 'Contract State', 'Deal Date', 'Deal Status')
   #     self.incoming = self.tc_web_logged_on(self.users['incoming'])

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
        filename = os.path.abspath('DealExtractor_traderig03_new_21.0 PROD PTE ids.csv')
        with open(filename, 'ab') as f:
            write = csv.writer(f)
            write.writerow(row)
            f.close()

    def tearDown(self):
        self.csv_writer(self.row)

    def extended_date(self, time_delta):
            extended_date = date.today() + timedelta(days=time_delta)
            return datetime.strftime(extended_date, '%Y/%m/%d')



    @workflow_tag('Biamend')
    @user_type_tag("Dealer")
    @interface_tag("TC_Web")
    @product_tag("Equity Share Option", "Equity Index Swap", "Equity Accumulator", "Equity Index Dividend Swap",
                 "Single Currency Interest Rate Swap", "Single Currency Basis Swap", "Swaption",
                 "Cross Currency Basis Swap",
                 "FRA", "ZC Inflation Swap", "Generic Product")
    @regime_tag("CFTC")
    @specid_tag("RM-1964", "MWDEV-58291")
    @gen_curried_tests(trade=['test/trades/IRS_EUR.txt',
                              'test/trades/OIS.txt'


                              ])
    def test_biamend_workflow24(self, trade):
        """Test Biamend workflow for CFTC regime"""

        new_trade_id = 'NA'

        trade = AddressedTrade(trade, self.sender_le, self.receiver_le)

        if trade.trade_data['product'] == 'Generic Product':
            trade.append("LFDT", "Main", "Reportable Price Type", "BasisPoints")
            trade.append("LFDT", "Main", "Reportable Price", "1000")

        trade_id = released_trade_id('direct', self.sender, self.receiver, trade.json())
        results = self.sender.blotter_search('Trade ID|is|{t}'.format(t=trade_id))
        row = results.get_rows_by_trade_id(trade_id)
        dvh = self.sender.compose_pte_dvh_action(row.dvh, 'biamend')
        self.sender.patch_trade_control(dvh, 'Amendment', 'Main', 'Amendment Reason', 'Amendment')
        self.sender.patch_trade_control(dvh, 'Amendment', 'Main', 'OK', '_button_clicked_')

        self.sender.patch_trade_control(dvh, 'LFDT', 'Cancellable Option', 'Cancelable Option', 'true')
        self.sender.patch_trade_control(dvh, 'LFDT', 'Cancellable Option', 'Cancelable Calc Agent', 'Buyer')

        self.sender.patch_trade_control(dvh, 'LFDT', 'Cancellable Option', 'Cancelable Prem Amount', '4567895')
        self.sender.compose_trade_action_affirm(dvh)
        results = self.sender.blotter_search('Trade ID|is|{t}'.format(t=trade_id))
        row = results.get_rows_by_trade_id_and_version(trade_id, 2)
        row = self.receiver.wait_for_row('Amendments', Amended(trade_id))
        self.receiver._post_actions_pickup_dvh(row.dvh)
        row = self.receiver.wait_for_row('Active Deals', AmendedPick(trade_id))
        self.receiver._post_actions_affirm_dvh(row.dvh)
        self.receiver.release_amended_trade_id(trade_id)

        self.sender.wait_for_row('Active Deals', DoneAmended(trade_id))
        self.sender.release_amended_trade_id(trade_id)

        results = self.sender.blotter_search('Trade ID|is|{t}'.format(t=trade_id))
        released_row = results.get_rows_by_trade_id_and_version(trade_id, 2)

        results = self.receiver.blotter_search('Trade ID|is|{t}'.format(t=trade_id))
        released_row = results.get_rows_by_trade_id_and_version(trade_id, 2)


        self.row = ['DE', 'Biamend', trade.trade_data['product'], self.sender.username, self.receiver.username,
                      trade_id
                      ]

    @workflow_tag('Biamend')
    @user_type_tag("Dealer")
    @interface_tag("TC_Web")
    @product_tag("Equity Share Option", "Equity Index Swap", "Equity Accumulator", "Equity Index Dividend Swap",
                 "Single Currency Interest Rate Swap", "Single Currency Basis Swap", "Swaption",
                 "Cross Currency Basis Swap",
                 "FRA", "ZC Inflation Swap", "Generic Product")
    @regime_tag("CFTC")
    @specid_tag("RM-1964", "MWDEV-58291")
    @gen_curried_tests(trade=['test/trades/BasisSwap.txt',
                              'test/trades/CCBS_new.txt'

                              ])
    def test_biamend_workflow18(self, trade):
        """Test Biamend workflow for CFTC regime"""

        new_trade_id = 'NA'

        trade = AddressedTrade(trade, self.sender_le, self.receiver_le)

        if trade.trade_data['product'] == 'Generic Product':
            trade.append("LFDT", "Main", "Reportable Price Type", "BasisPoints")
            trade.append("LFDT", "Main", "Reportable Price", "1000")

        trade_id = released_trade_id('direct', self.sender, self.receiver, trade.json())
        results = self.sender.blotter_search('Trade ID|is|{t}'.format(t=trade_id))
        row = results.get_rows_by_trade_id(trade_id)
        dvh = self.sender.compose_pte_dvh_action(row.dvh, 'biamend')
        self.sender.patch_trade_control(dvh, 'Amendment', 'Main', 'Amendment Reason', 'Amendment')
        self.sender.patch_trade_control(dvh, 'Amendment', 'Main', 'OK', '_button_clicked_')

        self.sender.patch_trade_control(dvh, 'LFDT', 'Main', 'Spread Over Index', '12')
        self.sender.patch_trade_control(dvh, 'LFDT', 'Main', 'Spread Over Index 2', '14')


        self.sender.compose_trade_action_affirm(dvh)
        results = self.sender.blotter_search('Trade ID|is|{t}'.format(t=trade_id))
        row = results.get_rows_by_trade_id_and_version(trade_id, 2)
        row = self.receiver.wait_for_row('Amendments', Amended(trade_id))
        self.receiver._post_actions_pickup_dvh(row.dvh)
        row = self.receiver.wait_for_row('Active Deals', AmendedPick(trade_id))
        self.receiver._post_actions_affirm_dvh(row.dvh)
        self.receiver.release_amended_trade_id(trade_id)

        self.sender.wait_for_row('Active Deals', DoneAmended(trade_id))
        self.sender.release_amended_trade_id(trade_id)

        results = self.sender.blotter_search('Trade ID|is|{t}'.format(t=trade_id))
        released_row = results.get_rows_by_trade_id_and_version(trade_id, 2)

        results = self.receiver.blotter_search('Trade ID|is|{t}'.format(t=trade_id))
        released_row = results.get_rows_by_trade_id_and_version(trade_id, 2)

        self.row = ['DE', 'Biamend', trade.trade_data['product'], self.sender.username, self.receiver.username,
                    trade_id
                    ]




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


    def test_trade_Inc_PTE_Amendment36(self):
        """Increase PTE  and Increase Amendment workflow for ESMA Multiple Corporate Sector """

        trade = AddressedTrade('test/trades/EIO_Europe_America.txt', self.sender_le, self.receiver_le)

        trade_id = released_trade_id('direct', self.sender, self.receiver, trade.json())
        results = self.sender.blotter_search('Trade ID|is|{t}'.format(t=trade_id))
        row = results.get_rows_by_trade_id(trade_id)
        dvh = self.sender.compose_pte_dvh_action(row.dvh, 'biamend')
        self.sender.patch_trade_control(dvh, 'Amendment', 'Main', 'Amendment Reason', 'Increase')

        # Performing Increase
        self.sender.patch_trade_control(dvh, 'Amendment', 'Main', 'OK', '_button_clicked_')
        previous_quantity = int(self.sender.compose_window_control(row.dvh, 'LFDT', 'Main', 'Option Quantity').v)
        increased_quantity = str(previous_quantity + 2)
        self.sender.patch_trade_control(dvh, 'LFDT', 'Increase/Decrease', 'Inc/Dec Quantity', increased_quantity)
        self.sender.patch_trade_control(dvh, 'LFDT', 'Increase/Decrease', 'Inc/Dec Premium', '53')
        self.sender.compose_trade_action_affirm(dvh)
        results = self.sender.blotter_search('Trade ID|is|{t}'.format(t=trade_id))
        row = results.get_rows_by_trade_id_and_version(trade_id, 2)


        self.assertEqual(self.sender.compose_window_control(row.dvh, 'LFDT', 'Main', 'Option Quantity').v,
                         str(int(increased_quantity) + previous_quantity))

        row = self.receiver.wait_for_row('Amendments', Amended(trade_id))
        self.receiver._post_actions_pickup_dvh(row.dvh)
        row = self.receiver.wait_for_row('Active Deals', AmendedPick(trade_id))
        self.receiver._post_actions_affirm_dvh(row.dvh)
        self.receiver.release_amended_trade_id(trade_id)

        self.sender.wait_for_row('Active Deals', DoneAmended(trade_id))
        self.sender.release_amended_trade_id(trade_id)

        results = self.sender.blotter_search('Trade ID|is|{t}'.format(t=trade_id))
        released_row = results.get_rows_by_trade_id_and_version(trade_id, 2)

        results = self.receiver.blotter_search('Trade ID|is|{t}'.format(t=trade_id))
        released_row = results.get_rows_by_trade_id_and_version(trade_id, 2)


        self.row = ['DE', 'Increase', trade.trade_data['product'], self.sender.username, self.receiver.username,
                      trade_id
                      ]



    @workflow_tag('Biamend', 'Decrease')
    @user_type_tag("Dealer")
    @interface_tag("TC_Web")
    @product_tag("Equity Index Option")
    @field_validation_tag()
    @mca_tag()
    def test_bilateral_amendment_decrease_workflow16(self):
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
        # self.receiver.get_blotter_deal_details(row1.dvh)
        # self.assertEqual(
        #     self.receiver.deal_details_control(row1.dvh, 'LFDT', 'Processing', 'Contractual Definitions').v, "ISDA2006")
        # self.assertEqual(
        #     self.receiver.deal_details_control(row1.dvh, 'LFDT', 'Processing', 'Master Agreement').v, "ISDAFIA-CDEA")
        # self.assertEqual(
        #     self.receiver.deal_details_control(row1.dvh, 'LFDT', 'Main', 'Notional').v, "1,400.00")
        self.row = ['DE', 'Partial decrease'
           , trade['product'], self.sender.username, self.receiver.username, trade_id]

    @workflow_tag('Biamend', 'Decrease')
    @user_type_tag("Dealer")
    @interface_tag("TC_Web")
    @product_tag("Equity Index Option")
    @field_validation_tag()
    @mca_tag()
    #
    def test_bilateral_amendment_decrease_workflow14(self):
        """MWDEV-53634: Add the test bilateral amendment decrease to cover EIO"""
        trade = AddressedTrade('test/trades/ESO_new.txt', self.sender.le.name, self.receiver.le.name).json()
        trade_id = released_trade_id('direct', self.sender, self.receiver, trade)

        results = self.sender.blotter_search('Trade ID|is|{t}'.format(t=trade_id))
        row = results.get_rows_by_trade_id(trade_id)
        dvh = self.sender.compose_pte_dvh_action(row.dvh, 'biamend')

        self.sender.patch_trade_control(dvh, 'Amendment', 'Main', 'Amendment Reason', 'Decrease')
        self.sender.patch_trade_control(dvh, 'Amendment', 'Main', 'Decrease Type', 'Full')
        self.sender.patch_trade_control(dvh, 'Amendment', 'Main', 'OK', '_button_clicked_')

        previous_quantity = int(self.sender.compose_window_control(row.dvh, 'LFDT', 'Main', 'Option Quantity').v)
        decreased_quantity = str(previous_quantity / 2)



        self.sender.patch_trade_control(dvh, 'LFDT', 'Increase/Decrease', 'Inc/Dec Premium', '53')
        self.sender.compose_trade_action_affirm(dvh)

        results = self.sender.blotter_search('Trade ID|is|{t}'.format(t=trade_id))
        row = results.get_rows_by_trade_id_and_version(trade_id, 2)

        self.assertEqual(row.values['Contract State'], 'Cancelled')
        self.assertEqual(row.values['Booking State'], 'Pending')
        self.sender.get_blotter_deal_details(row.dvh)

        self.receiver.affirm_cancelled_trade_id(trade_id)
        self.sender.release_cancelled_trade_id(trade_id)
        self.receiver.release_cancelled_trade_id(trade_id)

        results = self.receiver.blotter_search('Trade ID|is|{t}'.format(t=trade_id))
        released_row = results.get_rows_by_trade_id_and_version(trade_id, 2)
        self.assertEqual(released_row.values['Booking State'], 'Released')
        self.assertEqual(released_row.values['Contract State'], 'Cancelled')

        self.row = ['DE', 'Full Decrease', trade['product'], self.sender.username, self.receiver.username,
                      trade_id
                      ]

    @workflow_tag('Biamend', 'Decrease')
    @user_type_tag("Dealer")
    @interface_tag("TC_Web")
    @product_tag("Equity Index Option")
    @field_validation_tag()
    @mca_tag()
    def test_bilateral_amendment_decrease_workflow13(self):
        """MWDEV-53634: Add the test bilateral amendment decrease to cover EIO"""
        trade = AddressedTrade('test/trades/ESDS_new.txt', self.sender.le.name, self.receiver.le.name).json()
        trade_id = released_trade_id('direct', self.sender, self.receiver, trade)

        results = self.sender.blotter_search('Trade ID|is|{t}'.format(t=trade_id))
        row = results.get_rows_by_trade_id(trade_id)
        dvh = self.sender.compose_pte_dvh_action(row.dvh, 'biamend')

        self.sender.patch_trade_control(dvh, 'Amendment', 'Main', 'Amendment Reason', 'Decrease')
        self.sender.patch_trade_control(dvh, 'Amendment', 'Main', 'Decrease Type', 'Full')
        self.sender.patch_trade_control(dvh, 'Amendment', 'Main', 'OK', '_button_clicked_')

        previous_quantity = int(self.sender.compose_window_control(row.dvh, 'LFDT', 'Main', 'Option Quantity').v)
        decreased_quantity = str(previous_quantity / 2)


        self.sender.compose_trade_action_affirm(dvh)

        results = self.sender.blotter_search('Trade ID|is|{t}'.format(t=trade_id))
        row = results.get_rows_by_trade_id_and_version(trade_id, 2)

        self.assertEqual(row.values['Contract State'], 'Cancelled')
        self.assertEqual(row.values['Booking State'], 'Pending')
        self.sender.get_blotter_deal_details(row.dvh)

        self.receiver.affirm_cancelled_trade_id(trade_id)
        self.sender.release_cancelled_trade_id(trade_id)
        self.receiver.release_cancelled_trade_id(trade_id)

        results = self.receiver.blotter_search('Trade ID|is|{t}'.format(t=trade_id))
        released_row = results.get_rows_by_trade_id_and_version(trade_id, 2)
        self.assertEqual(released_row.values['Booking State'], 'Released')
        self.assertEqual(released_row.values['Contract State'], 'Cancelled')

        self.row = ['DE', 'Full Decrease', trade['product'], self.sender.username, self.receiver.username,
                    trade_id
                    ]

    def test_trade_Inc_PTE_Amendment100(self):
        """Increase PTE  and Increase Amendment workflow for ESMA Multiple Corporate Sector """

        trade = AddressedTrade('test/trades/ESVO.txt', self.sender_le, self.receiver_le)

        trade_id = released_trade_id('direct', self.sender, self.receiver, trade.json())
        results = self.sender.blotter_search('Trade ID|is|{t}'.format(t=trade_id))
        row = results.get_rows_by_trade_id(trade_id)
        dvh = self.sender.compose_pte_dvh_action(row.dvh, 'biamend')
        self.sender.patch_trade_control(dvh, 'Amendment', 'Main', 'Amendment Reason', 'Amendment')
        self.sender.patch_trade_control(dvh, 'Amendment', 'Main', 'OK', '_button_clicked_')
        # Performing Increase

        self.sender.patch_trade_control(dvh, 'LFDT', 'Main', 'Premium Payment Amount', '400000')
        self.sender.patch_trade_control(dvh, 'LFDT', 'Main', 'Vega Notional', '70')
        self.sender.patch_trade_control(dvh, 'LFDT', 'Main', 'Strike', '3')
        self.sender.compose_trade_action_affirm(dvh)
        results = self.sender.blotter_search('Trade ID|is|{t}'.format(t=trade_id))
        row = results.get_rows_by_trade_id_and_version(trade_id, 2)




        row = self.receiver.wait_for_row('Amendments', Amended(trade_id))
        self.receiver._post_actions_pickup_dvh(row.dvh)
        row = self.receiver.wait_for_row('Active Deals', AmendedPick(trade_id))
        self.receiver._post_actions_affirm_dvh(row.dvh)
        self.receiver.release_amended_trade_id(trade_id)

        self.sender.wait_for_row('Active Deals', DoneAmended(trade_id))
        self.sender.release_amended_trade_id(trade_id)

        results = self.sender.blotter_search('Trade ID|is|{t}'.format(t=trade_id))
        released_row = results.get_rows_by_trade_id_and_version(trade_id, 2)

        results = self.receiver.blotter_search('Trade ID|is|{t}'.format(t=trade_id))
        released_row = results.get_rows_by_trade_id_and_version(trade_id, 2)


        self.row = ['DE', 'Increase', trade.trade_data['product'], self.sender.username, self.receiver.username,
                      trade_id
                      ]


    if __name__ == '__main__':


        TestProgramEx()