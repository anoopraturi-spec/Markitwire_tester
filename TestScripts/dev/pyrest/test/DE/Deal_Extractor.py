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
from pyrest.tc_web_client.row import *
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


class TestDE(TestCase):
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
    receiver_le = 'DE!"$%^&*()-_-{}:@itG>_<?~[]nkLEB1'
    incoming_le = '0860bklegalentityC1'
    row = []
    row_1 = []
    def setUp(self):
        self.sender = self.tc_web_logged_on(self.users['sender'])
        self.sender_match = self.tc_web_logged_on(self.users['sender_match'])
        self.sender.add_columns_to_folder('Active Deals', 'Contract State', 'Message', 'Broker ID')
        self.sender.add_columns_to_folder('Blotter', 'Matching Trade ID', 'Number Of Shares', 'Broker Trade ID')
        self.sender.add_columns_to_folder('Brokered Deals', 'Broker ID')
        #self.sender_match.add_columns_to_folder('Blotter', 'Matching Trade ID', 'Number Of Shares')
       # self.sender_match.add_columns_to_folder('Unmatched', 'Booking State', 'Suggest Match With')

        self.receiver_match = self.tc_web_logged_on(self.users['receiver_match'])
        self.receiver = self.tc_web_logged_on(self.users['receiver'])
        self.receiver.add_columns_to_folder('Direct Deals', 'Contract State')
        self.receiver.add_columns_to_folder('Active Deals', 'Contract State', 'Message', 'Broker ID')
        self.receiver.add_columns_to_folder('Brokered Deals', 'Broker ID')
       # self.receiver.add_columns_to_folder('Blotter', 'Trade ID', 'Matching Trade ID', 'Number Of Shares', 'Broker Trade ID')

       # self.receiver_match.add_columns_to_folder('Blotter', 'Matching Trade ID', 'Number Of Shares')
#        self.receiver_match.add_columns_to_folder('Unmatched', 'Booking State', 'Suggest Match With')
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
        filename = os.path.abspath('DealExtractor_traderig03_again_21.0 PROD ids.csv')
        with open(filename, 'ab') as f:
            write = csv.writer(f)
            write.writerow(row)
            f.close()

    def tearDown(self):
        self.csv_writer(self.row)

    def extended_date(self, time_delta):
            extended_date = date.today() + timedelta(days=time_delta)
            return datetime.strftime(extended_date, '%Y/%m/%d')

# TEST
    @workflow_tag('Affirmation')
    @user_type_tag("Dealer")
    @interface_tag("TC_Web")
    @product_tag("CDS Matrix", "CDS Index")
    @regime_tag("CFTC")
    @specid_tag("RM-1964", "MWDEV-58291")
    @gen_curried_tests(trade=[
                              'test/trades/ZCInflationSwap.txt',


                              'test/trades/FRA.txt',

                              'test/trades/FFS.txt'


                              ])
    def test_directdeal_workflow39(self, trade):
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

    @workflow_tag('Affirmation')
    @user_type_tag("Dealer")
    @interface_tag("TC_Web")
    @product_tag("CDS Matrix", "CDS Index")
    @regime_tag("CFTC")
    @specid_tag("RM-1964", "MWDEV-58291")
    @gen_curried_tests(trade=['test/trades/IRS_EUR.txt',
                              'test/trades/OIS.txt',


                              ])
    def test_directdeal_workflow72(self, trade):
        """Test for new deal workflow for CFTC regime"""

        trade = AddressedTrade(trade, self.sender_le, self.receiver_le)
        trade.append('LFDT', "Add'l Payments 1-3", 'Additional Payment 1', 'true')
        trade.append('LFDT', "Add'l Payments 1-3", "Add'l Payment 1 Direction A", 'Pay')
        trade.append('LFDT', "Add'l Payments 1-3", "Add'l Payment 1 Amount", '343')
       # trade.append('LFDT', "DF Reporting", "USI Namespace", 160253432786708')
        #trade.append('LFDT', "DF Reporting", "USI Display Value", '564520')

        trade.append('LFDT', "Holidays", "Payment Lag", '89')
        trade.append('LFDT', 'Holidays', 'Split Payment Holiday Centres', '_button_clicked_')
        # floatPay = self.sender.compose_window_control(dvh, 'LFDT', 'Holidays', 'Payment Holiday Centres').v
        # fixedPay = self.sender.compose_window_control(dvh, 'LFDT', 'Holidays', 'Fixed Payment Holiday Centres').v
        # self.assertEqual(floatPay, fixedPay)
        #
        # #After split, the fixed and float leg become independent of each others changes
        # self.sender.patch_trade_control(dvh, 'LFDT', 'Holidays', 'Payment Holiday Centres', 'Manama,Muscat')
        # floatPay = self.sender.compose_window_control(dvh, 'LFDT', 'Holidays', 'Payment Holiday Centres').v
        # fixedPay = self.sender.compose_window_control(dvh, 'LFDT', 'Holidays', 'Fixed Payment Holiday Centres').v
        # self.assertNotEqual(floatPay, fixedPay)
        trade.append('LFDT', "Cancellable Option", "Cancelable Option", 'true')
        trade.append('LFDT', "Cancellable Option", "Cancelable Prem Amount", '123')
        trade.append('LFDT', "Main", "Zero Coupon Fixed", 'true')
        trade.append('LFDT', "Main", "ZC Select Fixed Amount", 'true')
        trade.append('LFDT', "Main", "ZC Fixed Amount", '879')
        trade_id = released_trade_id('direct', self.sender, self.receiver, trade.json())

        results = self.sender.blotter_search('Trade ID|is|{t}'.format(t=trade_id))
        self.assertEqual(len(results.rows), 1)
        self.assertEqual(results.rows[0].values['Booking State'], 'Released')
        self.assertEqual(results.rows[0].values['Contract State'], 'New')

        results = self.receiver.blotter_search('Trade ID|is|{t}'.format(t=trade_id))
        self.assertEqual(len(results.rows), 1)
        self.assertEqual(results.rows[0].values['Booking State'], 'Released')
        self.assertEqual(results.rows[0].values['Contract State'], 'New')

        self.row = ['Direct Dealer', trade.trade_data['product'], self.sender.username, self.receiver.username, trade_id, 'NA']

    @workflow_tag('Affirmation')
    @user_type_tag("Dealer")
    @interface_tag("TC_Web")
    @product_tag("CDS Matrix", "CDS Index")
    @regime_tag("CFTC")
    @specid_tag("RM-1964", "MWDEV-58291")
    @gen_curried_tests(trade=['test/trades/Swaption.txt',
                           ])
    def test_directdeal_workflow71(self, trade):
                """Test for new deal workflow for CFTC regime"""

                trade = AddressedTrade(trade, self.sender_le, self.receiver_le)
                trade.append('LFDT', "Holidays", 'Payment Holiday Centres', 'Manama')
                trade.append('LFDT', "Holidays", "Payment Lag", '3')

                trade_id = released_trade_id('direct', self.sender, self.receiver, trade.json())

                results = self.sender.blotter_search('Trade ID|is|{t}'.format(t=trade_id))
                self.assertEqual(len(results.rows), 1)
                self.assertEqual(results.rows[0].values['Booking State'], 'Released')
                self.assertEqual(results.rows[0].values['Contract State'], 'New')

                results = self.receiver.blotter_search('Trade ID|is|{t}'.format(t=trade_id))
                self.assertEqual(len(results.rows), 1)
                self.assertEqual(results.rows[0].values['Booking State'], 'Released')
                self.assertEqual(results.rows[0].values['Contract State'], 'New')

                self.row = ['Direct Dealer', trade.trade_data['product'], self.sender.username, self.receiver.username, trade_id, 'NA']

    # @workflow_tag('Affirmation')
    # @user_type_tag("Dealer")
    # @interface_tag("TC_Web")
    # @product_tag("CDS Matrix", "CDS Index")
    # @regime_tag("CFTC")
    # @specid_tag("RM-1964", "MWDEV-58291")
    # @gen_curried_tests(trade=['test/trades/IRS_EUR.txt',
    #                         'test/trades/OIS.txt',
    #
    #                           ])
    # def test_directdeal_workflow76(self, trade):
    #     """Test for new deal workflow for CFTC regime"""

        # trade = AddressedTrade(trade, self.sender_le, self.receiver_le)
        # trade.append('LFDT', "Add'l Payments 1-3", 'Additional Payment 1', 'true')
        # trade.append('LFDT', "Add'l Payments 1-3", "Add'l Payment 1 Direction A", 'Pay')
        # trade.append('LFDT', "Add'l Payments 1-3", "Add'l Payment 1 Amount", '343')
        # trade.append('LFDT', "DF Reporting", "USI Namespace", '588537463890694')
        # trade.append('LFDT', "DF Reporting", "USI Display Value", '255434')
        #
        # trade.append('LFDT', "Holidays", "Payment Lag", '89')
        # trade.append('LFDT', 'Holidays', 'Split Payment Holiday Centres', '_button_clicked_')
        # floatPay = self.sender.compose_window_control(dvh, 'LFDT', 'Holidays', 'Payment Holiday Centres').v
        # fixedPay = self.sender.compose_window_control(dvh, 'LFDT', 'Holidays', 'Fixed Holiday Centres').v
        # self.assertEqual(floatPay, fixedPay)
        #
        # #After split, the fixed and float leg become independent of each others changes
        # self.sender.patch_trade_control(dvh, 'LFDT', 'Holidays', 'Payment Holiday Centres', 'Manama,Muscat')
        # self.sender.patch_trade_control(dvh, 'LFDT', 'Holidays', 'Fixed Holiday Centres', 'Manama,Muscat')
        # floatPay = self.sender.compose_window_control(dvh, 'LFDT', 'Holidays', 'Payment Holiday Centres').v
        # fixedPay = self.sender.compose_window_control(dvh, 'LFDT', 'Holidays', 'Fixed Holiday Centres').v
        # self.assertNotEqual(floatPay, fixedPay)
       # trade.append('LFDT', "Cancellable Option", "Cancelable Option", 'true')
        # trade.append('LFDT', "Cancellable Option", "Cancelable Prem Amount", '123')
        # trade.append('LFDT', "Main", "Zero Coupon Fixed", 'true')
        # trade.append('LFDT', "Main", "ZC Select Fixed Amount", 'true')
        # trade.append('LFDT', "Main", "ZC Fixed Amount", '879')
        # trade_id = released_trade_id('direct', self.sender, self.receiver, trade.json())
        #
        # results = self.sender.blotter_search('Trade ID|is|{t}'.format(t=trade_id))
        # self.assertEqual(len(results.rows), 1)
        # self.assertEqual(results.rows[0].values['Booking State'], 'Released')
        # self.assertEqual(results.rows[0].values['Contract State'], 'New')
        #
        # results = self.receiver.blotter_search('Trade ID|is|{t}'.format(t=trade_id))
        # self.assertEqual(len(results.rows), 1)
        # self.assertEqual(results.rows[0].values['Booking State'], 'Released')
        # self.assertEqual(results.rows[0].values['Contract State'], 'New')
        #
        # self.row = ['Direct Dealer', trade.trade_data['product'], self.sender.username, self.receiver.username,
        #             trade_id, 'NA']

    @workflow_tag('Affirmation')
    @user_type_tag("Dealer")
    @interface_tag("TC_Web")
    @product_tag("CDS Matrix", "CDS Index")
    @regime_tag("CFTC")
    @specid_tag("RM-1964", "MWDEV-58291")
    # @gen_curried_tests(trade=['test/trades/IRS_EUR.txt',
    #                           'test/trades/OIS.txt',

    def test_directdeal_workflow87(self):
        """Test for new deal workflow for CFTC regime"""

        trade = AddressedTrade('test/trades/IRS_EUR.txt', self.sender.le.name, self.receiver.le.name).json()
        dvh = self.sender.compose('direct', self.receiver.participant.name, self.receiver.user.long_name, trade)
        self.sender.patch_trade_control(dvh, 'LFDT', "Add'l Payments 1-3", 'Additional Payment 1', 'true')
        self.sender.patch_trade_control(dvh, 'LFDT', "Add'l Payments 1-3", "Add'l Payment 1 Direction A", 'Pay')
        self.sender.patch_trade_control(dvh, 'LFDT', "Add'l Payments 1-3", "Add'l Payment 1 Amount", '343')
#        self.sender.patch_trade_control(dvh, 'LFDT', "DF Reporting", "USI Namespace", '160263740897654')
 #       self.sender.patch_trade_control(dvh, 'LFDT', "DF Reporting", "USI Display Value", '563357')

        self.sender.patch_trade_control(dvh, 'LFDT', "Holidays", "Payment Lag", '89')

        # Once we split, the fixed leg becomes available and equal to the float
        self.sender.patch_trade_control(dvh, 'LFDT', 'Holidays', 'Split Payment Holiday Centres', '_button_clicked_')
        floatPay = self.sender.compose_window_control(dvh, 'LFDT', 'Holidays', 'Payment Holiday Centres').v
        fixedPay = self.sender.compose_window_control(dvh, 'LFDT', 'Holidays', 'Fixing Holiday Centres').v
       # self.assertEqual(floatPay, fixedPay)

        # After split, the fixed and float leg become independent of each others changes
        self.sender.patch_trade_control(dvh, 'LFDT', 'Holidays', 'Payment Holiday Centres', 'Manama,Muscat')
        self.sender.patch_trade_control(dvh, 'LFDT', 'Holidays', 'Fixing Holiday Centres', 'Manama,Muscat')
        floatPay = self.sender.compose_window_control(dvh, 'LFDT', 'Holidays', 'Payment Holiday Centres').v
        fixedPay = self.sender.compose_window_control(dvh, 'LFDT', 'Holidays', 'Fixing Holiday Centres').v

        self.sender.patch_trade_control(dvh, 'LFDT', "Cancellable Option", "Cancelable Option", 'true')
        self.sender.patch_trade_control(dvh, 'LFDT', "Cancellable Option", "Cancelable Prem Amount", '123')
        self.sender.patch_trade_control(dvh, 'LFDT', "Main", "Zero Coupon Fixed", 'true')
        self.sender.patch_trade_control(dvh, 'LFDT', "Main", "ZC Select Fixed Amount", 'true')
        self.sender.patch_trade_control(dvh, 'LFDT', "Main", "ZC Fixed Amount", '879')

        self.sender.compose_trade_action_affirm(dvh)
        row = self.sender.wait_for_row('Active Deals', Row(dvh=dvh))
        trade_id = row.trade_id()
        row = self.receiver.wait_for_row('Direct Deals', New(trade_id))
        self.receiver.affirm_new_trade_id('Direct Deals', trade_id)
        self.receiver.release_trade_id(trade_id)
        self.sender.release_trade_id(trade_id)
        # Verifying the values on receiver side by searching in blotter
        results = self.receiver.blotter_search('Trade ID|is|{t}'.format(t=trade_id))
        row = results.get_rows_by_trade_id(trade_id)
        receiver_dvh = row.dvh
        self.assertEqual(row.values['Booking State'], 'Released')
        self.receiver.get_deal_details(receiver_dvh, 'Blotter')

        self.row = ['Direct Dealer', trade['product'], self.sender.username, self.receiver.username, trade_id, 'NA']

    @workflow_tag('Affirmation')
    @user_type_tag("Dealer")
    @interface_tag("TC_Web")
    @product_tag("CDS Matrix", "CDS Index")
    @regime_tag("CFTC")
    @specid_tag("RM-1964", "MWDEV-58291")
    # @gen_curried_tests(trade=['test/trades/IRS_EUR.txt',
    #                           'test/trades/OIS.txt',

    def test_directdeal_workflow56(self):
        """Test for new deal workflow for CFTC regime"""

       # trade = AddressedTrade('test/trades/CCIRS.txt', self.sender.le.name, self.receiver.le.name).json()
        trade = AddressedTrade('test/trades/CCIRS.txt', self.sender_le, self.receiver_le)
        trade.append('LFDT', "Holidays", "Payment Lag", '2')
        trade.append('LFDT', "Holidays", "Payment Lag 2", '3')

        trade_id = released_trade_id('direct', self.sender, self.receiver, trade.json())

        results = self.sender.blotter_search('Trade ID|is|{t}'.format(t=trade_id))
        self.assertEqual(len(results.rows), 1)
        self.assertEqual(results.rows[0].values['Booking State'], 'Released')
        self.assertEqual(results.rows[0].values['Contract State'], 'New')

        results = self.receiver.blotter_search('Trade ID|is|{t}'.format(t=trade_id))
        self.assertEqual(len(results.rows), 1)
        self.assertEqual(results.rows[0].values['Booking State'], 'Released')
        self.assertEqual(results.rows[0].values['Contract State'], 'New')

        self.row = ['Direct Dealer', trade.trade_data['product'], self.sender.username, self.receiver.username, trade_id, 'NA']


    @workflow_tag('Affirmation')
    @user_type_tag("Dealer")
    @interface_tag("TC_Web")
    @product_tag("CDS Matrix", "CDS Index")
    @regime_tag("CFTC")
    @specid_tag("RM-1964", "MWDEV-58291")
    # @gen_curried_tests(trade=['test/trades/IRS_EUR.txt',
    #                           'test/trades/OIS.txt',

    def test_directdeal_workflow54(self):
        """Test for new deal workflow for CFTC regime"""


        trade = AddressedTrade('test/trades/BasisSwap.txt', self.sender_le, self.receiver_le)
        trade.append('LFDT', "Main", "Spread Over Index", '12')
        trade.append('LFDT', "Main", "Spread Over Index 2", '14')

        trade_id = released_trade_id('direct', self.sender, self.receiver, trade.json())

        results = self.sender.blotter_search('Trade ID|is|{t}'.format(t=trade_id))
        self.assertEqual(len(results.rows), 1)
        self.assertEqual(results.rows[0].values['Booking State'], 'Released')
        self.assertEqual(results.rows[0].values['Contract State'], 'New')

        results = self.receiver.blotter_search('Trade ID|is|{t}'.format(t=trade_id))
        self.assertEqual(len(results.rows), 1)
        self.assertEqual(results.rows[0].values['Booking State'], 'Released')
        self.assertEqual(results.rows[0].values['Contract State'], 'New')

        self.row = ['Direct Dealer', trade.trade_data['product'], self.sender.username, self.receiver.username, trade_id, 'NA']

    @workflow_tag('Affirmation')
    @user_type_tag("Dealer")
    @interface_tag("TC_Web")
    @product_tag("CDS Matrix", "CDS Index")
    @regime_tag("CFTC")
    @specid_tag("RM-1964", "MWDEV-58291")
    # @gen_curried_tests(trade=['test/trades/IRS_EUR.txt',
    #                           'test/trades/OIS.txt',

    def test_directdeal_workflow45(self):
        """Test for new deal workflow for CFTC regime"""


        trade = AddressedTrade('test/trades/CCBS_1.txt', self.sender_le, self.receiver_le)
        trade.append('LFDT', "Main", "Spread Over Index", '12')
        trade.append('LFDT', "Main", "Spread Over Index 2", '14')

        trade_id = released_trade_id('direct', self.sender, self.receiver, trade.json())

        results = self.sender.blotter_search('Trade ID|is|{t}'.format(t=trade_id))
        self.assertEqual(len(results.rows), 1)
        self.assertEqual(results.rows[0].values['Booking State'], 'Released')
        self.assertEqual(results.rows[0].values['Contract State'], 'New')

        results = self.receiver.blotter_search('Trade ID|is|{t}'.format(t=trade_id))
        self.assertEqual(len(results.rows), 1)
        self.assertEqual(results.rows[0].values['Booking State'], 'Released')
        self.assertEqual(results.rows[0].values['Contract State'], 'New')

        self.row = ['Direct Dealer', trade.trade_data['product'], self.sender.username, self.receiver.username,
                    trade_id, 'NA']

    @workflow_tag('Affirmation')
    @user_type_tag("Dealer")
    @interface_tag("TC_Web")
    @product_tag("CDS Matrix", "CDS Index")
    @regime_tag("CFTC")
    @specid_tag("RM-1964", "MWDEV-58291")
    # @gen_curried_tests(trade=['test/trades/IRS_EUR.txt',
    #                           'test/trades/OIS.txt',

    def test_directdeal_workflow5(self):
        """Test for new deal workflow for CFTC regime"""

        trade = AddressedTrade('test/trades/Capfloor_USD.txt', self.sender_le, self.receiver_le)
        trade.append('LFDT', "Main", "Premium", '12')
        trade.append('LFDT', "Main", "Premium Payment Amount", '789')
        trade.append('LFDT', "Index", "Index Tenor 1", '2y')
        trade.append('LFDT', "Index", "Floating Rate Index", 'USD-LIBOR ICE Swap Rate-11:00')
        trade.append('LFDT', "Index", "CMS Spread", 'true')
        trade.append('LFDT', "Index", "Index Tenor 2", '1y')



        trade_id = released_trade_id('direct', self.sender, self.receiver, trade.json())

        results = self.sender.blotter_search('Trade ID|is|{t}'.format(t=trade_id))
        self.assertEqual(len(results.rows), 1)
        self.assertEqual(results.rows[0].values['Booking State'], 'Released')
        self.assertEqual(results.rows[0].values['Contract State'], 'New')

        results = self.receiver.blotter_search('Trade ID|is|{t}'.format(t=trade_id))
        self.assertEqual(len(results.rows), 1)
        self.assertEqual(results.rows[0].values['Booking State'], 'Released')
        self.assertEqual(results.rows[0].values['Contract State'], 'New')

        self.row = ['Direct Dealer', trade.trade_data['product'], self.sender.username, self.receiver.username,
                    trade_id, 'NA']



    @workflow_tag('Uniamend')
    @user_type_tag("Dealer")
    @interface_tag("TC_Web")
    @product_tag("Equity Index Swap", "Equity Share Option", "Equity Accumulator", "Equity Index Dividend Swap",
                 "Single Currency Interest Rate Swap", "Single Currency Basis Swap", "Swaption",
                 "Cross Currency Basis Swap", "FRA", "ZC Inflation Swap")
    @regime_tag("ESMA")

    @specid_tag("RM-1964", "MWDEV-58291")
    @gen_curried_tests(trade=['test/trades/IRS_EUR.txt',
                              'test/trades/CCBS_1.txt',
                              'test/trades/CCIRS.txt'
                              ])
    def test_uniamend_workflow11(self, trade):
        # Test to Uniamned a deal by providing the PLI value at sener end and verifying the same
        # along with MAS equity deatils

        trade = AddressedTrade(trade, self.sender_le, self.receiver_le).json()
        trade_id = released_trade_id('direct', self.sender, self.receiver, trade)

        sender_value = [
            {"page": "Internal Data", "field": "Private Internal Trade ID", "value": "123456789"},
            #{"page": "Processing", "field": "Fallbacks Mechanism", "value": "ISDA"}
        ]
        self.sender.compose_pte_uniamend(trade_id, sender_value)

        results = self.sender.blotter_search('Trade ID|is|{t}'.format(t=trade_id))
        uniamended_row = results.get_rows_by_trade_id(trade_id)

        self.assertEqual(self.sender.compose_window_control(uniamended_row.dvh, 'LFDT', 'Internal Data',
                                                            'Private Internal Trade ID').v, '123456789')

        self.row = ['Uniamend', trade['product'], self.sender.username, self.receiver.username, trade_id, 'NA']




    @workflow_tag('Affirmation')
    @user_type_tag("Dealer")
    @interface_tag("TC_Web")
    @product_tag("CDS Matrix", "CDS Index")
    @regime_tag("CFTC")
    @specid_tag("RM-1964", "MWDEV-58291")
    @gen_curried_tests(trade=['test/trades/IRS_CLP_ZeroCoupon.txt',
                              'test/trades/Swaption_INR.txt',
                              'test/trades/CCBS_THB_INR.txt'


                              ])
    def test_directdeal_workflow1(self, trade):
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

        self.row = ['Direct Dealer2', trade['product'], self.sender.username, self.receiver.username, trade_id, 'NA']

    @workflow_tag('Affirmation')
    @user_type_tag("Dealer")
    @interface_tag("TC_Web")
    @product_tag("CDS Matrix", "CDS Index")
    @regime_tag("CFTC")
    @specid_tag("RM-1964", "MWDEV-58291")
    # @gen_curried_tests(trade=['test/trades/IRS_EUR.txt',
    #                           'test/trades/OIS.txt',

    def test_directdeal_workflow22(self):
        """Test for new deal workflow for CFTC regime"""

        trade = AddressedTrade('test/trades/OIS.txt', self.sender.le.name, self.receiver.le.name).json()
        dvh = self.sender.compose('direct', self.receiver.participant.name, self.receiver.user.long_name, trade)
        self.sender.patch_trade_control(dvh, 'LFDT', "Add'l Payments 1-3", 'Additional Payment 1', 'true')
        self.sender.patch_trade_control(dvh, 'LFDT', "Add'l Payments 1-3", "Add'l Payment 1 Direction A", 'Pay')
        self.sender.patch_trade_control(dvh, 'LFDT', "Add'l Payments 1-3", "Add'l Payment 1 Amount", '343')
#        self.sender.patch_trade_control(dvh, 'LFDT', "DF Reporting", "USI Namespace", '16029123744897612')
 #       self.sender.patch_trade_control(dvh, 'LFDT', "DF Reporting", "USI Display Value", '17635')

        self.sender.patch_trade_control(dvh, 'LFDT', "Holidays", "Payment Lag", '89')

        # Once we split, the fixed leg becomes available and equal to the float
        self.sender.patch_trade_control(dvh, 'LFDT', 'Holidays', 'Split Payment Holiday Centres', '_button_clicked_')
        floatPay = self.sender.compose_window_control(dvh, 'LFDT', 'Holidays', 'Payment Holiday Centres').v
        fixedPay = self.sender.compose_window_control(dvh, 'LFDT', 'Holidays', 'Fixing Holiday Centres').v
       # self.assertEqual(floatPay, fixedPay)

        # After split, the fixed and float leg become independent of each others changes
        self.sender.patch_trade_control(dvh, 'LFDT', 'Holidays', 'Payment Holiday Centres', 'Manama,Muscat')
        self.sender.patch_trade_control(dvh, 'LFDT', 'Holidays', 'Fixing Holiday Centres', 'Manama,Muscat')
        floatPay = self.sender.compose_window_control(dvh, 'LFDT', 'Holidays', 'Payment Holiday Centres').v
        fixedPay = self.sender.compose_window_control(dvh, 'LFDT', 'Holidays', 'Fixing Holiday Centres').v

        self.sender.patch_trade_control(dvh, 'LFDT', "Cancellable Option", "Cancelable Option", 'true')
        self.sender.patch_trade_control(dvh, 'LFDT', "Cancellable Option", "Cancelable Prem Amount", '123')
        self.sender.patch_trade_control(dvh, 'LFDT', "Main", "Zero Coupon Fixed", 'true')
        self.sender.patch_trade_control(dvh, 'LFDT', "Main", "ZC Select Fixed Amount", 'true')
        self.sender.patch_trade_control(dvh, 'LFDT', "Main", "ZC Fixed Amount", '879')

        self.sender.compose_trade_action_affirm(dvh)
        row = self.sender.wait_for_row('Active Deals', Row(dvh=dvh))
        trade_id = row.trade_id()
        row = self.receiver.wait_for_row('Direct Deals', New(trade_id))
        self.receiver.affirm_new_trade_id('Direct Deals', trade_id)
        self.receiver.release_trade_id(trade_id)
        self.sender.release_trade_id(trade_id)
        # Verifying the values on receiver side by searching in blotter
        results = self.receiver.blotter_search('Trade ID|is|{t}'.format(t=trade_id))
        row = results.get_rows_by_trade_id(trade_id)
        receiver_dvh = row.dvh
        self.assertEqual(row.values['Booking State'], 'Released')
        self.receiver.get_deal_details(receiver_dvh, 'Blotter')

        self.row = ['Direct Dealer', trade['product'], self.sender.username, self.receiver.username, trade_id, 'NA']

# newly added on 1 may 2023  for Feedback mechanism enable

    @workflow_tag('Affirmation')
    @user_type_tag("Dealer")
    @interface_tag("TC_Web")
    @gen_curried_tests(trade=['test/trades/IRS_USD.txt',
                              'test/trades/OIS_EUR_new.txt',

])
    def test_directdeal_workflow_usd23(self, trade):
        """Test for new deal workflow for CFTC regime"""

        trade = AddressedTrade(trade, self.sender_le, self.receiver_le)
        trade.append('LFDT', "Add'l Payments 1-3", 'Additional Payment 1', 'true')
        trade.append('LFDT', "Add'l Payments 1-3", "Add'l Payment 1 Direction A", 'Pay')
        trade.append('LFDT', "Add'l Payments 1-3", "Add'l Payment 1 Amount", '343')
        trade.append('LFDT', "Holidays", "Payment Lag", '89')
        trade.append('LFDT', 'Holidays', 'Split Payment Holiday Centres', '_button_clicked_')
        trade.append('LFDT', "Cancellable Option", "Cancelable Option", 'true')
        trade.append('LFDT', "Cancellable Option", "Cancelable Prem Amount", '123')
        trade.append('LFDT', "Main", "Zero Coupon Fixed", 'true')
        trade.append('LFDT', "Main", "ZC Select Fixed Amount", 'true')
        trade.append('LFDT', "Main", "ZC Fixed Amount", '879')
        trade.append('LFDT', "Processing", "Fallbacks Mechanism", 'ISDA')
        trade_id = released_trade_id('direct', self.sender, self.receiver, trade.json())

        results = self.sender.blotter_search('Trade ID|is|{t}'.format(t=trade_id))
        self.assertEqual(len(results.rows), 1)
        self.assertEqual(results.rows[0].values['Booking State'], 'Released')
        self.assertEqual(results.rows[0].values['Contract State'], 'New')

        results = self.receiver.blotter_search('Trade ID|is|{t}'.format(t=trade_id))
        self.assertEqual(len(results.rows), 1)
        self.assertEqual(results.rows[0].values['Booking State'], 'Released')
        self.assertEqual(results.rows[0].values['Contract State'], 'New')

        self.row = ['Direct Dealer_feedback_mechanism', trade.trade_data['product'], self.sender.username, self.receiver.username,
                    trade_id, 'NA']

    @workflow_tag('Uniamend')
    @user_type_tag("Dealer")
    @interface_tag("TC_Web")
    @product_tag("Equity Index Swap", "Equity Share Option", "Equity Accumulator", "Equity Index Dividend Swap",
                 "Single Currency Interest Rate Swap", "Single Currency Basis Swap", "Swaption",
                 "Cross Currency Basis Swap", "FRA", "ZC Inflation Swap")
    @regime_tag("ESMA")

    @specid_tag("RM-1964", "MWDEV-58291")
    @gen_curried_tests(trade=['test/trades/IRS_USD.txt',
                              'test/trades/CCBS_new_FM.txt',
                              'test/trades/CCIRS_FM.txt'
                              ])
    def test_uniamend_workflow24(self, trade):

        trade = AddressedTrade(trade, self.sender_le, self.receiver_le).json()
        trade_id = released_trade_id('direct', self.sender, self.receiver, trade)

        sender_value = [
            {"page": "Internal Data", "field": "Private Internal Trade ID", "value": "123456789"},
            {"page": "Processing", "field": "Fallbacks Mechanism", "value": "ISDA"}
        ]
        self.sender.compose_pte_uniamend(trade_id, sender_value)

        results = self.sender.blotter_search('Trade ID|is|{t}'.format(t=trade_id))
        uniamended_row = results.get_rows_by_trade_id(trade_id)

        self.assertEqual(self.sender.compose_window_control(uniamended_row.dvh, 'LFDT', 'Internal Data',
                                                            'Private Internal Trade ID').v, '123456789')

        self.row = ['Uniamend_feedback_mechanism', trade['product'], self.sender.username, self.receiver.username, trade_id, 'NA']



    if __name__ == '__main__':


        TestProgramEx()