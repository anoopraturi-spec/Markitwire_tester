"""Unit test for bug 37919"""

from pyapi.util import *
from pyapi.swxml import GetNodes, GetValue


class TestBug37919(PyAPITestCase):

    community_id = 74
    users_config = {
        'num_igs': 2,
        'unsubscribe_igs': {'user': ['bkintA2']}
    }
    users = {'user': 'bankAdapi1'}

    def IGXMLToDict(self, igXml):
        """After changing subscriptions the XML might be returned in different order,
        so values must be compared instead of comparing raw xml"""

        return {GetValue(ig, 'GroupId'): GetValue(ig, 'Subscribed')
                for ig in GetNodes(igXml, 'InterestGroup')}

    def testBug37919(self):
        igXml = self.user.GetMyInterestGroups()

        # Invert the users subscriptions
        igXml = igXml.replace('true', 'foo')
        igXml = igXml.replace('false', 'true')
        igXml = igXml.replace('foo', 'false')

        # And re-set them
        self.user.SetMyInterestGroups(igXml)

        # Verify they changed to what we asked
        igXml2 = self.user.GetMyInterestGroups()
        self.assertEqual(self.IGXMLToDict(igXml), self.IGXMLToDict(igXml2))

        # test bad group name
        igXml = """\
<InterestGroups>
  <InterestGroup>
    <GroupId>NoSuchGroupId</GroupId>
    <Subscribed>true</Subscribed>
  </InterestGroup>
</InterestGroups>
"""
        self.assertAPIError(self.user.SetMyInterestGroups, (igXml,), swig_pyapi.SWERR_UnknownUserOrGroup)


if __name__ == "__main__":
    PyAPITestProgram()
