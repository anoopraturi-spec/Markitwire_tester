from pyapi.util import *
from pyapi.swxml import MockSession, PrivateData, ReaddressDirectDeal, GetRecipientsXml
from pyapi.deal import CompleteBackloadAndNovateDeal, CompleteOTCSDeal

class TestNC(PyAPITestCase):

    users = { 'outgoing': 'onb_cequalsc_or_1',
              'incoming': 'onb_cequalsc_ee_ai_1' }

    def testClearingDisallowed(self):
        remaining = MockSession(userName='onb_cequalsc_rp_1', legalEntity='ONBBKLEC1', participantId='ONBBKC')

        for pd, desc in [ (PrivateData(swClearIfEligible=True), 'Clear If Eligible'),
                          (PrivateData(swClearIfEligible=False), 'Clear If Eligible'),
                          (PrivateData(swClearingHouseId='ONBCHLEA1'), 'Private Clearing House') ]:

            msg = '%s is not supported' % desc

            # SubmitNewBackloadAndNovateDeal
            path = '{{sample_trades/valid/swdml/4.9/Offline_Trade_Credit/NC_MW_019A_Detail_OR_CDS-Single-Name_SNAC.xml.swdml.xml}}'
            self.outgoing.pd = pd
            with AssertAPIError(swig_pyapi.SWERR_InvalidXML, specifics=msg):
                CompleteBackloadAndNovateDeal(self.outgoing, self.incoming, remaining, path, submitOnly=True)

            # SubmitNewDirectDeal
            path = '{{sample_trades/valid/swdml/4.9/Offline_Trade_Credit_Summary/NC_MW_004_Summary_OR_CDS-Single-Name.xml.swdml.xml}}'
            self.outgoing.pd = pd
            with AssertAPIError(swig_pyapi.SWERR_InvalidXML, specifics=msg):
                CompleteOTCSDeal(self.outgoing, self.incoming, remaining, path, submitOnly=True)

            # SubmitNewMatchDeal
            path = '{{sample_trades/valid/swdml/4.9/Offline_Trade_Credit_Summary/NC_MW_004_Summary_EE_CDS-Single-Name.xml.swdml.xml}}'
            del self.outgoing.pd
            self.incoming.pd = pd
            with AssertAPIError(swig_pyapi.SWERR_InvalidXML, specifics=msg):
                CompleteOTCSDeal(self.incoming, self.outgoing, remaining, path, submitOnly=True)

if __name__ == "__main__":
    PyAPITestProgram()
