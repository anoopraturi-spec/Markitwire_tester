''' This script tests the newly added functions SubmitCSV and SubmitCSVAutoMatch
'''

import os

import json
import pyapi_com

def testSubmitCSV():

    reload(pyapi_com)
    utils = pyapi_com.PyapiCom()

    host = "testvip01.ldn.sw.com:9009"
    sender = "<<Enter a username here>>"
    receiver = "<<Enter a username here>>"
    debug = False
    
    ret = utils.RegisterSession("sender", host, debug)
    print 'Sender -> RegisterSession() returned: ', ret
    ret = utils.RegisterSession("receiver", host, debug)
    print 'Receiver -> RegisterSession() returned: ', ret

    try:
        ret = utils.CallAPIFunction("sender", "Connect",
                [("server", host),
                 ("timeout", 250),
                 ("tag", None),])
        print 'Sender -> Connect() returned: ', ret

        ret = utils.CallAPIFunction("sender", "Login",
                [("userID", sender),
                 ("password", sender),])
        print 'Sender -> Login() returned: ', ret

        ret = utils.CallAPIFunction("receiver", "Connect",
                [("server", host),
                 ("timeout", 250),
                 ("tag", None),])
        print 'Receiver -> Connect() returned: ', ret
        
        ret = utils.CallAPIFunction("receiver", "Login",
                [("userID", receiver),
                 ("password", receiver),])
        print 'Receiver -> Login() returned: ', ret              

        ret = utils.SubmitCSV("sender", "receiver", "C:\\PyCOM\\qtp\\csvAutoMatch\\IRS - PreProd.csv")
        print 'Sender -> SubmitCSV() returned: ', ret
        
        ret = utils.SubmitCSVAutoMatch("sender", "receiver", "C:\\PyCOM\\qtp\\csvAutoMatch\\IRS - PreProd.csv")
        print 'Sender -> SubmitCSVAutoMatch() returned: ', ret
        
    finally:
        ret = utils.CallAPIFunction("sender", "Logout", [])
        print 'Sender -> Logout() returned: ', ret

        ret = utils.CallAPIFunction("receiver", "Logout", [])
        print 'Receiver -> Logout() returned: ', ret

        ret = utils.CallAPIFunction("sender", "Disconnect", [])
        print 'Sender -> Disconnect() returned: ', ret

        ret = utils.CallAPIFunction("receiver", "Disconnect", [])
        print 'Receiver -> Disconnect() returned: ', ret

testSubmitCSV()
