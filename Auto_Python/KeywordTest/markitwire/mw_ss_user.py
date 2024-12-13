from core import test_user
from core.logs import logged


class SingleSidedUser(test_user.TestUser):
    """ A class for a single sided user.

        Although the functions have no effect, they need to be declared in order for the process sheet to run them.
    """

    def __init__(self, user, community):
        super(SingleSidedUser, self).__init__(user, community)

    # Process Sheet Functions
    @logged()
    def Login(self, User=None):
        self.log.info('No action for single sided user')

    @logged()
    def PickUp(self, User=None, DealId=None, ForceGoto=None):
        self.log.info('No action for single sided user')

    @logged()
    def CheckBlotterData(self, User, Search, Check, ContractVersion=None, PrivateVersion=None):
        self.log.info('No action for single sided user')

    @logged()
    def CheckDeal(self, User, DealId, DealData=None, Search=None, Check=None, DealDataFile=None, ContractVersion=None,
                  ForceGoto=None):
        self.log.info('No action for single sided user')

    @logged()
    def UniAmend(self, User, DealId, AddDataString=None, AddDataFile=None, ContractVersion=None):
        self.log.info('No action for single sided user')

    @logged()
    def Affirm(self, User=None, DealId=None, ContractVersion=None, AddDataString=None):
        self.log.info('No action for single sided user')

    @logged()
    def ReleaseDeal(self, User=None, DealId=None, ContractVersion=None, PrivateVersion=None, ExpectedResult=None):
        self.log.info('No action for single sided user')

    @logged()
    def Logout(self, User=None):
        self.log.info('No action for single sided user')

    @logged()
    def Disconnect(self, User=None):
        self.log.info('No action for single sided user')

    @logged()
    def CloseProgram(self, User=None):
        self.log.info('No action for single sided user')

    @logged()
    def AcceptAffirm(self, User=None, DealId=None, AddDataString=None):
        self.log.info('No action for single sided user')

    @logged()
    def Withdraw(self, User=None, DealId=None):
        self.log.info('No action for single sided user')

    @logged()
    def RejectDK(self, User, DealId, Message=None):
        self.log.info('No action for single sided user')
		
    @logged()
    def Cancel(self, User, Recipient, DealId, AddDataString=None, AddDataFile=None, ContractVersion=1):
        self.log.info('No action for single sided user')
		
    @logged()
    def Transfer(self, User, TransferUser, DealId, Message='Transfer'):
        self.log.info('No action for single sided user')
		
    @logged()
    def Accept(self, User, DealId, AddDataString=None):
        self.log.info('No action for single sided user')
		
    @logged()
    def CloseDeal(self, User, DealId, ContractVersion=None):
        self.log.info('No action for single sided user')

    @logged()
    def ClearDeal(self, User, DealId):
        self.log.info('No action for single sided user')
		
    @logged()
    def Modify(self, User, DealId, ContractVersion=None, AddDataString=None, AddDataFile=None):
        self.log.info('No action for single sided user')

    @logged()
    def ReturnRequiredMessage(self, User, MessageCode):
        self.log.info('No action for single sided user')

