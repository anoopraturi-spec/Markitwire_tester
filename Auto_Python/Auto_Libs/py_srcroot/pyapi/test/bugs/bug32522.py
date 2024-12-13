"""API test script for Bug 30185"""

from pyapi.util import PyAPITestCase, PyAPITestProgram
import swig_pyapi
from pyapi.util import APIError



class TestBug32522(PyAPITestCase):

    community_id = 57
    users = {'clearingHouse': 'clearinghouseAch1',
             'bankA': 'bankAdapi1'}

    def setUp(self):
        PyAPITestCase.setUp(self)

    def testGetParticipants(self):

        """ This test case verifies that GetParticipants will fail for LE Bic of a clearing house."""
        queryXML = """<?xml version="1.0"?>
<ParticipantQuery>
  <LegalEntity>
    <LegalEntityBIC>%s</LegalEntityBIC>
    <LegalEntityBIC>%s</LegalEntityBIC>
  </LegalEntity>
</ParticipantQuery>""" % (self.bankA.getALegalEntity(), self.clearingHouse.getALegalEntity())

        self.assertAPIError(self.clearingHouse.GetParticipants, (queryXML, ), swig_pyapi.SWERR_WrongUserType)

if __name__ == "__main__":
    PyAPITestProgram()
