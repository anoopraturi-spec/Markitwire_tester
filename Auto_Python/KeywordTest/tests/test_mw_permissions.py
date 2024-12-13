import unittest
import cx_Oracle
import re
from markitwire.mw_permissions import MWPermissions
from core.logs import Logger


class TestMWPermissions(unittest.TestCase):
    """ Test class for MWPermissions.

        In order to run these tests, the community UNIT11 must exist in TST01MSV.
    """
    database = 'TST10MSV'
    
    @classmethod
    def setUpClass(cls):
        cls.log = Logger.get_logger()

    def test_grant_product_to_part(self):
        with MWPermissions(self.database) as db:
            db.GrantProductToPart('UNIT11bankA', 'Single Currency Interest Rate Swap')
    
    def test_revoke_product_from_part(self):
        with MWPermissions(self.database) as db:
            db.GrantProductToPart('UNIT11bankA', 'Single Currency Interest Rate Swap')
            db.RevokeProductFromPart('UNIT11bankA', 'Single Currency Interest Rate Swap')
    
    def test_get_pky_by_username(self):
        with MWPermissions(self.database) as db:
            pky = db._get_pky_by_username('UNIT11bankAt11')
            self.assertRegexpMatches(pky, '^[0-9A-F]{32}$')
    
    def test_get_pky_by_name(self):
        with MWPermissions(self.database) as db:
            pky = db._get_pky_by_name('UNIT11bankA')
            self.assertRegexpMatches(pky, '^[0-9A-F]{32}$')
    
    def test_get_su_for_su_id(self):
        with MWPermissions(self.database) as db:
            pky = db._get_pky_by_username('UNIT11bankAt11')
            self.assertRegexpMatches(pky, '^[0-9A-F]{32}$')
            su = db._get_su_for_su_id(pky)
            self.assertRegexpMatches(su, '^[0-9A-F]{32}$')
    
    def test_set_part_attribute(self):
        with MWPermissions(self.database) as db:
            db.SetPartAttribute('UNIT11bankA', 'DisplayDealDetails', 'T')
    
    def test_set_participant_attribute(self):
        with MWPermissions(self.database) as db:
            db.SetParticipantAttribute('UNIT11bankAt11', 'DisplayDealDetails', 'T')
    
    def test_execute_permissions_list(self):
        with MWPermissions(self.database) as db:
            db.execute_permissions_list(['\'SetPartAttribute,UNIT11bankA,IndependentAmount,T',
                                         'SetPartAttribute,UNIT11bankB,IndependentAmount,T',
                                         'SetPartAttribute,UNIT11bankC,IndependentAmount,T,,,,',
                                         ',,,,',
                                         ''])
    
    def test_grant_data_source(self):
        with MWPermissions(self.database) as db:
            db.GrantDataSource('UNIT11bankA', 'RED')
    
    def test_revoke_data_source(self):
        with MWPermissions(self.database) as db:
            db.GrantDataSource('UNIT11bankA', 'RED')
            db.RevokeDataSource('UNIT11bankA', 'RED')
    
    def test_grant_trade_source_to_part(self):
        with MWPermissions(self.database) as db:
            db.GrantTradeSourceToPart('UNIT11bankA', 'Voice')
    
    @unittest.skip('Skip - Fails because of integrity constraint violation, would need to revoke from all users first.')
    def test_revoke_trade_source_from_part(self):
        with MWPermissions(self.database) as db:
            db.GrantTradeSourceToPart('UNIT11bankA', 'Voice')
            db.RevokeTradeSourceFromPart('UNIT11bankA', 'Voice')
    
    def test_grant_products_to_user(self):
        with MWPermissions(self.database) as db:
            db.GrantProductToPart('UNIT11bankA', 'Single Currency Interest Rate Swap')
            db.GrantProductsToUser('UNIT11bankAt11', 'Single Currency Interest Rate Swap')
    
    def test_revoke_products_from_user(self):
        with MWPermissions(self.database) as db:
            db.GrantProductToPart('UNIT11bankA', 'Single Currency Interest Rate Swap')
            db.GrantProductsToUser('UNIT11bankAt11', 'Single Currency Interest Rate Swap')
            db.RevokeProductFromUser('UNIT11bankAt11', 'Single Currency Interest Rate Swap')
    
    def test_grant_trade_source_to_user(self):
        with MWPermissions(self.database) as db:
            db.GrantTradeSourceToPart('UNIT11bankA', 'Voice')
            db.GrantTradeSourceToUser('UNIT11bankAt11', 'Voice')
    
    def test_revoke_trade_source_from_user(self):
        with MWPermissions(self.database) as db:
            db.GrantTradeSourceToPart('UNIT11bankA', 'Voice')
            db.GrantTradeSourceToUser('UNIT11bankAt11', 'Voice')
            db.RevokeTradeSourceFromUser('UNIT11bankAt11', 'Voice')
    
    def test_grant_permissions(self):
        with MWPermissions(self.database) as db:
            db.GrantPermissions('UNIT11bankAt11', 'Transfer')
    
    def test_revoke_permissions(self):
        with MWPermissions(self.database) as db:
            db.GrantPermissions('UNIT11bankAt11', 'Transfer')
            db.RevokePermissions('UNIT11bankAt11', 'Transfer')
    
    def test_grant_permissions_lists(self):
        with MWPermissions(self.database) as db:
            db.GrantPermissionsLists('UNIT11bankAt11', 'ROBOTDealSinkSysRole')
    
    def test_revoke_permissions_lists(self):
        with MWPermissions(self.database) as db:
            db.GrantPermissionsLists('UNIT11bankAt11', 'ROBOTDealSinkSysRole')
            db.RevokePermissionsLists('UNIT11bankAt11', 'ROBOTDealSinkSysRole')
    
    def test_activate_users(self):
        with MWPermissions(self.database) as db:
            db.ActivateUsers('UNIT11bankAt11')
    
    def test_user_exists(self):
        with MWPermissions(self.database) as db:
            db.UserExists('UNIT11bankAt11')
    
    def test_set_user_attribute(self):
        with MWPermissions(self.database) as db:
            db.SetUserAttribute('UNIT11bankAt11', 'IndependentAmount', '1')
    
    def test_set_user_attr(self):
        with MWPermissions(self.database) as db:
            db.SetUserAttr('UNIT11bankAt11', 'IndependentAmount', '1')
    
    def test_make_user_ai(self):
        with MWPermissions(self.database) as db:
            db.MakeUserAI('UNIT11bankAt15')
    
    def test_make_user_pi(self):
        with MWPermissions(self.database) as db:
            db.MakeUserPI('UNIT11bankAt15')
    
    def test_set_users_trade_input_type(self):
        with MWPermissions(self.database) as db:
            db.MakeUserAI('UNIT11bankAt15')
            db.SetUsersTradeInputType('UNIT11bankAt15', 'AI')
    
    def test_grant_2_way_le_permissions(self):
        with MWPermissions(self.database) as db:
            db.Grant2WayLEPermissions('UNIT11BKLEA5', 'UNIT11BKLEB5')
    
    @unittest.skip('Skip - Fails because of integrity constraint violation, would need to revoke from all users first.')
    def test_revoke_2_way_le_permissions(self):
        with MWPermissions(self.database) as db:
            db.Grant2WayLEPermissions('UNIT11BKLEA5', 'UNIT11BKLEB5')
            db.Revoke2WayLEPermissions('UNIT11BKLEA5', 'UNIT11BKLEB5')
            db.Grant2WayLEPermissions('UNIT11BKLEA5', 'UNIT11BKLEB5')
    
    def test_change_le_sub_type(self):
        with MWPermissions(self.database) as db:
            db.ChangeLESubType('UNIT11bklegalentityA5', 'Default')
            db.ChangeLESubType('UNIT11bklegalentityA5', 'Administrator')
            db.ChangeLESubType('UNIT11bklegalentityA5', 'Default')
    
    def test_set_master_confirmation_date(self):
        with MWPermissions(self.database) as db:
            db.SetMasterConfirmationDate('UNIT11BKLEA5',
                                         'UNIT11BKLEB5',
                                         'Americas Master.Private',
                                         'Equity Share Swap',
                                         '22/Mar/2005',
                                         'Annex',
                                         'Annex 1')
    
    def test_clear_master_confirmation_dates(self):
        with MWPermissions(self.database) as db:
            db.SetMasterConfirmationDate('UNIT11BKLEA1',
                                         'UNIT11BKLEB1',
                                         'Americas Master.Private',
                                         'Equity Share Swap',
                                         '22/Mar/2005',
                                         'Annex',
                                         'Annex 1')
            db.ClearMasterConfirmationDates('UNIT11bankA')
    
    def test_set_le_attribute(self):
        with MWPermissions(self.database) as db:
            db.SetLEAttribute('UNIT11BKLEA5', 'USINamespace', '104BA11213')
    
    def test_grant_le(self):
        with MWPermissions(self.database) as db:
            db.GrantLE('UNIT11BKLEA5', 'UNIT11bankAt15')
    
    def test_revoke_le(self):
        with MWPermissions(self.database) as db:
            db.GrantLE('UNIT11BKLEA5', 'UNIT11bankAt15')
            db.RevokeLE('UNIT11BKLEA5', 'UNIT11bankAt15')
            db.GrantLE('UNIT11BKLEA5', 'UNIT11bankAt15')
    
    def test_create_ig(self):
        with MWPermissions(self.database) as db:
            try:
                db.CreateIG('UNIT11bankA', 'UNIT11bkintA1', 'UNIT11BKIGA1')
            except cx_Oracle.DatabaseError as e:
                if re.match('^ORA-20001: Interest Group UNIT11bkintA1 already exists', e.message.message):
                    self.log.warning('Could not create book as it already exists.')
                else:
                    raise
    
    def test_grant_ig(self):
        with MWPermissions(self.database) as db:
            db.GrantIG('UNIT11bkintA1', 'UNIT11bankAt11')
    
    def test_revoke_ig(self):
        with MWPermissions(self.database) as db:
            db.GrantIG('UNIT11bkintA1', 'UNIT11bankAt11')
            db.RevokeIG('UNIT11bankAt11', 'UNIT11bkintA1')
    
    def test_subscribe_ig(self):
        with MWPermissions(self.database) as db:
            db.SubscribeIG('UNIT11bkintA1', 'UNIT11bankAt11')
    
    def test_unsubscribe_ig(self):
        with MWPermissions(self.database) as db:
            db.SubscribeIG('UNIT11bkintA1', 'UNIT11bankAt11')
            db.UnsubscribeIG('UNIT11bankAt11', 'UNIT11bkintA1')
    
    def test_enable_groups(self):
        with MWPermissions(self.database) as db:
            db.EnableGroups('UNIT11bklegalentityA1')
    
    def test_grant_le_to_ig_by_prod(self):
        with MWPermissions(self.database) as db:
            db.GrantLEToIGByProd('UNIT11bklegalentityA1', 'Single Currency Interest Rate Swap', 'UNIT11bkintA1')
    
    def test_set_ig_trade_input_type(self):
        with MWPermissions(self.database) as db:
            db.SetIGTradeInputType('UNIT11bkintA1', 'AI')
    
    def test_add_book_to_participant(self):
        with MWPermissions(self.database) as db:
            db.AddBookToPartcpt('UNIT11bankA', 'DUMMYBOOK1')

    def test_grant_books(self):
        with MWPermissions(self.database) as db:
            db.GrantBooks('UNIT11bankAt11', 'Book1')
    
    def test_add_users_default_books(self):
        with MWPermissions(self.database) as db:
            db.AddUsersDefaultBooks('UNIT11bankAt11', 'Book1')
    
    def test_revoke_books_to_user(self):
        with MWPermissions(self.database) as db:
            db.GrantBooks('UNIT11bankAt11', 'Book1')
            db.RevokeBooks('UNIT11bankAt11', 'Book1')
            db.GrantBooks('UNIT11bankAt11', 'Book1')
    
    def test_grant_broker_code_to_le(self):
        with MWPermissions(self.database) as db:
            db.GrantBrokerCodeToLE('UNIT11BRA', 'BrokerCode1', 'UNIT11BKLEA1')
    
    def test_grant_broker_code(self):
        with MWPermissions(self.database) as db:
            db.GrantBrokercode('UNIT11brokerAbrg1', 'BrokerCode1')
    
    def test_revoke_broker_code(self):
        with MWPermissions(self.database) as db:
            db.GrantBrokercode('UNIT11brokerAbrg1', 'BrokerCode1')
            db.RevokeBrokercode('UNIT11brokerAbrg1', 'BrokerCode1')
            db.GrantBrokercode('UNIT11brokerAbrg1', 'BrokerCode1')
    
    def test_set_reporting_classification(self):
        with MWPermissions(self.database) as db:
            db.SetReportingClassification('UNIT11BKLEA1', 'DF', 'Interest Rate Products',
                                          'SD', '', 'F', 'F', 'F', 'F', 'F', '1')
    
    def test_remove_reporting_classification(self):
        with MWPermissions(self.database) as db:
            db.SetReportingClassification('UNIT11BKLEA1', 'DF', 'Interest Rate Products',
                                          'SD', '', 'F', 'F', 'F', 'F', 'F', '1')
            db.RemoveReportingClassification('UNIT11BKLEA1', 'DF', 'Interest Rate Products')
    
    def test_set_le_identifier(self):
        with MWPermissions(self.database) as db:
            db.SetLEIdentifier('UNIT11BKLEA1', 'DDRL', '0000Z377')
    
    def test_remove_le_identifier(self):
        with MWPermissions(self.database) as db:
            db.SetLEIdentifier('UNIT11BKLEA1', 'DDRL', '0000Z377')
            db.RemoveLEIdentifier('UNIT11BKLEA1', 'DDRL')
    
    def test_set_le_country(self):
        with MWPermissions(self.database) as db:
            db.SetLECountry('UNIT11BKLEA1', 'USA')
    
    def test_remove_le_country(self):
        with MWPermissions(self.database) as db:
            db.SetLECountry('UNIT11BKLEA1', 'USA')
            db.RemoveLECountry('UNIT11BKLEA1', 'USA')
    
    def test_set_le_rep_regime_prefs(self):
        with MWPermissions(self.database) as db:
            db.SetLERepRegimePrefs('UNIT11BKLEA1', 'EMIR', 'I', 'T', 'Ropemaker Place', 'Ropemaker Street',
                                   'London', 'London', 'EC2Y 9LY', 'GBR')
    
    def test_remove_le_rep_regime_prefs(self):
        with MWPermissions(self.database) as db:
            db.SetLERepRegimePrefs('UNIT11BKLEA1', 'EMIR', 'I', 'T', 'Ropemaker Place', 'Ropemaker Street',
                                   'London', 'London', 'EC2Y 9LY', 'GBR')
            db.RemoveLERepRegimePrefs('UNIT11BKLEA1', 'EMIR')
    
    def test_set_report_product_preference(self):
        with MWPermissions(self.database) as db:
            db.SetReportProductPreference('UNIT11BKLEA1', 'CAN', 'Interest Rate Products', '', 'F', '', 'F', 'F', 'T',
                                          '', 'CTR')
    
    def test_remove_report_product_preference(self):
        with MWPermissions(self.database) as db:
            db.SetReportProductPreference('UNIT11BKLEA1', 'CAN', 'Interest Rate Products', '', 'F', '', 'F', 'F', 'T',
                                          '', 'CTR')
            db.RemoveReportProductPreference('UNIT11BKLEA1', 'CAN', 'Interest Rate Products')
    
    def test_set_report_type_preference(self):
        with MWPermissions(self.database) as db:
            db.SetReportTypePreference('UNIT11BKLEA1', 'CAN', 'Interest Rate Products', 'CONF', 'Full', 'DSD',
                                       'Yes if Canada', '', '', '')
    
    def test_remove_report_type_preference(self):
        with MWPermissions(self.database) as db:
            db.SetReportTypePreference('UNIT11BKLEA1', 'CAN', 'Interest Rate Products', 'CONF', 'Full', 'DSD',
                                       'Yes if Canada', '', '', '')
            db.RemoveReportTypePreference('UNIT11BKLEA1', 'CAN', 'Interest Rate Products', 'CONF', 'Full', 'DSD')
    
    def test_set_report_etp_preference(self):
        with MWPermissions(self.database) as db:
            db.SetReportETPreference('UNIT11BKLEA1', 'Equity Derivatives', 'DF US SDMSP', 'T', 'T')
    
    def test_remove_report_etp_preference(self):
        with MWPermissions(self.database) as db:
            db.SetReportETPreference('UNIT11BKLEA1', 'Equity Derivatives', 'DF US SDMSP', 'T', 'T')
            db.RemoveReportETPreference('UNIT11BKLEA1', 'Equity Derivatives', 'DF US SDMSP')
    
    def test_set_le_le_report_agree(self):
        with MWPermissions(self.database) as db:
            db.SetLELEReportAgree('UNIT11BKLEA1', 'UNIT11BKLEB1', 'CAN', 'Interest Rate Products',
                                  '', '', 'F', 'F', '', 'F')
    
    def test_remove_le_le_report_agree(self):
        with MWPermissions(self.database) as db:
            db.SetLELEReportAgree('UNIT11BKLEA1', 'UNIT11BKLEB1', 'CAN', 'Interest Rate Products',
                                  '', '', 'F', 'F', '', 'F')
            db.RemoveLELEReportAgree('UNIT11BKLEA1', 'UNIT11BKLEB1', 'CAN', 'Interest Rate Products')
    
    def test_set_le_le_collateral(self):
        with MWPermissions(self.database) as db:
            db.SetLELECollateral('UNIT11BKLEA1', 'UNIT11BKLEB1','Interest Rate Products','Fully', '', '', '', '')
    
    def test_remove_le_le_collateral(self):
        with MWPermissions(self.database) as db:
            db.SetLELECollateral('UNIT11BKLEA1', 'UNIT11BKLEB1', 'Interest Rate Products', 'Fully', '', '', '', '')
            db.RemoveLELECollateral('UNIT11BKLEA1', 'UNIT11BKLEB1', 'Interest Rate Products', 'Fully')
    
    def test_set_le_le_report_add_rule(self):
        with MWPermissions(self.database) as db:
            db.SetLELEReportAddRule('UNIT11BKLEA1', 'UNIT11BKLEB1', 'DF', 'CFTC', 'Part 43 Internal', 'T')
    
    def test_remove_le_le_report_add_rule(self):
        with MWPermissions(self.database) as db:
            db.SetLELEReportAddRule('UNIT11BKLEA1', 'UNIT11BKLEB1', 'DF', 'CFTC', 'Part 43 Internal', 'T')
            db.RemoveLELEReportAddRule('UNIT11BKLEA1', 'UNIT11BKLEB1', 'DF', 'CFTC', 'Part 43 Internal')
    
    def test_set_reporting_locations(self):
        with MWPermissions(self.database) as db:
            db.SetReportingLocations('UNIT11BKLEA1', 'CAN', 'Interest Rate Products', 'Quebec')
    
    def test_remove_reporting_locations(self):
        with MWPermissions(self.database) as db:
            db.SetReportingLocations('UNIT11BKLEA1', 'CAN', 'Interest Rate Products', 'Quebec')
            db.RemoveReportingLocations('UNIT11BKLEA1', 'CAN', 'Interest Rate Products', ['Quebec'])
    
    def test_remove_multiple_reporting_locations(self):
        with MWPermissions(self.database) as db:
            db.SetReportingLocations('UNIT11BKLEA1', 'CAN', 'Interest Rate Products', 'Quebec')
            db.SetReportingLocations('UNIT11BKLEA1', 'CAN', 'Interest Rate Products', 'Ontario')
            db.SetReportingLocations('UNIT11BKLEA1', 'CAN', 'Interest Rate Products', 'Manitoba')
            db.RemoveReportingLocations('UNIT11BKLEA1', 'CAN', 'Interest Rate Products')
    
    def test_add_ch_product_support(self):
        with MWPermissions(self.database) as db:
            db.AddCHProductSupport('UNIT11CHLEA1', 'Single Currency Interest Rate Swap')
    
    def test_grant_clearing_house_membership(self):
        with MWPermissions(self.database) as db:
            db.GrantClearingHouseMembership('UNIT11CHLEA1', 'UNIT11BKLEA1')
    
    def test_add_ch_membership(self):
        with MWPermissions(self.database) as db:
            db.AddCHMembership('UNIT11CHLEA1', 'UNIT11BKLEA1')
    
    def test_revoke_clearing_house_membership(self):
        with MWPermissions(self.database) as db:
            db.GrantClearingHouseMembership('UNIT11CHLEA1', 'UNIT11BKLEA1')
            db.RevokeClearingHouseMembership('UNIT11CHLEA1', 'UNIT11BKLEA1')
            db.GrantClearingHouseMembership('UNIT11CHLEA1', 'UNIT11BKLEA1')
    
    def test_set_default_clearing_house(self):
        with MWPermissions(self.database) as db:
            db.SetDefaultClearingHouse('UNIT11BKLEA1', 'UNIT11BKLEB1', 'Single Currency Interest Rate Swap',
                                       'UNIT11CHLEA1')
    
    def test_set_default_clearing_house_default(self):
        with MWPermissions(self.database) as db:
            db.SetDefaultClearingHouse('UNIT11BKLEA1', 'UNIT11BKLEB1', 'Single Currency Interest Rate Swap',
                                       'UNIT11CHLEA1', 'T')
    
    def test_add_product_clearing_house(self):
        with MWPermissions(self.database) as db:
            db.AddProductClearingHouse('UNIT11BKLEA1', 'UNIT11BKLEB1', 'Single Currency Interest Rate Swap',
                                       'UNIT11CHLEA1', 'T')
    
    def test_revoke_default_clearing_house(self):
        with MWPermissions(self.database) as db:
            db.SetDefaultClearingHouse('UNIT11BKLEA1', 'UNIT11BKLEB1', 'Single Currency Interest Rate Swap',
                                       'UNIT11CHLEA1')
            db.RevokeDefaultClearingHouse('UNIT11BKLEA1', 'UNIT11BKLEB1', 'Single Currency Interest Rate Swap',
                                          'UNIT11CHLEA1')
    
    def test_add_clearing_broker_mapping(self):
        with MWPermissions(self.database) as db:
            db.AddClearingBrokerMapping('UNIT11BKLEA1', 'UNIT11BKLEB5', 'UNIT11CHLEA1')
    
    def test_remove_clearing_broker_mapping(self):
        with MWPermissions(self.database) as db:
            db.AddClearingBrokerMapping('UNIT11BKLEA1', 'UNIT11BKLEB5', 'UNIT11CHLEA1')
            db.RemoveClearingBrokerMapping('UNIT11BKLEA1', 'UNIT11BKLEB5', 'UNIT11CHLEA1')

    def test_add_book_list_to_participant(self):
        with MWPermissions(self.database) as db:
            db.AddBookListToParticipant('UNIT11bankA', 'BookListTest1')

    def test_remove_book_list_from_participant(self):
        with MWPermissions(self.database) as db:
            db.RemoveBookListFromParticipant('UNIT11BKA', 'BookListTest1')

    def test_grant_book_list_to_user(self):
        with MWPermissions(self.database) as db:
            db.GrantBookListToUser('UNIT11bankAt11', 'BookListTest1')

    def test_revoke_book_list_from_user(self):
        with MWPermissions(self.database) as db:
            db.RevokeBookListFromUser('UNIT11bankAt11', 'BookListTest1')

    def test_add_product_list_to_participant(self):
        with MWPermissions(self.database) as db:
            db.AddProductListToParticipant('UNIT11bankA', 'ProductListDummy1')

    def test_remove_product_list_from_participant(self):
        with MWPermissions(self.database) as db:
            db.RemoveProductListFromParticipant('UNIT11BKA', 'ProductListDummy1')

    def test_grant_product_list_to_user(self):
        with MWPermissions(self.database) as db:
            db.GrantProductListToUser('UNIT11bankAt11', 'ProductListTest1')

    def test_revoke_product_list_from_user(self):
        with MWPermissions(self.database) as db:
            db.RevokeProductListFromUser('UNIT11bankAt11', 'ProductListTest1')

    def test_delete_book_from_participant(self):
        with MWPermissions(self.database) as db:
            db.AddBookToPartcpt('UNIT11bankA', 'BookTest1')
            db.DeleteBookFromParticipant('UNIT11BKA', 'BookTest1')

    def test_add_book_to_book_list(self):
        with MWPermissions(self.database) as db:
            db.AddBookToPartcpt('UNIT11bankA', 'BookTest1')
            db.AddBookListToParticipant('UNIT11bankA', 'BookListTest1')

            db.AddBookToBookList('UNIT11bankA', 'BookTest1', 'BookListTest1')

            db.RemoveBookListFromParticipant('UNIT11BKA', 'BookListTest1')
            db.DeleteBookFromParticipant('UNIT11BKA', 'BookTest1')

    def test_remove_book_from_book_list(self):
        with MWPermissions(self.database) as db:
            db.AddBookToPartcpt('UNIT11bankA', 'BookTest1')
            db.AddBookListToParticipant('UNIT11bankA', 'BookListTest1')
            db.AddBookToBookList('UNIT11bankA', 'BookTest1', 'BookListTest1')

            db.RemoveBookFromBookList('UNIT11bankA', 'BookTest1', 'BookListTest1')

            db.RemoveBookListFromParticipant('UNIT11BKA', 'BookListTest1')
            db.DeleteBookFromParticipant('UNIT11BKA', 'BookTest1')

    def test_add_product_into_productlist(self):
        with MWPermissions(self.database) as db:
            db.AddProductListToParticipant('UNIT11bankA', 'ProductListDummy1')
            db.AddProductIntoProductList('UNIT11bankA', 'ProductListDummy1', 'CDS')

    def test_remove_product_from_productlist(self):
        with MWPermissions(self.database) as db:
            db.AddProductIntoProductList('UNIT11bankA', 'ProductListDummy1', 'CDS')
            db.RemoveProductFromProductList('UNIT11bankA', 'ProductListDummy1', 'CDS')

    def test_delete_user(self):
        with MWPermissions(self.database) as db:
            db.DeleteUser('DPC060bankAdapi24')

    def test_activate_interest_group(self):
        with MWPermissions(self.database) as db:
            db.ActivateInterestGroup('DPC060bkintA5')

    def test_create_subgroup(self):
        with MWPermissions(self.database) as db:
            db.CreateSubGroup('DPC060bankA', 'SubgroupTesting11')

    def test_add_user_subgroup(self):
        with MWPermissions(self.database) as db:
            db.AddUserToSubGroup('DPC060bankA', 'DPC060bankAdapi1', 'SubgroupTesting11')

    def test_remove_user_subgroup(self):
        with MWPermissions(self.database) as db:
            db.RemoveUserFromSubGroup('DPC060bankA', 'DPC060bankAdapi1', 'SubgroupTesting11')

if __name__ == "__main__":
    unittest.main()