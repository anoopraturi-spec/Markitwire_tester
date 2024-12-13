import pyscal
import _pyscal
import pyapi
from pyapi.swxml import MockSession, ReaddressBrokeredDeal, InstallNewBrokeredDealId, GetRecipientXml, Print
import swmllint

import datetime

import broker_search_data

# A made-up user in ONBbrokerA
class MyMockBlsUser(_pyscal.MockBlsUser):

    currentDate = datetime.date.today()
    broker = pyscal.static_data.brokerA

    def GetUserId(self):
        return self.broker.userId

    def GetUserData(self):
        return (self.broker.partyInfo, self.broker.participant.partyInfo)

    def GetName(self):
        return self.broker.userName

    def GetUserDescription(self):
        return self.broker.description

    def GetTZOffsetMinutes(self):
        return 0

    def GetParticipantId(self):
        return self.broker.participant.groupId

    def GetClientVersion(self):
        return "client version xyz"

    def HasBrokerAPIPermission(self):
        return True

    def GetUserCurrentDateAsString(self):
        return self.currentDate.strftime('%d %b %Y')

    def GetPermission(self, permission, default):
        if permission == 'Broker Codes':
            return 'ONBBKLEA1'
        return default

# Override server function calls
def ExecuteServerFunction(user, useCache, functionName, parms):
    if functionName == 'LocalTime':
        return datetime.datetime.now().isoformat()
    if functionName == 'GMT':
        return '21 Oct 2011 10:10:10'
    if functionName == 'MasterConfirm':
        bic1, bic2, entityType, masterType = parms
        return '2001-12-12'
    elif functionName == 'MasterConfirmAndSubType':
        bic1, bic2, entityType, masterType = parms
        return '2010-12-12;2004 Interdealer'
    elif functionName == 'CDXGetSTSApplicablePublications':
        return 'CDXTranche;20/03/2007;false;CDXTranche;22/06/2009;false;StandardCDXTranche;22/06/2009;true;StandardCDXTranche;16/09/2009;false'
    elif functionName == 'GetTimeOffset':
        return '0'
    return ''

def ExecuteSearch(userId, userName, entityType, searchProcedure, attribute_names, attribute_values, maxRows, result):
    assert len(attribute_names) == len(attribute_values)

    print broker_search_data.search_data
    key = (searchProcedure, tuple(sorted(zip(attribute_names, attribute_values))))
    entity_type, search_result = broker_search_data.search_data[key]

    entity = pyscal.Entity(entityType, fw.factories)
    for key, value in search_result.iteritems():
        entity[key] = value
    result.append(entity.entity)

def SetToday(factories, today):
    """Set today's date in the context of the API"""
    year, month, day = [int(x) for x in today.split('-')]
    factories.typeFactory.SetToday(year, month, day)
    MyMockBlsUser.currentDate = datetime.date(year, month, day)

def CheckLeValidity(le, participant):
    return True

def CheckTradeSourceValidity(tradeSource, participant):
    return True

def CheckTradeSourcePermission(brokerId, tradeSource, productType):
    return True

def createEntityFromSwbml(options, dealXml, dealXmlString):
    broker, traderA, traderB = pyscal.static_data.brokerA, pyscal.static_data.traderA, pyscal.static_data.traderB

    brokerMock  = MockSession(broker.participant.shortName, broker.defaultLE.bic, broker.name)
    traderAMock = MockSession(traderA.participant.shortName, traderA.defaultLE.bic, traderA.name)
    traderBMock = MockSession(traderB.participant.shortName, traderB.defaultLE.bic, traderB.name)

    dealXml = ReaddressBrokeredDeal(dealXml, brokerMock, traderAMock, traderBMock)
    dealXml, brokerId = InstallNewBrokeredDealId(dealXml, brokerId='_broker_tradeid_')
    dealXml, brokerId = Print(dealXml), _pyscal._sw_bll_MultiPartDealIdType(brokerId, '')

    recip1XML = Print(GetRecipientXml('_1', traderA.participant.shortName, [traderA.name]))
    recip2XML = Print(GetRecipientXml('_2', traderB.participant.shortName, [traderB.name]))
    recip3XML = ''
    recipientA = _pyscal._sw_bll_Recipient('_1', traderA.participant.shortName, traderB.defaultLE.id)
    recipientB = _pyscal._sw_bll_Recipient('_2', traderB.participant.shortName, traderA.defaultLE.id)
    recipientC = _pyscal._sw_bll_Recipient('', '', '')

    blsUser = MyMockBlsUser()

    trade, validationXml = swmllint.getTradeXml(dealXml)
    trade = _pyscal._sw_xml_XercesParser().Parse(trade, '', '')

    blmh = _pyscal.BrokerLoadMessageHandler_Instance()
    blmh.Initialise(False)
    return blmh.ProcessBrokerApiSubmit40Impl(False, brokerId, recip1XML, recip2XML, recip3XML, dealXml, trade, recipientA, recipientB, recipientC, None, blsUser), dealXml

def SetUp(factories):
    # Need to poke entity type factory into tms
    factories.entityFactory.SetUserAttr('IndependentAmount', 'T')
    _pyscal.SetTmsEntityFactory(factories.entityFactory)

    factories.entityFactory.ExecuteSearch = ExecuteSearch
    factories.entityFactory.ExecuteServerFunction = ExecuteServerFunction
    factories.entityFactory.CheckLeValidity = CheckLeValidity
    factories.entityFactory.CheckTradeSourceValidity = CheckTradeSourceValidity
    factories.entityFactory.CheckTradeSourcePermission = CheckTradeSourcePermission

    mockuser = MyMockBlsUser()
    factories.entityFactory.SetCurrentUser(*mockuser.GetUserData())
    factories.entityFactory.SetCurrentUserName(mockuser.GetName())
    factories.entityFactory.SetCurrentParticipant(mockuser.GetParticipantId())

    factories.entityFactory.SetUserAttr('Broker Codes', 'ONBBKLEA1')

