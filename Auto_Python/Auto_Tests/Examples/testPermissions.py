__author__ = 'stephen.swannell'

from auto_testbase import AutoTestCase, runAutoTest
import os


class Test_Permissions(AutoTestCase):
    auto_community_id = 'SBS'
    userMap = {'Sender':     'p1u1',
               'Receiver':   'p2u1',
               'SenderLE':   'p1le3',
               'ReceiverLE': 'p2le3',
               'SenderIG':   'p1ig1',
               'ReceiverIG': 'p2ig1',
               'BrokerPart': 'b1',
               'BrokerLE':   'b1le1'}

    permissionFiles = [os.path.join('Area', 'pyapi', 'testPermissions.txt'),]
    permissionDelay = 30

    def test_Permissions(self):
        """
        Setting permissions in class and test
        """
        permissionFile = [os.path.join('Area', 'pyapi', 'testPermissions2.txt'),]
        #self.permissionFns.setupPermissions(permissionFile, delay=10)
        self.processFns.ExecutePermissionFile(RunPermFile=permissionFile)
        self.processFns.GrantPermission(User='Sender', Permission='Trades.AmendUnilateralData')
        self.processFns.RevokePermission(User='Sender', Permission='Trades.AmendUnilateralData')

        self.processFns.Login('Sender')
        self.processFns.CloseProgram('Sender')

if __name__ == "__main__":
    runAutoTest()