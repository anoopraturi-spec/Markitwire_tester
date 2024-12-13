""" API test script for Bug 30701 """

from pyapi.util import *
from pyapi.swxml import GetValue
from pyapi.deal import CompleteDirectDeal

# MWDEV-18905 - Introduce new bilateral field for matching in DerivSERV Data Migration - Data Migration project requirement
class TestBug30701(PyAPITestCase):

    community_id = 46
    users_config = {
        'interop_perms': [('EUA', 'BKA')],
        'interop_users': ['receiver']
    }
    users = {'sender': 'bankAdapi1',
             'receiver': 'enduserAeut1'}

    def testDataMigrationId(self):
        """Test submission of swDataMigrationId for interop"""

        path = '{{sample_trades/valid/swdml/3.0/SingleCurrencyInterestRateSwap/EUR_EarlyTermination_DataMigration.xml.swdml.xml}}'
        # Sender submits a deal containing a swDataMigrationId tag
        deal = CompleteDirectDeal(self.sender, self.receiver, path, override={'swInteroperable': 'true'})

        # Get SWML and look for swDataMigrationId
        swml = self.sender.DealGetSWML(swig_pyapi.SWML_RECOMMENDED, deal['sender'])
        self.assertEqual(GetValue(swml, 'swDataMigrationId'), '09GS54321')

if __name__ == "__main__":
    PyAPITestProgram()
