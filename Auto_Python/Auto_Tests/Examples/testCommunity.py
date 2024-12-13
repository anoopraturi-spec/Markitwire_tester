__author__ = 'Stephen.Swannell'

'''
Still to Do:
1. How to configure auto_community_id - file lookup?
2. Auto logout active user sessions at end of test
3. Parse user map file to generate userMap dict
4. Getting community info for permissions files
'''

from auto_testbase import AutoTestCase, runAutoTest
import os


class Test_1_GettingCommunityInfo(AutoTestCase):
    """
    Example of
    - how to access community info for a user and an le
    """
    auto_community_id = 'SBS'
    userMap = {'sender':     'p1u1',
               'receiver':   'p2u1',
               'senderLE':   'p1le1',
               'receiverLE': 'p2le1'}

    def testExecuteScript1(self):
        self.processFns.Login('sender')
        self.processFns.Login('receiver')
        self.processFns.CloseProgram('sender')
        self.processFns.CloseProgram('receiver')

        print self.community  # Show whole community's info
        print self.community['p1']  # Show participant info
        print self.community['p1u1']  # Show user info
        print self.community['p1le1']  # Show LE info
        print self.sender.CommunityCode
        print self.community[self.sender.CommunityCode]['UserName']


class Test_Community_CreateFromCommunityFile(AutoTestCase):
    """

    """
    auto_community_id = 'SBS'
    os.environ['AUTOPYTHON_TEST_COMMUNITY'] = os.path.join(os.environ['AUTOPYTHON_TEST_BASEPATH'], 'TestUserMappings',
                                 'ExternalCommunity', 'SRTCommunity_CN.xls')
    os.environ['AUTOPYTHON_TEST_USERMAP'] = 'DAPI2DAPI_Simple.txt'

    def testProcessCommunityFile(self):
        self.processFns.Login('Sender')
        self.processFns.Login('Receiver')
        self.processFns.CloseProgram('Sender')
        self.processFns.CloseProgram('Receiver')


if __name__ == "__main__":
    runAutoTest()

