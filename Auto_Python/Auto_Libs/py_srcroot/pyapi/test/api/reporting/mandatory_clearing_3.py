import swig_pyapi
from pyapi.util import *
from test_common import *

from reporting_base import SetDFData, PrimeBrokeredReportingBase
from mandatory_clearing import *

class TestMandatoryClearing_3(MandatoryClearingBase, PrimeBrokeredReportingBase):

    community_id = 19
    users_config = {
        'mandatory_clearing_les': True,
    }

    users = {'sender': 'bankAdapi1',
             'receiver': 'bankBdapi1',
             'enduser': 'enduserAeut1' }

    @gen_curried_tests(ebLE=['A_MC', 'A_NMC'], pbLE=['B_MC'], euLE=['A_MC', 'A_NMC'],
                       manualFlagEB=[None, False, True], manualFlagEU=[None, False, True],
                       path=paths)
    def testPrimeBrokered(self, ebLE, pbLE, euLE, manualFlagEB, manualFlagEU, path):
        self.path = path
        eb, pb, eu = self.sender, self.receiver, self.enduser
        eb.bic, pb.bic, eu.bic = ebLE, pbLE, euLE
        self.setPBRCP(eb, pb, eu, everyJFSA='Do Not Report')

        def overrideEB(swdml):
            swdml = self.override()(swdml)
            if manualFlagEB is not None:
                swdml = self.setManualFlag(swdml, manualFlagEB, parent='swInterDealerTransaction')
            return swdml

        def affirmEU(who, dvh, swdml):
            if who is eu and manualFlagEU is not None:
                swdml = self.setManualFlag(swdml, None, parent='swTradeHeader')
                swdml = self.setManualFlag(swdml, manualFlagEU, parent='swCustomerTransaction')
                return swdml
            else:
                # Affirm with no changes so we don't accidentally set the manual flag.
                return ''

        with SetDFData(self):
            deal = self.submitDirectToPB(eb, pb, eu, self.path,
                    **self.extArgs({'override': overrideEB, 'affirmWithSwdml': affirmEU}))
            for which, role, who, manualFlag in [
                    ('ebchild', 'execBroker', eb, manualFlagEB),
                    ('euchild', 'endUser', eu, manualFlagEU)]:
                self.assertMandatoryClearing(who, pb, deal[which][role], manualFlag)


if __name__ == "__main__":
    PyAPITestProgram()
