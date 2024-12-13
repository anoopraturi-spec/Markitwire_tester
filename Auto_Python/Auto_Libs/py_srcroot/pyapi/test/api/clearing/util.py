from pyapi.util import *
from pyapi.swxml import *
from pyapi.mwxml.mwSCML import *
from pyapi.mwxml.mwSinkQuery import *
from pyapi.mwxml.mwswTradeHeader import swClearingHouse
from datetime import datetime, timedelta

def GenCHRef(id, major):
    """CH Ref that this test uses - ie. we make it up but we check it later when we get it back"""
    return "Pyapi_" + str(id) + "_" + str(major) + "_"

def GenMWRef(id, major):
    """MW Ref : <id>-<major>"""
    return str(id) + "-" + str(major)

def AddClearingInfo(xml, clientClear, autoClear, clearerBic = None):
    """Set clearing tags in SWDML"""
    xml = Parse(xml)

    # create if not found
    if HasNode(xml, 'swMandatoryClearing') and not HasNode(xml, "swAutoSendForClearing"):
        xml = ImportFragmentBefore(xml, 'swMandatoryClearing', "<swAutoSendForClearing>" + ('true' if autoClear else 'false') + "</swAutoSendForClearing>", namespace='swml')
    else:
        xml = SetValue(xml, '//swml:swTradeHeader/swml:swAutoSendForClearing', 'true' if autoClear else 'false')
    xml = SetValue(xml, '//swml:swTradeHeader/swml:swClientClearing', 'true' if clientClear else 'false')

    ch = EvalXPath(xml, '//swml:swClearingHouse')
    ch = ch[0] if ch else None

    if clearerBic is not None:
        assert(clientClear)
        if ch is not None:
            # update swClearingHouse BIC in swTradeHeader
            SetValue(ch, 'partyId', clearerBic)
        else:
            # add swClearingHouse tag to swTradeHeader
            xml = ImportFragmentUnder(xml, 'swTradeHeader', swClearingHouse(clearerBic), namespace='swml')
    elif not clientClear and ch is not None:
        # remove swClearingHouse on inter-dealers deal
        ch.getparent().remove(ch)

    return xml

def PickupAndAffirm(receiver, dealId, cState, clientClear = False, clearerBic = None, sender = None):
    """Wait for, then Pickup and Affirm a deal with no changes"""
    dvh = receiver.waitFor({'dealId':dealId, 'contractState':cState,
                            'newState':swig_pyapi.SWDS_PendingDirectDealWithMe})['dvh']

    pd = PrivateData()
    if not clientClear and clearerBic is not None:
        pd.swClearingHouseId = clearerBic
    dvh = receiver.DealPickup(dvh, pd)

    if sender:
        sender.waitFor({'dealId': dealId, 'contractState': cState, 'newStateStr': 'Pending'})

    swdml = ''
    if clientClear:
        swdml = receiver.DealGetSWDML(swig_pyapi.SWML_RECOMMENDED, dvh)
        swdml = AddClearingInfo(swdml, clientClear, True, clearerBic if clientClear else None)

    dvh = receiver.DealAffirm(dvh, swdml, PrivateData(), '')
    return dvh

def QueryDealIdsByBookingState(session, pbs, range = timedelta(hours=1)):
    """Do a simple SinkQuery based on PrivateBookingState (for the last 'range' hours only)"""
    startTime = datetime.strptime(session.GetStaticData('SERVERTIME', 'Unused'), '%Y%m%d%H%M%S') - range
    qXml = SinkQuery(sqPrivateData(swPrivateBookingState=pbs), activityType='All',
                     ActivityStartDate=startTime)
    xml = session.QueryDeals(qXml)
    return [int(value) for value in GetValues(xml, '//tradeId')]

def WaitForDoneThenRelease(session, dealId):
    """Wait for a 'Done' notification, then release deal"""
    dvh = session.waitFor({'dealId':dealId, 'newState':swig_pyapi.SWDS_AffirmedDeal})['dvh']
    return session.DealRelease(dvh, PrivateData())

