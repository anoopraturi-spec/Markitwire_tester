from pyrest.api import TestCase, released_trade_id
from pyrest.tc_web_client.row import Row, Amended
from pyrest.trade_data import AddressedTrade, AddressedClearingTrade
from test_common import TestProgramEx
import os
import time


class TestClearingWorkflows(TestCase):
    community_id = 921
    community_has_manual_setup = True

    def setClearingLEAttributes(le):
        if le.bic.endswith(('CHLEB1', 'CHLEB2')):
            # Trade Division
            le.attributes['PostClearingCCPProvidesNetting'] = 'T'
            le.attributes['PostClearingCCPNotifications'] = 'T'

    users = {'sender': 'bankAdapi1',
             'receiver': 'bankBdapi1',
             'cb': 'bankCdapi1',
             'chA': 'CME_user1',
             'chB': 'clearinghouseBch1',  # supports Trade Division
             "brokerA": "brokerAbr1",
             # "brokerB": "brokerBbr1",
             'receiver_eu': 'enduserAeut1'
             }

    users_config = {
        'num_banks_le': 2,
        'num_chs_le': 2,
        'mcas': ['All'],
        'participant_attributes': {'AllowsActionOnClearedTrade': 'Both',
                                   'ClientClearingWorkflow': 'BilateralBrokerHidden',},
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
        self.broker.add_columns_to_folder('Results', 'Trade ID', 'Contract State', 'Deal Date', 'Deal Status')

        #self.receiver_eu = self.end_user_logged_on(self.users['receiver_eu'])

        if not os.path.isfile('SEF_Regression.csv'):
            string_values = "SEF Test, Trade ID, Allocation Trade ID(1), Allocation Trade ID(2)"+','+"\n"
            with open('SEF_Regression.csv', 'a') as file:
                file.write(string_values)

    def tearDown(self):
        TestClearingWorkflows.string_value = TestClearingWorkflows.string_values
        with open('SEF_Regression.csv','a') as file:
            file.write(TestClearingWorkflows.string_value)
            file.close()

    def test01_sef_regression_mandatory_clrearing_on_physical_exercise_lch_workflow(self):
        """MWDEV-57495 Tests under SEF DCO Manual Regression To be Automated"""

        trade = AddressedTrade('test/trades/Swaption_HKD.txt', self.sender.le.name, self.receiver.le.name)
        trade.update('Template Selection', 'Main', 'Currency', 'USD')
        trade_id = released_trade_id('direct', self.sender, self.receiver, trade.json())
        print trade_id

        # Performing Physical Exercise
        dvh = self.sender.compose_pte_exercise(trade_id, self.receiver, [])
        self.sender.compose_trade_action_affirm(dvh)
        self.receiver.pickup_exercised_physical_trade_id(trade_id)
        self.receiver.affirm_picked_up_exercised_physical_trade_id(trade_id)
        self.sender.release_exercised_physical_trade_id(trade_id)
        self.receiver.release_exercised_physical_trade_id(trade_id)

        # Finding a trade in blotter & get and check new IRS trade
        time.sleep(10)
        results = self.sender.blotter_search('Activity Date|today~' +
                                             'Contract State|New~' +
                                             'Product Type|IRS~' +
                                             'Trader|{trader}'.format(trader=self.sender.user.long_name))
        found_trades = [row['Trade ID'] for row in results.get_rows() if row['Trade ID'] > trade_id]
        assert len(found_trades) == 1
        row = results.get_rows_by_trade_id(found_trades[0])
        self.assertEqual(row.values['Booking State'], 'Released')

        self.sender.get_deal_details(row.dvh, 'Blotter')

        mandatory_clearing = self.sender.deal_details_control(row.dvh, 'LFDT', 'Clearing', 'Mandatory Clearing View').v
        self.assertEqual(mandatory_clearing, 'ESMA')

        self.assertEqual(self.sender.deal_details_control(row.dvh, 'LFDT', 'Processing', 'Parent Application ID').v,
                         trade_id)
        TestClearingWorkflows.string_values = 'Test_Physical Exercise_Swaption' + ',' + trade_id + ',' + '\n'


if __name__ == '__main__':
    TestProgramEx()
