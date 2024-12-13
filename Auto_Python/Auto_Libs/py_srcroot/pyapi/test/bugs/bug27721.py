"""API test script for Bug 27721"""

from pyapi.util import *
from pyapi.swxml import MockSession
from pyapi.deal import CompleteBrokeredDeal


path = '{{sample_trades/valid/swbml/3.0/SingleCurrencyInterestRateSwap/GBP_VANILLA_PAY_1.xml.swbml.xml}}'

# MWDEV-17492 - F0147168 - Bloomberg API crashing in UAT and Prod
class TestBug27721(PyAPITestCase):

    community_id = 34
    users_config = {'additional_users': ['brokerAbr1', 'brokerAbr2']}

    def testBug27721(self):
        good = APITestSession()
        bad = APITestSession()
        users = self.users_config['additional_users']
        good_name = self.community_prefix + users[0]
        bad_name = self.community_prefix + users[1]
        good.Login(good_name, good_name)
        bad.Login(bad_name, bad_name)

        # At this point disconnecting bad was messing up good.
        bad.Disconnect()

        receiverA = MockSession('Gringotts', 'DiagonA', 'Griphook')
        receiverB = MockSession('McDuck', 'CastleMD', 'Scrooge')

        # Make an api call to force lazy initialisation.
        with AssertAPIError(swig_pyapi.SWERR_UnknownParticipant):
            CompleteBrokeredDeal(good, receiverA, receiverB, path, submitOnly=True)

        # Check an api call that will fail. Forces use of resources.
        with AssertAPIError(swig_pyapi.SWERR_UnknownDeal):
            good.DealGetSWML("3.1", "ABCDEFABCDEFABCDEFABCDEFABCDEFABCDEFABCDEFABCDEFABCDEFABCDEFABCD")

if __name__ == "__main__":
    PyAPITestProgram()
