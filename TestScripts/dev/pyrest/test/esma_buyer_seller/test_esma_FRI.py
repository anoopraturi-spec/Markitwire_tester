from test_common import gen_curried_tests
from pyrest.trade_data import AddressedTrade, AddressedBrokerTrade, AddressedPrimeBrokerTrade
from pyrest.api import TestCase, released_trade_id, composed_trade_id, released_cancelled_deal, released_biamended_deal
from test_common import TestProgramEx, user_type_tag, product_tag, interface_tag, regime_tag, workflow_tag, specid_tag, \
    keyword_tag
from pyapi.swxml import GetAttribute, GetValue
from pyrest.tc_web_client.row import Row, New, Allocated, SubmittedBroker,PickedUp, Submitted, NewBroker, \
    PrimeBrokered, DoneNewPrimeBrokered, AgreedPrimeBrokered, Novated, NewNovated, CounterpartiesAccepted, AcceptAffirmed, AcceptedBroker, Amended, AmendedPick, DoneAmended, PendingAmended, SubmittedAmended, Exercised, ReleaseExercised, AmendedNewTradeID, AmendedWithNewTradeIDSender, PrimeBrokeredIntermediary, SubmittedPrimeBrokered, SubmittedExit, DoneExit, Exit
from pyrest.tc_web_client.view import ControlException


class TestBuyerSellerDirections(TestCase):
    community_id = 910

    users = {
        'sender'  : 'bankAdapi1',
        'receiver': 'bankBdapi1',
        'incoming': 'bankCdapi1',
        'broker'  : 'brokerAbr1'
    }

    users_config = {'mcas': ['All'],
                    'permissions': ['BreakOverride.Enter', 'NonDeliverable', 'Trade.AffirmAllocations',
                                    'Trade.ZeroCouponIRS', 'Publish', 'SingleSidedDeal.Trade',
                                    'Trade.OutsideNovate', 'Trade.PartialNovate', 'Trade.AffirmNovations'],
                    'attributes': {'IndependentAmount': 'T'},
                    'bics': ['_CRES', '_EQES', '_ESRS'], #for ESMA reeporting across rates credits and equities
                    'participant_attributes': {'Trade.Strategy': 'T', 'Receive.Strategy': 'T'},
                    'users_permissions': {'sender': ['ViewReportMessageContents'],
                                          'receiver': ['ViewReportMessageContents'],}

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
    @keyword_tag('FRI')
    @specid_tag('RM-1687')
    @gen_curried_tests(case=[('test/trades/IRS.txt', 'rates', 'HUF', 'HUF-BUBOR-Reuters'),
                             ('test/trades/IRS.txt', 'rates', 'EUR', 'EUR-EURIBOR-Telerate'),
                             ('test/trades/IRS.txt', 'rates', 'MYR', 'MYR-KLIBOR-BNM'),
                             ('test/trades/IRS.txt', 'rates', 'NOK', 'NOK-NIBOR-OIBOR'),
                             ('test/trades/IRS.txt', 'rates', 'CZK', 'CZK-PRIBOR-PRBO'),
                             ('test/trades/IRS.txt', 'rates', 'JPY', 'JPY-TIBOR-TIBM (10 Banks)'),
                             ('test/trades/IRS.txt', 'rates', 'PLN', 'PLN-WIBOR-WIBO'),
                             ('test/trades/IRS.txt', 'rates', 'CNY', 'CNY-CNREPOFIX=CFXS-Reuters'),
                             ('test/trades/IRS.txt', 'rates', 'HKD', 'HKD-HIBOR-HIBOR='),
                             ('test/trades/IRS.txt', 'rates', 'TWD', 'TWD-TAIBIR01'),
                             ('test/trades/OIS.txt', 'rates', 'EUR', 'EUR-EONIA-OIS-COMPOUND'),
                             ('test/trades/OIS.txt', 'rates', 'AUD', 'AUD-AONIA-OIS-COMPOUND'),
                             ('test/trades/OIS.txt', 'rates', 'USD', 'USD-Federal Funds-H.15-OIS-COMPOUND'),
                             ('test/trades/OIS.txt', 'rates', 'EUR', 'REPOFUNDS RATE-FRANCE-OIS-COMPOUND'),
                             ('test/trades/OIS.txt', 'rates', 'EUR', 'REPOFUNDS RATE-GERMANY-OIS-COMPOUND'),
                             ('test/trades/OIS.txt', 'rates', 'EUR', 'REPOFUNDS RATE-ITALY-OIS-COMPOUND'),
                             ('test/trades/BasisSwap.txt', 'rates', 'EUR', 'EUR-EURIBOR-Reuters'),
                             ('test/trades/BasisSwap.txt', 'rates', 'GBP', 'GBP-LIBOR-BBA'),
                             ('test/trades/BasisSwap.txt', 'rates', 'SEK', 'SEK-STIBOR-SIDE'),
                             ('test/trades/BasisSwap.txt', 'rates', 'JPY', 'JPY-TIBOR-TIBM (5 Banks)'),
                             ('test/trades/BasisSwap.txt', 'rates', 'TWD', 'TWD-Reuters-6165'),
                             ('test/trades/BasisSwap.txt', 'rates', 'USD', 'USD-SIFMA Municipal Swap Index'),
                             ('test/trades/BasisSwap.txt', 'rates', 'USD', 'USD-Prime-H.15'),
                             ('test/trades/BasisSwap.txt', 'rates', 'USD', 'USD-DTCC GCF Repo Index-Treasury-Bloomberg-COMPOUND'),
                             ('test/trades/CCIRS_FRI.txt', 'rates', 'EUR', 'EUR-LIBOR-BBA'),
                             ('test/trades/CCBS_FRI.txt', 'rates', 'DKK', 'DKK-CIBOR-DKNA13'),
                             ('test/trades/CCBS_FRI.txt', 'rates', 'JPY', 'JPY-TIBOR-17097'),
                             ('test/trades/CCBS_FRI.txt', 'rates', 'ILS', 'ILS-TELBOR01-Reuters'),
                             ('test/trades/FRA.txt', 'rates', 'DKK', 'DKK-CIBOR2-DKNA13'),
                             ('test/trades/FRA.txt', 'rates', 'ZAR', 'ZAR-JIBAR-SAFEX'),
                             ('test/trades/FRA.txt', 'rates', 'RUB', 'RUB-MOSPRIME-NFEA'),
                             ('test/trades/CapFloor.txt', 'rates', 'CAD', 'CAD-BA-CDOR'),
                             ('test/trades/CapFloor.txt', 'rates', 'JPY', 'JPY-LIBOR-BBA'),
                             ('test/trades/CapFloor.txt', 'rates', 'NOK', 'NOK-NIBOR-NIBR'),
                             ('test/trades/CapFloor.txt', 'rates', 'USD', 'USD-ISDA-Swap Rate'),
                             ('test/trades/Swaption.txt', 'rates', 'AUD', 'AUD-BBR-BBSW'),
                             ('test/trades/Swaption.txt', 'rates', 'AUD', 'AUD-BBR-BBSY (BID)'),
                             ('test/trades/Swaption.txt', 'rates', 'CHF', 'CHF-LIBOR-BBA'),
                             ('test/trades/Swaption.txt', 'rates', 'USD', 'USD-LIBOR-BBA'),
                             ('test/trades/Swaption.txt', 'rates', 'JPY', 'JPY-TIBOR-ZTIBOR'),
                             ('test/trades/Swaption.txt', 'rates', 'CNY', 'CNY-SHIBOR-Reuters'),
                             ('test/trades/ZCInflationSwap.txt', 'rates', 'AUD', 'AUD - Non Revised CPI'),
                             ('test/trades/ZCInflationSwap.txt', 'rates', 'EUR', 'EUR - Excluding Tobacco - Non-Revised CPI')
                             ])
    def test_the_FRI_values_rates_correctly_populates_in_ui_when_trade_is_released_by_both_sides(self, case):

        trade, asset_class, currency, trade_value = case

        sender_le, receiver_le = self.get_les_for_asset_class(asset_class)

        trade = AddressedTrade(trade, sender_le, receiver_le)

        trade.update('Template Selection', 'Main', 'Currency', currency)

        if trade.product() in ("IRS", "ZC Inflation Swap") :

            if trade.product() == "IRS" and currency == "EUR":

                trade.append('LFDT', 'Processing', 'Contractual Definitions', "2000 ISDA" )
                trade.append('LFDT', 'Index/Bonds', 'Floating Rate Index', trade_value)
            else:
                trade.append('LFDT', 'Index/Bonds', 'Floating Rate Index', trade_value)

        elif trade.product() in ("Basis Swap", "Cross Currency Basis Swap"):

            if trade.product() == "Cross Currency Basis Swap" and currency in ('DKK', 'ILS'):
                trade.append('LFDT', 'Main', 'Notional 2', '10m')
                trade.append('LFDT', 'Index/Stubs', 'Floating Rate Index', trade_value)

            elif trade.product() == "Cross Currency Basis Swap" and currency == "JPY":
                trade.append('LFDT', 'Main', 'Initial Notional 2', '10m')
                trade.append('LFDT', 'Index/Stubs', 'Floating Rate Index', trade_value)

            else:
                trade.append('LFDT', 'Index/Stubs', 'Floating Rate Index', trade_value)

        elif trade.product() in ("CapFloor", "OIS", "Cross Currency IRS") :

            if trade.product() == "Cross Currency IRS":
                trade.append('LFDT', 'Index', 'Floating Rate Index 2', trade_value)
            elif trade.product() == "CapFloor" and currency == "USD":
                trade.append('LFDT', 'Index', 'Index Tenor 1', "1y")
                trade.append('LFDT', 'Index', 'Floating Rate Index', trade_value)
            else:
                trade.append('LFDT', 'Index', 'Floating Rate Index', trade_value)

        elif trade.product() == "FRA" :

            trade.append('LFDT', 'Index/Holidays', 'Floating Rate Index', trade_value)

        else :

            trade.append('LFDT', 'Swap Index', 'Floating Rate Index', trade_value)


        trade_id = released_trade_id('direct', self.sender, self.receiver, trade.json())

        result = self.sender.blotter_search('Trade ID|is|{t}'.format(t=trade_id))

    @regime_tag('ESMA')
    @user_type_tag('Dealer')
    @interface_tag('TC_Web')
    @workflow_tag('Affirmation')
    @keyword_tag('FRI Defaulting')
    @specid_tag('RM-1687')
    @gen_curried_tests(case=[('test/trades/EIS_FRI.txt', 'equities', 'AUD', 'AUD-BBR-BBSW'),
                             ('test/trades/EIS_FRI.txt', 'equities', 'AUD', 'AUD-AONIA-OIS-COMPOUND'),
                             ('test/trades/EIS_FRI.txt', 'equities', 'AUD', 'AUD-LIBOR-BBA'),
                             ('test/trades/EIS_FRI.txt', 'equities', 'BRL', 'BRL-CDI'),
                             ('test/trades/EIS_FRI.txt', 'equities', 'CAD', 'CAD-BA-CDOR'),
                             ('test/trades/EIS_FRI.txt', 'equities', 'CAD', 'CAD-LIBOR-BBA'),
                             ('test/trades/EIS_FRI.txt', 'equities', 'CAD', 'CAD-LIBOR-BBA-ON'),
                             ('test/trades/EIS_FRI.txt', 'equities', 'CAD', 'CAD-LIBOR-BBA-Bloomberg'),
                             ('test/trades/EIS_FRI.txt', 'equities', 'CHF', 'CHF-LIBOR-BBA'),
                             ('test/trades/EIS_FRI.txt', 'equities', 'CHF', 'CHF-TOIS'),
                             ('test/trades/EIS_FRI.txt', 'equities', 'CHF', 'CHF-TOIS-OIS-COMPOUND'),
                             ('test/trades/EIS_FRI.txt', 'equities', 'CZK', 'CZK-PRIBOR-PRBO'),
                             ('test/trades/EIS_FRI.txt', 'equities', 'DKK', 'DKK-CIBOR-DKNA13'),
                             ('test/trades/EIS_FRI.txt', 'equities', 'DKK', 'DKK-CIBOR2-DKNA13'),
                             ('test/trades/EIS_FRI.txt', 'equities', 'DKK', 'DKK-DKKOIS-OIS-COMPOUND'),
                             ('test/trades/EIS_FRI.txt', 'equities', 'DKK', 'DKK-LIBOR-BBA-SN'),
                             ('test/trades/EIS_FRI.txt', 'equities', 'EUR', 'EUR-EONIA'),
                             ('test/trades/EIS_FRI.txt', 'equities', 'EUR', 'EUR-EONIA-OIS-COMPOUND'),
                             ('test/trades/EIS_FRI.txt', 'equities', 'EUR', 'EUR-EURIBOR-Reuters'),
                             ('test/trades/EIS_FRI.txt', 'equities', 'EUR', 'EUR-EURIBOR-Telerate'),
                             ('test/trades/EIS_FRI.txt', 'equities', 'EUR', 'EUR-LIBOR-BBA'),
                             ('test/trades/EIS_FRI.txt', 'equities', 'GBP', 'GBP-LIBOR-BBA'),
                             ('test/trades/EIS_FRI.txt', 'equities', 'GBP', 'GBP-SONIA'),
                             ('test/trades/EIS_FRI.txt', 'equities', 'GBP', 'GBP-WMBA-SONIA-COMPOUND'),
                             ('test/trades/EIS_FRI.txt', 'equities', 'HKD', 'HKD-HIBOR-HKAB'),
                             ('test/trades/EIS_FRI.txt', 'equities', 'HKD', 'HKD-HIBOR-HIBOR='),
                             ('test/trades/EIS_FRI.txt', 'equities', 'HKD', 'HKD-HIBOR-ISDC'),
                             ('test/trades/EIS_FRI.txt', 'equities', 'HKD', 'HKD-HONIX'),
                             ('test/trades/EIS_FRI.txt', 'equities', 'HUF', 'HUF-BUBOR-Reuters'),
                             ('test/trades/EIS_FRI.txt', 'equities', 'IDR', 'IDR-SOR-Reuters'),
                             ('test/trades/EIS_FRI.txt', 'equities', 'IDR', 'IDR-SOR-Telerate'),
                             ('test/trades/EIS_FRI.txt', 'equities', 'ILS', 'ILS-TELBOR01-Reuters'),
                             ('test/trades/EIS_FRI.txt', 'equities', 'INR', 'INR-MIFOR'),
                             ('test/trades/EIS_FRI.txt', 'equities', 'JPY', 'JPY-BOJ-TONAT'),
                             ('test/trades/EIS_FRI.txt', 'equities', 'JPY', 'JPY-LIBOR-BBA'),
                             ('test/trades/EIS_FRI.txt', 'equities', 'JPY', 'JPY-TIBOR-DTIBOR01'),
                             ('test/trades/EIS_FRI.txt', 'equities', 'JPY', 'JPY-TIBOR-TIBM (5 Banks)'),
                             ('test/trades/EIS_FRI.txt', 'equities', 'JPY', 'JPY-TIBOR-TIBM (10 Banks)'),
                             ('test/trades/EIS_FRI.txt', 'equities', 'JPY', 'JPY-TIBOR-ZTIBOR'),
                             ('test/trades/EIS_FRI.txt', 'equities', 'KRW', 'KRW-CD-3220'),
                             ('test/trades/EIS_FRI.txt', 'equities', 'KRW', 'KRW-CD-KSDA-Bloomberg'),
                             ('test/trades/EIS_FRI.txt', 'equities', 'MYR', 'MYR-KLIBOR-BNM'),
                             ('test/trades/EIS_FRI.txt', 'equities', 'NOK', 'NOK-NIBOR-NIBR'),
                             ('test/trades/EIS_FRI.txt', 'equities', 'NOK', 'NOK-NIBOR-BBA'),
                             ('test/trades/EIS_FRI.txt', 'equities', 'NZD', 'NZD-BBR-FRA'),
                             ('test/trades/EIS_FRI.txt', 'equities', 'NZD', 'NZD-BBR-Telerate'),
                             ('test/trades/EIS_FRI.txt', 'equities', 'PHP', 'PHP-PHIREF-Reuters'),
                             ('test/trades/EIS_FRI.txt', 'equities', 'PHP', 'USD-LIBOR-BBA'),
                             ('test/trades/EIS_FRI.txt', 'equities', 'PKR', 'KAR-KIBOR-Reuters'),
                             ('test/trades/EIS_FRI.txt', 'equities', 'PKR', 'USD-LIBOR-BBA'),
                             ('test/trades/EIS_FRI.txt', 'equities', 'PLN', 'PLN-WIBOR-WIBO'),
                             ('test/trades/EIS_FRI.txt', 'equities', 'PLN', 'PLZ-WIBOR-WIBO'),
                             ('test/trades/EIS_FRI.txt', 'equities', 'SEK', 'SEK-STIBOR-Bloomberg'),
                             ('test/trades/EIS_FRI.txt', 'equities', 'SEK', 'SEK-STIBOR-SIDE'),
                             ('test/trades/EIS_FRI.txt', 'equities', 'SGD', 'SGD-SIBOR-Reuters'),
                             ('test/trades/EIS_FRI.txt', 'equities', 'SGD', 'SGD-SOR-Reuters'),
                             ('test/trades/EIS_FRI.txt', 'equities', 'SGD', 'SGD-SOR-Telerate'),
                             ('test/trades/EIS_FRI.txt', 'equities', 'THB', 'THB-SOR-Telerate'),
                             ('test/trades/EIS_FRI.txt', 'equities', 'THB', 'THB-THBFIX-Reuters'),
                             ('test/trades/EIS_FRI.txt', 'equities', 'TRY', 'TRY-TRYIBOR-Reuters'),
                             ('test/trades/EIS_FRI.txt', 'equities', 'TRY', 'TRY-TRLIBOR-BAT-MID'),
                             ('test/trades/EIS_FRI.txt', 'equities', 'TWD', 'TWD-Reuters-6165'),
                             ('test/trades/EIS_FRI.txt', 'equities', 'TWD', 'TWD-Telerate-6165'),
                             ('test/trades/EIS_FRI.txt', 'equities', 'USD', 'USD-Federal Funds-H.15'),
                             ('test/trades/EIS_FRI.txt', 'equities', 'USD', 'USD-Federal Funds-Reference Dealers'),
                             ('test/trades/EIS_FRI.txt', 'equities', 'USD', 'USD-Overnight Bank Funding Rate'),
                             ('test/trades/EIS_FRI.txt', 'equities', 'USD', 'USD-Federal-Funds-Target'),
                             ('test/trades/EIS_FRI.txt', 'equities', 'USD', 'USD-LIBOR-BBA-ON'),
                             ('test/trades/EIS_FRI.txt', 'equities', 'VND', 'USD-LIBOR-BBA'),
                             ('test/trades/EIS_FRI.txt', 'equities', 'VND', 'VND-VNIBOR-Reuters'),
                             ('test/trades/EIS_FRI.txt', 'equities', 'ZAR', 'ZAR-DEPOSIT-SAFEX'),
                             ('test/trades/EIS_FRI.txt', 'equities', 'ZAR', 'ZAR-JIBAR-SAFEX'),
                             ('test/trades/ESS.txt', 'equities', 'AUD', 'AUD-BBR-BBSW'),
                             ('test/trades/ESS.txt', 'equities', 'AUD', 'AUD-AONIA-OIS-COMPOUND'),
                             ('test/trades/ESS.txt', 'equities', 'AUD', 'AUD-LIBOR-BBA'),
                             ('test/trades/ESS.txt', 'equities', 'BRL', 'BRL-CDI'),
                             ('test/trades/ESS.txt', 'equities', 'CAD', 'CAD-BA-CDOR'),
                             ('test/trades/ESS.txt', 'equities', 'CAD', 'CAD-LIBOR-BBA'),
                             ('test/trades/ESS.txt', 'equities', 'CAD', 'CAD-LIBOR-BBA-ON'),
                             ('test/trades/ESS.txt', 'equities', 'CAD', 'CAD-LIBOR-BBA-Bloomberg'),
                             ('test/trades/ESS.txt', 'equities', 'CHF', 'CHF-LIBOR-BBA'),
                             ('test/trades/ESS.txt', 'equities', 'CHF', 'CHF-TOIS'),
                             ('test/trades/ESS.txt', 'equities', 'CHF', 'CHF-TOIS-OIS-COMPOUND'),
                             ('test/trades/ESS.txt', 'equities', 'CZK', 'CZK-PRIBOR-PRBO'),
                             ('test/trades/ESS.txt', 'equities', 'DKK', 'DKK-CIBOR-DKNA13'),
                             ('test/trades/ESS.txt', 'equities', 'DKK', 'DKK-CIBOR2-DKNA13'),
                             ('test/trades/ESS.txt', 'equities', 'DKK', 'DKK-DKKOIS-OIS-COMPOUND'),
                             ('test/trades/ESS.txt', 'equities', 'DKK', 'DKK-LIBOR-BBA-SN'),
                             ('test/trades/ESS.txt', 'equities', 'EUR', 'EUR-EONIA'),
                             ('test/trades/ESS.txt', 'equities', 'EUR', 'EUR-EONIA-OIS-COMPOUND'),
                             ('test/trades/ESS.txt', 'equities', 'EUR', 'EUR-EURIBOR-Reuters'),
                             ('test/trades/ESS.txt', 'equities', 'EUR', 'EUR-EURIBOR-Telerate'),
                             ('test/trades/ESS.txt', 'equities', 'EUR', 'EUR-LIBOR-BBA'),
                             ('test/trades/ESS.txt', 'equities', 'GBP', 'GBP-LIBOR-BBA'),
                             ('test/trades/ESS.txt', 'equities', 'GBP', 'GBP-SONIA'),
                             ('test/trades/ESS.txt', 'equities', 'GBP', 'GBP-WMBA-SONIA-COMPOUND'),
                             ('test/trades/ESS.txt', 'equities', 'HKD', 'HKD-HIBOR-HKAB'),
                             ('test/trades/ESS.txt', 'equities', 'HKD', 'HKD-HIBOR-HIBOR='),
                             ('test/trades/ESS.txt', 'equities', 'HKD', 'HKD-HIBOR-ISDC'),
                             ('test/trades/ESS.txt', 'equities', 'HKD', 'HKD-HONIX'),
                             ('test/trades/ESS.txt', 'equities', 'HUF', 'HUF-BUBOR-Reuters'),
                             ('test/trades/ESS.txt', 'equities', 'IDR', 'IDR-SOR-Reuters'),
                             ('test/trades/ESS.txt', 'equities', 'IDR', 'IDR-SOR-Telerate'),
                             ('test/trades/ESS.txt', 'equities', 'ILS', 'ILS-TELBOR01-Reuters'),
                             ('test/trades/ESS.txt', 'equities', 'INR', 'INR-MIFOR'),
                             ('test/trades/ESS.txt', 'equities', 'JPY', 'JPY-BOJ-TONAT'),
                             ('test/trades/ESS.txt', 'equities', 'JPY', 'JPY-LIBOR-BBA'),
                             ('test/trades/ESS.txt', 'equities', 'JPY', 'JPY-TIBOR-DTIBOR01'),
                             ('test/trades/ESS.txt', 'equities', 'JPY', 'JPY-TIBOR-TIBM (5 Banks)'),
                             ('test/trades/ESS.txt', 'equities', 'JPY', 'JPY-TIBOR-TIBM (10 Banks)'),
                             ('test/trades/ESS.txt', 'equities', 'JPY', 'JPY-TIBOR-ZTIBOR'),
                             ('test/trades/ESS.txt', 'equities', 'KRW', 'KRW-CD-3220'),
                             ('test/trades/ESS.txt', 'equities', 'KRW', 'KRW-CD-KSDA-Bloomberg'),
                             ('test/trades/ESS.txt', 'equities', 'MYR', 'MYR-KLIBOR-BNM'),
                             ('test/trades/ESS.txt', 'equities', 'NOK', 'NOK-NIBOR-NIBR'),
                             ('test/trades/ESS.txt', 'equities', 'NOK', 'NOK-NIBOR-BBA'),
                             ('test/trades/ESS.txt', 'equities', 'NZD', 'NZD-BBR-FRA'),
                             ('test/trades/ESS.txt', 'equities', 'NZD', 'NZD-BBR-Telerate'),
                             ('test/trades/ESS.txt', 'equities', 'PHP', 'PHP-PHIREF-Reuters'),
                             ('test/trades/ESS.txt', 'equities', 'PHP', 'USD-LIBOR-BBA'),
                             ('test/trades/ESS.txt', 'equities', 'PKR', 'KAR-KIBOR-Reuters'),
                             ('test/trades/ESS.txt', 'equities', 'PKR', 'USD-LIBOR-BBA'),
                             ('test/trades/ESS.txt', 'equities', 'PLN', 'PLN-WIBOR-WIBO'),
                             ('test/trades/ESS.txt', 'equities', 'PLN', 'PLZ-WIBOR-WIBO'),
                             ('test/trades/ESS.txt', 'equities', 'SEK', 'SEK-STIBOR-Bloomberg'),
                             ('test/trades/ESS.txt', 'equities', 'SEK', 'SEK-STIBOR-SIDE'),
                             ('test/trades/ESS.txt', 'equities', 'SGD', 'SGD-SIBOR-Reuters'),
                             ('test/trades/ESS.txt', 'equities', 'SGD', 'SGD-SOR-Reuters'),
                             ('test/trades/ESS.txt', 'equities', 'SGD', 'SGD-SOR-Telerate'),
                             ('test/trades/ESS.txt', 'equities', 'THB', 'THB-THBFIX-Reuters'),
                             ('test/trades/ESS.txt', 'equities', 'THB', 'THB-SOR-Telerate'),
                             ('test/trades/ESS.txt', 'equities', 'TRY', 'TRY-TRYIBOR-Reuters'),
                             ('test/trades/ESS.txt', 'equities', 'TRY', 'TRY-TRLIBOR-BAT-MID'),
                             ('test/trades/ESS.txt', 'equities', 'TWD', 'TWD-Reuters-6165'),
                             ('test/trades/ESS.txt', 'equities', 'TWD', 'TWD-Telerate-6165'),
                             ('test/trades/ESS.txt', 'equities', 'USD', 'USD-Federal Funds-H.15'),
                             ('test/trades/ESS.txt', 'equities', 'USD', 'USD-Federal Funds-Reference Dealers'),
                             ('test/trades/ESS.txt', 'equities', 'USD', 'USD-Overnight Bank Funding Rate'),
                             ('test/trades/ESS.txt', 'equities', 'USD', 'USD-Federal-Funds-Target'),
                             ('test/trades/ESS.txt', 'equities', 'USD', 'USD-LIBOR-BBA'),
                             ('test/trades/ESS.txt', 'equities', 'USD', 'USD-LIBOR-BBA-ON'),
                             ('test/trades/ESS.txt', 'equities', 'VND', 'USD-LIBOR-BBA'),
                             ('test/trades/ESS.txt', 'equities', 'VND', 'VND-VNIBOR-Reuters'),
                             ('test/trades/ESS.txt', 'equities', 'ZAR', 'ZAR-DEPOSIT-SAFEX'),
                             ('test/trades/ESS.txt', 'equities', 'ZAR', 'ZAR-JIBAR-SAFEX')
                             ])
    def test_the_FRI_values_equities_correctly_populates_in_ui_when_trade_is_released_by_both_sides(self, case):

        trade, asset_class, currency, trade_value = case

        sender_le, receiver_le = self.get_les_for_asset_class(asset_class)

        trade = AddressedTrade(trade, sender_le, receiver_le)

        if trade.product() == "EIS":
            trade.update("Template Selection", "Main", "Docs Type", "Equity Swap (Global)")
            trade.append('LFDT', 'Main', 'Initial Price Currency', currency)
            trade.append('LFDT', 'Index/Settlement', 'Floating Rate Index', trade_value)
        else:
            trade.append('LFDT', 'Main', 'Initial Price Currency', currency)
            trade.append('LFDT', 'Index/Settlement', 'Floating Rate Index', trade_value)

        trade_id = released_trade_id('direct', self.sender, self.receiver, trade.json())

        result = self.sender.blotter_search('Trade ID|is|{t}'.format(t=trade_id))


if __name__ == '__main__':
    TestProgramEx()




























