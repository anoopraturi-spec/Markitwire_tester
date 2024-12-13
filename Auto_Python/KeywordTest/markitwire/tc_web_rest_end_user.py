from tc_web_rest_user import TCWebRestUser
from core.logs import logged
import mw_process_functions
import core.parameters
from mw_permissions import MWPermissions



class TCWebRestEndUser(TCWebRestUser):
    @logged()
    def CloseDeal(self, User, DealId, ContractVersion=None):
        self.log.info('Deals are closed automatically in TC Web End User')

    @logged()
    def ReleaseDeal(self, User, DealId, ContractVersion=None, PrivateVersion=None, ExpectedResult=None):
        self.log.info('Deals are released automatically in TC Web End User')

    @logged()
    def CheckBlotterData(self, User, Search, Check, ContractVersion=None, PrivateVersion=None):
        assert ';' not in Search
        search = Search.split('|')
        replacements = {
            'MarkitWire ID': 'Trade ID|is',
            'Allocation ID': 'Trade ID|is Allocation ID'
        }
        search[0] = replacements.get(search[0], search[0])
        Search = '|'.join(search)
        super(TCWebRestEndUser, self).CheckBlotterData(User, Search, Check, ContractVersion, PrivateVersion)

    @logged()
    def WEB_ClickHomeLink(self, **kwargs):
        self.log.info("No action for the TC Web Rest API")

    @logged()
    def GetSearchResults(self, User, Search, Return, Check=None):
        assert ';' not in Search
        search = Search.split('|')
        replacements = {
            'MarkitWire ID': 'Trade ID|is',
            'Allocation ID': 'Trade ID|is Allocation ID'
        }
        search[0] = replacements.get(search[0], search[0])
        Search = '|'.join(search)
        result = super(TCWebRestEndUser, self).GetSearchResults(User, Search, Return, Check)
        return result

    @logged()
    def SetUserEmail(self, User, EmailAddress, Username):
        Permission = ['\'SetUserAttr' , Username,  'EmailAddress',  EmailAddress]
        parameters = core.parameters.Parameters()
        database = parameters.get_parameter('Database')

        with MWPermissions(database) as db:
            db.execute_permissions_list(['\'SetUserAttr,' + Username+  ',EmailAddress,'+  EmailAddress])


        #runCommand = MWProcessFunctions.RunCommand(command)

    @logged()
    def SetUserUseTunnel(self, User):
        #Login via tunneling not supported in python framework
        return