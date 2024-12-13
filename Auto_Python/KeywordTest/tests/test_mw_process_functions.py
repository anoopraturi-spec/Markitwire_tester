from markitwire.mw_process_functions import MWProcessFunctions
from markitwire.mw_permissions import MWPermissions
from markitwire.mw_database_connection import MWDatabaseConnection
from markitwire.mw_community import DefaultMWCommunity
from markitwire.mw_products import Products
from core.parameters import Parameters
import core.utils
import unittest


class TestMWProcessFunctions(unittest.TestCase):
    """ Test class for MWPermissions.

        In order to run these tests, the community UNIT11 must exist in TST01MSV.
    """

    def setUp(self):
        self.parameters = Parameters()
        self.database = 'GLD00MSV'
        self.parameters.add_parameter('Database', 'GLD00MSV')
        self.parameters.add_parameter('UserMapping', core.utils.path_join('N:\\Perforce',
                                                                          'Testing',
                                                                          'MarkitWire_QTP',
                                                                          'TestUserMappings',
                                                                          'Reporting',
                                                                          'Novations',
                                                                          'Novation_Reporting_Users.txt'))
        self.community = DefaultMWCommunity(self.parameters, 'UNIT11', set_permissions=False)
        self.products = Products
        self.mw_process_functions = MWProcessFunctions(self.community, self.products, self.parameters)
        self.mw_permissions = MWPermissions(self.database)

    def test_remove_le_country(self):
        self.mw_permissions.SetLECountry('UNIT11BKLEA1R', 'USA')
        self.mw_permissions.SetLECountry('UNIT11BKLEB1R', 'USA')
        self.mw_permissions.SetLELEReportAgree('UNIT11BKLEA1', 'UNIT11BKLEB1', 'CAN', 'Interest Rate Products',
                                               '', '', 'F', 'F')

        with MWDatabaseConnection(self.database, ) as db:
            lebics = ['UNIT11BKLEA1R', 'UNIT11BKLEB1R']

            permissions = db.get_remove_le_country(lebics)

            self.assertEqual(permissions, ['RemoveLECountry,UNIT11BKLEA1R,USA',
                                           'RemoveLECountry,UNIT11BKLEB1R,USA'])

            self.mw_process_functions.ResetReportingPermissions()

            permissions = db.get_remove_le_country(lebics)

            self.assertEqual(permissions, [])

    def test_remove_le_country_one_le(self):
        self.mw_permissions.SetLECountry('UNIT11BKLEA1R', 'USA')
        self.mw_permissions.SetLECountry('UNIT11BKLEB1R', 'USA')
        self.mw_permissions.SetLELEReportAgree('UNIT11BKLEA1', 'UNIT11BKLEB1', 'CAN', 'Interest Rate Products',
                                               '', '', 'F', 'F')

        with MWDatabaseConnection(self.database) as db:
            lebics = ['UNIT11BKLEA1R', 'UNIT11BKLEB1R']

            permissions = db.get_remove_le_country(lebics)

            self.assertEqual(permissions, ['RemoveLECountry,UNIT11BKLEA1R,USA',
                                           'RemoveLECountry,UNIT11BKLEB1R,USA'])

            self.mw_process_functions.ResetReportingPermissions(LEName='SenderLE')

            permissions = db.get_remove_le_country(lebics)

            self.assertEqual(permissions, ['RemoveLECountry,UNIT11BKLEB1R,USA'])

    def test_remove_report_et_preference(self):
        self.mw_permissions.SetReportETPreference('UNIT11BKLEA1R', 'Equity Derivatives', 'DF US SDMSP', 'T', 'T')
        self.mw_permissions.SetReportETPreference('UNIT11BKLEB1R', 'Equity Derivatives', 'DF US SDMSP', 'T', 'T')
        self.mw_permissions.SetReportETPreference('UNIT11BKLEB2R', 'Equity Derivatives', 'DF US SDMSP', 'T', 'T')

        with MWDatabaseConnection(self.database) as db:
            lebics = ['UNIT11BKLEA1R', 'UNIT11BKLEB1R', 'UNIT11BKLEB2R']

            permissions = db.get_remove_report_et_preference(lebics)
            self.assertEqual(permissions, ['RemoveReportETPreference,UNIT11BKLEA1R,Equity Derivatives,DF US SDMSP',
                                           'RemoveReportETPreference,UNIT11BKLEB1R,Equity Derivatives,DF US SDMSP',
                                           'RemoveReportETPreference,UNIT11BKLEB2R,Equity Derivatives,DF US SDMSP'])
            self.mw_process_functions.ResetReportingPermissions()

            permissions = db.get_remove_report_et_preference(lebics)
            self.assertEqual(permissions, [])

    def test_remove_report_type_preference(self):
        self.mw_permissions.SetLEAttribute('UNIT11BKLEB1R', 'USINamespace', '1010000000')
        self.mw_permissions.SetReportTypePreference('UNIT11BKLEA1R', 'ASIC', 'Interest Rate Products', 'CONF',
                                                    'Generic', 'DSD', 'Yes if ASIC', '', '', '')
        self.mw_permissions.SetReportTypePreference('UNIT11BKLEB1R', 'DF', 'Interest Rate Products', 'RT', '', '',
                                                    'Yes if RCP', 'F', 'F', '')
        self.mw_permissions.SetReportTypePreference('UNIT11BKLEC1R', 'EMIR', 'Interest Rate Products', 'PTC', 'Full',
                                                    'DSD', 'Yes if ESMA', '', '', '')

        with MWDatabaseConnection(self.database) as db:
            lebics = ['UNIT11BKLEA1R', 'UNIT11BKLEB1R', 'UNIT11BKLEC1R']

            permissions = db.get_remove_report_type_preference(lebics)
            self.assertEqual(permissions, ['RemoveReportTypePreference,UNIT11BKLEA1R,ASIC,Interest Rate Products,CONF,Generic,DSD',
                                           'RemoveReportTypePreference,UNIT11BKLEB1R,DF,Interest Rate Products,RT,,',
                                           'RemoveReportTypePreference,UNIT11BKLEC1R,EMIR,Interest Rate Products,PTC,Full,DSD'])
            self.mw_process_functions.ResetReportingPermissions()

            permissions = db.get_remove_report_type_preference(lebics)
            self.assertEqual(permissions, [])

    def test_remove_le_le_report_agree(self):
        self.mw_permissions.SetLELEReportAgree('UNIT11BKLEA1R', 'UNIT11BKLEB1R', 'CAN',
                                               'Interest Rate Products', '', '', 'F', 'F')
        self.mw_permissions.SetLELEReportAgree('UNIT11BKLEA1R', 'UNIT11BKLEC1R', 'CAN',
                                               'Interest Rate Products', '', '', 'F', 'F')

        with MWDatabaseConnection(self.database) as db:
            lebics = ['UNIT11BKLEA1R', 'UNIT11BKLEB1R', 'UNIT11BKLEC1R']

            permissions = db.get_remove_le_le_report_agree(lebics)
            self.assertEqual(permissions, ['RemoveLELEReportAgree,UNIT11BKLEA1R,UNIT11BKLEB1R,CAN,Interest Rate Products',
                                           'RemoveLELEReportAgree,UNIT11BKLEA1R,UNIT11BKLEC1R,CAN,Interest Rate Products'])
            self.mw_process_functions.ResetReportingPermissions()

            permissions = db.get_remove_le_le_report_agree(lebics)
            self.assertEqual(permissions, [])

    def test_remove_le_le_report_master_agree(self):
        self.mw_permissions.SetLELECollateral('UNIT11BKLEA1R', 'UNIT11BKLEB1R', 'Interest Rate Products', '', '',
                                              'ISDA', 'ISDA 2002', '01-Jan-2002')
        self.mw_permissions.SetLELECollateral('UNIT11BKLEB1R', 'UNIT11BKLEC1R', 'Interest Rate Products', '', '',
                                              'ISDA', 'ISDA 2002', '01-Jan-2002')

        with MWDatabaseConnection(self.database) as db:
            lebics = ['UNIT11BKLEA1R', 'UNIT11BKLEB1R', 'UNIT11BKLEC1R']

            permissions = db.get_remove_le_le_report_master_agree(lebics)

            self.assertEqual(permissions, ['RemoveLELECollateral,UNIT11BKLEA1R,UNIT11BKLEB1R,Interest Rate Products,',
                                           'RemoveLELECollateral,UNIT11BKLEB1R,UNIT11BKLEC1R,Interest Rate Products,'])
            self.mw_process_functions.ResetReportingPermissions()

            permissions = db.get_remove_le_le_report_master_agree(lebics)
            self.assertEqual(permissions, [])

    def test_remove_le_le_collateral(self):
        self.mw_permissions.SetLELECollateral('UNIT11BKLEA1R', 'UNIT11BKLEB1R', 'Interest Rate Products', 'Fully')
        self.mw_permissions.SetLELECollateral('UNIT11BKLEB1R', 'UNIT11BKLEC1R', 'Interest Rate Products', 'Partially')

        with MWDatabaseConnection(self.database) as db:
            lebics = ['UNIT11BKLEA1R', 'UNIT11BKLEB1R', 'UNIT11BKLEC1R']

            permissions = db.get_remove_le_le_collateral(lebics)

            self.assertEqual(permissions, ['RemoveLELECollateral,UNIT11BKLEA1R,UNIT11BKLEB1R,Interest Rate Products,Fully',
                                           'RemoveLELECollateral,UNIT11BKLEA1R,UNIT11BKLEB1R,Interest Rate Products,Fully',
                                           'RemoveLELECollateral,UNIT11BKLEA1R,UNIT11BKLEB1R,Interest Rate Products,Fully',
                                           'RemoveLELECollateral,UNIT11BKLEA1R,UNIT11BKLEB1R,Interest Rate Products,Fully',
                                           'RemoveLELECollateral,UNIT11BKLEA1R,UNIT11BKLEB1R,Interest Rate Products,Fully',
                                           'RemoveLELECollateral,UNIT11BKLEA1R,UNIT11BKLEB1R,Interest Rate Products,Fully',
                                           'RemoveLELECollateral,UNIT11BKLEA1R,UNIT11BKLEB1R,Interest Rate Products,Fully',
                                           'RemoveLELECollateral,UNIT11BKLEA1R,UNIT11BKLEB1R,Interest Rate Products,Fully',
                                           'RemoveLELECollateral,UNIT11BKLEB1R,UNIT11BKLEC1R,Interest Rate Products,Partially',
                                           'RemoveLELECollateral,UNIT11BKLEB1R,UNIT11BKLEC1R,Interest Rate Products,Partially',
                                           'RemoveLELECollateral,UNIT11BKLEB1R,UNIT11BKLEC1R,Interest Rate Products,Partially',
                                           'RemoveLELECollateral,UNIT11BKLEB1R,UNIT11BKLEC1R,Interest Rate Products,Partially',
                                           'RemoveLELECollateral,UNIT11BKLEB1R,UNIT11BKLEC1R,Interest Rate Products,Partially',
                                           'RemoveLELECollateral,UNIT11BKLEB1R,UNIT11BKLEC1R,Interest Rate Products,Partially',
                                           'RemoveLELECollateral,UNIT11BKLEB1R,UNIT11BKLEC1R,Interest Rate Products,Partially',
                                           'RemoveLELECollateral,UNIT11BKLEB1R,UNIT11BKLEC1R,Interest Rate Products,Partially'])

            self.mw_process_functions.ResetReportingPermissions()

            permissions = db.get_remove_le_le_collateral(lebics)

            self.assertEqual(permissions, [])

    def test_remove_report_product_preference(self):
        self.mw_permissions.SetReportProductPreference('UNIT11BKLEA1R', 'DF', 'Interest Rate Products', 'T', 'F', '',
                                                       'F', '', '', '', 'DTCCSDR')
        self.mw_permissions.SetReportProductPreference('UNIT11BKLEA2R', 'HKMA', 'Interest Rate Products', '', 'F', '',
                                                       'F', '', 'T', '', 'HKTR')
        self.mw_permissions.SetReportProductPreference('UNIT11BKLEA3R', 'CAN', 'Interest Rate Products', '', 'F', '',
                                                       'F', 'F', 'T', '', 'CTR')
        self.mw_permissions.SetReportProductPreference('UNIT11BKLEB1R', 'MAS', 'Interest Rate Products', 'T', '', '',
                                                       'F', '', 'T', '', 'MASTR')
        self.mw_permissions.SetReportProductPreference('UNIT11BKLEB2R', 'ASIC', 'Interest Rate Products', 'T', '', '',
                                                       'F', '', 'T', '', 'AUTR')
        self.mw_permissions.SetReportProductPreference('UNIT11BKLEC2R', 'JFSA', 'Interest Rate Products', 'T', 'F', '',
                                                       'F', 'F', 'T', '', 'JTR')
        self.mw_permissions.SetReportProductPreference('UNIT11BKLEC3R', 'EMIR', 'Interest Rate Products', 'T', 'F', '',
                                                       'F', 'F', 'T', '', 'ETR')

        with MWDatabaseConnection(self.database) as db:
            lebics = ['UNIT11BKLEA1R', 'UNIT11BKLEA2R', 'UNIT11BKLEA3R', 'UNIT11BKLEB1R', 'UNIT11BKLEB2R',
                      'UNIT11BKLEC2R', 'UNIT11BKLEC3R']

            permissions = db.get_remove_report_product_preference(lebics)

            self.assertEqual(permissions, ['RemoveReportProductPreference,UNIT11BKLEA1R,DF,Interest Rate Products',
                                           'RemoveReportProductPreference,UNIT11BKLEA2R,HKMA,Interest Rate Products',
                                           'RemoveReportProductPreference,UNIT11BKLEA3R,CAN,Interest Rate Products',
                                           'RemoveReportProductPreference,UNIT11BKLEB1R,MAS,Interest Rate Products',
                                           'RemoveReportProductPreference,UNIT11BKLEB2R,ASIC,Interest Rate Products',
                                           'RemoveReportProductPreference,UNIT11BKLEC2R,JFSA,Interest Rate Products',
                                           'RemoveReportProductPreference,UNIT11BKLEC3R,EMIR,Interest Rate Products'])

            self.mw_process_functions.ResetReportingPermissions()

            permissions = db.get_remove_report_product_preference(lebics)

            self.assertEqual(permissions, [])


if __name__ == '__main__':
    unittest.main()