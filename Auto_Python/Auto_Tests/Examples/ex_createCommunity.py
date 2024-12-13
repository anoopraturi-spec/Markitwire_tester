import sys
sys.path.append(r'C:\Perforce\testing\MarkitWire_QTP\Auto_Python\Auto_Libs')

from auto_testbase import *
from auto_tradedata import *
from pyapi.util import *
from pyapi.deal import CompleteDirectDeal
from pyapi.mwxml.mwPrivateData import *

class Example__CreateCommunity(AutoTestBase):
    """ Example Script:
     - Create a standard community based on auto_community_id.
     - Creates additional users within the users dictionary.
     - Creates additional LEs within the les dictionary.
    """
    auto_community_id = 'SRT'
    users = {'sender'    : 'bankAdapi1_ES6',
             'receiver'   : 'bankBdapi1_ES6'}
    les = {'senderLE'     : 'BKLEA_ES6',
           'receiverLE'   : 'BKLEB_ES6',}

    permissionFiles = [os.path.join(MARKITWIRE_QTP_PATH, r'TestPermissions\Area\pyapi\Example_PartSetup.txt'),]
    permissionDelay = 20

    trades = getattr(TradeFiles, 'irs_swdml_42')

    @gen_curried_tests(trade=trades)
    def testCreateCommunity(self, trade):
        """
        Err#1: APIError: SWERR_UnknownParticipant: "The specified participant [SRT3BKB] is unknown in MarkitWire or you are not permissioned to submit to it [ParticipantInfo]"  by SRT3bankAdapi1_X1
        Fix#1: Setup 'Trade Requests Bank <-> Bank' in SWAdmin
        -------------------------
        Err#2: APIError: SWERR_InvalidLegalEntity: "An invalid Legal Entity [SRT3BKLEA1_X1] was specified for a Participant "  by SRT3bankAdapi1_X1
        Fix#2: Setup 'User Permitted LEs' in SWAdmin
               'Maintain Legal Entity' setting type, fullname, description and country.
        """
        self.log.info(self)
        self.sender.defaultLE, self.receiver.defaultLE = self.les['senderLE'], self.les['receiverLE']
        self.sender.bic, self.receiver.bic = self.sender.defaultLE, self.receiver.defaultLE
        self.sender.pd = self.receiver.pd = PrivateData(swTradingBookId='Book1').toxml()

        """New deal to released"""
        deal = CompleteDirectDeal(self.sender, self.receiver, trade)
        print deal

if __name__ == "__main__":
    run_autotest()
