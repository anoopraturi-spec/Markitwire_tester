"""API test script for Static Data Participant Info Query"""

from pyapi.util import *
from swig_pyapi import SW_SD_CATEGORY_PARTICIPANT_INFO_DATA
from pyapi.swxml import *
from pyapi.util import APIError


class TestTAMAPI(PyAPITestCase):
    """SW_SD_CATEGORY_GET_PARTICIPANT_INFO test for GetStaticData"""

    users = {'receiverA': 'USR02'}

    schema_root = etree.XML(open('api/files/ParticipantInfoQuery_Out.xsd').read())
    schema = etree.XMLSchema(schema_root)
    parser = etree.XMLParser(schema = schema)

    schema_rootIN = etree.XML(open('api/files/ParticipantInfoQuery.xsd').read())
    schemaIN = etree.XMLSchema(schema_rootIN)
    parserIN = etree.XMLParser(schema = schemaIN)

    paramList = {
'<?xml version = "1.0"?><ParticipantInfoQuery><Query>ReturnAllUsers</Query></ParticipantInfoQuery>','<?xml version = "1.0"?><ParticipantInfoQuery><InterestGroup>ADMINIG01</InterestGroup><Query>ReturnUsersForInterestGroup</Query></ParticipantInfoQuery>','<?xml version = "1.0"?><ParticipantInfoQuery><LegalEntity>ADMINLE01</LegalEntity><Query>ReturnUsersForLegalEntity</Query></ParticipantInfoQuery>','<?xml version = "1.0"?><ParticipantInfoQuery><Users><User>USR01</User><User>FULLUSR01</User></Users><Query>ReturnBooksBooklistsForUsers</Query></ParticipantInfoQuery>','<?xml version = "1.0"?><ParticipantInfoQuery><Booklist>Booklist3</Booklist><Query>ReturnBooksForBooklist</Query></ParticipantInfoQuery>','<?xml version = "1.0"?><ParticipantInfoQuery><Users><User>USR01</User><User>FULLUSR01</User></Users><Query>ReturnBooksForUsers</Query></ParticipantInfoQuery>','<?xml version = "1.0"?><ParticipantInfoQuery><BIC>ADMLE01</BIC><Query>ReturnClearingPermsForBIC</Query></ParticipantInfoQuery>','<?xml version = "1.0"?><ParticipantInfoQuery><Query>ReturnAllInterestGroups</Query></ParticipantInfoQuery>','<?xml version = "1.0"?><ParticipantInfoQuery><Users><User>USR03</User><User>FULLUSR01</User></Users><Query>ReturnIntGroupsForUsers</Query></ParticipantInfoQuery>','<?xml version = "1.0"?><ParticipantInfoQuery><InterestGroup>ADMINIG01</InterestGroup><Query>ReturnInterestGroInfo</Query></ParticipantInfoQuery>','<?xml version = "1.0"?><ParticipantInfoQuery><LegalEntity>ADMINLE01</LegalEntity><Query>ReturnTradePermsForLE</Query></ParticipantInfoQuery>','<?xml version = "1.0"?><ParticipantInfoQuery><Users><User>USR01</User><User>FULLUSR01</User></Users><Query>ReturnLegalEntitiesForUsers</Query></ParticipantInfoQuery>','<?xml version = "1.0"?><ParticipantInfoQuery><LegalEntity>ADMINLE01</LegalEntity><Query>ReturnLegalEntityInfo</Query></ParticipantInfoQuery>','<?xml version = "1.0"?><ParticipantInfoQuery><Query>ReturnAllLegalEntities</Query></ParticipantInfoQuery>','<?xml version = "1.0"?><ParticipantInfoQuery><Query>ReturnProductLists</Query></ParticipantInfoQuery>','<?xml version = "1.0"?><ParticipantInfoQuery><Users><User>USR01</User><User>FULLUSR01</User></Users><Query>ReturnProductsForUsers</Query></ParticipantInfoQuery>','<?xml version = "1.0"?><ParticipantInfoQuery><Query>ReturnTradeRequests</Query></ParticipantInfoQuery>','<?xml version = "1.0"?><ParticipantInfoQuery><Product>CDS</Product><Query>ReturnUsersForProduct</Query></ParticipantInfoQuery>','<?xml version = "1.0"?><ParticipantInfoQuery><Users><User>USR01</User><User>FULLUSR01</User></Users><Query>ReturnUserDetails</Query></ParticipantInfoQuery>'
    }

    def testInvalidDataCategory(self):
        """Test that an invalid category with a valid parameter will throw an exception"""

        valid_params = '<?xml version = "1.0"?><ParticipantInfoQuery><Query>ReturnAllUsers</Query></ParticipantInfoQuery>'
        for username, session in sessions:
            with AssertAPIError(swig_pyapi.SWERR_BadParameter):
                session.GetStaticData('someCompletelyNonexistentCategory', valid_params)

    def testValidParameters(self):

        """Test that a valid XML is returned from the API call, check against internal output schema. XSD validation using lxml"""
        for someXML in self.paramList:
            root2 = etree.fromstring(someXML, self.parserIN)
            output = self.receiverA.GetStaticData(SW_SD_CATEGORY_PARTICIPANT_INFO_DATA, someXML)
            root = etree.fromstring(output, self.parser)

if __name__ == "__main__":
    PyAPITestProgram()
