"""API test script for MWDEV40453"""

from pyapi import session
from pyapi.deal import CompleteBrokeredDeal
from pyapi.swxml import PrivateData
from swig_pyapi import *
from pyapi.util import *
from datetime import *
from test_common import *

class TestMWDEV40453(PyAPITestCase):

    users = { 'broker' : 'mwdev40453_broker',
              'receiverA' : 'mwdev40453A',
              'receiverB' : 'mwdev40453B'
            }

    def testMWDEV40453(self):
        mwdev40453_broker = self.broker
        mwdev40453A = self.receiverA
        mwdev40453B = self.receiverB

        brokerId = 'mwdev40453_' + str(datetime.now())
        privateData = PrivateData()

        mwdev40453DealA = self.readSrcFile('py_srcroot/pyapi/test/bugs/mwdev40453/mwdev40453A').replace('_broker_tradeid_',brokerId)
        mwdev40453DealB = self.readSrcFile('py_srcroot/pyapi/test/bugs/mwdev40453/mwdev40453B').replace('_broker_tradeid_',brokerId)
        mwdev40453DealC = self.readSrcFile('py_srcroot/pyapi/test/bugs/mwdev40453/mwdev40453C').replace('_broker_tradeid_',brokerId)

        mwdev40453Recipients = '<Recipients><Recipient id="_1"><ParticipantId>ONBBKA</ParticipantId><UserId>mwdev40453A</UserId></Recipient><Recipient id="_2"><ParticipantId>ONBBKB</ParticipantId><UserId>mwdev40453B</UserId> </Recipient></Recipients>'

        mwdev40453_broker.SubmitNewBrokeredDealEx(mwdev40453Recipients,mwdev40453DealA)
        mwdev40453_broker.DealWithdraw(brokerId)
        mwdev40453_broker.ReSubmitNewBrokeredDealEx(mwdev40453Recipients,mwdev40453DealB)
        mwdev40453_broker.DealWithdraw(brokerId)

        CompleteBrokeredDeal(mwdev40453_broker,mwdev40453A,mwdev40453B,mwdev40453DealC,resubmit=True)

        mwdev40453_broker.Logout()
        mwdev40453A.Logout()
        mwdev40453B.Logout()

if __name__ == "__main__":
    PyAPITestProgram()
