from test_common import gen_curried_tests
from pyrest.trade_data import AddressedTrade, AddressedBrokerTrade, AddressedPrimeBrokerTrade, create_two_matching_trades
from pyrest.api import TestCase, released_trade_id, composed_trade_id, released_cancelled_deal, released_biamended_deal
from test_common import TestProgramEx, user_type_tag, product_tag, interface_tag, regime_tag, workflow_tag, specid_tag, \
    keyword_tag
from pyapi.swxml import GetAttribute, GetValue
from pyrest.tc_web_client.row import Row, New, Allocated, SubmittedBroker,PickedUp, Submitted, NewBroker, \
    PrimeBrokered, DoneNewPrimeBrokered, AgreedPrimeBrokered, Novated, NewNovated, CounterpartiesAccepted, AcceptAffirmed, AcceptedBroker, Amended, AmendedPick, DoneAmended, PendingAmended, SubmittedAmended, Exercised, ReleaseExercised, AmendedNewTradeID, AmendedWithNewTradeIDSender, PrimeBrokeredIntermediary, SubmittedPrimeBrokered, NewMatchPending, NewMatchReleased
from pyrest.tc_web_client.view import ControlException


class TestBuyerSellerDirections(TestCase):
    community_id = 914

    users = {
        'sender'  : 'bankAdapi1',
        'receiver': 'bankBdapi1',
        'incoming': 'bankCdapi1',
        'broker'  : 'brokerAbr1'
    }

    users_config = {'mcas': ['All'],
                    'ai_users': ['sender', 'receiver'],
                    'permissions': ['BreakOverride.Enter', 'NonDeliverable', 'Trade.AffirmAllocations',
                                    'Trade.ZeroCouponIRS', 'Publish', 'SingleSidedDeal.Trade',
                                    'Trade.OutsideNovate', 'Trade.PartialNovate', 'Trade.AffirmNovations'],
                    'attributes': {'IndependentAmount': 'T'},
                    'bics': ['_CRES', '_EQES', '_ESRS'], #for ESMA reeporting across rates credits and equities
                    'participant_attributes': {'Trade.Strategy': 'T', 'Receive.Strategy': 'T', 'Amortising': 'T'},
                    'users_permissions': {'sender': ['ViewReportMessageContents'],
                                          'receiver': ['ViewReportMessageContents'],}

                    }

    def setUp(self):
        self.sender = self.tc_web_logged_on(self.users['sender'])
        self.sender.add_columns_to_folder('Brokered Deals', 'Broker ID')
        self.sender.add_columns_to_folder('Active Deals', 'Contract State', 'Message', 'Broker ID')
        self.sender.add_columns_to_folder('Blotter', 'Trade ID','Matching Trade ID', 'Booking State', 'Contract State',
                                          'Version','Number Of Shares', 'Notional')
        self.sender.add_columns_to_folder('Intermediated Deals', 'Description', 'Message', 'Contract State')
        self.sender.add_columns_to_folder('Unmatched', 'Booking State', 'Suggest Match With')

        self.receiver = self.tc_web_logged_on(self.users['receiver'])
        self.receiver.add_columns_to_folder('Brokered Deals', 'Broker ID')
        self.receiver.add_columns_to_folder('Direct Deals', 'Contract State')
        self.receiver.add_columns_to_folder('Active Deals', 'Contract State', 'Message', 'Broker ID')
        self.receiver.add_columns_to_folder('Blotter', 'Trade ID', 'Matching Trade ID', 'Number Of Shares', 'Booking State', 'Contract State',
                                            'Version', 'Notional')
        self.receiver.add_columns_to_folder('Intermediated Deals', 'Description', 'Message', 'Contract State')
        self.receiver.add_columns_to_folder('Unmatched', 'Suggest Match With', 'Booking State')
        self.receiver.add_columns_to_folder('Suggested Matches', 'Suggest Match With')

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
            sender_le = '0914BKA_ESRS'
            receiver_le = '0914BKB_ESRS'
        elif asset_class == 'equities':
            sender_le = '0914BKA_EQES'
            receiver_le = '0914BKB_EQES'
        elif asset_class == 'credits':
            sender_le = '0914BKA_CRES'
            receiver_le = '0914BKB_CRES'
        else:
            raise Exception('Invalid asset class passed should be: rates/equities/credits')

        return sender_le, receiver_le

    @regime_tag('ESMA')
    @user_type_tag('Dealer')
    @interface_tag('TC_Web')
    @workflow_tag('Matching')
    @keyword_tag('CFI Defaulting')
    @specid_tag('RM-1687')
    @gen_curried_tests(case=[('test/trades/ESS.txt', 'equities', 'SESPXC', 'Equity:Swap:PriceReturnBasicPerformance:SingleName'),
                             ('test/trades/CDSIndex_CFI.txt', 'credits', 'SCICSA', 'Credit:Index:iTraxx:iTraxxSovX'),
                             ('test/trades/CDSMaster_esma.txt', 'credits', 'SCUCCA','Credit:SingleName:Corporate:StandardEuropeanCorporate'),
                             ('test/trades/CDSMaster_CFI.txt', 'credits', 'SCUCSA', 'Credit:SingleName:Sovereign:AsiaSovereign'),
                             ('test/trades/CDSMatrix_CFI_2.txt', 'credits', 'SCUCLA', 'Credit:SingleName:Muni:USMunicipalGeneralFund'),
                             ('test/trades/CDSMatrix_CFI.txt', 'credits', 'SCUCSA', 'Credit:SingleName:Sovereign:AsiaSovereign'),
                             ('test/trades/CDSonLoans_CFI.txt', 'credits', 'SCUCCA', 'Credit:SingleName:Loans:LCDS'),
                             ('test/trades/CDSonMBS_CFI.txt', 'credits', 'SCUCCA', 'Credit:SingleName:ABS:MBS'),
                             ('test/trades/CDSIndexSwaption_ESMA_Call.txt', 'credits', 'HCIAVP','Credit:Swaptions:iTraxx:iTraxxEuropeSwaption'),
                             ('test/trades/CDSIndexSwaption_ESMA_Put.txt', 'credits', 'HCIDVP','Credit:Swaptions:iTraxx:iTraxxEuropeSwaption')
                            ])
    def test_CFI_values_correctly_populated_for_matching_workflow(self, case):
        trade, asset_class, expected_CFI, expected_taxonomy = case

        sender_le, receiver_le = self.get_les_for_asset_class(asset_class)

        trade1, trade2 = create_two_matching_trades(trade, sender_le, receiver_le)

        if trade == "test/trades/CDSMaster_esma.txt":
            trade2.update("LFDT", "Main", "Upfront Fee Direction A", "Rec")

        trade_id_1 = composed_trade_id('direct', self.sender, self.receiver, trade1.json())
        self.sender.wait_for_row('Unmatched', NewMatchPending(trade_id_1))
        trade_id_2 = composed_trade_id('direct', self.receiver, self.sender, trade2.json())
        self.sender.wait_until_row_is_removed('Unmatched', NewMatchPending(trade_id_1))

        search = 'Trade ID|is in the list|%s~Contract State|New-Match~Booking State|is|Released' % trade_id_1
        results = self.sender.wait_for_blotter_search(search, NewMatchReleased(trade_id_1))
        sender_row = results.get_rows_by_trade_id(trade_id_1)
        sender_dvh = sender_row.dvh

        self.assertEqual(sender_row.values['Trade ID'], trade_id_1)
        self.assertEqual(sender_row.values['Matching Trade ID'], trade_id_2)
        self.assertEqual(sender_row.values['Contract State'], 'New-Match')
        self.assertEqual(sender_row.values['Booking State'], 'Released')

        # Getting Sender side values
        self.sender.get_deal_details(sender_dvh, 'Blotter')

        sender_side_CFI = self.sender.deal_details_control(sender_dvh, 'LFDT', 'DF Reporting', 'CFI').v
        self.assertEqual(expected_CFI, sender_side_CFI)

        sender_side_taxonomy = self.sender.deal_details_control(sender_dvh, 'LFDT', 'DF Reporting', 'Product ID').v
        self.assertEqual(expected_taxonomy, sender_side_taxonomy)

        results = self.receiver.blotter_search('Trade ID|is|{t}'.format(t=trade_id_2))
        receiver_row = results.get_rows_by_trade_id(trade_id_2)
        receiver_dvh = receiver_row.dvh
        self.assertEqual(receiver_row.values['Trade ID'], trade_id_2)
        self.assertEqual(receiver_row.values['Matching Trade ID'], '')
        self.assertEqual(receiver_row.values['Contract State'], 'New-Match')
        self.assertEqual(receiver_row.values['Booking State'], 'Withdrawn')

        # Getting Receiver side values
        self.receiver.get_deal_details(receiver_dvh, 'Blotter')

        receiver_side_CFI = self.receiver.deal_details_control(receiver_dvh, 'LFDT', 'DF Reporting', 'CFI').v
        self.assertEqual(expected_CFI, receiver_side_CFI)

        receiver_side_taxonomy = self.receiver.deal_details_control(receiver_dvh, 'LFDT', 'DF Reporting',
                                                                    'Product ID').v
        self.assertEqual(expected_taxonomy, receiver_side_taxonomy)

        # check the swml values for both the sides
        sender_swml = str(self.sender._get_trade_dvh_swml(sender_dvh, params={'download': 'false'}).text)

        receiver_swml = str(self.receiver._get_trade_dvh_swml(receiver_dvh, params={'download': 'false'}).text)

        self.assertEqual(
            GetValue(sender_swml, '//swml:swTradeEventReportingDetails/swml:swReportableProduct/swml:swProductId[2]'),
            expected_CFI)
        self.assertEqual(
            GetValue(receiver_swml, '//swml:swTradeEventReportingDetails/swml:swReportableProduct/swml:swProductId[2]'),
            expected_CFI)

        self.assertEqual(
            GetValue(sender_swml, '//swml:swTradeEventReportingDetails/swml:swReportableProduct/swml:swProductId[1]'),
            expected_taxonomy)
        self.assertEqual(
            GetValue(receiver_swml, '//swml:swTradeEventReportingDetails/swml:swReportableProduct/swml:swProductId[1]'),
            expected_taxonomy)


if __name__ == '__main__':
    TestProgramEx()