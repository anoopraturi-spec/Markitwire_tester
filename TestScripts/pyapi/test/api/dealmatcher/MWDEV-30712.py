# A test implementing da_onesided_deal_matcher.exe functionality for MWDEV-30712

from pyapi.util import *
from pyapi.swxml import ReaddressDirectDeal, PrivateData, Parse, EvalXPath
from pyapi.deal import CompleteDirectDeal

def override(swdml):
    swdml = Parse(swdml)
    for node in EvalXPath(swdml, '//fpml:swMandatoryClearing'):
        node.getparent().remove(node)
    return swdml

class _LEWrapper(object):
    def __init__(self, leLongName, leBIC):
        self.longName = leLongName
        self.BIC = leBIC
        self.isDefault = 'true'
        self.isActive = 'true'
        self.isSingleSided = 'false'

class AllClientSession(APITestSession):
    """ pyapi fails on older clietns due to the method post_login() which sets the SW_CAP_EXTENDED_LE_RESULT_XML
        capability. This is not present in older clients so we override the post_login function in the APISessionAbstract class
    """
    def setupLegalEntities(self, leLongName, leBIC):
        
        self.longName = leLongName
        self.BIC = leBIC
        self.isDefault = True
        self.isActive = True
        self.isSingleSided = False
        return 

    def Login_wrapper(self, sw_login_func, *args):
        # Login handle
        #print 'overriden Login_wrapper'
        #self.lh.value = retval = self.checkedCall(sw_login_func, self.sh, *args)
        self.lh.value = retval = self.checkedCall(sw_login_func, self.sh.value, *args)

        # After a successful call to SW_Login, collect the login handle
        # and other useful information
        #self.RegisterDealNotifyExCallback(self.dealStateCB)

        self.post_login(args[0])

        if self.singleSided:
            self.Logout()

        return retval
    
    def post_login(self, username):
        #print 'overriden post_login'
        self.userId = username

        # Required to work with older clients
        self.lh = self.lh.value
        
        # Get participant and long/short username from SW_GetMyUserInfo:
        userInfo = swxml.Parse(self.GetMyUserInfo())
        self.participantId = swxml.GetAttribute(userInfo, "ParticipantAddressList", "id")
        self.userName = swxml.GetValue(userInfo, "UserId")
        self.groupSubType = swxml.GetValue(userInfo, "GroupSubType")
        self.singleSided = (self.groupSubType == "Single Sided")
        self.type = swxml.GetAttribute(userInfo, "UserId", 'type')
        self.isEndUser = (self.groupSubType == "End User")
        # Get our list of books from SW_GetMyBooks()
        self.books = swxml.GetValues(self.GetMyBooks(), "Book")

        # Get our list of legal entities from SW_GetLegalEntities
        if username == "SRTbankAdapi1_MWDEV30712":
            self.legalEntities = [_LEWrapper(leLongName,leBIC) for leLongName,leBIC in [['SRTBankALegalEntity1', 'SRTBKLEA1'],]]
        if username == "SRTbankBdapi1_MWDEV30712":
            self.legalEntities = [_LEWrapper(leLongName,leBIC) for leLongName,leBIC in [['SRTBankBLegalEntity1', 'SRTBKLEB1'],]]
        #self.SetCapability(swig_pyapi.SW_CAP_EXTENDED_LE_RESULT_XML, 1)
        #legalEntityInfo = self.GetLegalEntities(swxml.GetLegalEntityQueryXml(self.participantId))
        #self.legalEntities = [_LEWrapper(leElem) for leElem in swxml.GetNodes(legalEntityInfo, "LegalEntity")]
        #self.SetCapability(swig_pyapi.SW_CAP_EXTENDED_LE_RESULT_XML, 0)
        
        self.logged_in = True
        
class MWDEV_30712(PyAPITestCase):
    
    #users = {'sender':    'SRTbankAdapi1_MWDEV30712',
    #         'receiver':  'SRTbankBdapi1_MWDEV30712'}

    def testMWDEV_30712_MS_vs_Prudential_Backload(self):
        """
        csv File = csv/MWDEV_30712_MS_vs_Prudential_Backload.csv
        """
        csvFile = r'c:\Perforce\testing\MarkitWire_QTP\TestScripts\pyapi\test\api\dealmatcher\csv\MWDEV-30712-MS_vs_Prudential_Backload.csv'
        print '\ntestMWDEV_30712_MS_vs_Prudential_Backload:'
        print 'using csv:', csvFile

        AllClientSession.api_is_initialised = False
        self.sender = AllClientSession()
        self.sender.Connect(os.getenv('SW_UNIT_TEST_HOST'), 240, None)
        self.sender.Login('SRTbankAdapi1_MWDEV30712', 'SRTbankAdapi1_MWDEV30712')
        
        AllClientSession.api_is_initialised = False
        self.receiver = AllClientSession()
        self.receiver.Connect(os.getenv('SW_UNIT_TEST_HOST'), 240, None)
        self.receiver.Login('SRTbankBdapi1_MWDEV30712', 'SRTbankBdapi1_MWDEV30712')
        
        self.sender.defaultLE, self.receiver.defaultLE = 'SRTBKLEA1', 'SRTBKLEB1'
        self.sender.pd = PrivateData(swTradingBookId='Book1').toxml()
        self.receiver.pd = PrivateData(swTradingBookId='Book1').toxml()
        f = file(csvFile, 'r').readlines()
        cols = f[0]
        data = f[1:]
        for row in data:
            key = cols.split(',')
            for index, item in enumerate(key):
                if item == 'g_OurRef':
                    uniqueIndex = index
            xml = self.sender.CSVToXML('LongSWDML', '4-2', swig_pyapi.SW_CSV_FAMILY_BACKLOAD, cols, row)
            xml = ReaddressDirectDeal(xml, self.sender, self.receiver)
            deal = CompleteDirectDeal(self.sender, self.receiver, xml, override=override)[0]
            print '--',row.split(',')[uniqueIndex],'->','dealId:',deal['dealId']
            
if __name__ == "__main__":
    main_test()
