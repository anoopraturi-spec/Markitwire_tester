import os
import json

import pyapi_com

def test():

    reload(pyapi_com)
    utils = pyapi_com.PyapiCom()

    ret = utils.RegisterSession("sender", "testvip03.ldn.sw.com:9009", True)
    print 'Sender -> RegisterSession() returned: ', ret
    ret = utils.RegisterSession("receiver", "testvip03.ldn.sw.com:9009", True)
    print 'Receiver -> RegisterSession() returned: ', ret

    try:
        ret = utils.CallAPIFunction("sender", "Connect",
                [("server", "testvip03.ldn.sw.com:9009"),
                 ("timeout", 250),
                 ("tag", None),])
        print 'Sender -> Connect() returned: ', ret

        ret = utils.CallAPIFunction("receiver", "Connect",
                [("server", "testvip03.ldn.sw.com:9009"),
                 ("timeout", 250),
                 ("tag", None),])
        print 'Receiver -> Connect() returned: ', ret

        ret = utils.CallAPIFunction("sender", "Login",
                [("userID", "SRTbankAdapi1"),
                 ("password", "SRTbankAdapi1"),])
        print 'Sender -> Login() returned: ', ret

        ret = utils.CallAPIFunction("receiver", "Login",
                [("userID", "SRTbankBdapi1"),
                 ("password", "SRTbankBdapi1"),])
        print 'Receiver -> Login() returned: ', ret              
        
        swml = open("C:\\PyCOM\\qtp\\irs_trade1.DFTEST.swdml").read()

        ret = utils.CallAPIFunction("sender", "SetCapability",
                [("capability", "ReportInfoNotifications"),
                 ("enable", 1),])
        print 'Sender -> SetCapability() returned: ', ret        

        ret = utils.CallAPIFunction("receiver", "SetCapability",
                [("capability", "ReportInfoNotifications"),
                 ("enable", 1),])
        print 'Receiver -> SetCapability() returned: ', ret
        
        #swml = utils.CallUtilFunction("ReaddressDirectDeal",
        #                              [("xml", swml),
        #                               ("sender", "sender"),
        #                               ("receiver", "receiver")])
        #print swml
        #swml = json.loads(swml)["return_value"]

        ret = utils.CallUtilFunction("CompleteDirectDeal",
                                     [("sender", "sender"),
                                      ("receiver", "receiver"),
                                      ("swdmls", swml)])
        print 'Sender -> CompleteDirectDeal() returned: ', ret        
        prettyId = str(json.loads(ret)["return_value"][0]["dealId"])

        ret = utils.CallAPIFunction("sender", "DealGetReportingStatus",
                                    [("queryXml", "<?xml version =\"1.0\"?><ReportingStatusQuery><deals><tradeId>" + prettyId + "</tradeId></deals><reportRegime>DF</reportRegime><regulator>CFTC</regulator><reportVenue>DTCC SDR</reportVenue></ReportingStatusQuery>"),
                                     ("reserved", "0"),])
        print 'Sender -> DealGetReportingStatus() returned: ', ret

        ret = utils.CallAPIFunction("sender", "DealGetReportingStatus",
                                    [("queryXml", "<?xml version =\"1.0\"?><ReportingStatusQuery><deals><tradeId>" + prettyId + "</tradeId></deals><reportRegime>ODRF</reportRegime><regulator>Rates</regulator><reportVenue>DTCC GTR</reportVenue></ReportingStatusQuery>"),
                                     ("reserved", "0"),])
        print 'Sender -> DealGetReportingStatus() returned: ', ret

        ret = utils.GetMatchingNotifications("sender",
                                    [("dealId", prettyId),
                                     ("newState", 37),
                                     ("minorVer", 5),
                                     ("privateVer", 2)])
        
    finally:
        ret = utils.CallAPIFunction("sender", "Logout", [])
        print 'Sender -> Logout() returned: ', ret

        ret = utils.CallAPIFunction("receiver", "Logout", [])
        print 'Receiver -> Logout() returned: ', ret

        ret = utils.CallAPIFunction("sender", "Disconnect", [])
        print 'Sender -> Disconnect() returned: ', ret

        ret = utils.CallAPIFunction("receiver", "Disconnect", [])
        print 'Receiver -> Disconnect() returned: ', ret

def test_pycparser():
    pass
test()
#test_pycparser()
