from test_common import gen_curried_tests
from pyrest.trade_data import AddressedTrade, AddressedBrokerTrade, AddressedPrimeBrokerTrade
from pyrest.api import TestCase, released_trade_id, composed_trade_id, released_biamended_deal, released_cancelled_deal
from test_common import TestProgramEx, user_type_tag, product_tag, interface_tag, regime_tag, workflow_tag, specid_tag, \
    keyword_tag
from pyapi.swxml import GetAttribute, GetValue
from pyrest.tc_web_client.row import Row, New, Allocated, SubmittedBroker, PickedUp, Submitted, NewBroker, \
    PrimeBrokered, DoneNewPrimeBrokered, AgreedPrimeBrokered, Novated, NewNovated, AcceptAffirmed, \
    CounterpartiesAccepted, \
    AmendedPick, PendingAmended, Amended, DoneAmended, Exercised, ReleaseExercised, AmendedNewTradeID, AmendedWithNewTradeIDSender, PrimeBrokeredIntermediary, SubmittedPrimeBrokered, Exit, SubmittedExit, DoneExit
from pyrest.tc_web_client.view import ControlException


class TestBuyerSellerDirections(TestCase):
    community_id = 910

    users = {
        'sender': 'bankAdapi1',
        'receiver': 'bankBdapi1',
        'incoming': 'bankCdapi1',
        'broker': 'brokerAbr1'
    }

    users_config = {'mcas': ['All'],
                    'permissions': ['BreakOverride.Enter', 'NonDeliverable', 'Trade.AffirmAllocations',
                                    'Trade.ZeroCouponIRS', 'Publish', 'SingleSidedDeal.Trade',
                                    'Trade.OutsideNovate', 'Trade.PartialNovate', 'Trade.AffirmNovations'],
                    'attributes': {'IndependentAmount': 'T'},
                    'bics': ['_CRES', '_EQES', '_ESRS'],  # for ESMA reeporting across rates credits and equities
                    'participant_attributes': {'Trade.Strategy': 'T', 'Receive.Strategy': 'T'},
                    'users_permissions': {'sender': ['ViewReportMessageContents'],
                                          'receiver': ['ViewReportMessageContents'], }

                    }

    def setUp(self):
        self.sender = self.tc_web_logged_on(self.users['sender'])
        self.sender.add_columns_to_folder('Brokered Deals', 'Broker ID')
        self.sender.add_columns_to_folder('Active Deals', 'Contract State', 'Message', 'Broker ID')
        self.sender.add_columns_to_folder('Blotter', 'Trade ID', 'Booking State', 'Contract State',
                                          'Version', 'Notional')
        self.sender.add_columns_to_folder('Intermediated Deals', 'Description', 'Message', 'Contract State')

        self.receiver = self.tc_web_logged_on(self.users['receiver'])
        self.receiver.add_columns_to_folder('Brokered Deals', 'Broker ID')
        self.receiver.add_columns_to_folder('Direct Deals', 'Contract State')
        self.receiver.add_columns_to_folder('Active Deals', 'Contract State', 'Message', 'Broker ID')
        self.receiver.add_columns_to_folder('Blotter', 'Trade ID', 'Booking State', 'Contract State',
                                            'Version', 'Notional')
        self.receiver.add_columns_to_folder('Intermediated Deals', 'Description', 'Message', 'Contract State')

        self.incoming = self.tc_web_logged_on(self.users['incoming'])
        self.incoming.add_columns_to_folder('Direct Deals', 'Contract State')
        self.incoming.add_columns_to_folder('Active Deals', 'Contract State', 'Message')
        self.incoming.add_columns_to_folder('Blotter', 'Trade ID', 'Booking State', 'Contract State',
                                            'Version', 'Notional')
        self.incoming.add_columns_to_folder('Intermediated Deals', 'Description', 'Message', 'Contract State')

        self.broker = self.broker_user_logged_on(self.users['broker'])
        self.broker.add_columns_to_folder('Active Deals', 'Broker ID')
        self.broker.add_columns_to_folder('Results', 'Trade ID', 'Contract State', 'Deal Date', 'Deal Status')

    def get_les_for_asset_class(self, asset_class):
        if asset_class == 'rates':
            sender_le = '0910BKA_ESRS'
            receiver_le = '0910BKB_ESRS'
        elif asset_class == 'equities':
            sender_le = '0910BKA_EQES'
            receiver_le = '0910BKB_EQES'
        elif asset_class == 'credits':
            sender_le = '0910BKA_CRES'
            receiver_le = '0910BKB_CRES'
        else:
            raise Exception('Invalid asset class passed should be: rates/equities/credits')

        return sender_le, receiver_le

    def get_GP_asset_class_product_id_value(self, asset_class):
        if asset_class == 'credits':
            value = 'Credit:SingleName:Sovereign:SukukSovereign'
        elif asset_class == "equities":
            value = 'Equity:Forward:PriceReturnBasicPerformance:Basket'
        elif asset_class == 'rates':
            value = 'InterestRate:Exotic'

        return value

    @regime_tag('ESMA')
    @user_type_tag('Dealer')
    @interface_tag('TC_Web')
    @workflow_tag('Affirmation')
    @keyword_tag('Buyer & Seller Determination', 'CFI Defaulting')
    @specid_tag('RM-1687')
    @gen_curried_tests(case=[('test/trades/IRS.txt', 'rates', 'Pay', 'Seller', 'Buyer', 'SRCCSC'),
                             ('test/trades/IRS.txt', 'rates', 'Rec', 'Buyer', 'Seller', 'SRCCSC'),
                             ('test/trades/OIS.txt', 'rates', 'Pay', 'Seller', 'Buyer', 'SRHCSC'),
                             ('test/trades/OIS.txt', 'rates', 'Rec', 'Buyer', 'Seller', 'SRHCSC'),
                             ('test/trades/BasisSwap.txt', 'rates', 'Pay', 'Seller', 'Buyer', 'SRACSC'),
                             ('test/trades/BasisSwap.txt', 'rates', 'Rec', 'Buyer', 'Seller', 'SRACSC'),
                             ('test/trades/CCIRS.txt', 'rates', 'Rec', 'Seller', 'Buyer', 'SRCCCC'),
                             ('test/trades/CCIRS.txt', 'rates', 'Pay', 'Buyer', 'Seller', 'SRCCCC'),
                             ('test/trades/CCBS.txt', 'rates', 'Pay', 'Seller', 'Buyer', 'SRACCC'),
                             ('test/trades/CCBS.txt', 'rates', 'Rec', 'Buyer', 'Seller', 'SRACCC'),
                             ('test/trades/FRA.txt', 'rates', 'Buy', 'Seller', 'Buyer', 'JRIXFC'),
                             ('test/trades/FRA.txt', 'rates', 'Sell', 'Buyer', 'Seller', 'JRIXFC'),
                             ('test/trades/CapFloor.txt', 'rates', 'Buy', 'Seller', 'Buyer', 'HROAVC'),
                             ('test/trades/CapFloor.txt', 'rates', 'Sell', 'Buyer', 'Seller', 'HROAVC'),
                             ('test/trades/Swaption.txt', 'rates', 'Buy', 'Seller', 'Buyer', 'HRCAVC'),
                             ('test/trades/Swaption.txt', 'rates', 'Sell', 'Buyer', 'Seller', 'HRCAVC'),
                             ('test/trades/EIO.txt', 'equities', 'Buy', 'Seller', 'Buyer', 'HEIEVC'),
                             ('test/trades/EIO.txt', 'equities', 'Sell', 'Buyer', 'Seller', 'HEIEVC'),
                             ('test/trades/ESS.txt', 'equities', 'Pay', 'Buyer', 'Seller', 'SESPXC'),
                             ('test/trades/ESS.txt', 'equities', 'Rec', 'Seller', 'Buyer', 'SESPXC'),
                             ('test/trades/EIS.txt', 'equities', 'Pay', 'Buyer', 'Seller', 'SEIPXC'),
                             ('test/trades/EIS.txt', 'equities', 'Rec', 'Seller', 'Buyer', 'SEIPXC'),
                             ('test/trades/CDSIndex.txt', 'credits', 'Buy', 'Seller', 'Buyer', 'SCICCA'),
                             ('test/trades/CDSIndex.txt', 'credits', 'Sell', 'Buyer', 'Seller', 'SCICCA'),
                             ('test/trades/CDSIndexSwaption.txt', 'credits', 'Sell', 'Buyer', 'Seller', 'HCIAVP'),
                             ('test/trades/GP.txt', 'credits', 'We', 'Seller', 'Buyer', 'KCXXXX'),
                             ('test/trades/GP.txt', 'credits', 'Cpty', 'Buyer', 'Seller', 'KCXXXX'),
                             ('test/trades/GP_Equity.txt', 'equities', 'We', 'Seller', 'Buyer', 'KEXXXX'),
                             ('test/trades/GP_Equity.txt', 'equities', 'Cpty', 'Buyer', 'Seller', 'KEXXXX'),
                             ('test/trades/GP_rates.txt', 'rates', 'We', 'Seller', 'Buyer', 'KRXXXX'),
                             ('test/trades/GP_rates.txt', 'rates', 'Cpty', 'Buyer', 'Seller', 'KRXXXX')
                             ])
    def test_the_buyer_seller_and_CFI_values_correctly_populates_in_ui_and_swml_when_trade_is_released_by_both_sides(self, case):

        trade, asset_class, direction, expected_sender, expected_receiver, expected_CFI = case
        # After pickup by receiver, direction should be changed by receiver, so buyer seller values will be changed

        sender_le, receiver_le = self.get_les_for_asset_class(asset_class)

        trade = AddressedTrade(trade, sender_le, receiver_le)

        if 'Generic Product' == trade.product():
            trade.update('LFDT', 'Main', 'Option Direction Combo A', direction)

            # Appending some values related to GP Price and Price Type
            trade.append('LFDT', 'DF Reporting', 'Reportable Price', '4,500.00')
            trade.append('LFDT', 'DF Reporting', 'Reportable Price Type', 'BasisPoints')

            # appending values related to Product ID combo
            trade.append('LFDT', 'DF Reporting', 'Product ID Combo',
                         self.get_GP_asset_class_product_id_value(asset_class))
        else:
            trade.update('LFDT', 'Main', 'Direction Combo A', direction)

        # Already written for released
        # trade_id = released_trade_id('direct', self.sender, self.receiver, trade.json())
        # Adding few steps as providing pickup, change and affirm
        dvh = self.sender.compose('direct', self.receiver.participant.name, self.receiver.user.long_name, trade.json())
        self.sender.compose_trade_action_affirm(dvh)
        sender_row = self.sender.wait_for_row("Active Deals", Row(dvh=dvh))
        trade_id = sender_row.trade_id()

        row = self.receiver.wait_for_row('Direct Deals', New(trade_id))

        self.receiver._post_actions_pickup_dvh(row.dvh)

        self.receiver.wait_until_row_is_removed('Direct Deals', PickedUp(trade_id))

        receiver_row = self.receiver.wait_for_row('Active Deals', PickedUp(trade_id))

        # Added diffrence for generic Product
        if 'Generic Product' == trade.product():
            self.receiver.patch_trade_control(receiver_row.dvh, 'LFDT', 'Main', 'Option Direction Combo B', direction)
        else:
            self.receiver.patch_trade_control(receiver_row.dvh, 'LFDT', 'Main', 'Direction Combo B', direction)

        self.receiver._post_actions_affirm_dvh(receiver_row.dvh)
        self.sender._post_actions_affirm_dvh(sender_row.dvh)
        self.receiver.release_new_trade_id(trade_id)
        self.sender.release_new_trade_id(trade_id)

        # here new functionality ends
        result = self.sender.blotter_search('Trade ID|is|{t}'.format(t=trade_id))
        sender_dvh = result.rows[0].dvh

        self.sender.get_deal_details(sender_dvh, 'Blotter')

        sender_side = self.sender.deal_details_control(sender_dvh, 'LFDT', 'DF Reporting', 'Order Direction A').v
        print expected_sender,
        self.assertEqual(expected_sender, sender_side)

        CFI_value_sender = self.sender.deal_details_control(sender_dvh, 'LFDT', 'DF Reporting', 'CFI').v
        self.assertEqual(expected_CFI, CFI_value_sender)

        result = self.receiver.blotter_search('Trade ID|is|{t}'.format(t=trade_id))
        receiver_dvh = result.rows[0].dvh

        self.receiver.get_deal_details(receiver_dvh, 'Blotter')

        receiver_side = self.receiver.deal_details_control(receiver_dvh, 'LFDT', 'DF Reporting', 'Order Direction B').v
        self.assertEqual(expected_receiver, receiver_side)

        CFI_value_receiver = self.receiver.deal_details_control(receiver_dvh, 'LFDT', 'DF Reporting', 'CFI').v
        self.assertEqual(expected_CFI, CFI_value_receiver)

        # check the swml values for both the sides
        sender_swml = str(self.sender._get_trade_dvh_swml(sender_dvh, params={'download': 'false'}).text)

        receiver_swml = str(self.receiver._get_trade_dvh_swml(receiver_dvh, params={'download': 'false'}).text)

        buyer_party = '^(#?)partyA' if expected_sender == 'Buyer' else '^(#?)partyB'
        seller_party = '^(#?)partyB' if expected_receiver == 'Seller' else '^(#?)partyA'

        self.assertRegexpMatches(
            GetAttribute(sender_swml, '//swml:swTradeEventReportingDetails/swml:swBuyerPartyReference', 'href'),
            buyer_party)
        self.assertRegexpMatches(
            GetAttribute(sender_swml, '//swml:swTradeEventReportingDetails/swml:swSellerPartyReference', 'href'),
            seller_party)
        self.assertEqual(
            GetValue(sender_swml, '//swml:swTradeEventReportingDetails/swml:swReportableProduct/swml:swProductId[2]'),
            expected_CFI)
        self.assertRegexpMatches(
            GetAttribute(receiver_swml, '//swml:swTradeEventReportingDetails/swml:swBuyerPartyReference', 'href'),
            buyer_party)
        self.assertRegexpMatches(
            GetAttribute(receiver_swml, '//swml:swTradeEventReportingDetails/swml:swSellerPartyReference', 'href'),
            seller_party)
        self.assertEqual(
            GetValue(receiver_swml, '//swml:swTradeEventReportingDetails/swml:swReportableProduct/swml:swProductId[2]'),
            expected_CFI)

    @regime_tag('ESMA')
    @user_type_tag('Dealer')
    @interface_tag('TC_Web')
    @workflow_tag('Allocation')
    @keyword_tag('Buyer & Seller Determination', 'CFI Defaulting')
    @specid_tag('RM-1687')
    @gen_curried_tests(case=[('test/trades/BasisSwap.txt', 'rates', 'Pay', 'Buyer', 'Seller', 'SRACSC'),
                             ('test/trades/EIO.txt', 'equities', 'Buy', 'Buyer', 'Seller', 'HEIEVC'),
                             ('test/trades/IVS.txt', 'equities', 'Buy', 'Buyer', 'Seller', 'SEIVXC'),
                             ('test/trades/CDSIndex.txt', 'credits', 'Buy', 'Buyer', 'Seller', 'SCICCA'),
                             ('test/trades/CDSMaster_esma.txt', 'credits', 'Buy', 'Buyer', 'Seller', 'SCUCCA'),
                             ('test/trades/CCBS.txt', 'rates', 'Pay', 'Buyer', 'Seller', 'SRACCC'),
                             ('test/trades/IRS.txt', 'rates', 'Pay', 'Buyer', 'Seller', 'SRCCSC'),
                             ('test/trades/GP.txt', 'credits', 'We', 'Buyer', 'Seller', 'KCXXXX'),
                             ('test/trades/GP_Equity.txt', 'equities', 'We', 'Buyer', 'Seller', 'KEXXXX'),
                             ('test/trades/GP_rates.txt', 'rates', 'We', 'Buyer', 'Seller', 'KRXXXX')
                             ])
    def test_the_buyer_seller_and_CFI_values_are_carried_forward_to_child_allocations_ui_and_swml(self, case):

        trade, asset_class, direction, expected_sender, expected_receiver, expected_CFI = case

        sender_le, receiver_le = self.get_les_for_asset_class(asset_class)

        trade = AddressedTrade(trade, sender_le, receiver_le)

        # if 'We' == direction:
        if 'Generic Product' == trade.product():
            trade.update('LFDT', 'Main', 'Option Direction Combo A', direction)

            # Appending some values related to GP Price and Price Type
            trade.append('LFDT', 'DF Reporting', 'Reportable Price', '4,500.00')
            trade.append('LFDT', 'DF Reporting', 'Reportable Price Type', 'BasisPoints')

            # appending values related to Product ID combo
            trade.append('LFDT', 'DF Reporting', 'Product ID Combo',
                         self.get_GP_asset_class_product_id_value(asset_class))

        else:
            trade.update('LFDT', 'Main', 'Direction Combo A', direction)

        trade_id = composed_trade_id('direct', self.sender, self.receiver, trade.json())

        self.sender.wait_for_row('Active Deals', Submitted(trade_id))
        self.receiver.wait_for_row('Direct Deals', New(trade_id))

        self.receiver.pickup_new_trade_id(trade_id)
        row = self.receiver.wait_for_row("Active Deals", PickedUp(trade_id))

        if asset_class == 'equities' and 'We' != direction:
            self.receiver.patch_trade_control(row.dvh, 'LFDT', 'Independent Amount / Allocation', 'Allocated', 'true')
            self.receiver.patch_trade_control(row.dvh, 'LFDT', 'Independent Amount / Allocation', 'Add Row',
                                              '_button_clicked_')
            self.receiver.patch_trade_control(row.dvh, 'LFDT', 'Independent Amount / Allocation', 'Allocation Grid B',
                                              '2:1:40')
        else:
            self.receiver.allocation_allocated_true(row.dvh)
            self.receiver.allocation_add_row(row.dvh)
            self.receiver.allocation_set_value(row.dvh, 'B', 1, "Not'l %", 40)

        self.receiver._post_actions_affirm_dvh(row.dvh)
        row = self.receiver.wait_for_row('Active Deals', Row(dvh=row.dvh))
        trade_id = row.trade_id()
        row = self.sender.wait_for_row('Active Deals', PickedUp(trade_id))

        self.sender._post_actions_affirm_dvh(row.dvh)

        self.sender.release_new_trade_id(trade_id)
        self.receiver.release_new_trade_id(trade_id)

        search = 'Trade ID|is in the list|{t}~Contract State|Allocated~Booking State|is|Released'.format(t=trade_id)
        results = self.sender.wait_for_blotter_search(search, Allocated(trade_id))

        sender_dvh = results.rows[0].dvh
        self.sender.get_deal_details(sender_dvh, 'Blotter')

        sender_side = self.sender.deal_details_control(sender_dvh, 'LFDT', 'DF Reporting', 'Order Direction A').v

        self.assertEqual(sender_side, expected_sender)

        CFI_value_sender = self.sender.deal_details_control(sender_dvh, 'LFDT', 'DF Reporting', 'CFI').v

        self.assertEqual(expected_CFI, CFI_value_sender)

        results = self.receiver.wait_for_blotter_search(search, Allocated(trade_id))

        receiver_dvh = results.rows[0].dvh
        self.receiver.get_deal_details(receiver_dvh, 'Blotter')

        receiver_side = self.receiver.deal_details_control(receiver_dvh, 'LFDT', 'DF Reporting', 'Order Direction B').v

        self.assertEqual(receiver_side, expected_receiver)

        CFI_value_receiver = self.receiver.deal_details_control(receiver_dvh, 'LFDT', 'DF Reporting', 'CFI').v

        self.assertEqual(expected_CFI, CFI_value_receiver)

        receiver_allocation_ids = self.receiver.get_released_allocation_ids(trade_id, 2)
        result = self.receiver.blotter_search('Trade ID|is|{t}'.format(t=receiver_allocation_ids[0]))
        child_1_dvh = result.rows[0].dvh
        result = self.receiver.blotter_search('Trade ID|is|{t}'.format(t=receiver_allocation_ids[1]))
        child_2_dvh = result.rows[0].dvh

        self.receiver.get_deal_details(child_1_dvh, 'Blotter')

        receiver_side_child1 = self.receiver.deal_details_control(child_1_dvh, 'LFDT', 'DF Reporting',
                                                                  'Order Direction B').v
        self.assertEqual(receiver_side_child1, expected_receiver)

        CFI_value_receiver_side_child1 = self.receiver.deal_details_control(child_1_dvh, 'LFDT', 'DF Reporting', 'CFI').v

        self.assertEqual(expected_CFI, CFI_value_receiver_side_child1)

        self.receiver.get_deal_details(child_2_dvh, 'Blotter')

        receiver_side_child2 = self.receiver.deal_details_control(child_2_dvh, 'LFDT', 'DF Reporting',
                                                                  'Order Direction B').v
        self.assertEqual(receiver_side_child2, expected_receiver)

        CFI_value_receiver_side_child2 = self.receiver.deal_details_control(child_2_dvh, 'LFDT', 'DF Reporting',
                                                                            'CFI').v

        self.assertEqual(expected_CFI, CFI_value_receiver_side_child2)

        # check the swml values for both the sides in child allocation
        child1_swml = str(self.receiver._get_trade_dvh_swml(child_1_dvh, params={'download': 'false'}).text)

        child2_swml = str(self.receiver._get_trade_dvh_swml(child_2_dvh, params={'download': 'false'}).text)

        buyer_party = '^(#?)partyA' if expected_sender == 'Buyer' else '^(#?)partyB'
        seller_party = '^(#?)partyB' if expected_receiver == 'Seller' else '^(#?)partyA'

        self.assertRegexpMatches(
            GetAttribute(child1_swml, '//swml:swTradeEventReportingDetails/swml:swBuyerPartyReference', 'href'),
            buyer_party)
        self.assertRegexpMatches(
            GetAttribute(child1_swml, '//swml:swTradeEventReportingDetails/swml:swSellerPartyReference', 'href'),
            seller_party)
        self.assertEqual(
            GetValue(child1_swml, '//swml:swTradeEventReportingDetails/swml:swReportableProduct/swml:swProductId[2]'),
            expected_CFI)
        self.assertRegexpMatches(
            GetAttribute(child2_swml, '//swml:swTradeEventReportingDetails/swml:swBuyerPartyReference', 'href'),
            buyer_party)
        self.assertRegexpMatches(
            GetAttribute(child2_swml, '//swml:swTradeEventReportingDetails/swml:swSellerPartyReference', 'href'),
            seller_party)
        self.assertEqual(
            GetValue(child2_swml, '//swml:swTradeEventReportingDetails/swml:swReportableProduct/swml:swProductId[2]'),
            expected_CFI)

    @regime_tag('ESMA')
    @user_type_tag('Dealer')
    @interface_tag('TC_Web')
    @workflow_tag('Novation')
    @keyword_tag('Buyer & Seller Determination', 'CFI Defaulting')
    @specid_tag('RM-1687')
    @gen_curried_tests(case=[('test/trades/BasisSwap.txt', 'rates', 'Pay', 'Buyer', 'Seller', 'SRACSC'),
                             ('test/trades/FFS.txt', 'rates', 'Pay', 'Buyer', 'Seller', 'SRDCSC'),
                             ('test/trades/CCIRS.txt', 'rates', 'Rec', 'Buyer', 'Seller', 'SRCCCC'),
                             # ('test/trades/CapFloor.txt', 'rates', 'Buy', 'Buyer', 'Seller'), # Product not valid for novation
                             ('test/trades/ESO_ESMA.txt', 'equities', 'Buy', 'Buyer', 'Seller', 'HESEVC'),
                             ('test/trades/ESS.txt', 'equities', 'Pay', 'Seller', 'Buyer', 'SESPXC')
                             # flaky EIO novation on try -422 Action not completed - Another user has just modified the deal
                             ])
    def test_the_buyer_seller_and_CFI_values_are_correctly_populating_for_novations_in_ui_and_swml(self, case):

        trade, asset_class, direction, expected_sender, expected_receiver, expected_CFI = case
        sender_le, receiver_le = self.get_les_for_asset_class(asset_class)

        trade = AddressedTrade(trade, sender_le, receiver_le)
        trade.update('LFDT', 'Main', 'Direction Combo A', direction)

        trade_id = released_trade_id('direct', self.sender, self.receiver, trade.json())

        nov_deal_id = self.sender.novate_outgoing_deal_id(trade_id,
                                                          1,
                                                          'Full',
                                                          self.incoming.participant.name,
                                                          self.incoming.user.long_name,
                                                          self.incoming.le.name,
                                                          self.receiver.participant.name,
                                                          self.receiver.user.long_name)

        row = self.sender.wait_for_row('Novations', Novated(trade_id))
        new_novation_deal_id = self.incoming.get_new_novated_deal_id(nov_deal_id)

        self.incoming.wait_for_row("Novations", NewNovated(new_novation_deal_id))
        self.receiver.wait_for_row("Novations", NewNovated(new_novation_deal_id))

        self.receiver.pickup_new_novated_trade_id(new_novation_deal_id)
        self.incoming.pickup_new_novated_trade_id(new_novation_deal_id)

        self.receiver.affirm_picked_up_new_novated_trade_id(new_novation_deal_id)
        self.incoming.affirm_picked_up_new_novated_trade_id(new_novation_deal_id)
        self.incoming.release_affirmed_new_novated_trade_id(new_novation_deal_id)
        self.receiver.release_affirmed_new_novated_trade_id(new_novation_deal_id)

        self.sender.release_affirmed_novated_trade_id(trade_id)

        results = self.sender.wait_for_blotter_search('Trade ID|is|{t}'.format(t=trade_id),
                                                      Row(values={'Version': '2'}))

        self.assertEqual(len(results.rows), 2)
        self.assertEqual(results.rows[0].values['Version'], '2')
        self.assertEqual(results.rows[0].values['Booking State'], 'Released')
        self.assertEqual(results.rows[0].values['Contract State'], 'Novated')
        self.assertEqual(results.rows[1].values['Version'], '1')
        self.assertEqual(results.rows[1].values['Booking State'], 'Released')
        self.assertEqual(results.rows[1].values['Contract State'], 'New')

        results = self.receiver.wait_for_blotter_search('Trade ID|is|{t}'.format(t=trade_id),
                                                        Row(values={'Version': '2'}))

        self.assertEqual(len(results.rows), 2)
        self.assertEqual(results.rows[0].values['Version'], '2')
        self.assertEqual(results.rows[0].values['Booking State'], 'Released')
        self.assertEqual(results.rows[0].values['Contract State'], 'Novated')
        self.assertEqual(results.rows[1].values['Version'], '1')
        self.assertEqual(results.rows[1].values['Booking State'], 'Released')
        self.assertEqual(results.rows[1].values['Contract State'], 'New')

        result = self.incoming.blotter_search('Trade ID|is|{t}'.format(t=new_novation_deal_id))
        incoming_dvh = result.rows[0].dvh

        self.incoming.get_deal_details(incoming_dvh, 'Blotter')

        incoming_side = self.incoming.deal_details_control(incoming_dvh, 'LFDT', 'New DF Reporting',
                                                           'Order Direction A').v

        self.assertEqual(expected_sender, incoming_side)

        incoming_side_CFI_value = self.incoming.deal_details_control(incoming_dvh, 'LFDT', 'New DF Reporting',
                                                           'CFI').v

        self.assertEqual(expected_CFI, incoming_side_CFI_value)

        result = self.receiver.blotter_search('Trade ID|is|{t}'.format(t=new_novation_deal_id))
        receiver_dvh = result.rows[0].dvh

        self.receiver.get_deal_details(receiver_dvh, 'Blotter')

        receiver_side = self.receiver.deal_details_control(receiver_dvh, 'LFDT', 'New DF Reporting',
                                                           'Order Direction B').v
        self.assertEqual(expected_receiver, receiver_side)

        receiver_side_CFI_value = self.receiver.deal_details_control(receiver_dvh, 'LFDT', 'New DF Reporting',
                                                           'CFI').v
        self.assertEqual(expected_CFI, receiver_side_CFI_value)

    @regime_tag('ESMA')
    @user_type_tag('Broker')
    @interface_tag('TC_Web')
    @workflow_tag('Affirmation')
    @keyword_tag('Buyer & Seller Determination', 'CFI Defaulting')
    @specid_tag('RM-1687')
    @gen_curried_tests(case=[('test/trades/IRS_Broker.txt', 'rates', 'Pay', 'Buyer', 'Seller', 'SRCCSC'),
                             ('test/trades/OIS_Broker.txt', 'rates', 'Pay', 'Buyer', 'Seller', 'SRHCSC'),
                             ('test/trades/EIS_Broker.txt', 'equities', 'Pay', 'Seller', 'Buyer', 'SEIPXC'),
                             ('test/trades/EIO_Broker_ESMA.txt', 'equities', 'Sell', 'Seller', 'Buyer', 'HEIAVC'),
                             ('test/trades/ESVS_Broker.txt', 'equities', 'Sell', 'Seller', 'Buyer', 'SESVXC'),
                             ('test/trades/ESDS_Broker.txt', 'equities', 'Pay', 'Buyer', 'Seller', 'SESDXC'),
                             ('test/trades/CDSMatrix_Broker.txt', 'credits', 'Sell', 'Seller', 'Buyer', 'SCUCCA'),
                             ('test/trades/CCIRS_Broker.txt', 'rates', 'Pay', 'Seller', 'Buyer', 'SRCCCC'),
                             ('test/trades/CapFloor_Broker.txt', 'credits', 'Buy', 'Buyer', 'Seller', 'HROAVC'),
                             ('test/trades/CDSIndex_Broker.txt', 'credits', 'Buy', 'Buyer', 'Seller', 'SCICCA'),
                             ('test/trades/GP_Equity_Broker.txt', 'equities', 'LE A', 'Buyer', 'Seller', 'KEXXXX'),
                             ('test/trades/GP_credits_Broker.txt', 'credits', 'LE A', 'Buyer', 'Seller', 'KCXXXX'),
                             ('test/trades/GP_rates_Broker.txt', 'rates', 'LE A', 'Buyer', 'Seller', 'KRXXXX')
                             ])
    def test_buyer_seller_and_CFI_values_correctly_populated_for_broker_initiated_trade(self, case):
        trade, asset_class, direction, expected_sender, expected_receiver, expected_CFI = case

        sender_le, receiver_le = self.get_les_for_asset_class(asset_class)

        trade = AddressedBrokerTrade(trade, receiver_le, sender_le)
        broker_id = trade.get_broker_internal_trade_id()
        if "Generic Product" == trade.product():
            trade.update('LFDT', 'Main', 'Broker Option Direction Combo A', direction)
            # Appending some values related to GP Price and Price Type
            trade.append('LFDT', 'DF Reporting', 'Reportable Price', '4,500.00')
            trade.append('LFDT', 'DF Reporting', 'Reportable Price Type', 'BasisPoints')

            # appending values related to Product ID combo
            trade.append('LFDT', 'DF Reporting', 'Product ID Combo',
                         self.get_GP_asset_class_product_id_value(asset_class))

        else:
            trade.update('LFDT', 'Main', 'Broker Direction A', direction)

        self.broker.composed_brokered_trade_dvh('direct',
                                                self.sender.participant.name,
                                                self.sender.user.long_name,
                                                self.receiver.participant.name,
                                                self.receiver.user.long_name,
                                                trade.json())

        broker_row = self.broker.wait_for_row('Active Deals', SubmittedBroker(broker_id))
        broker_trade_id = broker_row.trade_id()
        broker_dvh = broker_row.dvh

        self.broker.get_deal_details(broker_dvh, 'Active Deals')

        # the buyer/seller field should not be visible to broker
        try:
            buyer_seller_value = self.broker.deal_details_control(broker_dvh, 'LFDT', 'DF Reporting',
                                                                  'Order Direction A').v
        except ControlException:
            pass

        sender_row = self.sender.wait_for_row('Brokered Deals', NewBroker(broker_id))
        receiver_row = self.receiver.wait_for_row('Brokered Deals', NewBroker(broker_id))

        self.sender.get_deal_details(sender_row.dvh, 'Brokered Deals')

        sender_side = self.sender.deal_details_control(sender_row.dvh, 'LFDT', 'DF Reporting', 'Order Direction A').v

        self.assertEqual(expected_sender, sender_side)

        CFI_value_sender = self.sender.deal_details_control(sender_row.dvh, 'LFDT', 'DF Reporting', 'CFI').v

        self.assertEqual(expected_CFI, CFI_value_sender)

        self.receiver.get_deal_details(receiver_row.dvh, 'Brokered Deals')

        receiver_side = self.receiver.deal_details_control(receiver_row.dvh, 'LFDT', 'DF Reporting',
                                                           'Order Direction B').v
        self.assertEqual(expected_receiver, receiver_side)

        CFI_value_receiver = self.receiver.deal_details_control(receiver_row.dvh, 'LFDT', 'DF Reporting', 'CFI').v

        self.assertEqual(expected_CFI, CFI_value_receiver)

        self.receiver._post_actions_acceptaffirm_dvh(receiver_row.dvh)
        self.receiver.wait_for_row('Active Deals', AcceptAffirmed(broker_id))

        self.sender._post_actions_acceptaffirm_dvh(sender_row.dvh)

        self.broker.wait_for_row('Active Deals', CounterpartiesAccepted(broker_id))

        self.receiver.release_broker_id(broker_id)
        self.sender.release_broker_id(broker_id)

        # Verify the fields after Deal is Released
        broker_results = self.broker.blotter_search('Deal ID|MarkitWire ID|{t}'.format(t=broker_trade_id))
        broker_released_dvh = broker_results.rows[0].dvh

        self.broker.get_deal_details(broker_released_dvh, 'Results')

        # the buyer/seller field should not be visible to broker
        try:
            buyer_seller_value = self.broker.deal_details_control(broker_released_dvh, 'LFDT', 'DF Reporting',
                                                                  'Order Direction A').v
        except ControlException:
            pass

        results1 = self.sender.blotter_search('Broker Id|{t}'.format(t=broker_id))

        self.assertEqual(len(results1.rows), 1)
        self.assertEqual(results1.rows[0].values['Booking State'], 'Released')
        self.assertEqual(results1.rows[0].values['Contract State'], 'New')

        sender_dvh = results1.rows[0].dvh
        self.sender.get_deal_details(sender_dvh, 'Blotter')
        sender_side_released = self.sender.deal_details_control(sender_dvh, 'LFDT', 'DF Reporting',
                                                                'Order Direction A').v
        self.assertEqual(expected_sender, sender_side_released)

        CFI_value_sender_side_released = self.sender.deal_details_control(sender_dvh, 'LFDT', 'DF Reporting',
                                                                'CFI').v
        self.assertEqual(expected_CFI, CFI_value_sender_side_released)

        results2 = self.receiver.blotter_search('Broker Id|{t}'.format(t=broker_id))
        self.assertEqual(len(results2.rows), 1)
        self.assertEqual(results2.rows[0].values['Booking State'], 'Released')
        self.assertEqual(results2.rows[0].values['Contract State'], 'New')

        receiver_dvh = results2.rows[0].dvh
        self.receiver.get_deal_details(receiver_dvh, 'Blotter')
        receiver_side_released = self.receiver.deal_details_control(receiver_dvh, 'LFDT', 'DF Reporting',
                                                                    'Order Direction B').v
        self.assertEqual(expected_receiver, receiver_side_released)

        CFI_value_receiver_side_released = self.receiver.deal_details_control(receiver_dvh, 'LFDT', 'DF Reporting',
                                                                    'CFI').v
        self.assertEqual(expected_CFI, CFI_value_receiver_side_released)



    @regime_tag('ESMA')
    @user_type_tag('Dealer')
    @interface_tag('TC_Web')
    @workflow_tag('Prime Broker')
    @keyword_tag('Buyer & Seller Determination', 'CFI Defaulting')
    @specid_tag('RM-1687')
    @gen_curried_tests(case=[('test/trades/IRSPrimeBroker_USD.txt', 'rates', 'Pay', 'Buyer', 'Seller', 'SRCCSC'),
                             ('test/trades/ESO_PB_AEJ.txt', 'equities', 'Buy', 'Buyer', 'Seller', 'HESEVC'),
                             ('test/trades/ESS_PrimeBroker.txt', 'equities', 'Pay', 'Seller', 'Buyer', 'SESPXC'),
                             ('test/trades/CCIRSPrimeBroker.txt', 'rates', 'Rec', 'Buyer', 'Seller', 'SRCCCC'),
                             ('test/trades/CDSIndex_PB.txt', 'credits', 'Buy', 'Buyer', 'Seller', 'SCICCA')
                             ])
    def test_buyer_seller_and_CFI_values_correctly_populated_for_prime_broker_trade(self, case):
        self.intermediary = self.incoming
        trade, asset_class, direction, expected_sender, expected_receiver, expected_CFI = case

        sender_le, receiver_le = self.get_les_for_asset_class(asset_class)

        trade = AddressedPrimeBrokerTrade(trade,
                                          sender_le, receiver_le, self.intermediary.le.name,
                                          self.intermediary.le.name)
        trade.update('LFDT', 'Main', 'Direction Combo A', direction)

        trade_id = self.sender.composed_prime_brokered_trade_id(self.receiver, self.intermediary, trade.json())

        row = self.receiver.wait_for_row('Intermediated Deals', PrimeBrokered(trade_id))
        self.receiver._post_actions_affirm_dvh(row.dvh)

        row = self.intermediary.wait_for_row('Intermediated Deals', AgreedPrimeBrokered(trade_id))
        self.intermediary._post_actions_acceptaffirm_dvh(row.dvh)

        results = self.intermediary.blotter_search('Trade ID|is|{t}'.format(t=trade_id))

        self.assertEqual(len(results.rows), 1)
        self.assertEqual(results.rows[0].values['Booking State'], 'Released')
        self.assertEqual(results.rows[0].values['Contract State'], 'PrimeBrokered')

        # Intermediary gets notification for
        # Sender to Intermediary
        # Intermediary to Receiver
        expected = DoneNewPrimeBrokered(trade_id, self.receiver.participant.short_name)
        row = self.intermediary.wait_for_row('Active Deals', expected)
        intermediary_receiver_dvh = row.dvh
        receiver_trade_id = row.trade_id()

        expected = DoneNewPrimeBrokered(trade_id, self.sender.participant.short_name)
        row = self.intermediary.wait_for_row('Active Deals', expected)
        intermediary_sender_dvh = row.dvh
        sender_trade_id = row.trade_id()

        # Sender gets notification for the Sender to Intermediary trade
        expected = DoneNewPrimeBrokered(trade_id, self.intermediary.participant.short_name)
        row = self.sender.wait_for_row('Active Deals', expected)
        sender_dvh = row.dvh

        # Receiver gets notification for the Intermediary to Receiver trade
        expected = DoneNewPrimeBrokered(trade_id, self.intermediary.participant.short_name)
        row = self.receiver.wait_for_row('Active Deals', expected)
        receiver_dvh = row.dvh

        self.sender._post_actions_release_dvh(sender_dvh)
        self.intermediary._post_actions_release_dvh(intermediary_sender_dvh)

        self.receiver._post_actions_release_dvh(receiver_dvh)
        self.intermediary._post_actions_release_dvh(intermediary_receiver_dvh)

        results = self.intermediary.blotter_search('Trade ID|is|{t}'.format(t=sender_trade_id))

        self.assertEqual(len(results.rows), 1)
        self.assertEqual(results.rows[0].values['Booking State'], 'Released')
        self.assertEqual(results.rows[0].values['Contract State'], 'New-PrimeBrokered')

        results = self.intermediary.blotter_search('Trade ID|is|{t}'.format(t=receiver_trade_id))

        self.assertEqual(len(results.rows), 1)
        self.assertEqual(results.rows[0].values['Booking State'], 'Released')
        self.assertEqual(results.rows[0].values['Contract State'], 'New-PrimeBrokered')

        result = self.sender.blotter_search('Trade ID|is|{t}'.format(t=trade_id))
        sender_dvh = result.rows[0].dvh

        self.sender.get_deal_details(sender_dvh, 'Blotter')

        sender_side = self.sender.deal_details_control(sender_dvh, 'LFDT', 'DF Reporting_PB_A',
                                                       'Order Direction A_PB_A').v

        self.assertEqual(expected_sender, sender_side)

        CFI_value_sender = self.sender.deal_details_control(sender_dvh, 'LFDT', 'DF Reporting_PB_A', 'CFI_PB_A').v

        self.assertEqual(expected_CFI, CFI_value_sender)

        result = self.receiver.blotter_search('Trade ID|is|{t}'.format(t=trade_id))
        receiver_dvh = result.rows[0].dvh

        self.receiver.get_deal_details(receiver_dvh, 'Blotter')

        receiver_side = self.receiver.deal_details_control(receiver_dvh, 'LFDT', 'DF Reporting_PB_B',
                                                           'Order Direction B_PB_B').v
        self.assertEqual(expected_receiver, receiver_side)

        CFI_value_receiver = self.receiver.deal_details_control(receiver_dvh, 'LFDT', 'DF Reporting_PB_B', 'CFI_PB_B').v

        self.assertEqual(expected_CFI, CFI_value_receiver)

    @regime_tag('ESMA')
    @user_type_tag('Dealer')
    @interface_tag('TC_Web')
    @workflow_tag('Biamend', 'Increase')
    @keyword_tag('Buyer & Seller Determination')
    @specid_tag('RM-1687')
    @gen_curried_tests(case=[('test/trades/EIS.txt', 'equities', 'Pay', 'Seller', 'Buyer', 'SEIPXC'),
                             ('test/trades/ESS.txt', 'equities', 'Pay', 'Seller', 'Buyer', 'SESPXC')
                             ])
    def test_buyer_seller_and_CFI_values_correctly_populated_for_increase_workflow(self, case):
        trade, asset_class, direction, expected_sender, expected_receiver, expected_CFI = case

        sender_le, receiver_le = self.get_les_for_asset_class(asset_class)

        trade = AddressedTrade(trade, sender_le, receiver_le)
        trade.update('LFDT', 'Main', 'Direction Combo A', direction)

        trade_id = released_trade_id('direct', self.sender, self.receiver, trade.json())
        print 'trade_id', trade_id

        results = self.sender.blotter_search('Trade ID|is|{t}'.format(t=trade_id))
        sender_row = results.get_rows_by_trade_id(trade_id)

        sender_dvh = sender_row.dvh

        self.sender.get_deal_details(sender_dvh, 'Blotter')

        sender_side = self.sender.deal_details_control(sender_dvh, 'LFDT', 'DF Reporting', 'Order Direction A').v

        self.assertEqual(expected_sender, sender_side)

        CFI_value_sender = self.sender.deal_details_control(sender_dvh, 'LFDT', 'DF Reporting', 'CFI').v

        self.assertEqual(expected_CFI, CFI_value_sender)

        results = self.receiver.blotter_search('Trade ID|is|{t}'.format(t=trade_id))
        receiver_row = results.get_rows_by_trade_id(trade_id)
        receiver_dvh = receiver_row.dvh

        self.receiver.get_deal_details(receiver_dvh, 'Blotter')

        receiver_side = self.receiver.deal_details_control(receiver_dvh, 'LFDT', 'DF Reporting', 'Order Direction B').v
        self.assertEqual(expected_receiver, receiver_side)

        CFI_value_receiver = self.receiver.deal_details_control(receiver_dvh, 'LFDT', 'DF Reporting', 'CFI').v

        self.assertEqual(expected_CFI, CFI_value_receiver)

        # perform Increase on Released Trade
        dvh = self.sender.compose_pte_dvh_action(sender_dvh, 'biamend')

        self.sender.patch_trade_control(dvh, 'Amendment', 'Main', 'Amendment Reason', 'Increase')
        self.sender.patch_trade_control(dvh, 'Amendment', 'Main', 'OK', '_button_clicked_')

        self.sender.patch_trade_control(dvh, 'LFDT', 'Increase/Termination', 'IncTerm Number Of Shares', '1100')
        self.sender.patch_trade_control(dvh, 'LFDT', 'Increase/Termination', 'IncTerm Initial Price', '20000')

        self.sender.compose_trade_action_affirm(dvh)

        results = self.sender.blotter_search('Trade ID|is Base Trade ID|{t}'.format(t=trade_id))

        row1 = results.get_row(PendingAmended())
        new_trade_id = row1.values['Trade ID']

        inc_shares = self.sender.compose_window_control(row1.dvh, 'LFDT', 'Main', 'Number Of Shares').v
        self.assertEqual(
            self.sender.compose_window_control(row1.dvh, 'LFDT', 'Increase/Termination', 'IncTerm Remaining Shares').v,
            inc_shares)

        self.assertEqual(self.sender.compose_window_control(row1.dvh, 'LFDT', 'DF Reporting', 'Order Direction A').v,
                         expected_sender)

        row = self.receiver.wait_for_row('Amendments', Amended(new_trade_id))
        self.receiver._post_actions_pickup_dvh(row.dvh)
        row = self.receiver.wait_for_row('Active Deals', AmendedPick(new_trade_id))
        self.receiver._post_actions_affirm_dvh(row.dvh)
        self.receiver.release_amended_trade_id(new_trade_id)

        self.sender.wait_for_row('Active Deals', DoneAmended(new_trade_id))
        self.sender.release_amended_trade_id(new_trade_id)

        self.sender.get_notifications()
        results = self.sender.blotter_search('Trade ID|is|{t}'.format(t=trade_id))
        sender_released_row = results.get_rows_by_trade_id_and_version(trade_id, 2)
        self.assertEqual(sender_released_row.values['Booking State'], 'Released')
        self.assertEqual(sender_released_row.values['Contract State'], 'Amended')
        self.assertEqual(
            self.sender.compose_window_control(sender_released_row.dvh, 'LFDT', 'DF Reporting', 'Order Direction A').v,
            expected_sender)
        self.assertEqual(self.sender.compose_window_control(sender_released_row.dvh, 'LFDT', 'DF Reporting', 'CFI').v,
                         expected_CFI)

        results = self.receiver.blotter_search('Trade ID|is|{t}'.format(t=trade_id))
        receiver_released_row = results.get_rows_by_trade_id_and_version(trade_id, 2)
        self.assertEqual(receiver_released_row.values['Booking State'], 'Released')
        self.assertEqual(receiver_released_row.values['Contract State'], 'Amended')
        self.assertEqual(self.receiver.compose_window_control(receiver_released_row.dvh, 'LFDT', 'DF Reporting',
                                                              'Order Direction B').v, expected_receiver)
        self.assertEqual(
            self.receiver.compose_window_control(receiver_released_row.dvh, 'LFDT', 'DF Reporting', 'CFI').v,
            expected_CFI)

    @regime_tag('ESMA')
    @user_type_tag('Dealer')
    @interface_tag('TC_Web')
    @workflow_tag('Biamend', 'Decrease')
    @keyword_tag('Buyer & Seller Determination')
    @specid_tag('RM-1687')
    @gen_curried_tests(case=[('test/trades/EIO.txt', 'equities', 'Buy', 'Buyer', 'Seller', 'HEIEVC'),
                             ('test/trades/ESO_ESMA.txt', 'equities', 'Buy', 'Buyer', 'Seller', 'HESEVC')
                             ])
    def test_buyer_seller_and_CFI_values_correctly_populated_for_decrease_workflow(self, case):
        trade, asset_class, direction, expected_sender, expected_receiver, expected_CFI = case

        sender_le, receiver_le = self.get_les_for_asset_class(asset_class)

        trade = AddressedTrade(trade, sender_le, receiver_le)
        trade.update('LFDT', 'Main', 'Direction Combo A', direction)

        trade_id = released_trade_id('direct', self.sender, self.receiver, trade.json())

        results1 = self.sender.blotter_search('Trade ID|is|{t}'.format(t=trade_id))
        sender_row = results1.get_rows_by_trade_id(trade_id)
        sender_dvh = sender_row.dvh
        self.sender.get_deal_details(sender_dvh, 'Blotter')
        sender_side = self.sender.deal_details_control(sender_dvh, 'LFDT', 'DF Reporting', 'Order Direction A').v
        self.assertEqual(expected_sender, sender_side)

        CFI_value_sender = self.sender.deal_details_control(sender_dvh, 'LFDT', 'DF Reporting', 'CFI').v
        self.assertEqual(expected_CFI, CFI_value_sender)

        results2 = self.receiver.blotter_search('Trade ID|is|{t}'.format(t=trade_id))
        receiver_row = results2.get_rows_by_trade_id(trade_id)
        receiver_dvh = receiver_row.dvh
        self.receiver.get_deal_details(receiver_dvh, 'Blotter')
        receiver_side = self.receiver.deal_details_control(receiver_dvh, 'LFDT', 'DF Reporting', 'Order Direction B').v
        self.assertEqual(expected_receiver, receiver_side)

        CFI_value_receiver = self.receiver.deal_details_control(receiver_dvh, 'LFDT', 'DF Reporting', 'CFI').v
        self.assertEqual(expected_CFI, CFI_value_receiver)

        # perform Decrease on Released Trade
        dvh = self.sender.compose_pte_dvh_action(sender_dvh, 'biamend')

        self.sender.patch_trade_control(dvh, 'Amendment', 'Main', 'Amendment Reason', 'Decrease')
        self.sender.patch_trade_control(dvh, 'Amendment', 'Main', 'Decrease Type', 'Partial')
        self.sender.patch_trade_control(dvh, 'Amendment', 'Main', 'OK', '_button_clicked_')

        self.sender.patch_trade_control(dvh, 'LFDT', 'Increase/Decrease', 'Inc/Dec Quantity', '20')
        self.sender.patch_trade_control(dvh, 'LFDT', 'Increase/Decrease', 'Inc/Dec Premium', '50')
        self.sender.compose_trade_action_affirm(dvh)

        results = self.sender.blotter_search('Trade ID|is|{t}'.format(t=trade_id))

        row1 = results.get_rows_by_trade_id_and_version(trade_id, 2)

        dec_quantity = self.sender.compose_window_control(row1.dvh, 'LFDT', 'Main', 'Option Quantity').v

        self.assertEqual(
            self.sender.compose_window_control(row1.dvh, 'LFDT', 'Increase/Decrease', 'Inc/Dec Remaining Contracts').v,
            dec_quantity)

        self.assertEqual(row1.values['Contract State'], 'Amended')
        self.assertEqual(row1.values['Booking State'], 'Pending')

        row = self.receiver.wait_for_row('Amendments', Amended(trade_id))
        self.receiver._post_actions_pickup_dvh(row.dvh)
        row = self.receiver.wait_for_row('Active Deals', AmendedPick(trade_id))
        self.receiver._post_actions_affirm_dvh(row.dvh)
        self.receiver.release_amended_trade_id(trade_id)

        self.sender.wait_for_row('Active Deals', DoneAmended(trade_id))
        self.sender.release_amended_trade_id(trade_id)

        results = self.sender.blotter_search('Trade ID|is|{t}'.format(t=trade_id))
        sender_released_row = results.get_rows_by_trade_id_and_version(trade_id, 2)
        self.assertEqual(sender_released_row.values['Booking State'], 'Released')
        self.assertEqual(sender_released_row.values['Contract State'], 'Amended')
        self.assertEqual(
            self.sender.compose_window_control(sender_released_row.dvh, 'LFDT', 'DF Reporting', 'Order Direction A').v,
            expected_sender)
        self.assertEqual(self.sender.compose_window_control(sender_released_row.dvh, 'LFDT', 'DF Reporting', 'CFI').v,
                         expected_CFI)

        results = self.receiver.blotter_search('Trade ID|is|{t}'.format(t=trade_id))
        receiver_released_row = results.get_rows_by_trade_id_and_version(trade_id, 2)
        self.assertEqual(receiver_released_row.values['Booking State'], 'Released')
        self.assertEqual(receiver_released_row.values['Contract State'], 'Amended')
        self.assertEqual(self.receiver.compose_window_control(receiver_released_row.dvh, 'LFDT', 'DF Reporting',
                                                              'Order Direction B').v, expected_receiver)
        self.assertEqual(
            self.receiver.compose_window_control(receiver_released_row.dvh, 'LFDT', 'DF Reporting', 'CFI').v,
            expected_CFI)

    @regime_tag('ESMA')
    @user_type_tag('Dealer')
    @interface_tag('TC_Web')
    @workflow_tag('Exercise')
    @keyword_tag('Buyer & Seller Determination')
    @specid_tag('RM-1687')
    @gen_curried_tests(case=[('test/trades/EIO_American.txt', 'equities', 'Buy', 'Buyer', 'Seller', 'HEIAVC'),
                             ('test/trades/ESO_American_ESMA.txt', 'equities', 'Buy', 'Buyer', 'Seller', 'HESAVP')
                             ])
    def test_buyer_seller_and_CFI_values_correctly_populated_for_exercise_workflow(self, case):
        trade, asset_class, direction, expected_sender, expected_receiver, expected_CFI = case

        sender_le, receiver_le = self.get_les_for_asset_class(asset_class)

        trade = AddressedTrade(trade, sender_le, receiver_le)
        trade.update('LFDT', 'Main', 'Direction Combo A', direction)

        trade_id = released_trade_id('direct', self.sender, self.receiver, trade.json())

        results1 = self.sender.blotter_search('Trade ID|is|{t}'.format(t=trade_id))
        sender_row = results1.get_rows_by_trade_id(trade_id)
        sender_dvh = sender_row.dvh
        self.sender.get_deal_details(sender_dvh, 'Blotter')
        sender_side = self.sender.deal_details_control(sender_dvh, 'LFDT', 'DF Reporting', 'Order Direction A').v
        self.assertEqual(expected_sender, sender_side)

        CFI_value_sender = self.sender.deal_details_control(sender_dvh, 'LFDT', 'DF Reporting', 'CFI').v
        self.assertEqual(expected_CFI, CFI_value_sender)

        results2 = self.receiver.blotter_search('Trade ID|is|{t}'.format(t=trade_id))
        receiver_row = results2.get_rows_by_trade_id(trade_id)
        receiver_dvh = receiver_row.dvh
        self.receiver.get_deal_details(receiver_dvh, 'Blotter')
        receiver_side = self.receiver.deal_details_control(receiver_dvh, 'LFDT', 'DF Reporting', 'Order Direction B').v
        self.assertEqual(expected_receiver, receiver_side)

        CFI_value_receiver = self.receiver.deal_details_control(receiver_dvh, 'LFDT', 'DF Reporting', 'CFI').v
        self.assertEqual(expected_CFI, CFI_value_receiver)

        # perform Full Exercise on Released Trade
        values = [
            {'page': 'Exercise', 'field': 'Exercise Price', 'value': '2000'},
            {'page': 'Exercise', 'field': 'Exercise Price Currency', 'value': 'EUR'}
        ]

        exercise_type = 'Full'

        dvh = self.sender.compose_pte_exercise_option(trade_id, self.receiver, values, exercise_type)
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
        sender_row = results.get_rows_by_trade_id_and_version(trade_id, 2)
        self.assertTrue(results.all_rows_have_value('Booking State', 'Released'))
        self.assertEqual(results.rows[0].values['Contract State'], 'Exercised')
        self.assertEqual(results.rows[1].values['Contract State'], 'New')
        self.assertEqual(
            self.sender.compose_window_control(sender_row.dvh, 'LFDT', 'DF Reporting', 'Order Direction A').v,
            expected_sender)
        self.assertEqual(self.sender.compose_window_control(sender_row.dvh, 'LFDT', 'DF Reporting', 'CFI').v,
                         expected_CFI)

        results = self.receiver.blotter_search('Trade ID|is|{t}'.format(t=trade_id))
        receiver_row = results.get_rows_by_trade_id_and_version(trade_id, 2)
        self.assertEqual(receiver_row.values['Booking State'], 'Released')
        self.assertEqual(receiver_row.values['Contract State'], 'Exercised')
        self.assertEqual(
            self.receiver.compose_window_control(receiver_row.dvh, 'LFDT', 'DF Reporting', 'Order Direction B').v,
            expected_receiver)
        self.assertEqual(self.receiver.compose_window_control(receiver_row.dvh, 'LFDT', 'DF Reporting', 'CFI').v,
                         expected_CFI)

    @regime_tag('ESMA')
    @user_type_tag('Dealer')
    @interface_tag('TC_Web')
    @workflow_tag('Biamend')
    @keyword_tag('Buyer & Seller Determination')
    @specid_tag('RM-1687')
    @gen_curried_tests(case=[('test/trades/IRS.txt', 'rates', 'Pay', 'Buyer', 'Seller', 'SRCCSC'),
                             ('test/trades/EIS.txt', 'equities', 'Pay', 'Seller', 'Buyer', 'SEIPXC')
                             ])
    def test_the_buyer_seller_and_CFI_values_are_correctly_populating_for_biamend_in_ui(self, case):

        trade, asset_class, direction, expected_sender, expected_receiver, expected_CFI = case
        sender_le, receiver_le = self.get_les_for_asset_class(asset_class)
        trade = AddressedTrade(trade, sender_le, receiver_le)
        trade.update('LFDT', 'Main', 'Direction Combo A', direction)

        trade_id = released_trade_id('direct', self.sender, self.receiver, trade.json())
        results1 = self.sender.blotter_search('Trade ID|is|{t}'.format(t=trade_id))
        sender_row = results1.get_rows_by_trade_id(trade_id)
        sender_dvh = sender_row.dvh
        self.sender.get_deal_details(sender_dvh, 'Blotter')
        sender_side = self.sender.deal_details_control(sender_dvh, 'LFDT', 'DF Reporting', 'Order Direction A').v
        self.assertEqual(expected_sender, sender_side)

        CFI_value_sender = self.sender.deal_details_control(sender_dvh, 'LFDT', 'DF Reporting', 'CFI').v
        self.assertEqual(expected_CFI, CFI_value_sender)

        results2 = self.receiver.blotter_search('Trade ID|is|{t}'.format(t=trade_id))
        receiver_row = results2.get_rows_by_trade_id(trade_id)
        receiver_dvh = receiver_row.dvh
        self.receiver.get_deal_details(receiver_dvh, 'Blotter')
        receiver_side = self.receiver.deal_details_control(receiver_dvh, 'LFDT', 'DF Reporting', 'Order Direction B').v
        self.assertEqual(expected_receiver, receiver_side)

        CFI_value_receiver = self.receiver.deal_details_control(receiver_dvh, 'LFDT', 'DF Reporting', 'CFI').v
        self.assertEqual(expected_CFI, CFI_value_receiver)

        # Perform Biamend on Released Trade
        values = [{'page': 'Main', 'field': 'Direction Combo A', 'value': 'Rec'}]
        if asset_class == 'equities':

            dvh = self.sender.compose_pte_dvh_action(sender_dvh, 'biamend')
            self.sender.patch_trade_control(dvh, 'Amendment', 'Main', 'Amendment Reason', 'Amendment')
            self.sender.patch_trade_control(dvh, 'Amendment', 'Main', 'OK', '_button_clicked_')
            self.sender.patch_trade_control(dvh, 'LFDT', 'Main', 'Direction Combo A', 'Rec')
            self.sender.compose_trade_action_affirm(dvh)
            results = self.sender.blotter_search('Trade ID|is Base Trade ID|{t}'.format(t=trade_id))
            self.assertEqual(results.rows[0].values['Contract State'], 'Amended')
            self.assertEqual(results.rows[0].values['Booking State'], 'Pending')
            new_trade_id = results.rows[0].trade_id()

            row = self.receiver.wait_for_row('Amendments', Amended(new_trade_id))
            self.receiver._post_actions_pickup_dvh(row.dvh)
            row = self.receiver.wait_for_row('Active Deals', AmendedPick(new_trade_id))
            self.receiver._post_actions_affirm_dvh(row.dvh)
            self.receiver.release_amended_trade_id(new_trade_id)

            self.sender.wait_for_row('Active Deals', DoneAmended(new_trade_id))
            self.sender.release_amended_trade_id(new_trade_id)

            results = self.sender.wait_for_blotter_search('Trade ID|is|{t}'.format(t=trade_id),
                                                          Row(values={'Version': '2'}))
            sender_released_row = results.get_rows_by_trade_id_and_version(trade_id, 2)
            self.assertEqual(sender_released_row.values['Booking State'], 'Released')
            self.assertEqual(sender_released_row.values['Contract State'], 'Amended')
            self.assertEqual(self.sender.compose_window_control(sender_released_row.dvh, 'LFDT', 'DF Reporting',
                                                                'Order Direction A').v, expected_receiver)
            self.assertEqual(self.sender.compose_window_control(sender_released_row.dvh, 'LFDT', 'DF Reporting',
                                                                'CFI').v, expected_CFI)

            results = self.receiver.wait_for_blotter_search('Trade ID|is|{t}'.format(t=trade_id),
                                                            Row(values={'Version': '2'}))
            receiver_released_row = results.get_rows_by_trade_id_and_version(trade_id, 2)
            self.assertEqual(receiver_released_row.values['Booking State'], 'Released')
            self.assertEqual(receiver_released_row.values['Contract State'], 'Amended')
            self.assertEqual(self.receiver.compose_window_control(receiver_released_row.dvh, 'LFDT', 'DF Reporting',
                                                                  'Order Direction B').v, expected_sender)
            self.assertEqual(self.receiver.compose_window_control(receiver_released_row.dvh, 'LFDT', 'DF Reporting',
                                                                  'CFI').v, expected_CFI)

        else:
            released_biamended_deal(self.sender, self.receiver, trade_id, 1, 'Amendment', values)

            results = self.receiver.blotter_search('Trade ID|is|{t}'.format(t=trade_id))
            receiver_released_row = results.get_rows_by_trade_id_and_version(trade_id, 2)
            self.assertEqual(receiver_released_row.values['Booking State'], 'Released')
            self.assertEqual(receiver_released_row.values['Contract State'], 'Amended')
            self.assertEqual(self.receiver.compose_window_control(receiver_released_row.dvh, 'LFDT', 'DF Reporting',
                                                                  'Order Direction B').v, expected_sender)
            self.assertEqual(self.receiver.compose_window_control(receiver_released_row.dvh, 'LFDT', 'DF Reporting',
                                                                  'CFI').v, expected_CFI)

            results = self.sender.blotter_search('Trade ID|is|{t}'.format(t=trade_id))
            sender_released_row = results.get_rows_by_trade_id_and_version(trade_id, 2)
            self.assertEqual(sender_released_row.values['Booking State'], 'Released')
            self.assertEqual(sender_released_row.values['Contract State'], 'Amended')
            self.assertEqual(self.sender.compose_window_control(sender_released_row.dvh, 'LFDT', 'DF Reporting',
                                                                'Order Direction A').v, expected_receiver)
            self.assertEqual(self.sender.compose_window_control(sender_released_row.dvh, 'LFDT', 'DF Reporting',
                                                                'CFI').v, expected_CFI)

    @regime_tag('ESMA')
    @user_type_tag('Dealer')
    @interface_tag('TC_Web')
    @workflow_tag('Cancel - Booked in Error')
    @keyword_tag('Buyer & Seller Determination')
    @specid_tag('RM-1687')
    @gen_curried_tests(case=[('test/trades/IRS.txt', 'rates', 'Pay', 'Buyer', 'Seller', 'SRCCSC'),
                             ('test/trades/EIO.txt', 'equities', 'Buy', 'Buyer', 'Seller', 'HEIEVC')
                             ])
    def test_buyer_seller_and_CFI_values_correctly_populated_for_cancel_workflow(self, case):
        trade, asset_class, direction, expected_sender, expected_receiver, expected_CFI = case

        sender_le, receiver_le = self.get_les_for_asset_class(asset_class)

        trade = AddressedTrade(trade, sender_le, receiver_le)
        trade.update('LFDT', 'Main', 'Direction Combo A', direction)

        trade_id = released_trade_id('direct', self.sender, self.receiver, trade.json())

        results1 = self.sender.blotter_search('Trade ID|is|{t}'.format(t=trade_id))
        sender_row = results1.get_rows_by_trade_id(trade_id)
        sender_dvh = sender_row.dvh
        self.sender.get_deal_details(sender_dvh, 'Blotter')
        sender_side = self.sender.deal_details_control(sender_dvh, 'LFDT', 'DF Reporting', 'Order Direction A').v
        self.assertEqual(expected_sender, sender_side)

        CFI_value_sender = self.sender.deal_details_control(sender_dvh, 'LFDT', 'DF Reporting', 'CFI').v
        self.assertEqual(expected_CFI, CFI_value_sender)

        results2 = self.receiver.blotter_search('Trade ID|is|{t}'.format(t=trade_id))
        receiver_row = results2.get_rows_by_trade_id(trade_id)
        receiver_dvh = receiver_row.dvh
        self.receiver.get_deal_details(receiver_dvh, 'Blotter')
        receiver_side = self.receiver.deal_details_control(receiver_dvh, 'LFDT', 'DF Reporting', 'Order Direction B').v
        self.assertEqual(expected_receiver, receiver_side)

        CFI_value_receiver = self.receiver.deal_details_control(receiver_dvh, 'LFDT', 'DF Reporting', 'CFI').v
        self.assertEqual(expected_CFI, CFI_value_receiver)

        # perform Cancellation on Released Trade

        values = [
            {
                "page": "Processing", "field": "Cancellation Reason", "value": "Booked in Error"
            }
        ]

        if asset_class == 'rates':
            released_cancelled_deal(self.sender, self.receiver, trade_id, 1, values)
        else:
            released_cancelled_deal(self.sender, self.receiver, trade_id, 1, "")

        results = self.sender.blotter_search('Trade ID|is|{t}'.format(t=trade_id))
        sender_row = results.get_rows_by_trade_id_and_version(trade_id, 2)
        self.assertEqual(sender_row.values['Contract State'], 'Cancelled')
        self.assertEqual(sender_row.values['Booking State'], 'Released')
        self.assertEqual(
            self.sender.compose_window_control(sender_row.dvh, 'LFDT', 'DF Reporting', 'Order Direction A').v,
            expected_sender)
        self.assertEqual(self.sender.compose_window_control(sender_row.dvh, 'LFDT', 'DF Reporting', 'CFI').v,
                         expected_CFI)

        results = self.receiver.blotter_search('Trade ID|is|{t}'.format(t=trade_id))
        receiver_row = results.get_rows_by_trade_id_and_version(trade_id, 2)
        self.assertEqual(receiver_row.values['Contract State'], 'Cancelled')
        self.assertEqual(receiver_row.values['Booking State'], 'Released')
        self.assertEqual(
            self.sender.compose_window_control(receiver_row.dvh, 'LFDT', 'DF Reporting', 'Order Direction B').v,
            expected_receiver)
        self.assertEqual(self.sender.compose_window_control(receiver_row.dvh, 'LFDT', 'DF Reporting', 'CFI').v,
                         expected_CFI)

    @regime_tag('ESMA')
    @user_type_tag('Dealer')
    @interface_tag('TC_Web')
    @workflow_tag('Biamend', 'Corporate Action')
    @keyword_tag('Buyer & Seller Determination')
    @specid_tag('RM-1687')
    @gen_curried_tests(case=[('test/trades/ESS.txt', 'equities', 'Pay', 'Seller', 'Buyer', 'SESPXC')
                             ])
    def test_buyer_seller_and_CFI_values_correctly_populated_for_corporate_action_workflow(self, case):
        trade, asset_class, direction, expected_sender, expected_receiver, expected_CFI = case

        sender_le, receiver_le = self.get_les_for_asset_class(asset_class)

        trade = AddressedTrade(trade, sender_le, receiver_le)
        trade.update('LFDT', 'Main', 'Direction Combo A', direction)

        trade_id = released_trade_id('direct', self.sender, self.receiver, trade.json())

        results1 = self.sender.blotter_search('Trade ID|is|{t}'.format(t=trade_id))
        sender_row = results1.get_rows_by_trade_id(trade_id)
        sender_dvh = sender_row.dvh
        self.sender.get_deal_details(sender_dvh, 'Blotter')
        sender_side = self.sender.deal_details_control(sender_dvh, 'LFDT', 'DF Reporting', 'Order Direction A').v
        self.assertEqual(expected_sender, sender_side)

        CFI_value_sender = self.sender.deal_details_control(sender_dvh, 'LFDT', 'DF Reporting', 'CFI').v
        self.assertEqual(expected_CFI, CFI_value_sender)

        results2 = self.receiver.blotter_search('Trade ID|is|{t}'.format(t=trade_id))
        receiver_row = results2.get_rows_by_trade_id(trade_id)
        receiver_dvh = receiver_row.dvh
        self.receiver.get_deal_details(receiver_dvh, 'Blotter')
        receiver_side = self.receiver.deal_details_control(receiver_dvh, 'LFDT', 'DF Reporting', 'Order Direction B').v
        self.assertEqual(expected_receiver, receiver_side)

        CFI_value_receiver = self.receiver.deal_details_control(receiver_dvh, 'LFDT', 'DF Reporting', 'CFI').v
        self.assertEqual(expected_CFI, CFI_value_receiver)

        # perform Corporate Action on Released Trade

        dvh = self.sender.compose_pte_dvh_action(sender_row.dvh, 'biamend')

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

        results = self.sender.blotter_search('Trade ID|is|{t}'.format(t=new_trade_id))
        sender_row = results.get_rows_by_trade_id_and_version(new_trade_id, 1)
        self.assertEqual(sender_row.values['Booking State'], 'Released')
        self.assertEqual(sender_row.values['Contract State'], 'Amended')
        self.assertEqual(
            self.sender.compose_window_control(sender_row.dvh, 'LFDT', 'DF Reporting', 'Order Direction A').v,
            expected_sender)
        self.assertEqual(self.sender.compose_window_control(sender_row.dvh, 'LFDT', 'DF Reporting', 'CFI').v,
                         expected_CFI)

        results = self.receiver.blotter_search('Trade ID|is|{t}'.format(t=new_trade_id))
        receiver_row = results.get_rows_by_trade_id_and_version(new_trade_id, 1)
        self.assertEqual(receiver_row.values['Booking State'], 'Released')
        self.assertEqual(receiver_row.values['Contract State'], 'Amended')
        self.assertEqual(
            self.receiver.compose_window_control(receiver_row.dvh, 'LFDT', 'DF Reporting', 'Order Direction B').v,
            expected_receiver)
        self.assertEqual(self.receiver.compose_window_control(receiver_row.dvh, 'LFDT', 'DF Reporting', 'CFI').v,
                         expected_CFI)

    @regime_tag('ESMA')
    @user_type_tag('Dealer')
    @interface_tag('TC_Web')
    @workflow_tag('Biamend', 'Partial Termination')
    @keyword_tag('Buyer & Seller Determination')
    @specid_tag('RM-1687')
    @gen_curried_tests(case=[('test/trades/IRS.txt', 'rates', 'Pay', 'Buyer', 'Seller', 'SRCCSC'),
                             ('test/trades/EIS.txt', 'equities', 'Pay', 'Seller', 'Buyer', 'SEIPXC')
                             ])
    def test_buyer_seller_and_CFI_values_correctly_populated_for_partial_termination_workflow(self, case):
        trade, asset_class, direction, expected_sender, expected_receiver, expected_CFI = case

        sender_le, receiver_le = self.get_les_for_asset_class(asset_class)

        trade = AddressedTrade(trade, sender_le, receiver_le)
        trade.update('LFDT', 'Main', 'Direction Combo A', direction)

        trade_id = released_trade_id('direct', self.sender, self.receiver, trade.json())
        print 'trade_id', trade_id
        results1 = self.sender.blotter_search('Trade ID|is|{t}'.format(t=trade_id))
        sender_row = results1.get_rows_by_trade_id(trade_id)
        sender_dvh = sender_row.dvh
        self.sender.get_deal_details(sender_dvh, 'Blotter')
        sender_side = self.sender.deal_details_control(sender_dvh, 'LFDT', 'DF Reporting', 'Order Direction A').v
        self.assertEqual(expected_sender, sender_side)

        CFI_value_sender = self.sender.deal_details_control(sender_dvh, 'LFDT', 'DF Reporting', 'CFI').v
        self.assertEqual(expected_CFI, CFI_value_sender)

        results2 = self.receiver.blotter_search('Trade ID|is|{t}'.format(t=trade_id))
        receiver_row = results2.get_rows_by_trade_id(trade_id)
        receiver_dvh = receiver_row.dvh
        self.receiver.get_deal_details(receiver_dvh, 'Blotter')
        receiver_side = self.receiver.deal_details_control(receiver_dvh, 'LFDT', 'DF Reporting', 'Order Direction B').v
        self.assertEqual(expected_receiver, receiver_side)

        CFI_value_receiver = self.receiver.deal_details_control(receiver_dvh, 'LFDT', 'DF Reporting', 'CFI').v
        self.assertEqual(expected_CFI, CFI_value_receiver)

        # perform Partial Termination on Released Trade

        values = [
            {'page': 'Main', 'field': "Notional", 'value': "500,000.00"}
        ]

        if asset_class == 'rates':
            released_biamended_deal(self.sender, self.receiver, trade_id, 1, 'Partial Termination', values)

            results = self.sender.blotter_search('Trade ID|is|{t}'.format(t=trade_id))
            sender_row = results.get_rows_by_trade_id_and_version(trade_id, 2)
            self.assertEqual(sender_row.values['Contract State'], 'Amended')
            self.assertEqual(self.sender.compose_window_control(sender_row.dvh, 'LFDT', 'Main', 'Notional').v,
                             '500,000.00')
            self.assertEqual(
                self.sender.compose_window_control(sender_row.dvh, 'LFDT', 'DF Reporting', 'Order Direction A').v,
                expected_sender)
            self.assertEqual(self.sender.compose_window_control(sender_row.dvh, 'LFDT', 'DF Reporting', 'CFI').v,
                             expected_CFI)

            results = self.receiver.blotter_search('Trade ID|is|{t}'.format(t=trade_id))
            receiver_row = results.get_rows_by_trade_id_and_version(trade_id, 2)
            self.assertEqual(receiver_row.values['Contract State'], 'Amended')
            self.assertEqual(self.receiver.compose_window_control(receiver_row.dvh, 'LFDT', 'Main', 'Notional').v,
                             '500,000.00')
            self.assertEqual(
                self.receiver.compose_window_control(receiver_row.dvh, 'LFDT', 'DF Reporting', 'Order Direction B').v,
                expected_receiver)
            self.assertEqual(self.receiver.compose_window_control(receiver_row.dvh, 'LFDT', 'DF Reporting', 'CFI').v,
                             expected_CFI)

        else:
            dvh = self.sender.compose_pte_dvh_action(sender_dvh, 'biamend')

            self.sender.patch_trade_control(dvh, 'Amendment', 'Main', 'Amendment Reason', 'Termination')
            self.sender.patch_trade_control(dvh, 'Amendment', 'Main', 'Termination Type', 'Partial')
            self.sender.patch_trade_control(dvh, 'Amendment', 'Main', 'OK', '_button_clicked_')
            self.sender.patch_trade_control(dvh, 'LFDT', 'Increase/Termination', 'IncTerm Number Of Shares', '200')
            self.sender.patch_trade_control(dvh, 'LFDT', 'Increase/Termination', 'IncTerm Initial Price', '10000')

            self.sender.compose_trade_action_affirm(dvh)

            results = self.sender.blotter_search('Trade ID|is Base Trade ID|{t}'.format(t=trade_id))

            row1 = results.get_row(PendingAmended())
            new_trade_id = row1.values['Trade ID']

            term_shares = self.sender.compose_window_control(row1.dvh, 'LFDT', 'Main', 'Number Of Shares').v
            self.assertEqual(self.sender.compose_window_control(row1.dvh, 'LFDT', 'Increase/Termination',
                                                                'IncTerm Remaining Shares').v, term_shares)

            self.assertEqual(
                self.sender.compose_window_control(row1.dvh, 'LFDT', 'DF Reporting', 'Order Direction A').v,
                expected_sender)

            row = self.receiver.wait_for_row('Amendments', Amended(new_trade_id))
            self.receiver._post_actions_pickup_dvh(row.dvh)
            row = self.receiver.wait_for_row('Active Deals', AmendedPick(new_trade_id))
            self.receiver._post_actions_affirm_dvh(row.dvh)
            self.receiver.release_amended_trade_id(new_trade_id)

            self.sender.wait_for_row('Active Deals', DoneAmended(new_trade_id))
            self.sender.release_amended_trade_id(new_trade_id)

            self.sender.get_notifications()
            results = self.sender.blotter_search('Trade ID|is|{t}'.format(t=trade_id))
            sender_released_row = results.get_rows_by_trade_id_and_version(trade_id, 2)
            self.assertEqual(sender_released_row.values['Booking State'], 'Released')
            self.assertEqual(sender_released_row.values['Contract State'], 'Amended')
            self.assertEqual(self.sender.compose_window_control(sender_released_row.dvh, 'LFDT', 'DF Reporting',
                                                                'Order Direction A').v, expected_sender)
            self.assertEqual(
                self.sender.compose_window_control(sender_released_row.dvh, 'LFDT', 'DF Reporting', 'CFI').v,
                expected_CFI)

            results = self.receiver.blotter_search('Trade ID|is|{t}'.format(t=trade_id))
            receiver_released_row = results.get_rows_by_trade_id_and_version(trade_id, 2)
            self.assertEqual(receiver_released_row.values['Booking State'], 'Released')
            self.assertEqual(receiver_released_row.values['Contract State'], 'Amended')
            self.assertEqual(self.receiver.compose_window_control(receiver_released_row.dvh, 'LFDT', 'DF Reporting',
                                                                  'Order Direction B').v, expected_receiver)
            self.assertEqual(
                self.receiver.compose_window_control(receiver_released_row.dvh, 'LFDT', 'DF Reporting', 'CFI').v,
                expected_CFI)

    @regime_tag('ESMA')
    @user_type_tag('Dealer')
    @interface_tag('TC_Web')
    @workflow_tag('Biamend', 'Exit')
    @keyword_tag('Buyer & Seller Determination')
    @specid_tag('RM-1687')
    @gen_curried_tests(case=[('test/trades/IRS.txt', 'rates', 'Pay', 'Buyer', 'Seller', 'SRCCSC'),
                             ('test/trades/EIS.txt', 'equities', 'Pay', 'Seller', 'Buyer', 'SEIPXC')
                             ])
    def test_the_buyer_seller_and_CFI_values_are_correctly_populating_for_exit_in_ui(self, case):

        trade, asset_class, direction, expected_sender, expected_receiver, expected_CFI = case
        sender_le, receiver_le = self.get_les_for_asset_class(asset_class)

        trade = AddressedTrade(trade, sender_le, receiver_le)
        trade.update('LFDT', 'Main', 'Direction Combo A', direction)

        trade_id = released_trade_id('direct', self.sender, self.receiver, trade.json())
        print "trade id is :", trade_id
        results1 = self.sender.blotter_search('Trade ID|is|{t}'.format(t=trade_id))
        sender_row = results1.get_rows_by_trade_id(trade_id)
        sender_dvh = sender_row.dvh
        self.sender.get_deal_details(sender_dvh, 'Blotter')
        sender_side = self.sender.deal_details_control(sender_dvh, 'LFDT', 'DF Reporting', 'Order Direction A').v
        self.assertEqual(expected_sender, sender_side)

        CFI_value_sender = self.sender.deal_details_control(sender_dvh, 'LFDT', 'DF Reporting', 'CFI').v
        self.assertEqual(expected_CFI, CFI_value_sender)

        results2 = self.receiver.blotter_search('Trade ID|is|{t}'.format(t=trade_id))
        receiver_row = results2.get_rows_by_trade_id(trade_id)
        receiver_dvh = receiver_row.dvh
        self.receiver.get_deal_details(receiver_dvh, 'Blotter')
        receiver_side = self.receiver.deal_details_control(receiver_dvh, 'LFDT', 'DF Reporting', 'Order Direction B').v
        self.assertEqual(expected_receiver, receiver_side)

        CFI_value_receiver = self.receiver.deal_details_control(receiver_dvh, 'LFDT', 'DF Reporting', 'CFI').v
        self.assertEqual(expected_CFI, CFI_value_receiver)

        ##Exit Workflow
        values = [
            {'page': "Processing", 'field': "Exit Reason", 'value': "exit reason please"}
        ]
        if asset_class == 'equities':
            dvh = self.sender.compose_pte_dvh_action(sender_dvh, 'biamend')
            self.sender.patch_trade_control(dvh, 'Amendment', 'Main', 'Amendment Reason', 'Exit')
            self.sender.patch_trade_control(dvh, 'Amendment', 'Main', 'OK', '_button_clicked_')
            self.sender.patch_trade_control(dvh, 'LFDT', 'Processing', 'Exit Reason', 'exit reason please')
            self.sender.compose_trade_action_affirm(dvh)
            results = self.sender.blotter_search('Trade ID|is Base Trade ID|{t}'.format(t=trade_id))
            self.assertEqual(results.rows[0].values['Contract State'], 'Exit')
            self.assertEqual(results.rows[0].values['Booking State'], 'Pending')
            new_trade_id = results.rows[0].trade_id()
            row1 = self.sender.wait_for_row('Active Deals', SubmittedExit(new_trade_id))

            row = self.receiver.wait_for_row('Amendments', Exit(new_trade_id))
            self.receiver._post_actions_affirm_dvh(row.dvh)
            row = self.receiver.wait_for_row('Active Deals', DoneExit(new_trade_id))
            self.receiver._post_actions_release_dvh(row.dvh)
            print "New Trade Id is:", new_trade_id
            row1 = self.sender.wait_for_row('Active Deals', DoneExit(new_trade_id))
            self.sender._post_actions_release_dvh(row1.dvh)

            results = self.sender.wait_for_blotter_search('Trade ID|is|{t}'.format(t=trade_id),
                                                          Row(values={'Version': '2'}))
            sender_released_row = results.get_rows_by_trade_id_and_version(trade_id, 2)
            self.assertEqual(sender_released_row.values['Booking State'], 'Released')
            self.assertEqual(sender_released_row.values['Contract State'], 'Exit')
            self.assertEqual(self.sender.compose_window_control(sender_released_row.dvh, 'LFDT', 'DF Reporting',
                                                                'Order Direction A').v, expected_sender)
            self.assertEqual(self.sender.compose_window_control(sender_released_row.dvh, 'LFDT', 'DF Reporting',
                                                                'CFI').v, expected_CFI)

            results = self.receiver.wait_for_blotter_search('Trade ID|is|{t}'.format(t=trade_id),
                                                            Row(values={'Version': '2'}))
            receiver_released_row = results.get_rows_by_trade_id_and_version(trade_id, 2)
            self.assertEqual(receiver_released_row.values['Booking State'], 'Released')
            self.assertEqual(receiver_released_row.values['Contract State'], 'Exit')
            self.assertEqual(self.receiver.compose_window_control(receiver_released_row.dvh, 'LFDT', 'DF Reporting',
                                                                  'Order Direction B').v, expected_receiver)
            self.assertEqual(self.receiver.compose_window_control(receiver_released_row.dvh, 'LFDT', 'DF Reporting',
                                                                  'CFI').v, expected_CFI)
        else:
            released_biamended_deal(self.sender, self.receiver, trade_id, 1, 'Exit', values)

            results = self.sender.blotter_search('Trade ID|is|{t}'.format(t=trade_id))
            row = results.get_rows_by_trade_id(trade_id)
            self.assertEqual(row.values['Contract State'], 'Exit')

            self.assertEqual(self.sender.compose_window_control(row.dvh, 'LFDT', 'Processing', 'Exit Reason').v,
                             'exit reason please')

            results = self.sender.blotter_search('Trade ID|is|{t}'.format(t=trade_id))
            sender_released_row = results.get_rows_by_trade_id_and_version(trade_id, 2)
            self.assertEqual(sender_released_row.values['Booking State'], 'Released')
            self.assertEqual(sender_released_row.values['Contract State'], 'Exit')
            self.assertEqual(self.sender.compose_window_control(sender_released_row.dvh, 'LFDT', 'DF Reporting',
                                                                'Order Direction A').v, expected_sender)
            self.assertEqual(self.sender.compose_window_control(sender_released_row.dvh, 'LFDT', 'DF Reporting',
                                                                'CFI').v, expected_CFI)

            results = self.receiver.blotter_search('Trade ID|is|{t}'.format(t=trade_id))
            receiver_released_row = results.get_rows_by_trade_id_and_version(trade_id, 2)
            self.assertEqual(receiver_released_row.values['Booking State'], 'Released')
            self.assertEqual(receiver_released_row.values['Contract State'], 'Exit')
            self.assertEqual(self.receiver.compose_window_control(receiver_released_row.dvh, 'LFDT', 'DF Reporting',
                                                                  'Order Direction B').v, expected_receiver)
            self.assertEqual(self.receiver.compose_window_control(receiver_released_row.dvh, 'LFDT', 'DF Reporting',
                                                                  'CFI').v, expected_CFI)

    @regime_tag('ESMA')
    @user_type_tag('Dealer')
    @interface_tag('TC_Web')
    @workflow_tag('Prime Broker')
    @keyword_tag('Buyer & Seller Determination')
    @specid_tag('RM-1687')
    @gen_curried_tests(case=[('test/trades/IRS.txt', 'rates', 'Pay', 'Buyer', 'Seller', 'SRCCSC'),
                             ('test/trades/CapFloor.txt', 'rates', 'Buy', 'Buyer', 'Seller', 'HROAVC'),
                             ('test/trades/IVS.txt', 'equities', 'Buy', 'Buyer', 'Seller', 'SEIVXC'),
                             ('test/trades/ESDS_ESMA.txt', 'equities', 'Pay', 'Buyer', 'Seller', 'SESDXC')
                             ])
    def test_buyer_seller_and_CFI_values_correctly_populated_for_2_step_prime_broker_workflow(self, case):
        self.intermediary = self.incoming
        trade, asset_class, direction, expected_sender, expected_receiver, expected_CFI = case

        sender_le, receiver_le = self.get_les_for_asset_class(asset_class)

        trade = AddressedTrade(trade, sender_le, receiver_le)
        trade.update('LFDT', 'Main', 'Direction Combo A', direction)

        trade_id = released_trade_id('direct', self.sender, self.receiver, trade.json())

        results1 = self.sender.blotter_search('Trade ID|is|{t}'.format(t=trade_id))
        sender_row = results1.get_rows_by_trade_id(trade_id)
        sender_dvh = sender_row.dvh
        self.sender.get_deal_details(sender_dvh, 'Blotter')
        sender_side = self.sender.deal_details_control(sender_dvh, 'LFDT', 'DF Reporting', 'Order Direction A').v
        self.assertEqual(expected_sender, sender_side)

        CFI_value_sender = self.sender.deal_details_control(sender_dvh, 'LFDT', 'DF Reporting', 'CFI').v
        self.assertEqual(expected_CFI, CFI_value_sender)

        results2 = self.receiver.blotter_search('Trade ID|is|{t}'.format(t=trade_id))
        receiver_row = results2.get_rows_by_trade_id(trade_id)
        receiver_dvh = receiver_row.dvh
        self.receiver.get_deal_details(receiver_dvh, 'Blotter')
        receiver_side = self.receiver.deal_details_control(receiver_dvh, 'LFDT', 'DF Reporting', 'Order Direction B').v
        self.assertEqual(expected_receiver, receiver_side)

        CFI_value_receiver = self.receiver.deal_details_control(receiver_dvh, 'LFDT', 'DF Reporting', 'CFI').v
        self.assertEqual(expected_CFI, CFI_value_receiver)

        # perform 2-step prime broker flow on Released Trade

        dvh = self.sender.compose_pte_prime_brokered(sender_dvh, self.receiver.participant.name,
                                                     self.receiver.user.long_name,
                                                     self.intermediary.participant.name,
                                                     self.intermediary.user.long_name,
                                                     self.intermediary.le.name, self.intermediary.le.name)
        self.sender.compose_trade_action_affirm(dvh)

        receiver_row = self.receiver.wait_for_row('Intermediated Deals', PrimeBrokered(trade_id))
        self.intermediary.wait_for_row('Intermediated Deals', PrimeBrokeredIntermediary(trade_id))
        self.sender.wait_for_row('Active Deals', SubmittedPrimeBrokered(trade_id))
        self.receiver._post_actions_affirm_dvh(receiver_row.dvh)

        row = self.intermediary.wait_for_row('Intermediated Deals', AgreedPrimeBrokered(trade_id))
        self.intermediary._post_actions_acceptaffirm_dvh(row.dvh)

        results = self.intermediary.blotter_search('Trade ID|is|{t}'.format(t=trade_id))
        self.assertEqual(len(results.rows), 1)
        self.assertEqual(results.rows[0].values['Booking State'], 'Released')
        self.assertEqual(results.rows[0].values['Contract State'], 'PrimeBrokered')

        expected = DoneNewPrimeBrokered(trade_id, self.receiver.participant.short_name)
        row = self.intermediary.wait_for_row('Active Deals', expected)
        intermediary_receiver_dvh = row.dvh
        receiver_trade_id = row.trade_id()

        expected = DoneNewPrimeBrokered(trade_id, self.sender.participant.short_name)
        row = self.intermediary.wait_for_row('Active Deals', expected)
        intermediary_sender_dvh = row.dvh
        sender_trade_id = row.trade_id()

        # Sender gets notification for the Sender to Intermediary trade
        expected = DoneNewPrimeBrokered(trade_id, self.intermediary.participant.short_name)
        row = self.sender.wait_for_row('Active Deals', expected)
        sender_dvh = row.dvh

        # Receiver gets notification for the Intermediary to Receiver trade
        expected = DoneNewPrimeBrokered(trade_id, self.intermediary.participant.short_name)
        row = self.receiver.wait_for_row('Active Deals', expected)
        receiver_dvh = row.dvh

        self.sender._post_actions_release_dvh(sender_dvh)
        self.intermediary._post_actions_release_dvh(intermediary_sender_dvh)

        self.receiver._post_actions_release_dvh(receiver_dvh)
        self.intermediary._post_actions_release_dvh(intermediary_receiver_dvh)

        results = self.intermediary.blotter_search('Trade ID|is|{t}'.format(t=sender_trade_id))
        sender_row_dvh = results.rows[0].dvh
        self.assertEqual(len(results.rows), 1)
        self.assertEqual(results.rows[0].values['Booking State'], 'Released')
        self.assertEqual(results.rows[0].values['Contract State'], 'New-PrimeBrokered')
        self.assertEqual(
            self.intermediary.compose_window_control(sender_row_dvh, 'LFDT', 'DF Reporting', 'Order Direction A').v,
            'Seller')
        self.assertEqual(self.intermediary.compose_window_control(sender_row_dvh, 'LFDT', 'DF Reporting', 'CFI').v,
                         expected_CFI)

        results = self.intermediary.blotter_search('Trade ID|is|{t}'.format(t=receiver_trade_id))
        receiver_row_dvh = results.rows[0].dvh
        self.assertEqual(len(results.rows), 1)
        self.assertEqual(results.rows[0].values['Booking State'], 'Released')
        self.assertEqual(results.rows[0].values['Contract State'], 'New-PrimeBrokered')
        self.assertEqual(
            self.intermediary.compose_window_control(receiver_row_dvh, 'LFDT', 'DF Reporting', 'Order Direction A').v,
            'Buyer')
        self.assertEqual(self.intermediary.compose_window_control(receiver_row_dvh, 'LFDT', 'DF Reporting', 'CFI').v,
                         expected_CFI)

	
if __name__ == '__main__':
    TestProgramEx()
