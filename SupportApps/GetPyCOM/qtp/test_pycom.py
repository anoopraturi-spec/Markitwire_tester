import os
import json

import pyapi_com

def test():

    reload(pyapi_com)
    utils = pyapi_com.PyapiCom()

    host = "testvip03.ldn.sw.com:9009"
    ret = utils.RegisterSession("sender", host, True)
    print 'Sender -> RegisterSession() returned: ', ret
    ret = utils.RegisterSession("receiver", host, True)
    print 'Receiver -> RegisterSession() returned: ', ret

    try:
        print 'test: Calling Connect' 

        ret = utils.CallAPIFunction("sender", "Connect",
                [("server", host),
                 ("timeout", 240),
                 ("tag", None),])
        print 'test:' , 'Connect: ', ret

        ret = utils.CallAPIFunction("receiver", "Connect",
                [("server", host),
                 ("timeout", 240),
                 ("tag", None),])
        print 'test:' , 'Connect: ', ret

        ret = utils.CallAPIFunction("sender", "Login",
                [("userID", "SWDWS042bankAdapi1"),
                 ("password", "SWDWS042bankAdapi1"),])
        print 'test:' , 'Login: ', ret

        ret = utils.CallAPIFunction("receiver", "Login",
                [("userID", "SWDWS042bankBdapi1"),
                 ("password", "SWDWS042bankBdapi1"),])
        print 'test:' , 'Login: ', ret

        swml = open(os.path.join(os.getcwd(), "qtp\irs_trade1.swdml")).read()

        swml = utils.CallUtilFunction("ReaddressDirectDeal",
                                      [("dom", swml),
                                       ("sender", "sender"),
                                       ("receiver", "receiver")])
        swml = json.loads(swml)["return_value"]

        ret = utils.CallUtilFunction("CompleteDirectDeal",
                                     [("sender", "sender"),
                                      ("receiver", "receiver"),
                                      ("dealXml", swml)])
        print 'test:' , 'CompleteDirectDeal: ', ret


    finally:
        ret = utils.CallAPIFunction("sender", "Logout", [])
        print 'test:' , 'Logout": ', ret

        ret = utils.CallAPIFunction("receiver", "Logout", [])
        print 'test:' , 'Logout": ', ret

        ret = utils.CallAPIFunction("sender", "Disconnect", [])
        print 'test:' , 'Disconnect": ', ret

        ret = utils.CallAPIFunction("receiver", "Disconnect", [])
        print 'test:' , 'Disconnect": ', ret

test()
