from pyrest.api import TestCase, released_trade_id
from pyrest.tc_web_client.row import Row, SubmittedBroker, NewBroker, NewBroker1
from pyrest.trade_data import AddressedTrade, AddressedBrokerTrade, AddressedClearingTrade
from test_common import TestProgramEx
import os
import datetime


class TestClearingWorkflows(TestCase):
    community_id = 967
    # community_has_manual_setup = True

    def setClearingLEAttributes(le):
        if le.bic.endswith(('CHLEB1', 'CHLEB2')):
            # Trade Division
            le.attributes['PostClearingCCPProvidesNetting'] = 'T'
            le.attributes['PostClearingCCPNotifications'] = 'T'
            le.attributes['ClearingPackageTradeOptIn'] = 'T'
            le.attributes['ClearingPackageTradeOptIn'] = 'T'

    users = {'sender': 'bankAdapi1',
             'receiver': 'bankBdapi1',
             'cb': 'bankCdapi1',
             'chA': 'clearinghouseAch1',
             'chB': 'clearinghouseBch1',
             "brokerA": "brokerAbr1",
             "brokerB": "brokerBbr1",
             'receiver_eu': 'enduserAeut1'
             }


    users_config = {
        'num_banks_le': 2,
        'num_chs_le': 2,
        'mcas': ['All'],
        'participant_attributes': {'AllowsActionOnClearedTrade': 'Both',
                                   'ClientClearingWorkflow': 'BilateralBrokerHidden','Trade.Strategy': 'T', 'Receive.Strategy': 'T'},
        'permissions': ['PostClearing.Cancel', 'PostClearing.AmendBilateralData', 'ReportingAll.Edit.ClearingFields',
                        'NonDeliverable', 'Trades.AmendUnilateralData', 'Clear',
                        'BreakOverride.Enter', 'NonDeliverable', 'Trade.AffirmAllocations', 'Trade.ZeroCouponIRS',
                        'Trade.Exercise', 'OneStepPhysicalExercise'],
        'attributes': {'IndependentAmount': 'T'},
        'overrideLEs': setClearingLEAttributes,
        'exclude_from_ch_membership': {'BKLEA2': ['CHLEA1', 'CHLEB1', 'CHLEA2', 'CHLEB2'],
                                       'BKLEB2': ['CHLEA1', 'CHLEB1', 'CHLEA2', 'CHLEB2']},
        'AddClearingBrokerMappings': ({'bic_le': 'BKLEA2',
                                       'bic_cb': 'BKLEC1',
                                       'bic_chs': ['CHLEA1', 'CHLEA2',
                                                   'CHLEB1', 'CHLEB2']},
                                      {'bic_le': 'BKLEB2',
                                       'bic_cb': 'BKLEC2',
                                       'bic_chs': ['CHLEA1', 'CHLEA2',
                                                   'CHLEB1', 'CHLEB2']})
    }

    def setUp(self):
        self.sender = self.tc_web_logged_on(self.users['sender'])
        self.sender.add_columns_to_folder('Brokered Deals', 'Broker ID')
        self.sender.add_columns_to_folder('Active Deals', 'Contract State', 'Trade ID', 'Broker ID')
        self.sender.add_columns_to_folder('Blotter', 'Contract State', 'Trade ID', 'Booking State', 'Version', 'Broker Trade ID')
        self.sender.add_columns_to_folder('Blotter', 'Contract State', 'Trade ID', 'Booking State', 'Version',
                                          'Broker Trade ID')
        self.receiver = self.tc_web_logged_on(self.users['receiver'])
        self.receiver.add_columns_to_folder('Brokered Deals', 'Broker ID')
        self.receiver.add_columns_to_folder('Active Deals', 'Contract State', 'Trade ID', 'Broker ID')
        self.receiver.add_columns_to_folder('Blotter', 'Contract State', 'Trade ID', 'Booking State', 'Version',
                                          'Broker Trade ID')
        self.receiver.add_columns_to_folder('Blotter', 'Contract State', 'Trade ID', 'Booking State', 'Version',
                                          'Broker Trade ID')

        self.broker = self.broker_user_logged_on(self.users['brokerA'])
        self.broker.add_columns_to_folder('Active Deals', 'Broker ID')
        # self.broker.add_columns_to_folder('Results', 'Trade ID', 'Contract State', 'Deal Date', 'Deal Status')

        self.receiver_eu = self.end_user_logged_on(self.users['receiver_eu'])

        string_values = "SEF Test, Trade ID, Allocation Trade ID(1), Allocation Trade ID(2)" + ',' + "\n"
        if not os.path.isfile('SEF_Regression.csv'):
            with open('SEF_Regression.csv', 'a') as file:
                file.write(string_values)
        else:
            with open('SEF_Regression.csv', 'w') as file:
                file.write(string_values)

    def tearDown(self):
        TestClearingWorkflows.string_value = TestClearingWorkflows.string_values
        with open('SEF_Regression.csv','a') as file:
            file.write(TestClearingWorkflows.string_value)

    def test_d2c_trade_with_allocation_split_trade_id_for_cme_le_workflow(self):
        """MWDEV-57498 SEF DCO Connector CME Rates Regression pack - Test 1"""

        TestClearingWorkflows.string_values = ''
        trade = AddressedClearingTrade('test/trades/IRS_Clearing.txt', self.sender.le.name, self.receiver_eu.le.name,
                                       ch_le='CMEClearingHouseLegalEntity1')
        clearing_house =  trade.get('LFDT', 'Clearing', 'Intended Clearing House')

        # creation of new client clearing deal
        dvh = self.sender.compose('clientclearing', self.receiver_eu.participant.name, self.receiver_eu.user.long_name,
                                  trade.json(), ch=clearing_house)

        self.sender.allocation_allocated_true(dvh)
        self.sender.allocation_add_row(dvh)
        self.sender.allocation_set_value(dvh, 'ACB', 1, "Not'l %", 40)

        grid = self.sender.compose_window_grid(dvh, 'LFDT', 'Allocation', 'Allocation Grid ACB')
        self.assertEqual(grid.displayed_value(0, "Not'l %"), '60.00')
        self.assertEqual(grid.displayed_value(1, "Not'l %"), '40.00')
        # Affirming the deal
        self.sender.compose_trade_action_affirm(dvh)

        row = self.sender.wait_for_row('Active Deals', Row(dvh=dvh))
        trade_id = row.trade_id()

        row = self.receiver_eu.pickup_new_trade_id(trade_id)
        # Providing fund LE and clearing broker mappings
        self.receiver_eu.allocation_set_value(row.dvh, 'EU CB', 0, "Fund", '0967eulegalentityA1')
        self.receiver_eu.allocation_set_value(row.dvh, 'EU CB', 1, "Fund", '0967eulegalentityA1')
        self.receiver_eu.allocation_set_value(row.dvh, 'EU CB', 0, "Clearing Broker", '0967bklegalentityC1')
        self.receiver_eu.allocation_set_value(row.dvh, 'EU CB', 1, "Clearing Broker", '0967bklegalentityC1')
        self.receiver_eu._post_actions_affirm_dvh(row.dvh)
        # Deal will be auto-released from end user side
        self.sender.release_new_trade_id(trade_id)

        allocation_ids = self.sender.get_pending_clearing_allocation_ids(trade_id, 2)

        results = self.sender.blotter_search('Trade ID|is|{t}'.format(t=trade_id))
        self.assertEqual(len(results.rows), 2)
        self.assertEqual(results.rows[0].values['Version'], '2')
        self.assertEqual(results.rows[0].values['Version'], '2')
        self.assertEqual(results.rows[0].values['Booking State'], 'Released')
        self.assertEqual(results.rows[0].values['Contract State'], 'Allocated')

        self.assertEqual(results.rows[1].values['Version'], '1')
        self.assertEqual(results.rows[1].values['Booking State'], 'Released')
        self.assertEqual(results.rows[1].values['Contract State'], 'New')
        print "allocstion ids",allocation_ids

        # Verifying new generated Associated trade IDs
        results = self.sender.wait_for_blotter_search('Trade ID|is Associated Trade ID|{t}'.format(t=allocation_ids[0]),
                                                      Row(values={'Version': '1'}))
        self.assertEqual(results.rows[0].values['Booking State'], 'Released')
        self.assertEqual(results.rows[0].values['Contract State'], 'New-Clearing')

        # results = self.receiver_eu.wait_for_blotter_search('Trade ID|is Associated Trade ID|{t}'.format(t=allocation_ids[1]),
        #                                                  Row(values = {'Version':'1'}))
        # self.assertEqual(results.rows[0].values['Booking State'], 'Released')
        # self.assertEqual(results.rows[0].values['Contract State'], 'New-Clearing')

        TestClearingWorkflows.string_values = 'Test_1' + ',' + trade_id + ',' + allocation_ids[0] + ',' + allocation_ids[1] + '\n'
        print TestClearingWorkflows.string_values

    def test01_package_trade_broker_cme_workflow(self):
        """MWDEV-57507 SEF DCO Manual Regression Pack : MWDEV-54090_D2D_IRS_DealGetClearingXML"""

        TestClearingWorkflows.string_values = ''
        # Creating trade data for IRS trade
        trade_1 = AddressedBrokerTrade('test/trades/IRS_Broker_SEF_Clearing_Auto_Processed.txt', self.receiver_eu.le.name, self.sender.le.name )

        # Creating trade data for FRA trade
        trade_2 = AddressedBrokerTrade('test/trades/IRS_Broker.txt', self.receiver_eu.le.name, self.sender.le.name)

        broker_id_1 = datetime.datetime.now().strftime("%Y-%m-%d%H:%M:%S") + "1"
        broker_id_2 = datetime.datetime.now().strftime("%Y-%m-%d%H:%M:%S") + "2"

        # Appending package trade details
        trade_1.update("LFDT", "Broker Internal Data", "Private Internal Trade ID", broker_id_1)
        trade_1.append("LFDT", "Broker Processing", "Intended Clearing House", "CMEClearingHouseLegalEntity1")
        trade_1.append("LFDT", "Main", "Package Namespace", broker_id_1)
        trade_1.append("LFDT", "Main", "Package Id", broker_id_1)
        trade_1.append("LFDT", "Main", "Total Number of Children", "2")
        print trade_1.json()

        # trade_2.append()
        trade_2.update("LFDT", "Broker Internal Data", "Private Internal Trade ID", broker_id_2)
        trade_2.append("LFDT", "Broker Processing", "Intended Clearing House", "CMEClearingHouseLegalEntity1")
        trade_2.append("LFDT", "Main", "Package Namespace", broker_id_1)
        trade_2.append("LFDT", "Main", "Package Id", broker_id_1)
        trade_2.append("LFDT", "Main", "Total Number of Children", "2")

        # Getting Broker ID
        broker_id_1 = trade_1.get_broker_internal_trade_id()
        broker_id_2 = trade_2.get_broker_internal_trade_id()
        self.broker.composed_brokered_trade_dvh('direct',
                                        self.sender.participant.name,
                                        self.sender.user.long_name,
                                        self.receiver_eu.participant.name,
                                        self.receiver_eu.user.long_name,
                                        trade_1.json())
        broker_row = self.broker.wait_for_row('Active Deals', SubmittedBroker(broker_id_1))
        broker_trade_id_1 = broker_row.trade_id()
        self.sender.wait_for_row('Brokered Deals', NewBroker1(broker_trade_id_1))
        self.receiver_eu.wait_for_row('Brokered Deals', NewBroker1(broker_trade_id_1))

        # create a package trade
        self.broker.composed_brokered_trade_dvh('direct',
                                                 self.sender.participant.name,
                                                 self.sender.user.long_name,
                                                 self.receiver_eu.participant.name,
                                                 self.receiver_eu.user.long_name,
                                                 trade_2.json())
        broker_row = self.broker.wait_for_row('Active Deals', SubmittedBroker(broker_id_1))
        broker_trade_id_2 = broker_row.trade_id()
        print "broker_2", broker_trade_id_2
        self.sender.wait_for_row('Brokered Deals', NewBroker1(broker_trade_id_2))
        self.receiver_eu.wait_for_row('Brokered Deals', NewBroker1(broker_trade_id_2))
        self.sender.get_notifications()
        self.receiver.get_notifications()

        # Writing into csv file
        TestClearingWorkflows.string_values = 'Package Trade 1 & 2' + ',' + '' + ',' + broker_trade_id_1 + ',' + broker_trade_id_2 + '\n'
        print TestClearingWorkflows.string_values


    def test01_cme_direct_without_allocation_workflow(self):
        """MWDEV-57638"""

        TestClearingWorkflows.string_values = ''
        trade = AddressedClearingTrade('test/trades/IRS_Clearing.txt', self.sender.le.name, self.receiver_eu.le.name,
                                       ch_le='CMEClearingHouseLegalEntity1')
        clearing_house = trade.get('LFDT', 'Clearing', 'Intended Clearing House')

        # creation of new client clearing deal
        dvh = self.sender.compose('clientclearing', self.receiver_eu.participant.name, self.receiver_eu.user.long_name,
                                  trade.json(), ch=clearing_house)
        # Affirming the deal
        self.sender.compose_trade_action_affirm(dvh)

        row = self.sender.wait_for_row('Active Deals', Row(dvh=dvh))
        trade_id = row.trade_id()
        print trade_id
        # Writing into csv file
        TestClearingWorkflows.string_values = 'Test_3' + ',' + '' + ',' + trade_id + '\n'
        print TestClearingWorkflows.string_values

if __name__ == '__main__':
    TestProgramEx()