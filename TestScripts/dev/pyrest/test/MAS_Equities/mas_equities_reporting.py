from pyrest.api import TestCase, released_trade_id, composed_trade_id, released_biamended_deal, \
    released_brokered_broker_id, released_cancelled_deal
from test_common import TestProgramEx,gen_curried_tests
from pyrest.trade_data import AddressedTrade,create_two_nearly_matching_trades, AddressedBrokerTrade
from pyrest.tc_web_client.row import Row, DoneNew, NewMatchPending,DoneSingleSided, NewMatchReleased,\
NewMatchNotPickedUp,PendingAmended, AmendedWithNewTradeIDSender,AmendedNewTradeID, SubmittedExit, Exit
from pyapi.swxml import  GetValue
import random
import os
import csv
from pyrest.tc_web_client.row import NewNovated, Novated, CancelledReleased,Amended
from test_common import TestProgramEx,gen_curried_tests,currency_tag, user_type_tag, product_tag, interface_tag, workflow_tag,\
regime_tag, specid_tag

class TestMasEquitiesReporting(TestCase):
    community_id = 852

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
                                    'ReceiveAllocation', 'ViewAllocation', 'Trade.Novate', 'Trade.exercise'],
                    'permissions_roles': ['MatchingSubRole'],
                    'attributes': {'IndependentAmount': 'T'},
                    'bics': ['_MAS_1', '_MAS_2', '_EQMAS'],
                    'participant_attributes': {'Trade.Strategy': 'T', 'Receive.Strategy': 'T'},
                    'users_permissions': {'sender': ['ViewReportMessageContents'],
                                          'receiver': ['ViewReportMessageContents'],}

                    }
    #Some constants used in multiple tests
    xpathWJ = '//swml:swClearedTradePrivateReportingDetails/swml:swPartyReportingRegimeInformation' \
              '[swml:swJurisdiction = "MAS"]/swml:swObligatoryReporting[1]'
    xpathPTC= '//swml:swPartyReportingRegimeInformation[swml:swJurisdiction = "MAS"]/swml:swReportingSpecification' \
              '[swml:swReportingPurpose="PTC"]/swml:swReportingInstruction'
    xpathCONF ='//swml:swPartyReportingRegimeInformation[swml:swJurisdiction = "MAS"]' \
               '/swml:swReportingSpecification[swml:swReportingPurpose="CONF"]/swml:swReportingInstruction'
    xpathIssuer ='//swml:swTradeEventReportingDetails/swml:swReportingRegimeInformation[swml:swJurisdiction="MAS"]' \
                 '/swml:swUniqueTransactionId/swml:swIssuer'
    xpathIdentifier = '//swml:swTradeEventReportingDetails/swml:swReportingRegimeInformation[swml:swJurisdiction="MAS"]' \
                      '/swml:swUniqueTransactionId/swml:swTradeId'
    sender_le = '0852BKA_EQMAS'
    receiver_le = '0852BKB_MAS_1'
    incoming_le = '0852BKC_EQMAS'
    PLIDisp = 'test' + str(random.randint(1, 100000) * 5)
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


    def csv_writer(self, row):
        #To write to CSV file
        filename = os.path.abspath('mas_equities_drop1_trade_ids.csv')
        with open(filename, 'ab') as f:
            write = csv.writer(f)
            write.writerow(row)
            f.close()

    def tearDown(self):
        self.csv_writer(self.row)

    @staticmethod
    def define_BK_LEs(community, participant):
        """Providing reporting MAS permissions to LEs"""

        le_maseq = participant.defined_LEs['_EQMAS']
        le_maseq.add_rep_classification('MAS', 'Equity Derivatives', 'LB', '', '', '', None, '', '')
        le_maseq.add_identifier('DDRL', '0000Z377', '')
        le_maseq.add_le_addl_repo_info('MAS', 'Equity Derivatives', '',
                                         '', 'LEI', 'MSERVREGTESTCICI0233')

        #Setting Reporting Classification
        le_maseq_A = participant.define_LE('_MAS_1')
        le_maseq_A.add_rep_classification('MAS', 'Equity Derivatives', 'LB', '', '', '', None, '', '')
        le_maseq_A.add_identifier('DDRL', '0000Z378', '')
        le_maseq_A.add_le_addl_repo_info('MAS', 'Equity Derivatives', '',
                                         '', 'LEI', 'MSERVREGTESTCICI0136')
        le_maseq_A.add_rep_product_group_prefs('MAS', 'MAS', 'Equity Derivatives', 'T', 'F', 'SGTR', 'T', '')
        le_maseq_A.add_rep_type_prefs('MAS', 'Equity Derivatives', 'CONF', 'DSD', 'Full', 'Yes if MAS')
        le_maseq_A.add_rep_type_prefs('MAS', 'Equity Derivatives', 'CONF', 'SSD', 'Full', 'Yes if MAS')
        le_maseq_A.add_rep_type_prefs('MAS', 'Equity Derivatives', 'PTC', 'DSD', 'Full', 'Yes if MAS')
        le_maseq_A.add_rep_type_prefs('MAS', 'Equity Derivatives', 'PTC', 'SSD', 'Full', 'Yes if MAS')
        le_maseq_A.add_rep_type_prefs('MAS', 'Equity Derivatives', 'PTC', 'DSD', 'Generic', 'Yes if MAS')

    def verify_swml(self, user_swml, location, values=None):
        #Verify the SWML and check the different tags related to reporting

        if location == True:
            values = values.split(';')
            self.assertEqual(GetValue(user_swml, '//swml:swBusinessUnit[@id="tradingDeskA"]/swml:swCountry[1]'), values[0])
            self.assertEqual(GetValue(user_swml, '//swml:swBusinessUnit[@id="tradingDeskA"]/swml:swCountry[2]'), values[1])
            self.assertEqual(GetValue(user_swml, '//swml:swReferencedPerson[@id="executingTraderLocationA"]/'
                                                 'swml:swCountry[1]'), values[0])
            self.assertEqual(GetValue(user_swml, '//swml:swReferencedPerson[@id="executingTraderLocationA"]'
                                                 '/swml:swCountry[2]'), values[1])
            self.assertEqual(GetValue(user_swml, '//swml:swPartyIdentifiers/swml:swCounterpartyPLI'), self.PLIDisp)

        self.assertEqual(GetValue(user_swml, self.xpathWJ), 'true')
        self.assertEqual(GetValue(user_swml, self.xpathPTC), 'Yes if MAS')
        self.assertEqual(GetValue(user_swml, self.xpathCONF), 'Yes if MAS')
        self.assertEqual(GetValue(user_swml, self.xpathIssuer), '0000452A')
        self.assertRegexpMatches(GetValue(user_swml, self.xpathIdentifier), r'MARKITWIRE')

    def verify_mastab_details(self, user, dvh, dtcc_local_id, location =None, PLI = False):
        #To verify the deatils of the MAS tab from GUI

        if 'bankAdapi1' in user:
            user = self.sender
        elif 'bankBdapi1' in user:
            user = self.receiver
        elif "bankAdapi2" in user:
            user = self.sender_match
        elif "bankBdapi2" in user:
            user = self.receiver_match

        # Navigate to MAS tab
        user.patch_trade_control(dvh, 'LFDT', 'DF Reporting', 'Current Jurisdiction', 'MAS (*)')
        user.get_deal_details(dvh, 'Blotter')

        if location is not None:
            self.assertEqual(user.deal_details_control(dvh, 'LFDT', 'DF Reporting', 'Trader Location').v,
                             location)
            self.assertEqual(user.deal_details_control(dvh, 'LFDT', 'DF Reporting', 'Desk Location').v,
                             location)
        if PLI == True:
            self.assertEqual(user.deal_details_control(dvh, 'LFDT', 'Party Identifier', 'PLI Value').v,
                             self.PLIDisp)
            self.assertEqual(user.deal_details_control(dvh, 'LFDT', 'Party Identifier', 'Mask Cpty At MAS').v,
                             'true')

        #Verify MAS tab details
        self.assertEqual(user.deal_details_control(dvh, 'LFDT', 'DF Reporting','MAS Within Jurisdiction').v,
                         'true')
        self.assertEqual(user.deal_details_control(dvh, 'LFDT', 'DF Reporting', 'MAS Report PTC').v,
                         'Yes if MAS')
        self.assertEqual(user.deal_details_control(dvh, 'LFDT', 'DF Reporting', 'MAS Report CONF').v,
                         'Yes if MAS')
        self.assertEqual(user.deal_details_control(dvh, 'LFDT', 'DF Reporting','MAS Destination SDRTR').v,
                         'DTCCSGTR')
        self.assertEqual(user.deal_details_control(dvh, 'LFDT', 'DF Reporting', 'MAS Intermediary Via').v,
                         'DTCCGTR')
        self.assertEqual(user.deal_details_control(dvh, 'LFDT', 'DF Reporting', 'MAS UTI Namespace').v,
                         '0000452A')
        self.assertRegexpMatches(user.deal_details_control(dvh, 'LFDT', 'DF Reporting','MAS UTI Display Value').v,
                                 r'MARKITWIRE')
        self.assertEqual(user.deal_details_control(dvh, 'LFDT', 'DF Reporting', 'MAS Local Acc ID').v,
                         dtcc_local_id)
        self.assertEqual(user.deal_details_control(dvh, 'LFDT', 'DF Reporting','MAS Local Acc ID Type').v,
                         'LEI')

    @workflow_tag('Affirmation')
    @currency_tag('EUR')
    @user_type_tag("Dealer")
    @interface_tag("TC_Web")
    @product_tag("Equity Index Swap", "Equity Share Option", "Equity Accumulator", "Equity Index Dividend Swap",
                 "Equity Share Volatility Swap", "Equity Share Swap", "Equity Share Variance Swap")
    @regime_tag("MAS")
    @specid_tag("RM-1848", "MWDEV-58069", "MWDEV-58067")
    @gen_curried_tests(trade=['test/trades/EIS.txt',
                              'test/trades/ESO.txt',
                              'test/trades/Equity_Accumulator.txt',
                              'test/trades/Index_Dividend_Swap.txt',
                              'test/trades/ESVS_direct.txt',
                              'test/trades/ESS.txt',
                              'test/trades/Equity_Share_Variance_Swap.txt'
                              ])
    def test_directdeal_masequities(self, trade):
        """Test to tick the PLI MAS checkbox as true and provide MAS PLI value, also provide the trade
        location and desk location as well while deal creation for MAS regime. Also ensure the reports acknowledged
        for new deal submission for MAS"""


        trade = AddressedTrade(trade, self.sender_le, self.receiver_le).json()

        #Start composing a new direct trade
        dvh = self.sender.compose_type('direct')
        dvh = self.sender.compose_address(dvh, 'sideA', self.receiver.participant.name, self.receiver.user.long_name)
        dvh = self.sender.compose_trade_product(dvh, trade['product'])
        self.sender.patch_trade_controls(dvh, 'Template Selection', trade)
        dvh = self.sender.compose_trade_action_next(dvh)

        self.sender.patch_trade_controls(dvh, 'LFDT', trade)

        #Provide PLI value and check by default MAS checkbox is False
        self.assertEqual(self.sender.compose_window_control(dvh, 'LFDT', 'Party Identifier', 'Mask Cpty At MAS').v,
                         'false')
        self.sender.patch_trade_control(dvh, 'LFDT', 'Party Identifier', 'Mask Cpty At MAS', 'true')
        self.sender.patch_trade_control(dvh, 'LFDT', 'Party Identifier', 'PLI Value', self.PLIDisp)

        #Providing desk and Trade location in MAS tab
        self.sender.patch_trade_control(dvh, 'LFDT', 'DF Reporting', 'Current Jurisdiction', 'MAS (*)')
        self.sender.patch_trade_control(dvh, 'LFDT', 'DF Reporting', 'Trader Location', 'Singapore,Australia')
        self.sender.patch_trade_control(dvh, 'LFDT', 'DF Reporting', 'Desk Location', 'Singapore,Australia')

        # Taking te deal to released state from both sides
        self.sender.compose_trade_action_affirm(dvh)
        row = self.sender.wait_for_row('Active Deals', Row(dvh=dvh))
        trade_id = row.trade_id()
        self.receiver.affirm_new_trade_id('Direct Deals', trade_id)
        self.sender.wait_for_row('Active Deals', DoneNew(trade_id))
        self.receiver.release_new_trade_id(trade_id)
        self.sender.release_new_trade_id(trade_id)

        #Searching the deal in blotter from sender side
        results = self.sender.blotter_search('Trade ID|is|{t}'.format(t=trade_id))
        row = results.get_rows_by_trade_id(trade_id)
        sender_dvh = row.dvh

        # Verify the MAS reporting tab deatils from sender side
        self.verify_mastab_details(self.sender.username, sender_dvh, 'MSERVREGTESTCICI0233', 'AUS; SGP', True)

        # Verifying the values on receiver side by searching in blotter
        results = self.receiver.blotter_search('Trade ID|is|{t}'.format(t=trade_id))
        row = results.get_rows_by_trade_id(trade_id)
        receiver_dvh = row.dvh
        self.assertEqual(row.values['Booking State'], 'Released')
        self.receiver.get_deal_details(receiver_dvh, 'Blotter')

        #Verify MAS reporting tab deatils from receiver side
        self.verify_mastab_details(self.receiver.username, receiver_dvh, 'MSERVREGTESTCICI0136')

        # check the swml values for receiver and sender side
        sender_swml = str(self.sender._get_trade_dvh_swml(dvh, params={'download': 'false'}).text)
        self.verify_swml(sender_swml, True, 'AUS;SGP')
        receiver_swml = str(self.receiver._get_trade_dvh_swml(receiver_dvh, params={'download': 'false'}).text)
        self.verify_swml(receiver_swml, receiver_dvh, False)

        self.row = ['Direct Dealer', trade['product'], self.sender.username, self.receiver.username, trade_id, 'NA']


    @workflow_tag('Affirmation')
    @currency_tag('EUR')
    @user_type_tag("Dealer", "Single Sided")
    @interface_tag("TC_Web")
    @product_tag("Equity Index Swap", "Equity Share Option", "Equity Accumulator", "Equity Index Dividend Swap",
                 "Equity Share Volatility Swap", "Equity Share Swap", "Equity Share Variance Swap")
    @regime_tag("MAS")
    @specid_tag("RM-1848", "MWDEV-58069", "MWDEV-58067")
    @gen_curried_tests(trade=['test/trades/EIS.txt',
                              'test/trades/ESO.txt',
                              'test/trades/Equity_Accumulator.txt',
                              'test/trades/Index_Dividend_Swap.txt',
                              'test/trades/ESVS_direct.txt',
                              'test/trades/ESS.txt',
                              'test/trades/Equity_Share_Variance_Swap.txt'
                              ])
    def test_singlesided_masequities(self, trade):
        """Test to tick the PLI MAS checkbox as true and provide MAS PLI value, also provide the trade
        location and desk location as well while single sided deal creation for MAS regime. Also ensure the
        reports acknowledged for single sided deal submission for MAS"""

        trade = AddressedTrade(trade, self.sender_le, self.receiver_ss.le.name).json()
        # Start composing a new direct trade
        dvh = self.sender.compose_type('direct')
        dvh = self.sender.compose_address(dvh, 'sideA',  self.receiver_ss.participant.name, self.receiver_ss.user.long_name)
        dvh = self.sender.compose_trade_product(dvh, trade['product'])
        self.sender.patch_trade_controls(dvh, 'Template Selection', trade)
        dvh = self.sender.compose_trade_action_next(dvh)

        self.sender.patch_trade_controls(dvh, 'LFDT', trade)

        # Provide PLI value and check by default MAS checkbox is False
        self.assertEqual(self.sender.compose_window_control(dvh, 'LFDT', 'Party Identifier', 'Mask Cpty At MAS').v,
                         'false')
        self.sender.patch_trade_control(dvh, 'LFDT', 'Party Identifier', 'Mask Cpty At MAS', 'true')
        self.sender.patch_trade_control(dvh, 'LFDT', 'Party Identifier', 'PLI Value', self.PLIDisp)

        # Providing desk and Trade location in MAS tab
        self.sender.patch_trade_control(dvh, 'LFDT', 'DF Reporting', 'Current Jurisdiction', 'MAS (*)')
        self.sender.patch_trade_control(dvh, 'LFDT', 'DF Reporting', 'Trader Location', 'Singapore,Brazil')
        self.sender.patch_trade_control(dvh, 'LFDT', 'DF Reporting', 'Desk Location', 'Singapore,Brazil')

        #For CONF reports
        self.sender.patch_trade_control(dvh, 'LFDT', 'DF Reporting', 'Off Platform Confirmed', 'Electronic')

        #Taking the deal to released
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

        # Verify MAS reporting tab deatils from sender's end
        self.verify_mastab_details(self.sender.username, sender_dvh, 'MSERVREGTESTCICI0233', 'BRA; SGP', True)

        # Sender SWML verification
        sender_swml = str(self.sender._get_trade_dvh_swml(dvh, params={'download': 'false'}).text)
        self.verify_swml(sender_swml, True, 'BRA;SGP')

        self.row =['Single Sided Deal', trade['product'], self.sender.username, self.receiver.username, trade_id, 'NA']

    @workflow_tag('Matching')
    @currency_tag('EUR')
    @user_type_tag("Dealer")
    @interface_tag("TC_Web")
    @product_tag("Equity Index Swap")
    @regime_tag("MAS")
    @specid_tag("RM-1848", "MWDEV-58069", "MWDEV-58067")
    @gen_curried_tests(trade=['test/trades/EIS.txt',
                              'test/trades/ESS.txt'
                              ])
    def test_matchertomatcher_masequities(self, trade):
        """Test to check the MAS tab reporting details  i.e. dtcc local value
        for matching scenario. Also ensure the reports acknowledged for matching deal submission for MAS"""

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
        sender_match_dvh = row.dvh
        self.assertEqual(row.values['Trade ID'], trade_id_2)
        self.assertEqual(row.values['Matching Trade ID'], trade_id_1)
        self.assertEqual(row.values['Contract State'], 'New-Match')
        self.assertEqual(row.values['Booking State'], 'Released')

        #Search deal in blotter at receiver
        results = self.receiver_match.blotter_search('Trade ID|is|{t}'.format(t=trade_id_2))
        row = results.get_rows_by_trade_id(trade_id_2)
        receiver_match_dvh = row.dvh

        #Verify reporting details from sender and receiver side
        self.verify_mastab_details(self.sender_match.username, sender_match_dvh, 'MSERVREGTESTCICI0233')
        self.verify_mastab_details(self.receiver_match.username, receiver_match_dvh, 'MSERVREGTESTCICI0136')

        #verify SWML of sender and receiver
        sender_swml = str(self.sender_match._get_trade_dvh_swml(sender_match_dvh, params={'download': 'false'}).text)
        self.verify_swml(sender_swml, False)

        receiver_swml = str(self.receiver_match._get_trade_dvh_swml(receiver_match_dvh, params={'download': 'false'}).text)
        self.verify_swml(receiver_swml, False)

        self.row = ['Matching', trade['product'], self.sender.username, self.receiver.username, trade_id_1, 'NA']

    @gen_curried_tests(trade=['test/trades/EIS.txt',
                              'test/trades/ESO.txt',
                              'test/trades/Equity_Accumulator.txt',
                              'test/trades/Index_Dividend_Swap.txt'])
    def test_uniamend_masequities(self, trade):
        #Test to Uniamned a deal by providing the PLI value at sener end and verifying the same
        #along with MAS equity deatils

        trade = AddressedTrade(trade, self.sender_le, self.receiver_le).json()
        trade_id = released_trade_id('direct', self.sender, self.receiver, trade)

        results = self.sender.blotter_search('Trade ID|is|{t}'.format(t=trade_id))
        row = results.get_rows_by_trade_id(trade_id)
        pli_value = self.PLIDisp
        sender_value = [
            {"page": "Party Identifier", "field": "Mask Cpty At MAS", "value": "true"},
            {"page": "Party Identifier", "field": "PLI Value", "value": pli_value},
            {"page": "DF Reporting", "field": "Current Jurisdiction", "value": 'MAS (*)'},
            {"page": "DF Reporting", "field": "Trader Location", "value": 'Singapore,Brazil'},
            {"page": "DF Reporting", "field": "Desk Location", "value": 'Singapore,Brazil'}
        ]

        #Uniamend the deal providing the PLI checkbox as TRUE and value with some random value
        self.sender.compose_pte_uniamend(trade_id, sender_value)

        results_send = self.sender.blotter_search('Trade ID|is|{t}'.format(t=trade_id))
        results_rec = self.receiver.blotter_search('Trade ID|is|{t}'.format(t=trade_id))

        uniamended_row_send = results_send.get_rows_by_trade_id(trade_id)
        uniamended_row_recv = results_rec.get_rows_by_trade_id(trade_id)

        #Sender side verify that the uniamend deatils is populated correctly
        #Verify the MAS reporting tab deatils for equity product for both sender and receiver
        self.verify_mastab_details(self.sender.username, uniamended_row_send.dvh, 'MSERVREGTESTCICI0233', 'BRA; SGP', True)
        self.verify_mastab_details(self.receiver.username, uniamended_row_recv.dvh, 'MSERVREGTESTCICI0136')

        #SWML verification sender and receiver side for MAS reporting deatils
        sender_swml = str(self.sender._get_trade_dvh_swml(uniamended_row_send.dvh, params={'download': 'false'}).text)
        self.verify_swml(sender_swml, False)

        receiver_swml = str(self.receiver._get_trade_dvh_swml(uniamended_row_recv.dvh, params={'download': 'false'}).text)
        self.verify_swml(receiver_swml, False)

        self.row = ['Uniamend', trade['product'], self.sender.username, self.receiver.username, trade_id, 'NA']

    @gen_curried_tests(trade=['test/trades/EIS.txt',
                              'test/trades/ESO.txt',
                              'test/trades/Equity_Accumulator.txt',
                              'test/trades/Index_Dividend_Swap.txt'])
    def test_biamend_masequities(self, trade):
        # Test to Biamend a deal by providing the MAS local id sener end and verifying the same
        # along with MAS equity deatils

        new_trade_id = 'NA'
        trade = AddressedTrade(trade, self.sender_le, self.receiver_le).json()
        trade_id = released_trade_id('direct', self.sender, self.receiver, trade)

        results = self.sender.blotter_search('Trade ID|is|{t}'.format(t=trade_id))
        row = results.get_rows_by_trade_id(trade_id)

        values = [
            {'page': 'DF Reporting', 'field': 'Current Jurisdiction', 'value': 'MAS (*)'},
            {'page': 'DF Reporting', 'field': 'MAS Local Acc ID', 'value': 'MSERVREGTESTCICI0136'}
        ]
        #For EIS new trade id is created
        if trade['product'] == 'Equity Index Swap':
            dvh = self.sender.compose_post_trade_event(trade_id, 1, 'biamend', 'Amendment', self.receiver.participant.name,
                                                       self.receiver.user.long_name, values)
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
            released_biamended_deal(self.sender, self.receiver, trade_id, 1, 'Amendment', values)

            results_send = self.sender.blotter_search('Trade ID|is|{t}'.format(t=trade_id))
            results_rec = self.receiver.blotter_search('Trade ID|is|{t}'.format(t=trade_id))

            biamended_row_send = results_send.get_rows_by_trade_id(trade_id)
            biamended_row_recv = results_rec.get_rows_by_trade_id(trade_id)

        self.assertEqual(biamended_row_send.values['Contract State'], 'Amended')
        self.assertEqual(biamended_row_recv.values['Contract State'], 'Amended')

        #Verify the Biamended deatils from sender side only as MAS is unilateral and reporting deatils from receiver
        self.verify_mastab_details(self.sender.username, biamended_row_send.dvh, 'MSERVREGTESTCICI0136')
        self.verify_mastab_details(self.receiver.username, biamended_row_recv.dvh, 'MSERVREGTESTCICI0136')

        #Verify SWML from sender and receiver end
        sender_swml = str(self.sender._get_trade_dvh_swml(biamended_row_send.dvh, params={'download': 'false'}).text)
        self.verify_swml(sender_swml, False)

        receiver_swml = str(self.receiver._get_trade_dvh_swml(biamended_row_recv.dvh, params={'download': 'false'}).text)
        self.verify_swml(receiver_swml, False)

        self.row = ['Biamend', trade['product'], self.sender.username, self.receiver.username, trade_id, new_trade_id]


    @gen_curried_tests(trade=['test/trades/EIS.txt',
                              'test/trades/ESO.txt',
                              'test/trades/Equity_Accumulator.txt',
                              'test/trades/Index_Dividend_Swap.txt'])
    def test_exit_masequities(self, trade):
        #Test to check the reporting details are same after EXIT workflow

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

            results_send = self.sender.blotter_search('Trade ID|is|{t}'.format(t=new_trade_id))
            results_rec = self.receiver.blotter_search('Trade ID|is|{t}'.format(t=new_trade_id))
            exit_row_send = results_send.get_rows_by_trade_id(new_trade_id)
            exit_row_recv = results_rec.get_rows_by_trade_id(new_trade_id)

        else:
            released_biamended_deal(self.sender, self.receiver, trade_id, 1, 'Exit', values)
            results_send = self.sender.blotter_search('Trade ID|is|{t}'.format(t=trade_id))
            results_rec = self.receiver.blotter_search('Trade ID|is|{t}'.format(t=trade_id))
            exit_row_send = results_send.get_rows_by_trade_id(trade_id)
            exit_row_recv = results_rec.get_rows_by_trade_id(trade_id)

        self.assertEqual(exit_row_send.values['Contract State'], 'Exit')
        self.assertEqual(exit_row_send.values['Booking State'], 'Released')
        self.assertEqual(exit_row_recv.values['Booking State'], 'Released')
        self.assertEqual(self.sender.compose_window_control(exit_row_send.dvh, 'LFDT', 'Processing', 'Exit Reason').v,
                         'exit reason please')

        #Verify MAS reporting tab deatils from sender and receiver
        self.verify_mastab_details(self.sender.username, exit_row_send.dvh, 'MSERVREGTESTCICI0233')
        self.verify_mastab_details(self.receiver.username, exit_row_recv.dvh, 'MSERVREGTESTCICI0136')

        # Verify SWML from sender and receiver end
        sender_swml = str(self.sender._get_trade_dvh_swml(exit_row_send.dvh, params={'download': 'false'}).text)
        self.verify_swml(sender_swml, False)

        receiver_swml = str(self.receiver._get_trade_dvh_swml(exit_row_recv.dvh, params={'download': 'false'}).text)
        self.verify_swml(receiver_swml, False)

        self.row = ['Exit', trade['product'], self.sender.username, self.receiver.username, trade_id, new_trade_id]


    @workflow_tag('Broker')
    @currency_tag('EUR')
    @user_type_tag("Dealer", "Broker")
    @interface_tag("TC_Web")
    @product_tag("Equity Index Dividend Swap","Equity Share Volatility Swap", "Equity Share Swap",
                 "Equity Share Variance Swap")
    @regime_tag("MAS")
    @specid_tag("RM-1848", "MWDEV-58069")
    @gen_curried_tests(trade=['test/trades/Index_Dividend_Swap_Broker.txt',
                              'test/trades/Equity_Share_Volatility_Swap_Broker.txt',
                              'test/trades/ESS_Europe_Broker.txt',
                              'test/trades/Share_Variance_Swap_Broker.txt'
                              ])
    def test_broker_mas_reports(self, trade):
        """Test to ensure MAS equity reports are successfully acknowledged for Broker workflow"""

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
        self.row = ['Broker', trade.trade_data['product'], self.sender.username, self.receiver.username, trade_id, broker_id]


    @workflow_tag('1 step allocation','Allocation')
    @currency_tag('EUR')
    @user_type_tag("Dealer")
    @interface_tag("TC_Web")
    @product_tag("Equity Index Dividend Swap", "Equity Share Volatility Swap", "Equity Share Swap",
                 "Equity Share Variance Swap")
    @regime_tag("MAS")
    @specid_tag("RM-1848", "MWDEV-58069")
    @gen_curried_tests(trade=['test/trades/Index_Dividend_Swap.txt',
                              'test/trades/ESVS_direct.txt',
                              'test/trades/ESS.txt',
                              'test/trades/Equity_Share_Variance_Swap.txt'
                              ])
    def test_onestep_allocation_mas_reports(self, trade):
        """Test to ensure MAS equity reports are successfully acknowledged for 1 step allocation workflow"""

        trade = AddressedTrade(trade, self.sender_le, self.receiver_le)
        page = "Independent Amount / Allocation"
        if trade.trade_data['product'] == 'Index Dividend Swap':
            page = "Allocation"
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

        self.row = ['1 step allocation', trade.trade_data['product'], self.sender.username, self.receiver.username, trade_id,
                    str(allocation_ids)]

    @workflow_tag('Biamend', 'Error Correction')
    @currency_tag('EUR')
    @user_type_tag("Dealer")
    @interface_tag("TC_Web")
    @product_tag("Equity Index Dividend Swap", "Equity Share Volatility Swap", "Equity Share Swap",
                 "Equity Share Variance Swap")
    @regime_tag("MAS")
    @specid_tag("RM-1848", "MWDEV-58069")

    @gen_curried_tests(trade=['test/trades/Index_Dividend_Swap.txt',
                            'test/trades/ESVS_direct.txt',
                            'test/trades/ESS.txt',
                            'test/trades/Equity_Share_Variance_Swap.txt'
                            ])

    def test_error_correction_mas_repoting(self,trade):
        """Test to ensure MAS equity reports are successfully acknowledged for Error correction workflow"""

        new_trade_id = 'NA'
        trade = AddressedTrade(trade, self.sender_le, self.receiver_le).json()

        if trade['product'] == 'Equity Share Swap':
            values = [{'page': 'Main', 'field': "Number Of Shares", 'value': "550"}
                      ]
        elif trade['product'] == 'Index Dividend Swap':
            values = [{'page': 'Main', 'field': "Option Quantity", 'value': "200"}
                      ]
        else:
            values = [{'page': 'Main', 'field': "Vega Notional", 'value': "10000"}
                      ]

        trade_id = released_trade_id('direct', self.sender, self.receiver, trade)

        # For ESS new trade id is created
        if trade['product'] == 'Equity Share Swap':
            dvh = self.sender.compose_post_trade_event(trade_id, 1, 'biamend', 'Error Correction',
                                                       self.receiver.participant.name,
                                                       self.receiver.user.long_name, values)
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
            released_biamended_deal(self.sender, self.receiver, trade_id, 1, 'Error Correction', values)

            results_send = self.sender.blotter_search('Trade ID|is|{t}'.format(t=trade_id))
            results_rec = self.receiver.blotter_search('Trade ID|is|{t}'.format(t=trade_id))

            biamended_row_send = results_send.get_rows_by_trade_id(trade_id)
            biamended_row_recv = results_rec.get_rows_by_trade_id(trade_id)

        self.assertEqual(biamended_row_send.values['Contract State'], 'Amended')
        self.assertEqual(biamended_row_recv.values['Contract State'], 'Amended')

        self.row = ['Error Correction', trade['product'], self.sender.username, self.receiver.username, trade_id, new_trade_id]

    @workflow_tag('Novation')
    @currency_tag('EUR')
    @user_type_tag("Dealer")
    @interface_tag("TC_Web")
    @product_tag("Equity Index Dividend Swap", "Equity Share Volatility Swap", "Equity Share Swap",
                 "Equity Share Variance Swap")
    @regime_tag("MAS")
    @specid_tag("RM-1848", "MWDEV-58069")
    @gen_curried_tests(trade=['test/trades/Index_Dividend_Swap.txt',
                              'test/trades/ESVS_direct.txt',
                              'test/trades/ESS.txt',
                              'test/trades/Equity_Share_Variance_Swap.txt'
                              ])
    def test_partial_novation_mas_reporting(self, trade):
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
                {'page': 'Novation Confirmation', 'field': 'Vega Notional', 'value': '20'}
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

        self.row = ['Novation', trade['product'], self.sender.username, self.receiver.username, trade_id,
                    new_novation_deal_id]

    @workflow_tag('Cancellation')
    @currency_tag('EUR')
    @user_type_tag("Dealer")
    @interface_tag("TC_Web")
    @product_tag("Equity Index Dividend Swap", "Equity Share Volatility Swap", "Equity Share Swap",
                 "Equity Share Variance Swap")
    @regime_tag("MAS")
    @specid_tag("RM-1848", "MWDEV-58069")
    @gen_curried_tests(trade=['test/trades/Index_Dividend_Swap.txt',
                              'test/trades/ESVS_direct.txt',
                              'test/trades/ESS.txt',
                              'test/trades/Equity_Share_Variance_Swap.txt'
                              ])
    def test_cancellation_mas_reporting(self, trade):
        """Test to ensure MAS equity reports are successfully acknowledged for cancellation workflow"""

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
            results = self.sender.wait_for_blotter_search('Trade ID|is|{t}'.format(t=trade_id),CancelledReleased(trade_id))
            row = results.get_rows_by_trade_id_and_version(trade_id, 2)
        else:
            released_cancelled_deal(self.sender, self.receiver, trade_id, 1, "")
            results = self.sender.blotter_search('Trade ID|is|{t}'.format(t=trade_id))
            row = results.get_rows_by_trade_id_and_version(trade_id, 2)

        self.assertEqual(row.values['Contract State'], 'Cancelled')
        self.assertEqual(row.values['Booking State'], 'Released')

        self.row = ['Cancellation', trade['product'], self.sender.username, self.receiver.username, trade_id, receiver_trade]

    @workflow_tag('Swaption Exercise Cash')
    @currency_tag('EUR')
    @user_type_tag("Dealer")
    @interface_tag("TC_Web")
    @product_tag("Equity Share Option")
    @regime_tag("MAS")
    @specid_tag("RM-1848", "MWDEV-58069")
    def test_partial_exercise_mas_reporting(self):
        """Test to ensure MAS equity reports are successfully acknowledged for partial exercise workflow"""
        trade = AddressedTrade('test/trades/ESO_American.txt', self.sender_le, self.receiver_le).json()
        trade_id = released_trade_id('direct', self.sender, self.receiver, trade)

        values = [
            {'page': 'Exercise', 'field': 'Exercise Price', 'value': '1000'},
            {'page': 'Exercise', 'field': 'Exercise Price Currency', 'value': 'EUR'},
            {'page': 'Exercise', 'field': 'Exercise Quantity 2', 'value': '1'}
        ]
        exercise_type = 'Partial'
        dvh = self.sender.compose_pte_exercise_option(trade_id, self.receiver, values, exercise_type)
        self.sender.compose_trade_action_affirm(dvh)
        receiver_row = self.receiver.wait_for_row('Exercise', Amended(trade_id))
        receiver_dvh = receiver_row.dvh
        self.assertEqual(self.receiver.compose_window_control(receiver_dvh, 'LFDT', 'Exercise', 'Exercise Price').v,
                         '1,000.00')
        self.assertEqual(
            self.receiver.compose_window_control(receiver_dvh, 'LFDT', 'Exercise', 'Exercise Price Currency').v,
            'EUR')
        self.assertEqual(self.receiver.compose_window_control(receiver_dvh, 'LFDT', 'Exercise', 'Exercise Quantity 2').v,
                         '1')
        self.receiver.pickup_partial_exercise_trade_id(trade_id)
        self.receiver.affirm_partial_exercise_trade_id(trade_id)
        self.receiver.release_amended_trade_id(trade_id)
        self.sender.release_amended_trade_id(trade_id)
        results = self.sender.blotter_search('Trade ID|is|{t}'.format(t=trade_id))
        row = results.get_rows_by_trade_id(trade_id)
        self.assertEqual(row.values['Contract State'], 'Amended')
        self.assertEqual(row.values['Booking State'], 'Released')

        self.row = ['Partial Exercise', trade['product'], self.sender.username, self.receiver.username, trade_id]


if __name__ == '__main__':
    TestProgramEx()
