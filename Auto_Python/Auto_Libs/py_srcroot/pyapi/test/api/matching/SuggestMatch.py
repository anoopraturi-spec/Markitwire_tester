"""API test script for Equity Swap Suggest Match workflow"""

from pyapi.util import *
from pyapi.swxml import *
from pyapi.deal import *
from pyapi.mwxml.mwTransferRecipient import *
from test_common import disabled
#from pyapi.deal import CompleteMatchDeal
#from pyapi.deal import CompleteDirectDeal
#from pyapi.deal import CompletePositionChange
from collections import namedtuple
import inspect
import os
import time
import random
import decimal
import itertools


# Set this to True in order to see the function calls being made.
DebugMode = False
# This flag determines whether we check for any other notifications for our users.
# It can only reliably be used when operating in your own environment against your
# sandpit since the main db has a lot of extra trades.
StrictMode = False

# A holder for a dealId and associated actions.
# This is the main method of checking for responses from the server.
# The id is a deal_id_container, see below.
# The action is a string containing the action expected.
IdAndAction = namedtuple('IdAndAction', ['id', 'action'])

# A container for a deal id (as an integer) and it's associated
# DVHs. The dictionary of DVHs is keyed by the session.

class DealIdContainer():
    def __init__(self):
        self.value = None
        # Key: session, Value: DVH
        self.dvhs = dict()
    def __repr__(self):
        s = "DealId(" + str(self.value) + ") DVHs("
        for d in self.dvhs.keys():
            s = s + d.userName + ":" + self.dvhs[d]
        s = s + ")"
        return  s

# A container which will hold the anything returned from a function.
# The framework needs to have a proxy to store it in since we declare the variable
# before execution.
class GenericContainer():
    def __init__(self):
        self.value = None


class EquitySwapSuggestMatch(PyAPITestCase):
    COMPARISONROWTRADEREF = "//mi:matchInfo/comparisonRow/@tradeRef"
    SCOREROWTRADEREF = "//mi:matchInfo/comparisonRow/score/@tradeRef"
    UPDATEDTRADEREF = "//mi:matchInfo/updatedTrade/@tradeRef"

    increaseXML = """<?xml version="1.0" encoding="UTF-8" ?>
<PositionChange xmlns="http://www.fpml.org/2010/FpML-4-9" xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" xsi:schemaLocation="http://www.fpml.org/2010/FpML-4-9 swdml-eqd-main-4-9.xsd">
  <tradeDate>2009-02-04</tradeDate>
  <positionChangeType>Increase</positionChangeType>
  <equity>
    <equitySwap>
      <effectiveDate>2009-02-04</effectiveDate>
      <numberOfUnits>200000</numberOfUnits>
      <newNumberOfUnits>400000</newNumberOfUnits>
      <price>
        <currency>GBP</currency>
        <amount>21.00</amount>
      </price>
      <positionChangeFee>
        <payerPartyReference>ONBBKLEA1</payerPartyReference>
        <receiverPartyReference>ONBBKLEB1</receiverPartyReference>
        <paymentAmount>
            <currency>GBP</currency>
            <amount>20.0</amount>
        </paymentAmount>
        <paymentDate>2013-01-31</paymentDate>
      </positionChangeFee>
    </equitySwap>
  </equity>
</PositionChange>
    """
    decreaseXML = """<?xml version="1.0" encoding="UTF-8" ?>
<PositionChange xmlns="http://www.fpml.org/2010/FpML-4-9" xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" xsi:schemaLocation="http://www.fpml.org/2010/FpML-4-9 swdml-eqd-main-4-9.xsd">
  <tradeDate>2009-02-04</tradeDate>
  <positionChangeType>Increase</positionChangeType>
  <equity>
    <equitySwap>
      <effectiveDate>2009-02-04</effectiveDate>
      <numberOfUnits>100000</numberOfUnits>
      <newNumberOfUnits>300000</newNumberOfUnits>
      <price>
        <currency>GBP</currency>
        <amount>21.00</amount>
      </price>
      <positionChangeFee>
        <payerPartyReference>ONBBKLEA1</payerPartyReference>
        <receiverPartyReference>ONBBKLEB1</receiverPartyReference>
        <paymentAmount>
            <currency>GBP</currency>
            <amount>20.0</amount>
        </paymentAmount>
        <paymentDate>2013-01-31</paymentDate>
      </positionChangeFee>
    </equitySwap>
  </equity>
</PositionChange>
    """
    cancellationXML = """<cancellation xmlns="http://www.fpml.org/2005/FpML-4-2" xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" xsi:schemaLocation="http://www.fpml.org/2010/FpML-4-2 Cancellation.xsd">
                      <swCancellationType>BookedInError</swCancellationType>
                      <swModificationTradeDate>2009-02-04</swModificationTradeDate>
                      <swModificationEffectiveDate>2009-02-04</swModificationEffectiveDate>
                  </cancellation>"""
    exitXML = """<?xml version = "1.0"?>
<Exit>
    <swModificationTradeDate>2009-02-04</swModificationTradeDate>
    <swModificationEffectiveDate>2009-02-02</swModificationEffectiveDate>
    <swExitReason>Exit Reason</swExitReason>
</Exit>"""


    # If the parent class users variable is set to something callable then it will
    # be called in order to get the user dictionary.
    community_id = 120
    users_config = {
        'ai_users': ['M_A', 'M_A2', 'M_B'],
        'mcas': ['CDS Index', 'Equity Share Swap']
    }
    users = {
        # Adapi1, Adapi2, Bdapi1 - AI
        'M_A': 'bankAdapi1',
        'M_A2': 'bankAdapi2',
        'M_B': 'bankBdapi1',

        # Adapi3, Bdapi2, Bdapi3 - PI
        'A_A': 'bankAdapi3',
        'A_B': 'bankBdapi2',
        'A_B2': 'bankBdapi3'
    }

    def loadDeal(self, dealPath, version = '4.9'):
        dealPath = os.path.join('sample_trades/valid/swdml/%s' % version, dealPath)
        swdml = Parse(self.readSrcFile(dealPath))
        return swdml
    def loadAndReverseDeal(self, dealPath, version = '4.9' ):
        return ReverseDeal(self.loadDeal(dealPath))
    def setAttributes(self, swdml, attrs):
        swdml = Parse(swdml)
        if attrs.has_key('notional'):
            swdml = self.__SetUniqueNotionalValue(swdml)
            attrs.pop('notional')
        for k, v in attrs.items():
            if k not in ["senderLE", "receiverLE"]:
                SetValue(swdml, k, v)
        return swdml

    def readdressAndMungeMatchDeal(self, swdml, A, B, attrs = {}):
        swdml = Clone(swdml.value)
        senderLE = attrs.get("senderLE", None)
        receiverLE = attrs.get("receiverLE", None)
        swdml = ReaddressDirectDeal(swdml, A, B, senderLE = senderLE, receiverLE = receiverLE)
        swdml = self.setAttributes(swdml, attrs)
        return swdml

    def dumpDeal(self, swdmls):
        for s in swdmls:
            print "\n\nDeal: ", Print(s.value), "\n\n"

    def submitNewMatchDeal(self, whoFrom, whoTo, swdml, attrs = {}, pd = PrivateData()):
        recipXML = GetRecipientXml("partyB", whoTo.participantId, whoTo.userName)
        self.setAttributes(swdml.value, attrs)
        dvh = whoFrom.SubmitNewMatchDeal(swdml.value, pd, recipXML, "")
        dealId, _, _, _ = whoFrom.DealGetIDVersionsAndSide(dvh)
        return dealId

    def submitPTEAmendment(self, whoFrom, whoTo, dealId, swdml, xml, attrs = {}, pd = PrivateData()):
#        numUnits = self.getFieldValue(swdml.value, '//fpml:returnLeg/fpml:notional/fpml:notionalAmount/fpml:amount')
#        posChange = GeneratePositionChangeXML(swdml.value[0], priceCurrency='GBP', amendmentType='Termination', terminationType='Full', iaType='amount', iaValue='2', numberOfUnits='777676', newNumberOfUnits='')
        recipXML = GetRecipientXml("partyB", whoTo.participantId, whoTo.userName)
        deal = whoFrom.SubmitPostTradeEvent(dealId.value, xml, pd, recipXML, "")
#        deal = CompletePositionChange(whoFrom, whoTo, dealId.value, self.posChgXML)
        return deal

    def submitNewDirectDeal(self, whoFrom, whoTo, swdml, dvh, attrs = {}, pd = PrivateData()):
        recipXML = GetRecipientXml("partyB", whoTo.participantId, whoTo.userName)
        self.setAttributes(swdml.value, attrs)
        dvh.value = whoFrom.SubmitNewDirectDeal(swdml.value, pd, recipXML, "")
        dealId, _, _, _ = whoFrom.DealGetIDVersionsAndSide(dvh.value)
        return dealId

    def submitMatchAmendment(self, whoFrom, whoTo, dealId, swdml, attrs = {}, pd = PrivateData()):
        recipXML = GetRecipientXml("partyB", whoTo.participantId, whoTo.userName)
        self.setAttributes(swdml.value, attrs)
        dvh = whoFrom.MatchUpdate(dealId.dvhs[whoFrom], swdml.value, pd, "")
        return dvh

    def submitSuggestMatch(self, whoFrom, dealId1, dealId2, status=swig_pyapi.SWERR_Success):
        self.assertTrue(whoFrom in dealId1.dvhs)
        self.assertTrue(whoFrom in dealId2.dvhs)
        try:
            whoFrom.DealSuggestMatch(dealId1.dvhs[whoFrom], dealId2.dvhs[whoFrom])
        except APIError as e:
            if e.return_code != status:
                print "\n\nReceived error code ", e.return_code_str, "(", e.return_code, ") expected ", status, "\n"
                raise
    def withdrawSuggestMatch(self, whoFrom, dealId1, dealId2, status=swig_pyapi.SWERR_Success):
        self.assertTrue(whoFrom in dealId1.dvhs)
        self.assertTrue(whoFrom in dealId2.dvhs)
        try:
            whoFrom.DealWithdrawSuggestMatch(dealId1.dvhs[whoFrom], dealId2.dvhs[whoFrom])
        except APIError as e:
            if e.return_code != status:
                print "\n\nReceived error code ", e.return_code_str, "(", e.return_code, ") expected ", status, "\n"
                raise

    def submitForceMatch(self, whoFrom, dealId1, dealId2, status=swig_pyapi.SWERR_Success):
        self.assertTrue(whoFrom in dealId1.dvhs)
        self.assertTrue(whoFrom in dealId2.dvhs)
        try:
            whoFrom.DealForceMatch(dealId1.dvhs[whoFrom], dealId2.dvhs[whoFrom])
        except APIError as e:
            if e.return_code != status:
                print "\n\nReceived error code ", e.return_code_str, "(", e.return_code, ") expected ", status, "\n"
                raise

    def submitMatchPush(self, who, dealId, status=swig_pyapi.SWERR_Success):
        try:
            dvh = who.MatchPush(dealId.dvhs[who])
            dealId.dvhs[who] = dvh
        except APIError as e:
            if e.return_code != status:
                print "\n\nReceived error code ", e.return_code_str, "(", e.return_code, ") expected ", status, "\n"
                raise

    def submitMatchPull(self, who, dealId, status=swig_pyapi.SWERR_Success):
        try:
            dvh = who.MatchPull(dealId.dvhs[who])
            dealId.dvhs[who] = dvh
        except APIError as e:
            if e.return_code != status:
                print "\n\nReceived error code ", e.return_code_str, "(", e.return_code, ") expected ", status, "\n"
                raise

    def dealPickup(self, who, dealId):
        dealId.dvhs[who] = who.DealPickup(dealId.dvhs[who], PrivateData())

    def dealAffirm(self, who, dealId, swdml = '') :
        if swdml != '':
            swdml = swdml.value
        dealId.dvhs[who] = who.DealAffirm(dealId.dvhs[who], swdml, PrivateData(), '')

    def dealRelease(self, who, dealId):
        return who.DealRelease(dealId.dvhs[who], PrivateData())

    def withdrawMatches(self, who, deals):
        for deal in deals:
            dvh = who.MatchDelete(deal.dvhs[who])
    def withdrawDeals(self, who, deals):
        for deal in deals:
            dvh = who.DealWithdraw(deal.value)

    def dealTransfer(self, whoFrom, dvh, whoTo):
        return whoFrom.DealTransfer(dvh.dvhs[whoFrom], PrivateData(), TransferRecipient(UserId='bankAdapi3'), "")

    def checkNoNotifications(self, sessions):
        unexpectedExtra = ""
        for session in sessions:
            if session.notifications:
                unexpectedExtra = unexpectedExtra + \
                    "User %s has %d unexpected Extra Notifications: %s\n" % (session.userName, len(session.notifications), str(session.notifications))
                session.notifications.clear()
        #assert not unexpectedExtra, unexpectedExtra

    def setUp(self):
        PyAPITestCase.setUp(self)

    def init(self):
        self.filename = "Equity_Share_Swap/ESWLF_bmwDefault_FX.xml.swdml.xml"
        self.cds_filename = "CDS_Index/CDSIndexTranche_iTraxx_Asia_ex-Japan_Series_Number_2_Version_1.xml.swdml.xml"
        for session in self.users.values():
            if session.type == 'AI':
                session.SetCapability(swig_pyapi.SW_CAP_MATCHINFO_NOTIFICATIONS, 1)

    def tearDown(self):
        for session in self.users.values():
            if session.type == 'AI':
                session.SetCapability(swig_pyapi.SW_CAP_MATCHINFO_NOTIFICATIONS, 0)
            if StrictMode:
                self.checkNoNotifications([session])

    def getSetOfDealIds(self, dealIdAndActions):
        return set([d.id.value for d in dealIdAndActions])
    def getSetOfActions(self, dealIdAndActions):
        return set([d.action for d in dealIdAndActions])

    def checkMatchInfo(self, session, matchInfoXML, dealIdAndActions):
        # Ensure there are no duplicate tradeIdentifiers
        tiRefs = EvalXPath(matchInfoXML, '//mi:matchInfo/tradeIdentifier/@id')
        tiRefs.sort()
        tiRefsSet = list(set(tiRefs))
        tiRefsSet.sort()
        self.assertListEqual(tiRefs, tiRefsSet)

        # Ensure we only have updated trade refs which are included in the tradeIdentifiers
        upRefs = set(EvalXPath(matchInfoXML, self.UPDATEDTRADEREF))
        self.assertTrue(upRefs.issubset(tiRefs))

        # Ensure we have tradeIdentifiers for all the other areas. tradeIdentifiers must be a superset of all the others
        tiRefs = set(EvalXPath(matchInfoXML, '//mi:matchInfo/tradeIdentifier/fpml:tradeId[1]/text()'))
        self.checkTradeRefContains(self.UPDATEDTRADEREF, matchInfoXML, tiRefs)
        self.checkTradeRefContains(self.COMPARISONROWTRADEREF, matchInfoXML, tiRefs)
        self.checkTradeRefContains(self.SCOREROWTRADEREF, matchInfoXML, tiRefs)

        deals = list(int(x[3:]) for x in EvalXPath(matchInfoXML, self.UPDATEDTRADEREF))
        actions = EvalXPath(matchInfoXML, '//mi:matchInfo/updatedTrade/@action')

        if DebugMode:
            print "Checking MatchInfo"
            print "\tExpected: ", sorted([(d.id.value, d.action) for d in dealIdAndActions]), "\n\tReceived: ", sorted(zip(deals, actions))


        # The match info can be either a bunch of xml with a load of actions and deal ids or
        # just a single action which corresponds to the main deal id
        # Firstly test for the multi-action situation
        if self.getSetOfDealIds(dealIdAndActions).issubset(set(deals)) and self.getSetOfActions(dealIdAndActions).issubset(set(actions)):
            # Success
            return
        elif dealIdAndActions[0].id.value in deals and dealIdAndActions[0].action in actions:
            # Also success, just looking for a single deal id
            return
        else:
            # Failure
            err = "setOfDealIds: " + str(self.getSetOfDealIds(dealIdAndActions))
            err = err + "\nsetOfActions: " +  str(self.getSetOfActions(dealIdAndActions))
            err = err + "\nset(deals): " + str(set(deals))
            err = err + "\nset(actions): " + str(set(actions))
            err = err + "\ndealSubset: " + str(self.getSetOfDealIds(dealIdAndActions).issubset(set(deals)))
            err = err + "\nactionSubset: " + str(self.getSetOfActions(dealIdAndActions).issubset(set(actions)))
            self.assertTrue(False, err)



    def checkTradeRefContains(self, path, xml, refs):
        values = set(x[3:] for x in EvalXPath(xml, path))
        self.assertTrue(values.issubset(refs))

    def updateDVHs(self, session, matchInfoXML, dealIdAndActions):
        dealIds = EvalXPath(matchInfoXML, '//mi:matchInfo/tradeIdentifier/fpml:tradeId[1]/text()')
        DVHs = EvalXPath(matchInfoXML, '//mi:matchInfo/tradeIdentifier/fpml:tradeId[2]/text()')

        # Update the dvhs on the deals that we were passed in as a parameter
        new_dvhs = dict(zip(dealIds, DVHs))
        for d in dealIdAndActions:
            # If we've received a new dvh update the one we store, otherwise leave it as the current value.1
            if str(d.id.value) in new_dvhs:
                d.id.dvhs[session] = new_dvhs[str(d.id.value)]
                # Get the latest SWML for this new dvh too.
                swml = Parse(session.DealGetSWML(swig_pyapi.SWML_RECOMMENDED, d.id.dvhs[session]))
                return swml
    def getSWDML(self, session, dealId):
        swdml = Parse(session.DealGetSWDML(swig_pyapi.SWML_RECOMMENDED, dealId.value))
        return swdml

    #
    # This is a bit of a tricky function, since the MatchInfo notifications are so badly broken.
    # In addition to the main dealId, there are also deal ids buried in the newStateStr and each of those
    # can have an associated action.
    # The parameters are therefore:
    # session: the user waiting for notifications
    # dealIdAndActions: a list of tuples, each tuple contains a dealId and expected action.The first dealId in this list
    # will be the main id of the message, but may also appear in the newStateStr.
    # cs: the expected contractState.
    #
    def waitForMatchInfoNotification(self, session, dealIdAndActions, cs='New-Match', dealSWML=None, ):
        defaultActions=["Alleged", "CptyAlleged", "AllegeUpdated",
                        "CptyAllegeUpdated", "AllegeWithdrawn", "CptyAllegeWithdrawn", "Done", "MatchWithdrawn"]
        if cs == 'New' and (dealIdAndActions[0].action in ['PickedUp', 'Done'] and len(dealIdAndActions) == 1):
            expectedState = swig_pyapi.SWDS_DealUpdated
        elif session.type == 'AI':
            expectedState = swig_pyapi.SWDS_MatchInfo
        elif cs == 'New' and (dealIdAndActions[0].action == 'Withdrawn'):
            expectedState = swig_pyapi.SWDS_Terminated
        else:
            expectedState = swig_pyapi.SWDS_DealUpdated

        mainDealId = dealIdAndActions[0].id.value
        notification =  session.waitFor({'dealId': mainDealId,
                                         'contractState': cs,
                                         'newState': expectedState})
        try:
            matchInfoXML = Parse(notification['newStateStr'])
        except Exception as e:
            for action in [x.action for x in dealIdAndActions]:
                if action == notification['newStateStr']:
                    return
                else:
                    print "Failed to match the expected state: "+notification['newStateStr']+" != "+dealIdAndActions[0].action
                    raise
        try:
            self.checkMatchInfo(session, matchInfoXML, dealIdAndActions)
        except Exception as e:
            print "checkMatchInfo failed when checking: " + str(matchInfoXML) + " parsed from " + notification['newStateStr'] + " against expected " + str(dealIdAndActions)
            raise
        try:
            swml = self.updateDVHs(session, matchInfoXML, dealIdAndActions)
            if dealSWML is not None:
                dealSWML.value = swml
        except Exception as e:
            print "update DVHs failed when checking: " + str(matchInfoXML) + " parsed from " + notification['newStateStr'] + " against expected " + str(dealIdAndActions)
            raise

        return notification['newStateStr']

    def waitForProxyNotification(self, session, dealIdAndActions, productType='Equity Share Swap'):
        # We can't use "waitFor" when getting a proxy notification since we don't know
        # any of the fields that are required for calling that function.
        while True:
            for n in session.popNotifications(100, 100, justOne=True):
                if n['productType'] == productType and \
                        n['contractState'] == 'New' and  \
                        n['majorVer'] == 1 and           \
                        n['minorVer'] == 1 and           \
                        n['newState'] == SWDS_PendingDirectDealWithMe :
                    swml = Parse(session.DealGetSWML(swig_pyapi.SWML_RECOMMENDED, n['dvh']))
                    dealIdAndActions[0].id.value = n['dealId']
                    dealIdAndActions[0].id.dvhs[session] = n['dvh']
                    self.assertEqual(GetNode(swml, 'swHibernated').text, "true")
                    return swml

    def waitForReleaseNotification(self, session, dealIdAndAction, cs='New-Match'):
        mainDealId = dealIdAndAction.id.value
        notification = session.waitFor({'dealId' : mainDealId,
                                        'contractState' : cs ,
                                        'newStateStr' : dealIdAndAction.action})
        dealIdAndAction.id.dvhs[session] = notification['dvh']

        return notification['dvh']

    def waitForSuggestMatchNotifications(self, session, dealIdAndActions):
        mainDealId = dealIdAndActions[0].id.value
        matchInfoXML = Parse(
            session.waitFor(
                {'dealId':mainDealId,
                 'contractState': 'New%s' % ('-Match' if session.type == 'AI' else ''),
                 'newState':swig_pyapi.SWDS_MatchInfo}, maxtime=10, timeout=10)
            ['newStateStr'])
        self.checkMatchInfo(session, matchInfoXML, dealIdAndActions)
        self.updateDVHs(session, matchInfoXML, dealIdAndActions)

    #
    # The next set of functions are concerned with altering the deals to prevent them matching
    # in order to test the suggest, amendment, push pull functionality
    #
    field_lookup = { 'Currency' : '//fpml:notional/fpml:notionalAmount/fpml:currency',
#                     'Notional' : '//fpml:notional/fpml:notionalAmount/fpml:amount',
#                     'OpenUnits' : '//fpml:underlyer/fpml:singleUnderlyer/fpml:openUnits',
                     'Notional' : '//fpml:returnLeg/fpml:notional/fpml:notionalAmount/fpml:amount',
                     'UnitPrice' : '//fpml:rateOfReturn/fpml:initialPrice/fpml:netPrice/fpml:amount',
                     'NumUnits' : '//fpml:underlyer/fpml:singleUnderlyer/fpml:openUnits',
                     'NetPrice' : '//fpml:initialPrice/fpml:netPrice/fpml:amount',
                     'Index' : '//fpml:interestCalculation/fpml:floatingRateCalculation/fpml:floatingRateIndex',
                     'CDSNotional' : '//fpml:protectionTerms/fpml:calculationAmount/fpml:amount',
                     'CDSInitialValue' : '//fpml:notionalStepSchedule/fpml:initialValue'}

    def alterFieldValue(self, swdml, field, value):
        nodes_set = 0
        for node in EvalXPath(swdml, self.field_lookup[field] ):
            try:
                node.text = value
            except:
                node.text = str(value)
            nodes_set += 1
        if not nodes_set:
            raise ValueError('Could not alter value for ' + field)

    def getFieldValue(self, swdml, field):
        for node in EvalXPath(swdml, self.field_lookup[field] ):
            return node.text

    def alterDealForNonMatching(self, swdml, field='Notional'):
        # Make sure we don't call twice in same second
        time.sleep(1)

        swdml = Clone(swdml.value)
        if field == 'Notional':
            numberOfUnits = int(time.strftime('%g%j%H'))
            unitPrice = int(time.strftime('%M%S')) + 1
            notional = numberOfUnits * unitPrice
            self.alterFieldValue(swdml, 'Notional', str(notional))
            self.alterFieldValue(swdml, 'UnitPrice', str(unitPrice))
            self.alterFieldValue(swdml, 'NumUnits', str(numberOfUnits))
        elif field == 'Currency':
            self.alterFieldValue(swdml, 'Currency', 'EUR')
            self.alterFieldValue(swdml, 'Index', 'EUR-EONIA')
        elif field == 'Direction':
            swdml = ReverseDeal(swdml)
        elif field == 'CDSNotional':
            notional = str(int(time.strftime('%Y%j%H%M%S')) - 2010000000000) + '.' + str(int(time.time() * 100) % 100)
            self.alterFieldValue(swdml, 'CDSNotional', notional)
#            self.alterFieldValue(swdml, 'CDSInitialValue', notional)
        else:
            raise ValueError("Unknown field to alter: " + field)

        return swdml

    def stringify(self, val):
        if isinstance(val,APITestSession):
            return val.userName + "(" + str(val) + ")"
        elif isinstance(val,DealIdContainer):
            return val.__repr__()
        elif isinstance(val, list):
            s = [self.stringify(v) for v in val]
            return s.__repr__()
        elif isinstance(val, IdAndAction):
            return "Id: " + str(val.id) + " Action: " + str(val.action)
        else:
            return str(val)
        #     return str(val) + "(" + str(type(val)) + ")"

    def dumpCall(self, count, func, var_list, retval):
        print "\nSTEP ", count, " of test ", self
        print "Calling: ", func.__name__
        print "with parameters:"
        print "\t", "\n\t".join(self.stringify(x) for x in var_list)
        print "putting result in"
        print "\t", self.stringify(retval)

    def cmpEqZero(self, values):
        self.assertEqual(values, set())
    def cmpNotEqZero(self, value):
        self.assertNotEqual(value, 0)

    def checkComparisonScore(self, xml1, xml2, func):
        scores = set(EvalXPath(xml1.value, '//mi:matchInfo/comparisonRow/score[1]/text()'))
        func(scores)
        scores = set(EvalXPath(xml2.value, '//mi:matchInfo/comparisonRow/score[1]/text()'))
        func(scores)

    def checkParentChildIds(self, parentDealId, parentSWML, childDealId, childSWML):
        parentIdFromProxy = int(GetNode(childSWML.value, 'swLinkedId').text)
        childIdFromParent = int(GetNode(parentSWML.value, 'swLinkedId').text)
        self.assertEqual(parentIdFromProxy, parentDealId.value)
        self.assertEqual(childIdFromParent, childDealId.value)


    #
    # testRunner expects to get a list of test steps that must be performed
    # Each test step will take the will be a dictionary with the following keys:
    # func (mandatory): the name of the function to be called.
    # result (optional): the variable where the result will be stored.
    # var (optional): the list of parameters to be passed to the function.
    #
    def localTestRunner(self, steps):
        count = 1
        for step in steps:
            func = step[0]
            retval = step[1]
            var_list = step[2]

            if DebugMode:
                self.dumpCall(count, func, var_list, retval)
                count = count + 1

            if retval == None:
                    func(*var_list)
            else:
                retval.value = func(*var_list)

    def test_MatcherMatcherWithSuggest(self):
        """Matcher-Matcher trade with SuggestMatch.

        Matcher A submits deal 1, Matcher B submits slightly different deal 2.
        A suggests that B updates his deal to match.
        B updates his deal and the match is made.
        """

        self.init()

        # We need to pre-declare the return variables to be used as they are added to the
        # list of test_steps and will then be assigned by the test_runner.
        deal = GenericContainer()
        rev_deal = GenericContainer()
        deal1 = GenericContainer()
        deal2_orig = GenericContainer()
        deal2 = GenericContainer()
        dealId1 = DealIdContainer()
        dealId2 = DealIdContainer()

        test_steps = [
            #  FUNCTION TO CALL                       RETURN VAL    PARAMETERS
            (self.loadDeal,                         deal,        [self.filename]),
            (self.loadAndReverseDeal,               rev_deal,    [self.filename]),
            (self.readdressAndMungeMatchDeal,       deal1,       [deal, self.M_A, self.M_B]),
            (self.readdressAndMungeMatchDeal,       deal2_orig,  [rev_deal, self.M_B, self.M_A]),
            (self.alterDealForNonMatching,          deal2,       [deal2_orig]),
            (self.submitNewMatchDeal,               dealId1,     [self.M_A, self.M_B, deal1]),
            (self.waitForMatchInfoNotification,     None,        [self.M_A, [IdAndAction(dealId1, 'Alleged')]]),
            (self.waitForMatchInfoNotification,     None,        [self.M_B, [IdAndAction(dealId1, 'CptyAlleged')]]),
            (self.submitNewMatchDeal,               dealId2,     [self.M_B, self.M_A, deal2]),
            (self.waitForMatchInfoNotification,     None,        [self.M_A, [IdAndAction(dealId2, 'CptyAlleged')]]),
            (self.waitForMatchInfoNotification,     None,        [self.M_B, [IdAndAction(dealId2, 'Alleged')]]),
            (self.submitSuggestMatch,               None,        [self.M_A, dealId1, dealId2]),
            (self.waitForMatchInfoNotification,     None,        [self.M_A, [IdAndAction(dealId2, 'CptyAllegeUpdated')]]),
            (self.waitForMatchInfoNotification,     None,        [self.M_A, [IdAndAction(dealId1, 'AllegeUpdated')]]),
            (self.waitForMatchInfoNotification,     None,        [self.M_B, [IdAndAction(dealId2,'AllegeUpdated')]]),
            (self.waitForMatchInfoNotification,     None,        [self.M_B, [IdAndAction(dealId1,'CptyAllegeUpdated')]]),
            (self.submitMatchAmendment,             None,        [self.M_B, self.M_A, dealId2, deal2_orig]),
            (self.waitForMatchInfoNotification,     None,        [self.M_A, [IdAndAction(dealId1, 'Done'),
                                                                             IdAndAction(dealId2, 'CptyAllegeUpdated'),
                                                                             IdAndAction(dealId2, 'MatchWithdrawn')]]),
            (self.waitForMatchInfoNotification,     None,        [self.M_B, [IdAndAction(dealId1, 'Done'),
                                                                             IdAndAction(dealId2, 'AllegeUpdated'),
                                                                             IdAndAction(dealId2, 'MatchWithdrawn')]]),
            (self.waitForReleaseNotification,       None,        [self.M_A, IdAndAction(dealId1, 'Released')]),
            (self.waitForReleaseNotification,       None,        [self.M_B, IdAndAction(dealId1, 'Released')])]

        self.localTestRunner(test_steps)

    def test_MatcherMatcherWithCptySuggest(self):
        self.init()

        # We need to pre-declare the return variables to be used as they are added to the
        # list of test_steps and will then be assigned by the test_runner.
        deal = GenericContainer()
        rev_deal = GenericContainer()
        deal1 = GenericContainer()
        deal1_orig = GenericContainer()
        deal2 = GenericContainer()
        dealId1 = DealIdContainer()
        dealId2 = DealIdContainer()

        test_steps = [
            #  FUNCTION TO CALL                       RETURN VAL    PARAMETERS
            (self.loadDeal,                         deal,        [self.filename]),
            (self.loadAndReverseDeal,               rev_deal,    [self.filename]),
            (self.readdressAndMungeMatchDeal,       deal1_orig,  [deal, self.M_A, self.M_B]),
            (self.readdressAndMungeMatchDeal,       deal2,       [rev_deal, self.M_B, self.M_A]),
            (self.alterDealForNonMatching,          deal1,       [deal1_orig]),
            (self.submitNewMatchDeal,               dealId1,     [self.M_A, self.M_B, deal1]),
            (self.waitForMatchInfoNotification,     None,        [self.M_A, [IdAndAction(dealId1, 'Alleged')]]),
            (self.waitForMatchInfoNotification,     None,        [self.M_B, [IdAndAction(dealId1, 'CptyAlleged')]]),
            (self.submitNewMatchDeal,               dealId2,     [self.M_B, self.M_A, deal2]),
            (self.waitForMatchInfoNotification,     None,        [self.M_A, [IdAndAction(dealId2, 'CptyAlleged')]]),
            (self.waitForMatchInfoNotification,     None,        [self.M_B, [IdAndAction(dealId2, 'Alleged')]]),
            (self.submitSuggestMatch,               None,        [self.M_B, dealId2, dealId1]),
            (self.waitForMatchInfoNotification,     None,        [self.M_A, [IdAndAction(dealId1, 'AllegeUpdated')]]),
            (self.waitForMatchInfoNotification,     None,        [self.M_A, [IdAndAction(dealId2, 'CptyAllegeUpdated')]]),
            (self.waitForMatchInfoNotification,     None,        [self.M_B, [IdAndAction(dealId1, 'CptyAllegeUpdated')]]),
            (self.waitForMatchInfoNotification,     None,        [self.M_B, [IdAndAction(dealId2, 'AllegeUpdated')]]),
            (self.submitMatchAmendment,             None,        [self.M_A, self.M_B, dealId1, deal1_orig]),
            (self.waitForMatchInfoNotification,     None,        [self.M_A, [IdAndAction(dealId2, 'Done'),
                                                                             IdAndAction(dealId1, 'AllegeUpdated'),
                                                                             IdAndAction(dealId1, 'MatchWithdrawn')]]),
            (self.waitForMatchInfoNotification,     None,        [self.M_B, [IdAndAction(dealId2, 'Done'),
                                                                             IdAndAction(dealId1, 'CptyAllegeUpdated'),
                                                                             IdAndAction(dealId1, 'MatchWithdrawn')]]),
            (self.waitForReleaseNotification,       None,        [self.M_A, IdAndAction(dealId2, 'Released')]),
            (self.waitForReleaseNotification,       None,        [self.M_B, IdAndAction(dealId2, 'Released')])]

        self.localTestRunner(test_steps)

    def test_MatcherAffirmer(self):
        self.init()
        deal = GenericContainer()
        deal1 = GenericContainer()
        dealId1 = DealIdContainer()
        dealIdP = DealIdContainer()
        proxySWML = GenericContainer()
        dealSWML = GenericContainer()

        test_steps = [
            #  FUNCTION TO CALL                     RETURN VAL         PARAMETERS
            (self.loadAndReverseDeal,               deal,        [self.filename]),
            (self.readdressAndMungeMatchDeal,       deal1,       [deal, self.M_A, self.A_B]),
            (self.submitNewMatchDeal,               dealId1,     [self.M_A, self.A_B, deal1]),
            (self.waitForMatchInfoNotification,     None,        [self.M_A, [IdAndAction(dealId1, 'Alleged')], 'New-Match', dealSWML]),
            (self.waitForProxyNotification,         proxySWML,   [self.A_B, [IdAndAction(dealIdP, '')]]),
            (self.waitForMatchInfoNotification,     None,        [self.M_A, [IdAndAction(dealIdP,'CptyAllegePulled'),
                                                                             IdAndAction(dealIdP, 'CptyAlleged')], 'New']),
            (self.checkParentChildIds,              None,        [dealId1, dealSWML, dealIdP, proxySWML]),
            (self.dealPickup,                       None,        [self.A_B, dealIdP]),
            (self.waitForMatchInfoNotification,     None,        [self.A_B, [IdAndAction(dealIdP, 'PickedUp')], 'New']),
            (self.dealAffirm,                       None,        [self.A_B, dealIdP]),
            (self.waitForMatchInfoNotification,     None,        [self.M_A, [IdAndAction(dealIdP, 'PickedUp')], 'New']),
            (self.waitForMatchInfoNotification,     None,        [self.M_A, [IdAndAction(dealIdP, 'Done')], 'New']),
            (self.waitForMatchInfoNotification,     None,        [self.M_A, [IdAndAction(dealIdP, 'Done'),
                                                                             IdAndAction(dealId1, 'AllegeUpdated'),
                                                                             IdAndAction(dealId1, 'MatchWithdrawn')], 'New']),
            (self.dealRelease,                      None,        [self.A_B, dealIdP]),
            (self.waitForReleaseNotification,       None,        [self.M_A, IdAndAction(dealIdP, 'Released'), 'New'])]

        self.localTestRunner(test_steps)

    #
    # This server doesn't currently have the functionality to pass this test.
    # The test is not yet complete, and therefore stops when SuggestMatch returns
    # ActionUnavailable.
    #
    def test_MatcherAffirmerWithSuggest(self):
        self.init()
        deal = GenericContainer()
        affirm_deal = GenericContainer()
        deal1 = GenericContainer()
        deal2 = GenericContainer()
        deal2_orig = GenericContainer()
        dealId1 = DealIdContainer()
        dealIdP = DealIdContainer()

        test_steps = [
            #  FUNCTION TO CALL                     RETURN VAL         PARAMETERS
            (self.loadAndReverseDeal,               deal,        [self.filename]),
            (self.loadDeal,                         affirm_deal, [self.filename]),
            (self.readdressAndMungeMatchDeal,       deal1,       [deal, self.M_A, self.A_B]),
            (self.readdressAndMungeMatchDeal,       deal2_orig,  [affirm_deal, self.A_B, self.M_A]),
            (self.alterDealForNonMatching,          deal2,       [deal2_orig]),
            (self.submitNewMatchDeal,               dealId1,     [self.M_A, self.A_B, deal1]),
            (self.waitForMatchInfoNotification,     None,        [self.M_A, [IdAndAction(dealId1, 'Alleged')]]),
            (self.waitForProxyNotification,         None,        [self.A_B, [IdAndAction(dealIdP, '')]]),
            (self.waitForMatchInfoNotification,     None,        [self.M_A, [IdAndAction(dealIdP,'CptyAlleged'),
                                                                             IdAndAction(dealIdP,'CptyAllegePulled')], 'New']),
            (self.dealPickup,                       None,        [self.A_B, dealIdP]),
            (self.waitForMatchInfoNotification,     None,        [self.A_B, [IdAndAction(dealIdP, 'PickedUp')], 'New']),
            (self.dealAffirm,                       None,        [self.A_B, dealIdP]),
            (self.waitForMatchInfoNotification,     None,        [self.M_A, [IdAndAction(dealIdP, 'PickedUp')], 'New']),
            (self.waitForMatchInfoNotification,     None,        [self.M_A, [IdAndAction(dealIdP, 'Done')], 'New']),
            (self.waitForMatchInfoNotification,     None,        [self.M_A, [IdAndAction(dealIdP, 'Done'),
                                                                             IdAndAction(dealId1, 'AllegeUpdated'),
                                                                             IdAndAction(dealId1, 'MatchWithdrawn')], 'New']),
            (self.submitSuggestMatch,               None,        [self.M_A, dealId1, dealIdP, swig_pyapi.SWERR_ActionUnavailable])]
            # (self.withdrawMatches,                    None,        [self.M_A, [dealId1]]),
            # (self.waitForMatchInfoNotification,     None,        [self.M_A, [IdAndAction(dealId1, 'AllegeWithdrawn')]]),
            # (self.waitForMatchInfoNotification,     None,        [self.A_B, [IdAndAction(dealId1, 'CptyAllegeWithdrawn')]]),
            # (self.withdrawMatches,                    None,        [self.A_B, [dealIdP]]),
            # (self.waitForMatchInfoNotification,     None,        [self.M_A, [IdAndAction(dealIdP, 'CptyAllegeWithdrawn')]]),
            # (self.waitForMatchInfoNotification,     None,        [self.A_B, [IdAndAction(dealIdP, 'AllegeWithdrawn')]])]

    #         (self.waitForSuggestMatchNotifications, None,        [self.M_A, [IdAndAction(dealIdP, 'Suggest')]]),
    #         (self.waitForSuggestMatchNotifications, None,        [self.A_B, [IdAndAction(dealIdP,'CptySuggest')]]),
    #         (self.dealRelease,                      None,        [self.A_B, dealIdP]),
    #         (self.waitForReleaseNotification,       None,        [self.M_A, IdAndAction(dealIdP, 'Released'), 'New'])]

        self.localTestRunner(test_steps)

    def test_MatcherMatcherWithPull(self):
        self.init()

        filename = "Equity_Share_Swap/ESWLF_bmwDefault_FX.xml.swdml.xml"
        deal = DealIdContainer()
        rev_deal = DealIdContainer()
        deal1 = DealIdContainer()
        deal2_orig = DealIdContainer()
        deal2 = DealIdContainer()
        dealId1 = DealIdContainer()
        dealId2 = DealIdContainer()
        dealId3 = DealIdContainer()

        test_steps = [
            # FUNCTION TO CALL                    RETURN VALUE       PARAMETERS
            (self.loadDeal,                         deal,       [filename]),
            (self.loadAndReverseDeal,               rev_deal,   [filename]),
            (self.readdressAndMungeMatchDeal,       deal1,      [deal, self.M_A, self.M_B]),
            (self.readdressAndMungeMatchDeal,       deal2_orig, [rev_deal, self.M_B, self.M_A]),
            (self.alterDealForNonMatching,          deal2,      [deal2_orig]),
            (self.submitNewMatchDeal,               dealId1,    [self.M_A, self.M_B, deal1]),
            (self.waitForMatchInfoNotification,     None,       [self.M_A, [IdAndAction(dealId1, 'Alleged')]]),
            (self.waitForMatchInfoNotification,     None,       [self.M_B, [IdAndAction(dealId1, 'CptyAlleged')]]),
            (self.submitNewMatchDeal,               dealId2,    [self.M_A, self.M_B, deal1]),
            (self.waitForMatchInfoNotification,     None,       [self.M_A, [IdAndAction(dealId2, 'Alleged')]]),
            (self.waitForMatchInfoNotification,     None,       [self.M_B, [IdAndAction(dealId2, 'CptyAlleged')]]),
            (self.submitNewMatchDeal,               dealId3,    [self.M_B, self.M_A, deal2]),
            (self.waitForMatchInfoNotification,     None,       [self.M_A, [IdAndAction(dealId3, 'CptyAlleged')]]),
            (self.waitForMatchInfoNotification,     None,       [self.M_B, [IdAndAction(dealId3, 'Alleged')]]),
            (self.submitMatchPull,                  None,       [self.M_A, dealId2]),
            (self.waitForMatchInfoNotification,     None,       [self.M_A, [IdAndAction(dealId2, 'AllegePulled')]]),
            (self.waitForMatchInfoNotification,     None,       [self.M_B, [IdAndAction(dealId2, 'CptyAllegePulled')]]),
            (self.submitSuggestMatch,               None,       [self.M_A, dealId1, dealId3]),
            (self.waitForMatchInfoNotification,     None,       [self.M_A, [IdAndAction(dealId3, 'CptyAllegeUpdated')]]),
            (self.waitForMatchInfoNotification,     None,       [self.M_A, [IdAndAction(dealId1, 'AllegeUpdated')]]),
            (self.waitForMatchInfoNotification,     None,       [self.M_B, [IdAndAction(dealId3, 'AllegeUpdated')]]),
            (self.waitForMatchInfoNotification,     None,       [self.M_B, [IdAndAction(dealId1, 'CptyAllegeUpdated')]]),
            (self.submitMatchAmendment,             None,       [self.M_B, self.M_A, dealId3, deal2_orig]),
            (self.waitForMatchInfoNotification,     None,       [self.M_A, [IdAndAction(dealId1, 'Done'),
                                                                            IdAndAction(dealId3, 'CptyAllegeUpdated'),
                                                                            IdAndAction(dealId3, 'MatchWithdrawn')]]),
            (self.waitForMatchInfoNotification,     None,       [self.M_B, [IdAndAction(dealId1, 'Done'),
                                                                            IdAndAction(dealId3, 'AllegeUpdated'),
                                                                            IdAndAction(dealId3, 'MatchWithdrawn')]]),
            (self.waitForReleaseNotification,       None,       [self.M_A, IdAndAction(dealId1, 'Released')]),
            (self.waitForReleaseNotification,       None,       [self.M_B, IdAndAction(dealId1, 'Released')]),
            (self.withdrawMatches,                    None,       [self.M_A, [dealId2]]),
            (self.waitForMatchInfoNotification,     None,       [self.M_A, [IdAndAction(dealId2, "AllegeWithdrawn")]]),
            (self.waitForMatchInfoNotification,     None,       [self.M_B, [IdAndAction(dealId2, "CptyAllegeWithdrawn")]])]

        self.localTestRunner(test_steps)

    def test_MatcherMatcherWithCptyPush(self):
            self.init()

            deal = DealIdContainer()
            rev_deal = DealIdContainer()
            deal1 = DealIdContainer()
            deal2_orig = DealIdContainer()
            deal2 = DealIdContainer()
            dealId1 = DealIdContainer()
            dealId2 = DealIdContainer()
            dealId3 = DealIdContainer()

            test_steps = [
                # FUNCTION TO CALL                    RETURN VALUE       PARAMETERS
                (self.loadDeal,                         deal,       [self.filename]),
                (self.loadAndReverseDeal,               rev_deal,   [self.filename]),
                (self.readdressAndMungeMatchDeal,       deal1,      [deal, self.M_A, self.M_B]),
                (self.readdressAndMungeMatchDeal,       deal2_orig, [rev_deal, self.M_B, self.M_A]),
                (self.alterDealForNonMatching,          deal2,      [deal2_orig]),
                (self.submitNewMatchDeal,               dealId1,    [self.M_A, self.M_B, deal1]),
                (self.waitForMatchInfoNotification,     None,       [self.M_A, [IdAndAction(dealId1, 'Alleged')]]),
                (self.waitForMatchInfoNotification,     None,       [self.M_B, [IdAndAction(dealId1, 'CptyAlleged')]]),
                (self.submitNewMatchDeal,               dealId2,    [self.M_A, self.M_B, deal1]),
                (self.waitForMatchInfoNotification,     None,       [self.M_A, [IdAndAction(dealId2, 'Alleged')]]),
                (self.waitForMatchInfoNotification,     None,       [self.M_B, [IdAndAction(dealId2, 'CptyAlleged')]]),
                (self.submitNewMatchDeal,               dealId3,    [self.M_B, self.M_A, deal2]),
                (self.waitForMatchInfoNotification,     None,       [self.M_A, [IdAndAction(dealId3, 'CptyAlleged')]]),
                (self.waitForMatchInfoNotification,     None,       [self.M_B, [IdAndAction(dealId3, 'Alleged')]]),
                (self.submitMatchPush,                  None,       [self.M_B, dealId2]),
                (self.waitForMatchInfoNotification,     None,       [self.M_A, [IdAndAction(dealId2, 'AllegePushed')]]),
                (self.waitForMatchInfoNotification,     None,       [self.M_B, [IdAndAction(dealId2, 'CptyAllegePushed')]]),
                (self.submitSuggestMatch,               None,       [self.M_A, dealId1, dealId3]),
                (self.waitForMatchInfoNotification,     None,       [self.M_A, [IdAndAction(dealId3, 'CptyAllegeUpdated')]]),
                (self.waitForMatchInfoNotification,     None,       [self.M_A, [IdAndAction(dealId1, 'AllegeUpdated')]]),
                (self.waitForMatchInfoNotification,     None,       [self.M_B, [IdAndAction(dealId3, 'AllegeUpdated')]]),
                (self.waitForMatchInfoNotification,     None,       [self.M_B, [IdAndAction(dealId1, 'CptyAllegeUpdated')]]),
                (self.submitMatchAmendment,             None,       [self.M_B, self.M_A, dealId3, deal2_orig]),
                (self.waitForMatchInfoNotification,     None,       [self.M_A, [IdAndAction(dealId1, 'Done'),
                                                                                IdAndAction(dealId3, 'CptyAllegeUpdated'),
                                                                                IdAndAction(dealId3, 'MatchWithdrawn')]]),
                (self.waitForMatchInfoNotification,     None,       [self.M_B, [IdAndAction(dealId1, 'Done'),
                                                                                IdAndAction(dealId3, 'AllegeUpdated'),
                                                                                IdAndAction(dealId3, 'MatchWithdrawn')]]),
                (self.waitForReleaseNotification,       None,       [self.M_A, IdAndAction(dealId1, 'Released')]),
                (self.waitForReleaseNotification,       None,       [self.M_B, IdAndAction(dealId1, 'Released')]),
                (self.withdrawMatches,                    None,       [self.M_A, [dealId2]]),
                (self.waitForMatchInfoNotification,     None,       [self.M_A, [IdAndAction(dealId2, "AllegeWithdrawn")]]),
                (self.waitForMatchInfoNotification,     None,       [self.M_B, [IdAndAction(dealId2, "CptyAllegeWithdrawn")]])]

            self.localTestRunner(test_steps)

    def test_MatcherMatcher_AmendToMatch(self):
        self.init()

        deal = DealIdContainer()
        rev_deal = DealIdContainer()
        deal1 = DealIdContainer()
        deal2_orig = DealIdContainer()
        deal2 = DealIdContainer()
        dealId1 = DealIdContainer()
        dealId2 = DealIdContainer()

        test_steps = [
            # FUNCTION TO CALL                    RETURN VALUE       PARAMETERS
            (self.loadDeal,                         deal,       [self.filename]),
            (self.loadAndReverseDeal,               rev_deal,   [self.filename]),
            (self.readdressAndMungeMatchDeal,       deal1,      [deal, self.M_A, self.M_B]),
            (self.readdressAndMungeMatchDeal,       deal2_orig, [rev_deal, self.M_B, self.M_A]),
            (self.alterDealForNonMatching,          deal2,      [deal2_orig]),
            (self.submitNewMatchDeal,               dealId1,    [self.M_A, self.M_B, deal1]),
            (self.waitForMatchInfoNotification,     None,       [self.M_A, [IdAndAction(dealId1, 'Alleged')]]),
            (self.waitForMatchInfoNotification,     None,       [self.M_B, [IdAndAction(dealId1, 'CptyAlleged')]]),
            (self.submitNewMatchDeal,               dealId2,    [self.M_B, self.M_A, deal2]),
            (self.waitForMatchInfoNotification,     None,       [self.M_A, [IdAndAction(dealId2, 'CptyAlleged')]]),
            (self.waitForMatchInfoNotification,     None,       [self.M_B, [IdAndAction(dealId2, 'Alleged')]]),
            (self.submitMatchAmendment,             None,       [self.M_B, self.M_A, dealId2, deal2_orig]),
            (self.waitForMatchInfoNotification,     None,       [self.M_A, [IdAndAction(dealId1, 'Done'),
                                                                            IdAndAction(dealId2, 'CptyAllegeUpdated'),
                                                                            IdAndAction(dealId2, 'MatchWithdrawn')]]),
            (self.waitForMatchInfoNotification,     None,       [self.M_B, [IdAndAction(dealId1, 'Done'),
                                                                            IdAndAction(dealId2, 'AllegeUpdated'),
                                                                            IdAndAction(dealId2, 'MatchWithdrawn')]]),
            (self.waitForReleaseNotification,       None,       [self.M_A, IdAndAction(dealId1, 'Released')]),
            (self.waitForReleaseNotification,       None,       [self.M_B, IdAndAction(dealId1, 'Released')])]

        self.localTestRunner(test_steps)

    def test_MatcherMatcher_AmendToMatchFromHibernated(self):
        self.init()

        deal = DealIdContainer()
        rev_deal = DealIdContainer()
        deal1 = DealIdContainer()
        deal2_orig = DealIdContainer()
        deal2 = DealIdContainer()
        dealId1 = DealIdContainer()
        dealId2 = DealIdContainer()

        test_steps = [
            # FUNCTION TO CALL                    RETURN VALUE       PARAMETERS
            (self.loadDeal,                         deal,       [self.filename]),
            (self.loadAndReverseDeal,               rev_deal,   [self.filename]),
            (self.readdressAndMungeMatchDeal,       deal1,      [deal, self.M_A, self.M_B]),
            (self.readdressAndMungeMatchDeal,       deal2_orig, [rev_deal, self.M_B, self.M_A]),
            (self.alterDealForNonMatching,          deal2,      [deal2_orig]),
            (self.submitNewMatchDeal,               dealId1,    [self.M_A, self.M_B, deal1]),
            (self.waitForMatchInfoNotification,     None,       [self.M_A, [IdAndAction(dealId1, 'Alleged')]]),
            (self.waitForMatchInfoNotification,     None,       [self.M_B, [IdAndAction(dealId1, 'CptyAlleged')]]),
            (self.submitNewMatchDeal,               dealId2,    [self.M_B, self.M_A, deal2]),
            (self.waitForMatchInfoNotification,     None,       [self.M_A, [IdAndAction(dealId2, 'CptyAlleged')]]),
            (self.waitForMatchInfoNotification,     None,       [self.M_B, [IdAndAction(dealId2, 'Alleged')]]),
            (self.submitMatchPush,                  None,       [self.M_A, dealId2]),
            (self.waitForMatchInfoNotification,     None,       [self.M_A, [IdAndAction(dealId2, 'CptyAllegePushed')]]),
            (self.waitForMatchInfoNotification,     None,       [self.M_B, [IdAndAction(dealId2, 'AllegePushed')]]),
            (self.submitMatchAmendment,             None,       [self.M_B, self.M_A, dealId2, deal2_orig]),
            (self.waitForMatchInfoNotification,     None,       [self.M_A, [IdAndAction(dealId1, 'Done'),
                                                                            IdAndAction(dealId2, 'CptyAllegeUpdated'),
                                                                            IdAndAction(dealId2, 'MatchWithdrawn')]]),
            (self.waitForMatchInfoNotification,     None,       [self.M_B, [IdAndAction(dealId1, 'AllegeUpdated'),
                                                                            IdAndAction(dealId2, 'Done'),
                                                                            IdAndAction(dealId2, 'MatchWithdrawn')]]),
            (self.waitForReleaseNotification,       None,       [self.M_A, IdAndAction(dealId1, 'Released')]),
            (self.waitForReleaseNotification,       None,       [self.M_B, IdAndAction(dealId1, 'Released')])]

        self.localTestRunner(test_steps)

    def test_MatcherMatcher_NonMatchingFields(self):
        # The purpose of this test is to make sure that trades will not match when they differ by
        # various fields.
        self.init()

        mismatch_fields = [ 'Notional', 'Currency' ]
        for field in mismatch_fields:
            deal = GenericContainer()
            rev_deal = GenericContainer()
            deal1 = GenericContainer()
            deal2_orig = GenericContainer()
            deal2 = GenericContainer()
            dealId1 = DealIdContainer()
            dealId2 = DealIdContainer()

            test_steps = [
                #  FUNCTION TO CALL                       RETURN VAL    PARAMETERS
                (self.loadDeal,                         deal,        [self.filename]),
                (self.loadAndReverseDeal,               rev_deal,    [self.filename]),
                (self.readdressAndMungeMatchDeal,       deal1,       [deal, self.M_A, self.M_B]),
                (self.readdressAndMungeMatchDeal,       deal2_orig,  [rev_deal, self.M_B, self.M_A]),
#                (self.dumpDeal,                         None,        [[deal2_orig]]),
                (self.alterDealForNonMatching,          deal2,       [deal2_orig, field]),
                (self.submitNewMatchDeal,               dealId1,     [self.M_A, self.M_B, deal1]),
                (self.waitForMatchInfoNotification,     None,        [self.M_A, [IdAndAction(dealId1, 'Alleged')]]),
                (self.waitForMatchInfoNotification,     None,        [self.M_B, [IdAndAction(dealId1, 'CptyAlleged')]]),
                (self.submitNewMatchDeal,               dealId2,     [self.M_B, self.M_A, deal2]),
                (self.waitForMatchInfoNotification,     None,        [self.M_A, [IdAndAction(dealId2, 'CptyAlleged')]]),
                (self.waitForMatchInfoNotification,     None,        [self.M_B, [IdAndAction(dealId2, 'Alleged')]]),
                (self.submitSuggestMatch,               None,        [self.M_A, dealId1, dealId2]),
                (self.waitForMatchInfoNotification,     None,        [self.M_A, [IdAndAction(dealId2, 'CptyAllegeUpdated')]]),
                (self.waitForMatchInfoNotification,     None,        [self.M_A, [IdAndAction(dealId1, 'AllegeUpdated')]]),
                (self.waitForMatchInfoNotification,     None,        [self.M_B, [IdAndAction(dealId2,'AllegeUpdated')]]),
                (self.waitForMatchInfoNotification,     None,        [self.M_B, [IdAndAction(dealId1,'CptyAllegeUpdated')]]),
                (self.submitMatchAmendment,             None,        [self.M_B, self.M_A, dealId2, deal2_orig]),
                (self.waitForMatchInfoNotification,     None,        [self.M_A, [IdAndAction(dealId1, 'Done'),
                                                                                 IdAndAction(dealId2, 'CptyAllegeUpdated'),
                                                                                 IdAndAction(dealId2, 'MatchWithdrawn')]]),
                (self.waitForMatchInfoNotification,     None,        [self.M_B, [IdAndAction(dealId1, 'Done'),
                                                                                 IdAndAction(dealId2, 'AllegeUpdated'),
                                                                                 IdAndAction(dealId2, 'MatchWithdrawn')]]),
                (self.waitForReleaseNotification,       None,        [self.M_A, IdAndAction(dealId1, 'Released')]),
                (self.waitForReleaseNotification,       None,        [self.M_B, IdAndAction(dealId1, 'Released')])]

            self.localTestRunner(test_steps)

    def test_MatcherMatcher_FailedFirstPassFields(self):
        self.init()

        deal = GenericContainer()
        rev_deal = GenericContainer()
        deal1 = GenericContainer()
        deal2_nonzero = GenericContainer()
        deal2_zero = GenericContainer()
        dealId1 = DealIdContainer()
        dealId2 = DealIdContainer()
        newStateXML1 = GenericContainer()
        newStateXML2 = GenericContainer()

        first_pass_fields = ['Direction']
        for field in first_pass_fields:
            test_steps = [
                # FUNCTION TO CALL                    RETURN VALUE       PARAMETERS
                (self.loadDeal,                       deal,              [self.filename]),
                (self.loadAndReverseDeal,             rev_deal,          [self.filename]),
                (self.readdressAndMungeMatchDeal,     deal1,             [deal, self.M_A, self.M_B]),
                (self.readdressAndMungeMatchDeal,     deal2_nonzero,     [rev_deal, self.M_B, self.M_A]),
                # change notional to test for non-zero score after aligning first-pass fields.
                (self.alterDealForNonMatching,        deal2_nonzero,     [deal2_nonzero, 'Notional']),
                # now misalign the first-pass fields.
                (self.alterDealForNonMatching,        deal2_zero,        [deal2_nonzero, field]),
#                (self.dumpDeal,                       None,              [[deal1, deal2_zero]]),
                (self.submitNewMatchDeal,             dealId1,           [self.M_A, self.M_B, deal1]),
                (self.waitForMatchInfoNotification,   None,              [self.M_A, [IdAndAction(dealId1, 'Alleged')]]),
                (self.waitForMatchInfoNotification,   None,              [self.M_B, [IdAndAction(dealId1, 'CptyAlleged')]]),
                (self.submitNewMatchDeal,             dealId2,           [self.M_B, self.M_A, deal2_zero]),
                (self.waitForMatchInfoNotification,   newStateXML1,      [self.M_A, [IdAndAction(dealId2, 'CptyAlleged')]]),
                (self.waitForMatchInfoNotification,   newStateXML2,      [self.M_B, [IdAndAction(dealId2, 'Alleged')]]),
                (self.checkComparisonScore,           None,              [newStateXML1, newStateXML2, self.cmpEqZero]),
                (self.submitMatchAmendment,           None,              [self.M_B, self.M_A, dealId2, deal2_nonzero]),
                (self.waitForMatchInfoNotification,   newStateXML1,      [self.M_A, [IdAndAction(dealId2, 'CptyAllegeUpdated')]]),
                (self.waitForMatchInfoNotification,   newStateXML2,      [self.M_B, [IdAndAction(dealId2, 'AllegeUpdated')]]),
                (self.checkComparisonScore,           None,              [newStateXML1, newStateXML2, self.cmpNotEqZero]),
                (self.withdrawMatches,                  None,              [self.M_A, [dealId1]]),
                (self.waitForMatchInfoNotification,   None,              [self.M_A, [IdAndAction(dealId1, 'AllegeWithdrawn')]]),
                (self.waitForMatchInfoNotification,   None,              [self.M_B, [IdAndAction(dealId1, 'CptyAllegeWithdrawn')]]),
                (self.withdrawMatches,                  None,              [self.M_B, [dealId2]]),
                (self.waitForMatchInfoNotification,   None,              [self.M_A, [IdAndAction(dealId2, 'CptyAllegeWithdrawn')]]),
                (self.waitForMatchInfoNotification,   None,              [self.M_B, [IdAndAction(dealId2, 'AllegeWithdrawn')]])]
            self.localTestRunner(test_steps)

    #@disabled("Temporarily disabled while investigating problems")
    def test_MatcherMatcher_SuggestOnFailedFirstPassFields(self):
        self.init()

        deal = GenericContainer()
        rev_deal = GenericContainer()
        deal1 = GenericContainer()
        deal2 = GenericContainer()
        dealId1 = DealIdContainer()
        dealId2 = DealIdContainer()
        newStateXML1 = GenericContainer()
        newStateXML2 = GenericContainer()
        test_steps = [
            # FUNCTION TO CALL                    RETURN VALUE       PARAMETERS
            (self.loadDeal,                       deal,              [self.filename]),
            (self.loadAndReverseDeal,             rev_deal,          [self.filename]),
            (self.readdressAndMungeMatchDeal,     deal1,             [deal, self.M_A, self.M_B]),
            (self.readdressAndMungeMatchDeal,     deal2,             [rev_deal, self.M_B, self.M_A]),
            # misalign the first-pass fields.
            (self.alterDealForNonMatching,        deal2,             [deal2, 'Direction']),
            (self.submitNewMatchDeal,             dealId1,           [self.M_A, self.M_B, deal1]),
            (self.waitForMatchInfoNotification,   None,              [self.M_A, [IdAndAction(dealId1, 'Alleged')]]),
            (self.waitForMatchInfoNotification,   None,              [self.M_B, [IdAndAction(dealId1, 'CptyAlleged')]]),
            (self.submitNewMatchDeal,             dealId2,           [self.M_B, self.M_A, deal2]),
            (self.waitForMatchInfoNotification,   newStateXML1,      [self.M_A, [IdAndAction(dealId2, 'CptyAlleged')]]),
            (self.waitForMatchInfoNotification,   newStateXML2,      [self.M_B, [IdAndAction(dealId2, 'Alleged')]]),
            (self.checkComparisonScore,           None,              [newStateXML1, newStateXML2, self.cmpEqZero]),
            (self.submitSuggestMatch,             None,              [self.M_A, dealId1, dealId2, swig_pyapi.SWERR_ActionUnavailable]),
            (self.withdrawMatches,                  None,              [self.M_A, [dealId1]]),
            (self.waitForMatchInfoNotification,   None,              [self.M_A, [IdAndAction(dealId1, 'AllegeWithdrawn')]]),
            (self.waitForMatchInfoNotification,   None,              [self.M_B, [IdAndAction(dealId1, 'CptyAllegeWithdrawn')]]),
            (self.withdrawMatches,                  None,              [self.M_B, [dealId2]]),
            (self.waitForMatchInfoNotification,   None,              [self.M_A, [IdAndAction(dealId2, 'CptyAllegeWithdrawn')]]),
            (self.waitForMatchInfoNotification,   None,              [self.M_B, [IdAndAction(dealId2, 'AllegeWithdrawn')]])]
        self.localTestRunner(test_steps)

    def test_MatcherMatcher_BadProduct(self):
        self.init()

        deal = GenericContainer()
        rev_deal = GenericContainer()
        deal1 = GenericContainer()
        deal2 = GenericContainer()
        dealId1 = DealIdContainer()
        dealId2 = DealIdContainer()
        newStateXML1 = GenericContainer()
        newStateXML2 = GenericContainer()
        test_steps = [
            # FUNCTION TO CALL                    RETURN VALUE       PARAMETERS
            (self.loadDeal,                       deal,              [self.cds_filename]),
            (self.loadAndReverseDeal,             rev_deal,          [self.cds_filename]),
            (self.readdressAndMungeMatchDeal,     deal1,             [deal, self.M_A, self.M_B]),
            (self.readdressAndMungeMatchDeal,     deal2,             [rev_deal, self.M_B, self.M_A]),
            # mbisalign the first-pass fields.
            (self.alterDealForNonMatching,        deal2,             [deal2, 'CDSNotional']),
            (self.submitNewMatchDeal,             dealId1,           [self.M_A, self.M_B, deal1]),
            (self.waitForMatchInfoNotification,   None,              [self.M_A, [IdAndAction(dealId1, 'Alleged')]]),
            (self.waitForMatchInfoNotification,   None,              [self.M_B, [IdAndAction(dealId1, 'CptyAlleged')]]),
            (self.submitNewMatchDeal,             dealId2,           [self.M_B, self.M_A, deal2]),
            (self.waitForMatchInfoNotification,   newStateXML1,      [self.M_A, [IdAndAction(dealId2, 'CptyAlleged')]]),
            (self.waitForMatchInfoNotification,   newStateXML2,      [self.M_B, [IdAndAction(dealId2, 'Alleged')]]),
            (self.submitSuggestMatch,             None,              [self.M_A, dealId1, dealId2, swig_pyapi.SWERR_ActionUnavailable]),
            (self.submitMatchPush,                None,              [self.M_A, dealId2, swig_pyapi.SWERR_ActionUnavailable]),
            (self.submitMatchPull,                None,              [self.M_A, dealId1, swig_pyapi.SWERR_ActionUnavailable]),
            (self.withdrawMatches,                  None,              [self.M_A, [dealId1]]),
            (self.waitForMatchInfoNotification,   None,              [self.M_A, [IdAndAction(dealId1, 'AllegeWithdrawn')]]),
            (self.waitForMatchInfoNotification,   None,              [self.M_B, [IdAndAction(dealId1, 'CptyAllegeWithdrawn')]]),
            (self.withdrawMatches,                  None,              [self.M_B, [dealId2]]),
            (self.waitForMatchInfoNotification,   None,              [self.M_A, [IdAndAction(dealId2, 'CptyAllegeWithdrawn')]]),
            (self.waitForMatchInfoNotification,   None,              [self.M_B, [IdAndAction(dealId2, 'AllegeWithdrawn')]])]
        self.localTestRunner(test_steps)

    def test_SuggestForLinkedDeal(self):
        self.init()
        deal = GenericContainer()
        rev_deal = GenericContainer()
        deal1 = GenericContainer()
        deal2 = GenericContainer()
        deal2_orig = GenericContainer()
        dealId1 = DealIdContainer()
        dealIdP = DealIdContainer()

        test_steps = [
            #  FUNCTION TO CALL                     RETURN VAL         PARAMETERS
            (self.loadAndReverseDeal,               rev_deal,    [self.filename]),
            (self.loadDeal,                         deal,        [self.filename]),
            (self.readdressAndMungeMatchDeal,       deal1,       [rev_deal, self.M_A, self.A_B]),
            (self.readdressAndMungeMatchDeal,       deal2_orig,  [deal, self.A_B, self.M_A]),
            (self.alterDealForNonMatching,          deal2,       [deal2_orig]),
            (self.submitNewMatchDeal,               dealId1,     [self.M_A, self.A_B, deal1]),
            (self.waitForMatchInfoNotification,     None,        [self.M_A, [IdAndAction(dealId1, 'Alleged')]]),
            (self.waitForProxyNotification,         None,        [self.A_B, [IdAndAction(dealIdP, '')]]),
            (self.waitForMatchInfoNotification,     None,        [self.M_A, [IdAndAction(dealIdP,'CptyAllegePulled'),
                                                                             IdAndAction(dealIdP, 'CptyAlleged')], 'New']),
            (self.dealPickup,                       None,        [self.A_B, dealIdP]),
            (self.waitForMatchInfoNotification,     None,        [self.A_B, [IdAndAction(dealIdP, 'PickedUp')], 'New']),
            (self.dealAffirm,                       None,        [self.A_B, dealIdP, deal2]),
            (self.waitForMatchInfoNotification,     None,        [self.M_A, [IdAndAction(dealIdP, 'CptyAllegeUpdated')], 'New']),
            (self.submitSuggestMatch,               None,        [self.M_A, dealId1, dealIdP, swig_pyapi.SWERR_Success]),
            (self.waitForMatchInfoNotification,     None,        [self.M_A, [IdAndAction(dealId1, 'AllegeUpdated')]]),
            (self.waitForMatchInfoNotification,     None,        [self.M_A, [IdAndAction(dealIdP, 'CptyAllegeUpdated')], 'New']),
            (self.withdrawMatches,                  None,        [self.M_A, [dealId1]]),
            (self.waitForMatchInfoNotification,   None,          [self.M_A, [IdAndAction(dealId1, 'AllegeWithdrawn')]]),
            (self.waitForMatchInfoNotification,   None,          [self.A_B, [IdAndAction(dealIdP, 'Affirm'),
                                                                             IdAndAction(dealIdP, 'CptyAffirm'),
                                                                             IdAndAction(dealIdP, 'Pending'),
                                                                             IdAndAction(dealIdP, 'Withdrawn'),
                                                                             IdAndAction(dealIdP, 'Cancelled')], 'New'])]


        self.localTestRunner(test_steps)
    def test_SuggestForNonLinkedDeal(self):
        self.init()
        deal = GenericContainer()
        rev_deal = GenericContainer()
        deal1 = GenericContainer()
        deal2 = GenericContainer()
        deal2_orig = GenericContainer()
        dealId1 = DealIdContainer()
        dealIdP = DealIdContainer()
        dealId2 = DealIdContainer()
        dvh = GenericContainer()

        test_steps = [
            #  FUNCTION TO CALL                     RETURN VAL         PARAMETERS
            (self.loadAndReverseDeal,               rev_deal,    [self.filename]),
            (self.loadDeal,                         deal,        [self.filename]),
            (self.readdressAndMungeMatchDeal,       deal1,       [rev_deal, self.M_A, self.A_B]),
            (self.readdressAndMungeMatchDeal,       deal2_orig,  [deal, self.A_B, self.M_A]),
            (self.alterDealForNonMatching,          deal2,       [deal2_orig]),
            (self.submitNewMatchDeal,               dealId1,     [self.M_A, self.A_B, deal1]),
            (self.waitForMatchInfoNotification,     None,        [self.M_A, [IdAndAction(dealId1, 'Alleged')]]),
            (self.waitForProxyNotification,         None,        [self.A_B, [IdAndAction(dealIdP, '')]]),
            (self.waitForMatchInfoNotification,     None,        [self.M_A, [IdAndAction(dealIdP,'CptyAllegePulled'),
                                                                             IdAndAction(dealIdP, 'CptyAlleged')], 'New']),
            (self.submitNewDirectDeal,              dealId2,     [self.A_B, self.M_A, deal2, dvh]),
            (self.waitForMatchInfoNotification,     None,        [self.M_A, [IdAndAction(dealId2, 'CptyAlleged')], 'New']),
            (self.waitForMatchInfoNotification,     None,        [self.A_B, [IdAndAction(dealId2, 'Sent')], 'New']),
            (self.submitSuggestMatch,               None,        [self.M_A, dealId1, dealId2, swig_pyapi.SWERR_ActionUnavailable]),
            (self.withdrawMatches,                  None,        [self.M_A, [dealId1]]),
            (self.waitForMatchInfoNotification,     None,        [self.M_A, [IdAndAction(dealId1, 'AllegeWithdrawn')]]),
            (self.waitForMatchInfoNotification,     None,        [self.A_B, [IdAndAction(dealIdP, 'Withdrawn')], 'New'])]


        self.localTestRunner(test_steps)

    @disabled("Will currently fail, awaiting BA input")
    def test_MatcherTransferDealToAffirmer(self):
        self.init()
        deal = GenericContainer()
        deal1 = GenericContainer()
        dealId1 = DealIdContainer()
        dvh = GenericContainer()

        test_steps = [
            # FUNCTION TO CALL                    RETURN VALUE       PARAMETERS
            (self.loadDeal,                       deal,              [self.filename]),
            (self.readdressAndMungeMatchDeal,     deal1,             [deal, self.A_B2, self.M_A]),
            (self.submitNewDirectDeal,            dealId1,           [self.A_B2, self.M_A, deal1, dvh]),
            (self.waitForMatchInfoNotification,   None,              [self.M_A, [IdAndAction(dealId1, 'CptyAlleged')], 'New']),
            (self.dealTransfer,                   None,              [self.M_A, dealId1, self.A_A]),
            (self.withdrawDeals,                  None,              [self.A_B2, [dvh]]),
            (self.waitForMatchInfoNotification,   None,              [self.M_A, [IdAndAction(dealId1, 'CptyAllegeWithdrawn')], 'New'])]
        self.localTestRunner(test_steps)

    @disabled("Will currently fail, awaiting BA input")
    def test_MatcherTransferProxyDealToAffirmer(self):
        self.init()
        deal = GenericContainer()
        deal1 = GenericContainer()
        dealId1 = DealIdContainer()
        dealIdP = DealIdContainer()
        dvh = GenericContainer()

        test_steps = [
            # FUNCTION TO CALL                    RETURN VALUE       PARAMETERS
            (self.loadAndReverseDeal,             deal,              [self.filename]),
            (self.readdressAndMungeMatchDeal,     deal1,             [deal, self.M_A, self.A_B2]),
            (self.submitNewMatchDeal,             dealId1,           [self.M_A, self.A_B2, deal1]),
            (self.waitForMatchInfoNotification,   None,              [self.M_A, [IdAndAction(dealId1, 'Alleged')]]),
            (self.waitForProxyNotification,       None,              [self.A_B2, [IdAndAction(dealIdP, '')]]),
            (self.waitForMatchInfoNotification,   None,              [self.M_A, [IdAndAction(dealIdP,'CptyAlleged'),
                                                                                 IdAndAction(dealIdP,'CptyAllegePulled')], 'New']),
            (self.dealTransfer,                   None,              [self.M_A, dealId1, self.A_A]),
            (self.waitForMatchInfoNotification,   None,              [self.M_A, [IdAndAction(dealId1, 'Alleged')]]),
            (self.withdrawMatches,                None,              [self.M_A, [dealId1]]),
            (self.waitForMatchInfoNotification,   None,              [self.M_A, [IdAndAction(dealId1, 'CptyAllegeWithdrawn')], 'New'])]
        self.localTestRunner(test_steps)

    @disabled("Will currently fail, awaiting BA input")
    def test_MatcherTransferProxyDealToMatcher(self):
        self.init()
        deal = GenericContainer()
        deal1 = GenericContainer()
        dealId1 = DealIdContainer()
        dealIdP = DealIdContainer()
        dvh = GenericContainer()

        test_steps = [
            # FUNCTION TO CALL                    RETURN VALUE       PARAMETERS
            (self.loadAndReverseDeal,             deal,              [self.filename]),
            (self.readdressAndMungeMatchDeal,     deal1,             [deal, self.M_A, self.A_B]),
            (self.submitNewMatchDeal,             dealId1,           [self.M_A, self.A_B2, deal1]),
            (self.waitForMatchInfoNotification,   None,              [self.M_A, [IdAndAction(dealId1, 'Alleged')]]),
            (self.waitForProxyNotification,       None,              [self.A_B2, [IdAndAction(dealIdP, '')]]),
            (self.waitForMatchInfoNotification,   None,              [self.M_A, [IdAndAction(dealIdP,'CptyAlleged'),
                                                                                 IdAndAction(dealIdP,'CptyAllegePulled')], 'New']),
            (self.dealTransfer,                   None,              [self.M_A, dealId1, self.M_A2]),
            (self.waitForMatchInfoNotification,   None,              [self.M_A, [IdAndAction(dealId1, 'AllegeWithdrawn')]]),
            (self.waitForMatchInfoNotification,   None,              [self.M_A2, [IdAndAction(dealId1, 'Alleged')]]),
            (self.waitForMatchInfoNotification,   None,              [self.M_A2, [IdAndAction(dealIdP, 'CptyAlleged'),
                                                                                  IdAndAction(dealIdP, 'CptyAllegePulled')], 'New']),
            (self.waitForMatchInfoNotification,   None,              [self.M_A2, [IdAndAction(dealId1, 'AllegeWithdrawn')]]),
            (self.withdrawMatches,                None,              [self.M_A2, [dealId1]]),
            (self.waitForMatchInfoNotification,   None,              [self.M_A2, [IdAndAction(dealId1, 'CptyAllegeWithdrawn')], 'New'])]
        self.localTestRunner(test_steps)

    def test_MatcherMatcherWithdrawSuggestMatch(self):
        """Matcher-Matcher trade with SuggestMatch and then withdraw the suggest.

        Matcher A submits deal 1, Matcher B submits slightly different deal 2.
        A suggests that B updates his deal to match.
        A then withdraws the suggest match.
        """

        self.init()

        # We need to pre-declare the return variables to be used as they are added to the
        # list of test_steps and will then be assigned by the test_runner.
        deal = GenericContainer()
        rev_deal = GenericContainer()
        deal1 = GenericContainer()
        deal2_orig = GenericContainer()
        deal2 = GenericContainer()
        dealId1 = DealIdContainer()
        dealId2 = DealIdContainer()

        test_steps = [
            #  FUNCTION TO CALL                       RETURN VAL    PARAMETERS
            (self.loadDeal,                         deal,        [self.filename]),
            (self.loadAndReverseDeal,               rev_deal,    [self.filename]),
            (self.readdressAndMungeMatchDeal,       deal1,       [deal, self.M_A, self.M_B]),
            (self.readdressAndMungeMatchDeal,       deal2_orig,  [rev_deal, self.M_B, self.M_A]),
            (self.alterDealForNonMatching,          deal2,       [deal2_orig]),
            (self.submitNewMatchDeal,               dealId1,     [self.M_A, self.M_B, deal1]),
            (self.waitForMatchInfoNotification,     None,        [self.M_A, [IdAndAction(dealId1, 'Alleged')]]),
            (self.waitForMatchInfoNotification,     None,        [self.M_B, [IdAndAction(dealId1, 'CptyAlleged')]]),
            (self.submitNewMatchDeal,               dealId2,     [self.M_B, self.M_A, deal2]),
            (self.waitForMatchInfoNotification,     None,        [self.M_A, [IdAndAction(dealId2, 'CptyAlleged')]]),
            (self.waitForMatchInfoNotification,     None,        [self.M_B, [IdAndAction(dealId2, 'Alleged')]]),
            (self.submitSuggestMatch,               None,        [self.M_A, dealId1, dealId2]),
            (self.waitForMatchInfoNotification,     None,        [self.M_A, [IdAndAction(dealId2, 'CptyAllegeUpdated')]]),
            (self.waitForMatchInfoNotification,     None,        [self.M_A, [IdAndAction(dealId1, 'AllegeUpdated')]]),
            (self.waitForMatchInfoNotification,     None,        [self.M_B, [IdAndAction(dealId2,'AllegeUpdated')]]),
            (self.waitForMatchInfoNotification,     None,        [self.M_B, [IdAndAction(dealId1,'CptyAllegeUpdated')]]),
            (self.withdrawSuggestMatch,             None,        [self.M_A, dealId1, dealId2]),
            (self.waitForMatchInfoNotification,     None,        [self.M_A, [IdAndAction(dealId2, 'CptyAllegeUpdated')]]),
            (self.waitForMatchInfoNotification,     None,        [self.M_A, [IdAndAction(dealId1, 'AllegeUpdated')]]),
            (self.waitForMatchInfoNotification,     None,        [self.M_B, [IdAndAction(dealId2,'AllegeUpdated')]]),
            (self.waitForMatchInfoNotification,     None,        [self.M_B, [IdAndAction(dealId1,'CptyAllegeUpdated')]]),
            (self.withdrawMatches,                  None,        [self.M_A, [dealId1]]),
            (self.waitForMatchInfoNotification,     None,        [self.M_A, [IdAndAction(dealId1, "AllegeWithdrawn")]]),
            (self.waitForMatchInfoNotification,     None,        [self.M_B, [IdAndAction(dealId1, "CptyAllegeWithdrawn")]]),
            (self.withdrawMatches,                  None,        [self.M_B, [dealId2]]),
            (self.waitForMatchInfoNotification,     None,        [self.M_A, [IdAndAction(dealId2, "CptyAllegeWithdrawn")]]),
            (self.waitForMatchInfoNotification,     None,        [self.M_B, [IdAndAction(dealId2, "AllegeWithdrawn")]])]

        self.localTestRunner(test_steps)

    @disabled("Unimplemented functionality")
    def test_MatcherAffirmerWithdrawSuggestMatch(self):
        """Matcher-Affirmer trade with SuggestMatch and then withdraw the suggest.

        Matcher A submits deal 1, Affirmer B submits slightly different deal 2.
        A suggests that B updates his deal to match.
        A then withdraws the suggest match.
        """

        self.init()

        # We need to pre-declare the return variables to be used as they are added to the
        # list of test_steps and will then be assigned by the test_runner.
        deal = GenericContainer()
        rev_deal = GenericContainer()
        deal1 = GenericContainer()
        deal2_orig = GenericContainer()
        deal2 = GenericContainer()
        dealId1 = DealIdContainer()
        dealId2 = DealIdContainer()

        test_steps = [
            #  FUNCTION TO CALL                       RETURN VAL    PARAMETERS
            (self.loadDeal,                         deal,        [self.filename]),
            (self.loadAndReverseDeal,               rev_deal,    [self.filename]),
            (self.readdressAndMungeMatchDeal,       deal1,       [deal, self.M_A, self.A_B2]),
            (self.readdressAndMungeMatchDeal,       deal2_orig,  [rev_deal, self.A_B2, self.M_A]),
            (self.alterDealForNonMatching,          deal2,       [deal2_orig]),
            (self.submitNewMatchDeal,               dealId1,     [self.M_A, self.A_B2, deal1]),
            (self.waitForMatchInfoNotification,     None,        [self.M_A, [IdAndAction(dealId1, 'Alleged')]]),
            (self.waitForMatchInfoNotification,     None,        [self.A_B2, [IdAndAction(dealId1, 'CptyAlleged')]]),
            (self.submitNewMatchDeal,               dealId2,     [self.A_B2, self.M_A, deal2]),
            (self.waitForMatchInfoNotification,     None,        [self.M_A, [IdAndAction(dealId2, 'CptyAlleged')]]),
            (self.waitForMatchInfoNotification,     None,        [self.A_B2, [IdAndAction(dealId2, 'Alleged')]]),
            (self.submitSuggestMatch,               None,        [self.M_A, dealId1, dealId2]),
            (self.waitForSuggestMatchNotifications, None,        [self.M_A, [IdAndAction(dealId2, 'AllegeUpdated')]]),
            (self.waitForSuggestMatchNotifications, None,        [self.A_B2, [IdAndAction(dealId2,'CptyAllegeUpdated')]]),
            (self.withdrawSuggestMatch,             None,        [self.M_A, dealId1, dealId2]),
            (self.waitForMatchInfoNotification,     None,        [self.M_A, [IdAndAction(dealId1, 'Done'),
                                                                               IdAndAction(dealId2, 'CptyAllegeUpdated'),
                                                                               IdAndAction(dealId2, 'MatchWithdrawn')]]),
            (self.waitForMatchInfoNotification,     None,        [self.A_B2, [IdAndAction(dealId1, 'Done'),
                                                                             IdAndAction(dealId2, 'AllegeUpdated'),
                                                                             IdAndAction(dealId2, 'MatchWithdrawn')]]),
            (self.withdrawMatches,                  None,       [self.M_A, [dealId1]]),
            (self.waitForMatchInfoNotification,     None,       [self.M_A, [IdAndAction(dealId1, "AllegeWithdrawn")]]),
            (self.waitForMatchInfoNotification,     None,       [self.A_B2, [IdAndAction(dealId1, "CptyAllegeWithdrawn")]]),
            (self.withdrawMatches,                  None,       [self.A_B2, [dealId2]]),
            (self.waitForMatchInfoNotification,     None,       [self.M_A, [IdAndAction(dealId2, "CptyAllegeWithdrawn")]]),
            (self.waitForMatchInfoNotification,     None,       [self.A_B2, [IdAndAction(dealId2, "AllegeWithdrawn")]])]

        self.localTestRunner(test_steps)

    @disabled("Unimplemented functionality")
    def test_MatcherAffirmerPTEAmendment(self):
        self.init()
        deal = GenericContainer()
        deal1 = GenericContainer()
        dealId1 = DealIdContainer()
        dealIdP = DealIdContainer()
        proxySWDML = GenericContainer()
        dealSWDML = GenericContainer()
        dealSWML = GenericContainer()

        test_steps = [
            #  FUNCTION TO CALL                     RETURN VAL         PARAMETERS
            (self.loadAndReverseDeal,               deal,       [self.filename]),
            (self.readdressAndMungeMatchDeal,       deal1,      [deal, self.M_A, self.A_B]),
            (self.submitNewMatchDeal,               dealId1,    [self.M_A, self.A_B, deal1]),
            (self.waitForMatchInfoNotification,     None,       [self.M_A, [IdAndAction(dealId1, 'Alleged')], 'New-Match', dealSWML]),
            (self.waitForProxyNotification,         proxySWDML, [self.A_B, [IdAndAction(dealIdP, '')]]),
            (self.waitForMatchInfoNotification,     None,       [self.M_A, [IdAndAction(dealIdP,'CptyAllegePulled'),
                                                                            IdAndAction(dealIdP, 'CptyAlleged')], 'New']),
            (self.checkParentChildIds,              None,       [dealId1, dealSWML, dealIdP, proxySWDML]),
            (self.dealPickup,                       None,       [self.A_B, dealIdP]),
            (self.waitForMatchInfoNotification,     None,       [self.A_B, [IdAndAction(dealIdP, 'PickedUp')], 'New']),
            (self.dealAffirm,                       None,       [self.A_B, dealIdP]),
            (self.waitForMatchInfoNotification,     None,       [self.M_A, [IdAndAction(dealIdP, 'PickedUp')], 'New']),
            (self.waitForMatchInfoNotification,     None,       [self.M_A, [IdAndAction(dealIdP, 'Done')], 'New']),
            (self.waitForMatchInfoNotification,     None,       [self.M_A, [IdAndAction(dealIdP, 'Done'),
                                                                            IdAndAction(dealId1, 'AllegeUpdated'),
                                                                            IdAndAction(dealId1, 'MatchWithdrawn')], 'New']),
            (self.dealRelease,                      None,       [self.A_B, dealIdP]),
            (self.waitForReleaseNotification,       None,       [self.M_A, IdAndAction(dealIdP, 'Released'), 'New']),
            (self.waitForReleaseNotification,       dealIdP,    [self.A_B, IdAndAction(dealIdP, 'Released'), 'New']),
            # Done a complete deal now
            (self.getSWDML,                         dealSWDML,  [self.M_A, dealIdP]),
            (self.submitPTEAmendment,               dealIdP,    [self.M_A, self.A_B, dealIdP, dealSWDML, self.increaseXML]),
            (self.waitForMatchInfoNotification,     None,       [self.M_A, IdAndAction(dealId1, 'Amended-Match')]),
            (self.waitForMatchInfoNotification,     None,       [self.A_B, IdAndAction(dealId1, 'Amended-Match')])]

        self.localTestRunner(test_steps)


    @disabled("Temporarily disabled until latest changes are in")
    def test_MatcherMatcher_PTEIncrease(self):
        self.init()

        deal = DealIdContainer()
        rev_deal = DealIdContainer()
        deal1 = DealIdContainer()
        deal2_orig = DealIdContainer()
        deal2 = DealIdContainer()
        dealId1 = DealIdContainer()
        dealId2 = DealIdContainer()
        dealSWDML = GenericContainer()
        dealIdP = GenericContainer()

        test_steps = [
            # FUNCTION TO CALL                    RETURN VALUE       PARAMETERS
            (self.loadDeal,                         deal,       [self.filename]),
            (self.loadAndReverseDeal,               rev_deal,   [self.filename]),
            (self.readdressAndMungeMatchDeal,       deal1,      [deal, self.M_A, self.M_B]),
            (self.readdressAndMungeMatchDeal,       deal2,      [rev_deal, self.M_B, self.M_A]),
            #(self.dumpDeal,                         None,       [[deal1]]),
            (self.submitNewMatchDeal,               dealId1,    [self.M_A, self.M_B, deal1]),
            (self.waitForMatchInfoNotification,     None,       [self.M_A, [IdAndAction(dealId1, 'Alleged')]]),
            (self.waitForMatchInfoNotification,     None,       [self.M_B, [IdAndAction(dealId1, 'CptyAlleged')]]),
            (self.submitNewMatchDeal,               dealId2,    [self.M_B, self.M_A, deal2]),
            (self.waitForMatchInfoNotification,     None,       [self.M_A, [IdAndAction(dealId1, 'Done'),
                                                                            IdAndAction(dealId2, 'CptyAlleged'),
                                                                            IdAndAction(dealId2, 'MatchWithdrawn')]]),
            (self.waitForMatchInfoNotification,     None,       [self.M_B, [IdAndAction(dealId1, 'Done'),
                                                                            IdAndAction(dealId2, 'Alleged'),
                                                                            IdAndAction(dealId2, 'MatchWithdrawn')]]),
            (self.waitForReleaseNotification,       dealIdP,    [self.M_A, IdAndAction(dealId1, 'Released')]),
            (self.waitForReleaseNotification,       None,       [self.M_B, IdAndAction(dealId1, 'Released')]),
            (self.submitPTEAmendment,               dealIdP,    [self.M_A, self.M_B, dealIdP, dealSWDML, self.increaseXML ]),
            (self.getSWDML,                         dealSWDML,  [self.M_A, dealIdP])]

        self.localTestRunner(test_steps)

    @disabled("Temporarily disabled until latest changes are in")
    def test_MatcherMatcher_PTEDecrease(self):
        self.init()

        deal = DealIdContainer()
        rev_deal = DealIdContainer()
        deal1 = DealIdContainer()
        deal2_orig = DealIdContainer()
        deal2 = DealIdContainer()
        dealId1 = DealIdContainer()
        dealId2 = DealIdContainer()
        dealSWDML = GenericContainer()
        dealIdP = GenericContainer()

        test_steps = [
            # FUNCTION TO CALL                    RETURN VALUE       PARAMETERS
            (self.loadDeal,                         deal,       [self.filename]),
            (self.loadAndReverseDeal,               rev_deal,   [self.filename]),
            (self.readdressAndMungeMatchDeal,       deal1,      [deal, self.M_A, self.M_B]),
            (self.readdressAndMungeMatchDeal,       deal2,      [rev_deal, self.M_B, self.M_A]),
#            (self.dumpDeal,                         None,       [[deal1]]),
            (self.submitNewMatchDeal,               dealId1,    [self.M_A, self.M_B, deal1]),
            (self.waitForMatchInfoNotification,     None,       [self.M_A, [IdAndAction(dealId1, 'Alleged')]]),
            (self.waitForMatchInfoNotification,     None,       [self.M_B, [IdAndAction(dealId1, 'CptyAlleged')]]),
            (self.submitNewMatchDeal,               dealId2,    [self.M_B, self.M_A, deal2]),
            (self.waitForMatchInfoNotification,     None,       [self.M_A, [IdAndAction(dealId1, 'Done'),
                                                                            IdAndAction(dealId2, 'CptyAlleged'),
                                                                            IdAndAction(dealId2, 'MatchWithdrawn')]]),
            (self.waitForMatchInfoNotification,     None,       [self.M_B, [IdAndAction(dealId1, 'Done'),
                                                                            IdAndAction(dealId2, 'Alleged'),
                                                                            IdAndAction(dealId2, 'MatchWithdrawn')]]),
            (self.waitForReleaseNotification,       dealIdP,    [self.M_A, IdAndAction(dealId1, 'Released')]),
            (self.waitForReleaseNotification,       None,       [self.M_B, IdAndAction(dealId1, 'Released')]),
            (self.submitPTEAmendment,               dealIdP,    [self.M_A, self.M_B, dealIdP, dealSWDML, self.decreaseXML ]),
            (self.getSWDML,                         dealSWDML,  [self.M_A, dealIdP])]

        self.localTestRunner(test_steps)

    @disabled("Temporarily disabled until latest changes are in")
    def test_MatcherMatcher_PTECancellation(self):
        self.init()

        deal = DealIdContainer()
        rev_deal = DealIdContainer()
        deal1 = DealIdContainer()
        deal2_orig = DealIdContainer()
        deal2 = DealIdContainer()
        dealId1 = DealIdContainer()
        dealId2 = DealIdContainer()
        dealSWDML = GenericContainer()
        dealIdP = GenericContainer()

        test_steps = [
            # FUNCTION TO CALL                    RETURN VALUE       PARAMETERS
            (self.loadDeal,                         deal,       [self.filename]),
            (self.loadAndReverseDeal,               rev_deal,   [self.filename]),
            (self.readdressAndMungeMatchDeal,       deal1,      [deal, self.M_A, self.M_B]),
            (self.readdressAndMungeMatchDeal,       deal2,      [rev_deal, self.M_B, self.M_A]),
            #(self.dumpDeal,                         None,       [[deal1]]),
            (self.submitNewMatchDeal,               dealId1,    [self.M_A, self.M_B, deal1]),
            (self.waitForMatchInfoNotification,     None,       [self.M_A, [IdAndAction(dealId1, 'Alleged')]]),
            (self.waitForMatchInfoNotification,     None,       [self.M_B, [IdAndAction(dealId1, 'CptyAlleged')]]),
            (self.submitNewMatchDeal,               dealId2,    [self.M_B, self.M_A, deal2]),
            (self.waitForMatchInfoNotification,     None,       [self.M_A, [IdAndAction(dealId1, 'Done'),
                                                                            IdAndAction(dealId2, 'CptyAlleged'),
                                                                            IdAndAction(dealId2, 'MatchWithdrawn')]]),
            (self.waitForMatchInfoNotification,     None,       [self.M_B, [IdAndAction(dealId1, 'Done'),
                                                                            IdAndAction(dealId2, 'Alleged'),
                                                                            IdAndAction(dealId2, 'MatchWithdrawn')]]),
            (self.waitForReleaseNotification,       dealIdP,    [self.M_A, IdAndAction(dealId1, 'Released')]),
            (self.waitForReleaseNotification,       None,       [self.M_B, IdAndAction(dealId1, 'Released')]),
            (self.submitPTEAmendment,               dealIdP,    [self.M_A, self.M_B, dealIdP, dealSWDML, self.cancellationXML]),
            (self.getSWDML,                         dealSWDML,  [self.M_A, dealIdP])]


        self.localTestRunner(test_steps)


    @disabled("Temporarily disabled until latest changes are in")
    def test_MatcherMatcher_PTEExit(self):
        self.init()

        deal = DealIdContainer()
        rev_deal = DealIdContainer()
        deal1 = DealIdContainer()
        deal2_orig = DealIdContainer()
        deal2 = DealIdContainer()
        dealId1 = DealIdContainer()
        dealId2 = DealIdContainer()
        dealSWDML = GenericContainer()
        dealIdP = GenericContainer()

        test_steps = [
            # FUNCTION TO CALL                    RETURN VALUE       PARAMETERS
            (self.loadDeal,                         deal,       [self.filename]),
            (self.loadAndReverseDeal,               rev_deal,   [self.filename]),
            (self.readdressAndMungeMatchDeal,       deal1,      [deal, self.M_A, self.M_B]),
            (self.readdressAndMungeMatchDeal,       deal2,      [rev_deal, self.M_B, self.M_A]),
            #(self.dumpDeal,                         None,       [[deal1]]),
            (self.submitNewMatchDeal,               dealId1,    [self.M_A, self.M_B, deal1]),
            (self.waitForMatchInfoNotification,     None,       [self.M_A, [IdAndAction(dealId1, 'Alleged')]]),
            (self.waitForMatchInfoNotification,     None,       [self.M_B, [IdAndAction(dealId1, 'CptyAlleged')]]),
            (self.submitNewMatchDeal,               dealId2,    [self.M_B, self.M_A, deal2]),
            (self.waitForMatchInfoNotification,     None,       [self.M_A, [IdAndAction(dealId1, 'Done'),
                                                                            IdAndAction(dealId2, 'CptyAlleged'),
                                                                            IdAndAction(dealId2, 'MatchWithdrawn')]]),
            (self.waitForMatchInfoNotification,     None,       [self.M_B, [IdAndAction(dealId1, 'Done'),
                                                                            IdAndAction(dealId2, 'Alleged'),
                                                                            IdAndAction(dealId2, 'MatchWithdrawn')]]),
            (self.waitForReleaseNotification,       dealIdP,    [self.M_A, IdAndAction(dealId1, 'Released')]),
            (self.waitForReleaseNotification,       None,       [self.M_B, IdAndAction(dealId1, 'Released')]),
            (self.submitPTEAmendment,               dealIdP,    [self.M_A, self.M_B, dealIdP, dealSWDML, self.exitXML]),
            (self.getSWDML,                         dealSWDML,  [self.M_A, dealIdP])]


        self.localTestRunner(test_steps)

if __name__ == "__main__":
    PyAPITestProgram()
