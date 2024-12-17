from test_common import gen_curried_tests, make_test_cases
from pyrest.trade_data import AddressedTrade, AddressedPrimeBrokerTrade, AddressedBrokerTrade
from pyrest.api import TestCase, released_trade_id, composed_trade_id, released_biamended_deal, resubmit_brokered_trade
from test_common import TestProgramEx,user_type_tag, product_tag, interface_tag, workflow_tag, complex_trade_tag, disabled
from pyrest.tc_web_client.row import Row, New, DoneNew, SubmittedReceiverReply,PickedUp, Submitted,\
        Connected, PulledRevise, PulledReviseReceiver, DealPulled, Allocated,NewNovated, Novated, \
        PrimeBrokered, SubmittedPrimeBrokeredDeal, DoneNewPrimeBrokered, AgreedPrimeBrokered, \
        PrimeBrokeredIntermediary, PrimeBrokeredSender, PrimeBrokeredAffirmed, PrimeBrokeredIntermediateDeal, \
        IntermediaryAcceptAffirm, NewBroker, SubmittedBroker, WithdrawnByBroker
import random
import time

class Test_LEI_PLI(TestCase):
    community_id = 902

    users = {
        'sender': 'bankAdapi1',
        'receiver': 'bankBdapi1',
        'incoming': 'bankCdapi1',
        'intermediary': 'bankDdapi1',
        'broker': 'brokerAbr1'
    }

    users_config = {'mcas': ['All'],
                    'permissions': ['BreakOverride.Enter', 'NonDeliverable', 'Trade.AffirmAllocations',
                                    'Trade.ZeroCouponIRS', 'Trade.Exercise', 'OneStepPhysicalExercise'],
                    'attributes': {'IndependentAmount': 'T'},
                    'participant_attributes': {'Trade.Strategy': 'T', 'Receive.Strategy': 'T'}}

    def setUp(self):
        self.sender = self.tc_web_logged_on(self.users['sender'])
        self.sender.add_columns_to_folder('Active Deals', 'Contract State', 'Message')
        self.sender.add_columns_to_folder('Brokered Deals', 'Broker ID')
        self.sender.add_columns_to_folder('Blotter', 'Trade ID', 'Booking State', 'Contract State',
                                          'Version', 'Notional')

        self.receiver = self.tc_web_logged_on(self.users['receiver'])
        self.receiver.add_columns_to_folder('Direct Deals', 'Contract State')
        self.receiver.add_columns_to_folder('Active Deals', 'Contract State', 'Message')
        self.receiver.add_columns_to_folder('Brokered Deals', 'Broker ID')
        self.receiver.add_columns_to_folder('Intermediated Deals', 'Description', 'Message', 'Contract State')
        self.receiver.add_columns_to_folder('Blotter', 'Trade ID', 'Booking State', 'Contract State',
                                          'Version', 'Notional')
        self.incoming = self.tc_web_logged_on(self.users['incoming'])
        self.incoming.add_columns_to_folder('Direct Deals', 'Contract State')
        self.incoming.add_columns_to_folder('Active Deals', 'Contract State', 'Message')
        self.incoming.add_columns_to_folder('Blotter', 'Trade ID', 'Booking State', 'Contract State',
                                          'Version', 'Notional')
        self.intermediary = self.tc_web_logged_on(self.users['intermediary'])
        self.intermediary.add_columns_to_folder('Direct Deals', 'Contract State')
        self.intermediary.add_columns_to_folder('Active Deals', 'Contract State', 'Message')
        self.intermediary.add_columns_to_folder('Intermediated Deals', 'Description', 'Message', 'Contract State')
        self.intermediary.add_columns_to_folder('Blotter', 'Trade ID', 'Booking State', 'Contract State',
                                          'Version', 'Notional')
        self.broker = self.broker_user_logged_on(self.users['broker'])
        self.broker.add_columns_to_folder('Active Deals', 'Broker ID')
        self.broker.add_columns_to_folder('Results', 'Trade ID', 'Contract State', 'Deal Date', 'Deal Status')

    @product_tag("CapFloor","Cross Currency Basis Swap","Cross Currency IRS","OIS","Single Currency Basis Swap","FRA",\
    "Single Currency Interest Rate Swap","Swaption","Equity Index Option","Equity Share Option","Equity Index Variance Swap")
    @interface_tag("TC_Web")
    @workflow_tag('Biamend', 'Uniamend')
    @user_type_tag("Dealer")
    @complex_trade_tag()
    @gen_curried_tests(trade=['test/trades/IRS.txt',
                              'test/trades/CCIRS.txt',
                              'test/trades/CCBS.txt',
                              'test/trades/FRA.txt',
                              'test/trades/OIS.txt',
                              'test/trades/CapFloor.txt',
                              'test/trades/BasisSwap.txt',
                              'test/trades/Swaption.txt',
                              'test/trades/EIO.txt',
                              'test/trades/ESO.txt',
                              'test/trades/EIVS.txt'
                             ])
    def testNewDeals_Uni_BiAmend(self, trade):
        """submit deals for all asset class and take to released state with LEI and PLI Values, Uni Amend and
           and update the values, Bi amend and change any field and make sure that value of both LEI and PLI
           gets carried over."""

        trade = AddressedTrade(trade, self.sender.le.name, self.receiver.le.name).json()

        dvh = self.sender.compose('direct', self.receiver.participant.name, self.receiver.user.long_name, trade)

        ## GUI005
        ## Check LEI field is editable and defaulted to blank for sender and update it with 20 Char value
        self.assertEqual(self.sender.compose_window_control(dvh, 'LFDT', 'Party Identifier', 'LEI Value').e, True)
        self.assertEqual(self.sender.compose_window_control(dvh, 'LFDT', 'Party Identifier', 'LEI Value').v, '')
        self.sender.patch_trade_control(dvh, 'LFDT', 'Party Identifier', 'LEI Value', 'abcdefghijk123456789')
#       self.sender.patch_trade_control(dvh, 'LFDT', 'Party Identifier', 'PLI Value', 'a2')

        # Check Complex Trade Field behaviour and setters
        self.assertEqual(self.sender.compose_window_control(dvh, 'LFDT', 'DF Reporting', 'Complex Price CCY').e, False)
        self.sender.patch_trade_control(dvh, 'LFDT', 'DF Reporting', 'Complex Price Nota', 'Price')
        self.assertEqual(self.sender.compose_window_control(dvh, 'LFDT', 'DF Reporting', 'Complex Price CCY').e, True)
        self.sender.patch_trade_control(dvh, 'LFDT', 'DF Reporting', 'Complex Price', '523.567483787489')
        self.sender.patch_trade_control(dvh, 'LFDT', 'DF Reporting', 'Complex Price CCY', 'USD')
        self.sender.patch_trade_control(dvh, 'LFDT', 'DF Reporting', 'Complex Price Nota', 'BasisPoints')
        self.assertEqual(self.sender.compose_window_control(dvh, 'LFDT', 'DF Reporting', 'Complex Price CCY').v, "")
        self.sender.patch_trade_control(dvh, 'LFDT', 'DF Reporting', 'Complex Price Nota', 'Price')
        self.sender.patch_trade_control(dvh, 'LFDT', 'DF Reporting', 'Complex Price CCY', 'GBP')
        self.sender.patch_trade_control(dvh, 'LFDT', 'DF Reporting', 'Complex Trade ID', 'TESTCTID12345')

        self.sender.compose_trade_action_affirm(dvh)
        row = self.sender.wait_for_row("Active Deals", Row(dvh=dvh))
        trade_id = row.trade_id()

        row = self.receiver.wait_for_row('Direct Deals', New(trade_id))

        response = self.receiver._post_actions_pickup_dvh(row.dvh)

        self.receiver.wait_until_row_is_removed('Direct Deals', PickedUp(trade_id))

        row = self.receiver.wait_for_row('Active Deals', PickedUp(trade_id))

        ## GUI005
        ## Check LEI is defaulted to Blank for receiver
        self.assertEqual(self.receiver.compose_window_control(row.dvh, 'LFDT', 'Party Identifier', 'LEI Value').v, '')
        self.receiver.patch_trade_control(row.dvh, 'LFDT', 'Party Identifier', 'LEI Value', 'receiverSetLEI123456')
#       self.receiver.patch_trade_control(row.dvh, 'LFDT', 'Party Identifier', 'PLI Value', 'b2')

        self.receiver._post_actions_affirm_dvh(row.dvh)
        self.receiver.release_new_trade_id(trade_id)
        self.sender.release_new_trade_id(trade_id)

        results = self.sender.blotter_search('Trade ID|is|{t}'.format(t=trade_id))
        row = results.get_rows_by_trade_id(trade_id)

        self.assertEqual(self.sender.compose_window_control(row.dvh, 'LFDT', 'Party Identifier', 'LEI Value').v, 'abcdefghijk123456789')
#       self.assertEqual(self.sender.compose_window_control(row.dvh, 'LFDT', 'Party Identifier', 'PLI Value').v, 'a2')
        self.assertEqual(self.sender.compose_window_control(row.dvh, 'LFDT', 'DF Reporting', 'Complex Trade ID').v, 'TESTCTID12345')
        self.assertEqual(self.sender.compose_window_control(row.dvh, 'LFDT', 'DF Reporting', 'Complex Price').v, '523.567484')
        self.assertEqual(self.sender.compose_window_control(row.dvh, 'LFDT', 'DF Reporting', 'Complex Price Nota').v, 'Price')
        self.assertEqual(self.sender.compose_window_control(row.dvh, 'LFDT', 'DF Reporting', 'Complex Price CCY').v, 'GBP')

        results = self.receiver.blotter_search('Trade ID|is|{t}'.format(t=trade_id))
        row = results.get_rows_by_trade_id(trade_id)

        self.assertEqual(self.receiver.compose_window_control(row.dvh, 'LFDT', 'Party Identifier', 'LEI Value').v, 'receiverSetLEI123456')
#       self.assertEqual(self.receiver.compose_window_control(row.dvh, 'LFDT', 'Party Identifier', 'PLI Value').v, 'b2')

        sender_value = [
            {"page": "Party Identifier", "field": "LEI Value", "value": "senderSetNewLEI12345"},
            {"page": "DF Reporting", "field": "Complex Trade ID", "value": "TESTCTID23456"},
            {"page": "DF Reporting", "field": "Complex Price", "value": "5000.1234"},
#           {"page": "Party Identifier", "field": "PLI Value", "value": "123abc"}
        ]

        receiver_value = [
            {"page": "Party Identifier", "field": "LEI Value", "value": "receiverSetNewLEI123"},
            {"page": "DF Reporting", "field": "Complex Trade ID", "value": "RECCTID23456"},
            {"page": "DF Reporting", "field": "Complex Price", "value": "5200.1234"},
#           {"page": "Party Identifier", "field": "PLI Value", "value": "456def"}
        ]

        # Sender Uniamends and sets LEI and PLI for Cpty
        self.sender.compose_pte_uniamend(trade_id, sender_value)

        results = self.sender.blotter_search('Trade ID|is|{t}'.format(t=trade_id))
        row = results.get_rows_by_trade_id(trade_id)

        self.assertEqual(self.sender.compose_window_control(row.dvh, 'LFDT', 'Party Identifier', 'LEI Value').v, 'senderSetNewLEI12345')
#       self.assertEqual(self.sender.compose_window_control(row.dvh, 'LFDT', 'Party Identifier', 'PLI Value').v, '123abc')
        self.assertEqual(self.sender.compose_window_control(row.dvh, 'LFDT', 'DF Reporting', 'Complex Trade ID').v, 'TESTCTID23456')
        self.assertEqual(self.sender.compose_window_control(row.dvh, 'LFDT', 'DF Reporting', 'Complex Price').v, "5,000.123400")
        self.assertEqual(self.sender.compose_window_control(row.dvh, 'LFDT', 'DF Reporting', 'Complex Price Nota').v, 'Price')
        self.assertEqual(self.sender.compose_window_control(row.dvh, 'LFDT', 'DF Reporting', 'Complex Price CCY').v, 'GBP')

        # Receiver Uniamends and sets LEI and PLI for Cpty
        self.receiver.compose_pte_uniamend(trade_id, receiver_value)

        results = self.receiver.blotter_search('Trade ID|is|{t}'.format(t=trade_id))
        row = results.get_rows_by_trade_id(trade_id)

        self.assertEqual(self.receiver.compose_window_control(row.dvh, 'LFDT', 'Party Identifier', 'LEI Value').v, 'receiverSetNewLEI123')
#       self.assertEqual(self.receiver.compose_window_control(row.dvh, 'LFDT', 'Party Identifier', 'PLI Value').v, '456def')

        #BiAmend the trade
        values = [
            {
                'page': 'Main',
                'field': 'Trade Date',
                'value': '26 Jul 2016'
            }
        ]

        released_biamended_deal(self.sender, self.receiver, trade_id, 1, 'Amendment', values)

        results = self.sender.blotter_search('Trade ID|is|{t}'.format(t=trade_id))
        row = results.get_rows_by_trade_id(trade_id)

        self.assertEqual(self.sender.compose_window_control(row.dvh, 'LFDT', 'Party Identifier', 'LEI Value').v, 'senderSetNewLEI12345')
#       self.assertEqual(self.sender.compose_window_control(row.dvh, 'LFDT', 'Party Identifier', 'PLI Value').v, '123abc')

        results = self.receiver.blotter_search('Trade ID|is|{t}'.format(t=trade_id))
        row = results.get_rows_by_trade_id(trade_id)

        self.assertEqual(self.receiver.compose_window_control(row.dvh, 'LFDT', 'Party Identifier', 'LEI Value').v, 'receiverSetNewLEI123')
#       self.assertEqual(self.receiver.compose_window_control(row.dvh, 'LFDT', 'Party Identifier', 'PLI Value').v, '456def')
        self.assertEqual(self.receiver.compose_window_control(row.dvh, 'LFDT', 'DF Reporting', 'Complex Trade ID').v, 'RECCTID23456')
        self.assertEqual(self.receiver.compose_window_control(row.dvh, 'LFDT', 'DF Reporting', 'Complex Price').v, '5,200.123400')
        self.assertEqual(self.receiver.compose_window_control(row.dvh, 'LFDT', 'DF Reporting', 'Complex Price Nota').v, '')
        self.assertEqual(self.receiver.compose_window_control(row.dvh, 'LFDT', 'DF Reporting', 'Complex Price CCY').v, '')


    @product_tag("CapFloor","Cross Currency Basis Swap","Cross Currency IRS","OIS","Single Currency Basis Swap","FRA",\
    "Single Currency Interest Rate Swap","Swaption","Equity Index Option","Equity Share Option","Equity Index Variance Swap",\
    "Equity Share Swap","Equity Index Swap","CDS Index","CDS Index Swaption","CDS Master","CDS Matrix")
    @interface_tag("TC_Web")
    @workflow_tag('1 step allocation', 'Allocation')
    @user_type_tag("Dealer")
    @gen_curried_tests(case=make_test_cases(
        fields=['trade', 'asset_class'],
        cases=[
                ('test/trades/IRS.txt', 'Rates'),
                ('test/trades/CCIRS.txt', 'Rates'),
                ('test/trades/CCBS.txt', 'Rates'),
                ('test/trades/FRA.txt', 'Rates'),
                ('test/trades/OIS.txt', 'Rates'),
                ('test/trades/CapFloor.txt', 'Rates'),
                ('test/trades/BasisSwap.txt', 'Rates'),
                ('test/trades/Swaption.txt', 'Rates'),
                ('test/trades/EIO.txt', 'Equity'),
                ('test/trades/ESO.txt', 'Equity'),
                ('test/trades/EIVS.txt', 'Equity'),
                ('test/trades/ESS.txt', 'Equity'),
                ('test/trades/EIS.txt', 'Equity'),
                ('test/trades/CDSIndex.txt', 'Credit'),
                ('test/trades/CDSIndexSwaption.txt', 'Credit'),
                ('test/trades/CDSMaster.txt', 'Credit'),
                ('test/trades/CDSMatrix.txt', 'Credit'),
            ]
        )
    )
    def test_value_not_carried_over_on_allocation(self, case):
        """Test that value is carried over on Allocating the trade"""

        trade, asset_class = case.trade, case.asset_class

        trade = AddressedTrade(trade, self.sender.le.name, self.receiver.le.name).json()

        dvh = self.sender.compose('direct', self.receiver.participant.name, self.receiver.user.long_name, trade)

        self.sender.patch_trade_control(dvh, 'LFDT', 'Party Identifier', 'LEI Value', 'senderSetLEI12345678')
        self.sender.patch_trade_control(dvh, 'LFDT', 'DF Reporting', 'Complex Price Nota', 'Price')
        self.sender.patch_trade_control(dvh, 'LFDT', 'DF Reporting', 'Complex Price', '1234')
        self.sender.patch_trade_control(dvh, 'LFDT', 'DF Reporting', 'Complex Price CCY', 'GBP')
        self.sender.patch_trade_control(dvh, 'LFDT', 'DF Reporting', 'Complex Trade ID', 'TESTCTID12345')
        if asset_class == "Equity":
            self.sender.patch_trade_control(dvh, 'LFDT', 'Independent Amount / Allocation', 'Allocated', 'true')
            self.sender.patch_trade_control(dvh, 'LFDT', 'Independent Amount / Allocation', 'Add Row', '_button_clicked_')
            self.sender.patch_trade_control(dvh, 'LFDT', 'Independent Amount / Allocation', 'Allocation Grid A', '2:1:40')
        else:
            self.sender.patch_trade_control(dvh, 'LFDT', 'Allocation', 'Allocated', 'true')
            self.sender.patch_trade_control(dvh, 'LFDT', 'Allocation', 'Add Row', '_button_clicked_')
            self.sender.patch_trade_control(dvh, 'LFDT', 'Allocation', 'Allocation Grid A', '2:1:40')

        self.sender.compose_trade_action_affirm(dvh)
        row = self.sender.wait_for_row("Active Deals", Row(dvh=dvh))
        trade_id = row.trade_id()

        row = self.receiver.wait_for_row('Direct Deals', New(trade_id))

        response = self.receiver._post_actions_pickup_dvh(row.dvh)

        self.receiver.wait_until_row_is_removed('Direct Deals', PickedUp(trade_id))

        row = self.receiver.wait_for_row('Active Deals', PickedUp(trade_id))

        self.receiver.patch_trade_control(row.dvh, 'LFDT', 'Party Identifier', 'LEI Value', 'receiverSetLEI123456')

        self.receiver._post_actions_affirm_dvh(row.dvh)
        self.receiver.release_new_trade_id(trade_id)
        self.sender.release_new_trade_id(trade_id)

        search = 'Trade ID|is in the list|{t}~Contract State|Allocated~Booking State|is|Released'.format(t=trade_id)

        results = self.sender.wait_for_blotter_search(search, Allocated(trade_id))

        allocation_ids = self.sender.get_released_allocation_ids(trade_id, 2)

        results = self.sender.blotter_search('Trade ID|is|{t}'.format(t=allocation_ids[0]))
        row = results.get_rows_by_trade_id(allocation_ids[0])

        self.assertEqual(self.sender.compose_window_control(row.dvh, 'LFDT', 'Party Identifier', 'LEI Value').v, '')
        if "CapFloor" in case.trade:
            self.assertEqual(self.sender.compose_window_control(row.dvh, 'LFDT', 'DF Reporting', 'Complex Trade ID').v, 'MARKITWIRE' + allocation_ids[0])
        else:
            self.assertEqual(self.sender.compose_window_control(row.dvh, 'LFDT', 'DF Reporting', 'Complex Trade ID').v, '')
        self.assertEqual(self.sender.compose_window_control(row.dvh, 'LFDT', 'DF Reporting', 'Complex Price Nota').v, '')
        self.assertEqual(self.sender.compose_window_control(row.dvh, 'LFDT', 'DF Reporting', 'Complex Price').v, '')
        self.assertEqual(self.sender.compose_window_control(row.dvh, 'LFDT', 'DF Reporting', 'Complex Price CCY').v, '')

        results = self.receiver.blotter_search('Trade ID|is|{t}'.format(t=allocation_ids[1]))
        row = results.get_rows_by_trade_id(allocation_ids[1])

        self.assertEqual(self.receiver.compose_window_control(row.dvh, 'LFDT', 'Party Identifier', 'LEI Value').v, '')
        self.assertEqual(self.receiver.compose_window_control(row.dvh, 'LFDT', 'DF Reporting', 'Complex Price').v, '')

    @product_tag("Cross Currency Basis Swap","Cross Currency IRS","OIS","Single Currency Basis Swap","FRA",\
    "Single Currency Interest Rate Swap","Swaption","Equity Index Option","Equity Share Option")
    @interface_tag("TC_Web")
    @workflow_tag('Novation')
    @user_type_tag("Dealer")
    @complex_trade_tag()
    @gen_curried_tests(case=make_test_cases(
        fields=['trade', 'asset_class'],
        cases=[
                ('test/trades/IRS.txt', 'Rates'),
                ('test/trades/CCIRS.txt', 'Rates'),
                ('test/trades/CCBS.txt', 'Rates'),
                ('test/trades/FRA.txt', 'Rates'),
                ('test/trades/OIS.txt', 'Rates'),
                ('test/trades/BasisSwap.txt', 'Rates'),
                ('test/trades/Swaption.txt', 'Rates'),
              # ('test/trades/EIO.txt','EquityOption'),
              # ('test/trades/ESO.txt','EquityOption'),
                ('test/trades/EIVS.txt','EquityInVaSw'),
              # ('test/trades/ESS.txt','EquitySwap'),
              # ('test/trades/EIS.txt','EquitySwap'),
            ]
        ),
        novation_type=["Full","Partial"]
    )
    def test_novation(self, case, novation_type):

        trade, asset_class = case.trade, case.asset_class

        trade = AddressedTrade(trade, self.sender.le.name, self.receiver.le.name).json()

        dvh = self.sender.compose('direct', self.receiver.participant.name, self.receiver.user.long_name, trade)

        self.sender.patch_trade_control(dvh, 'LFDT', 'Party Identifier', 'LEI Value', 'oldTradeSenderSetLEI')
#       self.sender.patch_trade_control(dvh, 'LFDT', 'Party Identifier', 'PLI Value', 'old1')
        self.sender.patch_trade_control(dvh, 'LFDT', 'DF Reporting', 'Complex Price Nota', 'Price')
        self.sender.patch_trade_control(dvh, 'LFDT', 'DF Reporting', 'Complex Price', '1234')
        self.sender.patch_trade_control(dvh, 'LFDT', 'DF Reporting', 'Complex Price CCY', 'GBP')
        self.sender.patch_trade_control(dvh, 'LFDT', 'DF Reporting', 'Complex Trade ID', 'NOVSCTID12345')
        self.sender.compose_trade_action_affirm(dvh)
        row = self.sender.wait_for_row("Active Deals", Row(dvh=dvh))
        trade_id = row.trade_id()

        row = self.receiver.wait_for_row('Direct Deals', New(trade_id))

        response = self.receiver._post_actions_pickup_dvh(row.dvh)

        self.receiver.wait_until_row_is_removed('Direct Deals', PickedUp(trade_id))

        row = self.receiver.wait_for_row('Active Deals', PickedUp(trade_id))

        self.receiver.patch_trade_control(row.dvh, 'LFDT', 'Party Identifier', 'LEI Value', 'oldTrdReceiverSetLEI')
#       self.receiver.patch_trade_control(row.dvh, 'LFDT', 'Party Identifier', 'PLI Value', 'old2')
        self.receiver.patch_trade_control(row.dvh, 'LFDT', 'DF Reporting', 'Complex Price', '1234')
        self.receiver.patch_trade_control(row.dvh, 'LFDT', 'DF Reporting', 'Complex Trade ID', 'NOVRCTID12345')

        self.receiver._post_actions_affirm_dvh(row.dvh)
        self.receiver.release_new_trade_id(trade_id)
        self.sender.release_new_trade_id(trade_id)

        if asset_class == "Rates":
            values = [{'page': 'Novation Confirmation', 'field': 'Notional', 'value': '100000'}]
        elif asset_class == "EquityOption":
            values = [{'page': 'Novation Confirmation', 'field': 'Option Quantity', 'value': '7'}]
        elif asset_class == "EquitySwap":
            values = [{'page': 'Novation Confirmation', 'field': 'Number Of Shares', 'value': '100'}]
        elif asset_class == "EquityInVaSw":
            values = [{'page': 'Novation Confirmation', 'field': 'Vega Notional', 'value': '1m'}]

        if novation_type == "Full":
            nov_deal_id = self.sender.novate_outgoing_deal_id(trade_id,
                                                              1,
                                                              novation_type,
                                                              self.incoming.participant.name,
                                                              self.incoming.user.long_name,
                                                              self.incoming.le.name,
                                                              self.receiver.participant.name,
                                                              self.receiver.user.long_name)
        else:
            nov_deal_id = self.sender.novate_outgoing_deal_id(trade_id,
                                                              1,
                                                              novation_type,
                                                              self.incoming.participant.name,
                                                              self.incoming.user.long_name,
                                                              self.incoming.le.name,
                                                              self.receiver.participant.name,
                                                              self.receiver.user.long_name, values)

        new_novation_deal_id = self.incoming.get_new_novated_deal_id(nov_deal_id)


        row_new_novated = self.incoming.wait_for_row('Novations', NewNovated(new_novation_deal_id))

        ## GUI018, LEI012, LEI014
        # incoming can see Fee and New Party Identifer but not Old Party Identifer and therefore can set LEI value
        # on both Fee and New trade
        try:
            self.incoming.patch_trade_control(row_new_novated.dvh, 'LFDT', 'Old Party Identifier', 'LEI Value', 'c1')
        except Exception as e:
            self.assertIn("No page named", e.message)

        self.incoming.patch_trade_control(row_new_novated.dvh, 'LFDT', 'New Party Identifier', 'LEI Value', 'newTradeIncomingLEI1')
        self.incoming.patch_trade_control(row_new_novated.dvh, 'LFDT', 'Party Identifier Fee', 'LEI Value', 'feeTradeIncomingLEI1')
#       self.incoming.patch_trade_control(row_new_novated.dvh, 'LFDT', 'New Party Identifier', 'PLI Value', 'new1')

        row_new_novated = self.receiver.wait_for_row('Novations', NewNovated(new_novation_deal_id))

        ## GUI017, LEI012, LEI013
        # Remaining can see Old and New Party Identifer but not Fee Party Identifer and therefore can set LEI only
        # for New trade
        try:
            self.receiver.patch_trade_control(row_new_novated.dvh, 'LFDT', 'Party Identifier Fee', 'LEI Value', 'c1')
        except Exception as e:
            self.assertIn("No page named", e.message)

        self.receiver.patch_trade_control(row_new_novated.dvh, 'LFDT', 'New Party Identifier', 'LEI Value', 'newTradeReceiverLEI1')
#       self.receiver.patch_trade_control(row_new_novated.dvh, 'LFDT', 'New Party Identifier', 'PLI Value', 'new2')
        self.receiver.pickup_new_novated_trade_id(new_novation_deal_id)
        self.incoming.pickup_new_novated_trade_id(new_novation_deal_id)

        self.receiver.affirm_picked_up_new_novated_trade_id(new_novation_deal_id)
        self.incoming.affirm_picked_up_new_novated_trade_id(new_novation_deal_id)

        self.incoming.release_affirmed_new_novated_trade_id(new_novation_deal_id)
        self.receiver.release_affirmed_new_novated_trade_id(new_novation_deal_id)

        self.sender.release_affirmed_novated_trade_id(trade_id)

        results = self.sender.blotter_search("Trade ID|is|{t}".format(t=trade_id))
        self.assertEqual(len(results.rows), 2)
        results = self.sender.wait_for_blotter_search('Trade ID|is|{t}'.format(t=trade_id),
                                                      Row(values={'Version': '2'}))
        row = results.get_rows_by_trade_id(trade_id)

        ## GUI18
        # Outgoing can see Old and Fee Party Identifer but not New Party Identifer
        try:
            self.sender.patch_trade_control(row.dvh, 'LFDT', 'New Party Identifier', 'LEI Value', 'c1')
        except Exception as e:
            self.assertIn("No page named", e.message)

        self.assertEqual(self.sender.compose_window_control(row.dvh, 'LFDT', 'Old DF Reporting', 'Complex Trade ID').v, 'NOVSCTID12345')
        self.assertEqual(self.sender.compose_window_control(row.dvh, 'LFDT', 'Old Party Identifier', 'LEI Value').v, 'oldTradeSenderSetLEI')
#       self.assertEqual(self.sender.compose_window_control(row.dvh, 'LFDT', 'Old Party Identifier', 'PLI Value').v, 'old1')

        results = self.receiver.blotter_search('Trade ID|is|{t}'.format(t=trade_id))
        self.assertEqual(len(results.rows), 2)
        results = self.receiver.wait_for_blotter_search('Trade ID|is|{t}'.format(t=trade_id),
                                                      Row(values={'Version': '2'}))
        row = results.get_rows_by_trade_id(trade_id)

        self.assertEqual(self.receiver.compose_window_control(row.dvh, 'LFDT', 'Old DF Reporting', 'Complex Trade ID').v, 'NOVRCTID12345')
        self.assertEqual(self.receiver.compose_window_control(row.dvh, 'LFDT', 'Old Party Identifier', 'LEI Value').v, 'oldTrdReceiverSetLEI')
#       self.assertEqual(self.receiver.compose_window_control(row.dvh, 'LFDT', 'Old Party Identifier', 'PLI Value').v, 'old2')

        results = self.incoming.blotter_search("Trade ID|is|{t}".format(t=new_novation_deal_id))
        self.assertEqual(len(results.rows), 1)

        row = results.get_rows_by_trade_id(new_novation_deal_id)

        self.assertEqual(self.incoming.compose_window_control(row.dvh, 'LFDT', 'New Party Identifier', 'LEI Value').v, 'newTradeIncomingLEI1')
#       self.assertEqual(self.incoming.compose_window_control(row.dvh, 'LFDT', 'New Party Identifier', 'PLI Value').v, 'new1')

        results = self.receiver.blotter_search('Trade ID|is|{t}'.format(t=new_novation_deal_id))

        self.assertEqual(len(results.rows), 1)

        row = results.get_rows_by_trade_id(new_novation_deal_id)

        self.assertEqual(self.receiver.compose_window_control(row.dvh, 'LFDT', 'New DF Reporting', 'Complex Price').v, '')
        self.assertEqual(self.receiver.compose_window_control(row.dvh, 'LFDT', 'New DF Reporting', 'Complex Trade ID').v, '')
        self.assertEqual(self.receiver.compose_window_control(row.dvh, 'LFDT', 'New Party Identifier', 'LEI Value').v, 'newTradeReceiverLEI1')
#       self.assertEqual(self.receiver.compose_window_control(row.dvh, 'LFDT', 'New Party Identifier', 'PLI Value').v, 'new2')

    @product_tag('Single Currency Interest Rate Swap', 'Single Currency Basis Swap', 'Cross Currency IRS', 'Equity Share Option', 'OIS', 'FRA')
    @interface_tag("TC_Web")
    @workflow_tag('Prime Broker')
    @gen_curried_tests(trade=['test/trades/IRSPrimeBroker_USD.txt',
                              'test/trades/BasisSwap_CAD.txt',
                              'test/trades/CCIRSPrimeBroker.txt',
                              'test/trades/ESO_PB_AEJ.txt',
                              'test/trades/FRA_PB_GBP.txt',
                              ])
    def test_prime_broker_workflow(self, trade):

        trade = AddressedPrimeBrokerTrade(trade,
                                          self.sender.le.name, self.receiver.le.name, self.intermediary.le.name,
                                          self.intermediary.le.name).json()

        trade_id = self.sender.composed_prime_brokered_trade_id(self.receiver, self.intermediary, trade)
        sender_row = self.sender.wait_for_row('Active Deals', SubmittedPrimeBrokeredDeal(trade_id))

        ## GUI014
        # EB can't view Client Identifers tab
        try:
            self.sender.patch_trade_control(sender_row.dvh, 'LFDT', 'Party Identifier_PB_B', 'LEI Value_PB_B', 'c1')
        except Exception as e:
            self.assertIn("No page named", e.message)

        receiver_row = self.receiver.wait_for_row('Intermediated Deals', PrimeBrokered(trade_id))
        receiver_current_rows_count = len(self.receiver.folders.folders['Intermediated Deals'].rows)

        ## GUI015
        # Client can't view EB Identifers tab
        try:
            self.receiver.patch_trade_control(receiver_row.dvh, 'LFDT', 'Party Identifier_PB_A', 'LEI Value_PB_A', 'c1')
        except Exception as e:
            self.assertIn("No page named", e.message)

#       self.receiver.patch_trade_control(receiver_row.dvh, 'LFDT', 'Party Identifier_PB_B', 'PLI Value_PB_B', 'c1')

        intermediate_row = self.intermediary.wait_for_row('Intermediated Deals', PrimeBrokeredIntermediary(trade_id))
        intermediary_current_rows_count = len(self.intermediary.folders.folders['Intermediated Deals'].rows)

        self.receiver._post_actions_affirm_dvh(receiver_row.dvh)
        self.receiver.wait_for_row('Active Deals', PrimeBrokeredAffirmed(trade_id))

        results = self.sender.blotter_search('Trade ID|is|{t}'.format(t=trade_id))
        new_dvh = results.rows[0].dvh

        self.sender.get_deal_details(new_dvh, 'Active Deals')
        chat_history = self.sender.deal_details_chat_history(new_dvh)
        expected_message = 'Info|Intermediated deal has been agreed'
        self.assertEqual(expected_message, chat_history.rows[2]['Message'])

        sender_value = [
            {"page": "DF Reporting_PB_A", "field": "Complex Trade ID_PB_A", "value": "PBSCTID12345"},
            {"page": "DF Reporting_PB_A", "field": "Complex Price Nota_PB_A", "value": "BasisPoints"},
            {"page": "DF Reporting_PB_A", "field": "Complex Price_PB_A", "value": "123.312345"},
        ]
        self.sender.compose_pte_uniamend(trade_id, sender_value)

        self.intermediary.wait_for_row('Intermediated Deals', PrimeBrokeredIntermediateDeal(trade_id))

        ## GUI013
        # PB can view both Eb and Client tab
        self.intermediary.patch_trade_control(intermediate_row.dvh, 'LFDT', 'Party Identifier_PB_A', 'LEI Value_PB_A', 'execbrokerValidLEI2A')
#       self.intermediary.patch_trade_control(intermediate_row.dvh, 'LFDT', 'Party Identifier_PB_A', 'PLI Value_PB_A', 'eb2')

        self.intermediary.patch_trade_control(intermediate_row.dvh, 'LFDT', 'Party Identifier_PB_B', 'LEI Value_PB_B', 'clientValidLEIClient')
#       self.intermediary.patch_trade_control(intermediate_row.dvh, 'LFDT', 'Party Identifier_PB_B', 'PLI Value_PB_B', 'c2')

        self.intermediary._post_actions_acceptaffirm_dvh(intermediate_row.dvh)
        self.intermediary.wait_for_row('Active Deals', IntermediaryAcceptAffirm(trade_id))

        results_sender = self.sender.blotter_search_wait_for_result('Trade ID|is Prime Broker ID|{t}'.format(t=trade_id))
        self.assertEquals(results_sender.rows[0].values['Booking State'],'Done')
        self.assertEquals(results_sender.rows[0].values['Contract State'],'New-PrimeBrokered')
        sender_trade_id = results_sender.rows[0].values['Trade ID']

        results_receiver = self.receiver.blotter_search_wait_for_result('Trade ID|is Prime Broker ID|{t}'.format(t=trade_id))
        self.assertEquals(results_receiver.rows[0].values['Booking State'],'Done')
        self.assertEquals(results_receiver.rows[0].values['Contract State'],'New-PrimeBrokered')
        receiver_trade_id = results_receiver.rows[0].values['Trade ID']

        self.sender._post_findtrade(data={'id': sender_trade_id})
        self.receiver._post_findtrade(data={'id': receiver_trade_id})

        sender_response = self.sender.wait_for_row('Active Deals', PrimeBrokeredSender(sender_trade_id))
        receiver_response = self.receiver.wait_for_row('Active Deals', PrimeBrokeredSender(receiver_trade_id))

        self.assertEqual(self.sender.compose_window_control(sender_response.dvh, 'LFDT', 'DF Reporting', 'Complex Trade ID').v, '')
        self.assertEqual(self.sender.compose_window_control(sender_response.dvh, 'LFDT', 'DF Reporting', 'Complex Price').v, '')

        self.sender._post_actions_release_dvh(sender_response.dvh)
        self.receiver._post_actions_release_dvh(receiver_response.dvh)

        results_sender = self.sender.blotter_search_wait_for_result('Trade ID|is Prime Broker ID|{t}'.format(t=trade_id))
        self.assertEquals(results_sender.rows[0].values['Booking State'],'Released')
        self.assertEquals(results_sender.rows[0].values['Contract State'],'New-PrimeBrokered')

        results_receiver = self.receiver.blotter_search_wait_for_result('Trade ID|is Prime Broker ID|{t}'.format(t=trade_id))
        self.assertEquals(results_receiver.rows[0].values['Booking State'],'Released')
        self.assertEquals(results_receiver.rows[0].values['Contract State'],'New-PrimeBrokered')

    @product_tag('Single Currency Interest Rate Swap', 'CDS Matrix', 'Cross Currency Basis Swap', 'Equity Index Swap', 'Equity Index Option', 'FRA')
    @interface_tag("TC_Web")
    @user_type_tag("Broker")
    @workflow_tag('Broker')
    @complex_trade_tag()
    @gen_curried_tests(trade=['test/trades/IRS_Broker.txt',
                              'test/trades/FRA_Broker.txt',
                              'test/trades/CDSMatrix_Broker.txt',
                              'test/trades/EIS_Broker.txt',
                              'test/trades/IRS_Broker_EUR.txt',
                              'test/trades/CCBS_Broker.txt',
                              'test/trades/EIO_Broker.txt'
                              ], SEF=[True, False])
    def test_broker(self, trade, SEF):

        trade = AddressedBrokerTrade(trade, self.receiver.le.name,
                                     self.sender.le.name)

        broker_id = trade.get_broker_internal_trade_id()

        self.broker.composed_brokered_trade_dvh('direct',
                                                self.sender.participant.name,
                                                self.sender.user.long_name,
                                                self.receiver.participant.name,
                                                self.receiver.user.long_name,
                                                trade.json())

        broker_row = self.broker.wait_for_row('Active Deals', SubmittedBroker(broker_id))

        self.broker._post_actions_withdraw_dvh(broker_row.dvh)

        self.broker.wait_for_row('Active Deals', WithdrawnByBroker(broker_id))

        if SEF:
            ## LEI009
            # SEF can provide LEI during submission
            USIDisp = random.randint(1,100000)* 5
            self.broker.patch_trade_control(broker_row.dvh, 'LFDT', 'DF Reporting', 'Execution Venue', 'SEF')
            self.broker.patch_trade_control(broker_row.dvh, 'LFDT', 'DF Reporting', 'USI Namespace', '117TESTACT')
            self.broker.patch_trade_control(broker_row.dvh, 'LFDT', 'DF Reporting', 'USI Display Value', 'test' + str(USIDisp))
            self.broker.patch_trade_control(broker_row.dvh, 'LFDT', 'Party Identifier', 'LEI Value_A', 'broker1LEIForPartyAS')
            self.broker.patch_trade_control(broker_row.dvh, 'LFDT', 'Party Identifier', 'LEI Value_B', 'broker2LEIForPartyBS')
        else:
            ##LEI10, GUI019
            # An IDB shall NOT be able to view or provide an LEI on the GUI or via API.
            try:
                self.broker.patch_trade_control(broker_row.dvh, 'LFDT', 'Party Identifier', 'LEI Value_A', 'broker1LEIForPartyAS')
                self.broker.patch_trade_control(broker_row.dvh, 'LFDT', 'Party Identifier', 'LEI Value_B', 'broker2LEIForPartyBS')
            except Exception as e:
                self.assertIn("No page named", e.message)

        self.broker.patch_trade_control(broker_row.dvh, 'LFDT', 'DF Reporting', 'Broker Locations Selection', 'Party B Details')
        self.broker.patch_trade_control(broker_row.dvh, 'LFDT', 'DF Reporting', 'Complex Price Nota', 'Price')
        self.broker.patch_trade_control(broker_row.dvh, 'LFDT', 'DF Reporting', 'Complex Price', '2000.123')
        self.broker.patch_trade_control(broker_row.dvh, 'LFDT', 'DF Reporting', 'Complex Price CCY', 'GBP')
        self.broker.patch_trade_control(broker_row.dvh, 'LFDT', 'DF Reporting', 'Complex Trade ID', 'BROKERCTID12345')

        broker_dvh = resubmit_brokered_trade(self.broker, self.sender, self.receiver, broker_id)

        sender_row = self.sender.wait_for_row('Brokered Deals', NewBroker(broker_id))

        self.assertEqual(self.sender.compose_window_control(sender_row.dvh, 'LFDT', 'DF Reporting', 'Broker Complex TID').v, 'BROKERCTID12345')
        self.assertEqual(self.sender.compose_window_control(sender_row.dvh, 'LFDT', 'DF Reporting', 'Complex Price Nota').v, 'Price')
        self.assertEqual(self.sender.compose_window_control(sender_row.dvh, 'LFDT', 'DF Reporting', 'Complex Price').v, '2,000.123000')
        self.assertEqual(self.sender.compose_window_control(sender_row.dvh, 'LFDT', 'DF Reporting', 'Complex Price CCY').v, 'GBP')

        receiver_row = self.receiver.wait_for_row('Brokered Deals', NewBroker(broker_id))

        if SEF:
            self.assertEqual(self.sender.compose_window_control(sender_row.dvh, 'LFDT', 'Party Identifier', 'LEI Value').v, 'broker1LEIForPartyAS')
            self.assertEqual(self.receiver.compose_window_control(receiver_row.dvh, 'LFDT', 'Party Identifier', 'LEI Value').v, 'broker2LEIForPartyBS')

        self.assertEqual(self.receiver.compose_window_control(receiver_row.dvh, 'LFDT', 'DF Reporting', 'Broker Complex TID').v, 'BROKERCTID12345')
        self.assertEqual(self.receiver.compose_window_control(receiver_row.dvh, 'LFDT', 'DF Reporting', 'Complex Price Nota').v, 'Price')
        self.assertEqual(self.receiver.compose_window_control(receiver_row.dvh, 'LFDT', 'DF Reporting', 'Complex Price').v, '2,000.123000')
        self.assertEqual(self.receiver.compose_window_control(receiver_row.dvh, 'LFDT', 'DF Reporting', 'Complex Price CCY').v, 'GBP')


    @product_tag("Swaption")
    @interface_tag("TC_Web")
    @workflow_tag('Swaption Exercise Physical', 'Exercise')
    @user_type_tag("Dealer")
    @complex_trade_tag()
    def test_exercise_swaption_physical_auto(self):
        """MWDEV-45218 Physical Exercise a released swaption deal with auto create and check IRS created"""
        trade = AddressedTrade('test/trades/Swaption.txt', self.sender.le.name, self.receiver.le.name)
        # update trade to physical auto
        trade.update("LFDT", "Main", "Option Settlement", "Physical")
        trade.update("LFDT", "Option Exercise", "Option Automatic Exercise", "true")
        trade_id = released_trade_id('direct', self.sender, self.receiver, trade.json())

        sender_value = [
            {"page": "DF Reporting", "field": "Complex Trade ID", "value": "SwaptionCTID123"},
            {"page": "DF Reporting", "field": "Complex Price Nota", "value": "Price"},
            {"page": "DF Reporting", "field": "Complex Price", "value": "123.312345"},
            {"page": "DF Reporting", "field": "Complex Price CCY", "value": "USD"},
            {"page": "Party Identifier", "field": "LEI Value", "value": "senderSetValidLEI123"},
        ]

        # Sender Uniamends and sets LEI and PLI for Cpty
        self.sender.compose_pte_uniamend(trade_id, sender_value)

        dvh = self.sender.compose_pte_exercise(trade_id, self.receiver, [])
        self.sender.compose_trade_action_affirm(dvh)
        self.receiver.pickup_exercised_physical_trade_id(trade_id)

        self.receiver.affirm_picked_up_exercised_physical_trade_id(trade_id)
        self.receiver.release_exercised_physical_trade_id(trade_id)
        self.sender.release_exercised_physical_trade_id(trade_id)

        # get and check new IRS trade
        time.sleep(10)
        results = self.sender.blotter_search('Activity Date|today~' +
                                             'Contract State|New~' +
                                             'Product Type|IRS~' +
                                             'Trader|{trader}'.format(trader=self.sender.user.long_name))
        found_trades = [row['Trade ID'] for row in results.get_rows() if row['Trade ID'] > trade_id]
        assert len(found_trades) == 1
        row = results.get_rows_by_trade_id(found_trades[0])

        ##LEI007
        # Underlying IRS has same LEI carried forward,
        self.assertEqual(self.sender.compose_window_control(row.dvh, 'LFDT', 'DF Reporting', 'Complex Trade ID').v, '')
        self.assertEqual(self.sender.compose_window_control(row.dvh, 'LFDT', 'DF Reporting', 'Complex Price Nota').v, '')
        self.assertEqual(self.sender.compose_window_control(row.dvh, 'LFDT', 'DF Reporting', 'Complex Price').v, '')
        self.assertEqual(self.sender.compose_window_control(row.dvh, 'LFDT', 'DF Reporting', 'Complex Price CCY').v, '')
        self.assertEqual(self.sender.compose_window_control(row.dvh, 'LFDT', 'Party Identifier', 'LEI Value').v, 'senderSetValidLEI123')

if __name__ == '__main__':
    TestProgramEx()
