#! /usr/bin/env python

# Emulate production type activities in a way to provoke race conditions
# in the same way as we see on production

import os
import sys
import getopt
import time
from random import random, randint, sample

from swig_pyapi import *
from pyapi.util import APITestSession, APIError, PyAPITestCase
from pyapi.swxml import *

class Participant(object):
    def __init__(self, participantId):
        self.participantId = participantId
        self.users = []

    def getALegalEntity(self):
        return self.legalEntities[0]

def usage():
    print """usage:
    %s [-s server] [-t time] [-r recip] username [password]""" % sys.argv[0]
    print "-s Specify server (default localhost:9009)"
    print "-t Process for N seconds and exit (default - 30)"
    print "-r Recipient for new deals (may be specified more than once) (default none)"
    print "   In the form PartShortCode:UserLongName"

class Session(APITestSession):
    def __init__(self, host):
        APITestSession.__init__(self, host)

    def dealStateCB(self, dealData):
        try:
            #print ">>>>", dealData
            self.notifications.append(dealData)
        except:
            print "Unexpected error:" + str(sys.exc_info()[0])

    def poll(self, maxtimems, timeoutms):
        temp = self.verbose
        self.verbose = False
        self.Poll(maxtimems, timeoutms)
        self.verbose = temp

    def uniamend(self, dvh):
        elems = { "swAdditionalField sequence=\"1\"" : str(time.time()) }
        privateData = "<SinkUpdate><swPrivateData>"
        for elemName, elemValue in elems.iteritems():
            privateData += "<" + elemName + ">" + elemValue + "</"+ elemName.split(' ')[0] + ">"
        privateData += "</swPrivateData></SinkUpdate>"
        try:
            return self.DealUpdate(dvh, privateData)
        except APIError,ex:
            if ex.return_code == SWERR_ActionUnavailable and \
                ex.specifics == "You cannot amend the private data of a trade that is not assigned to a book":
                # Rejected trade
                return dvh
            elif ex.return_code == SWERR_InvalidDeal and \
                "Counterparty is required" in ex.specifics:
                # Draft trade - BUG37372
                return dvh
            raise


    def action(self, dvh, newState):
        newdvh = dvh
        try:
            if newState != SWDS_PendingDirectDealWithMe and random() < 0.1:
                dealId, maj, prov, side = self.DealGetIDVersionsAndSide(dvh)
                if prov > 0:
                    dvh = self.uniamend(dvh)

            if newState == SWDS_PendingDirectDealWithMe:
                if random() < 0.1:
                    newdvh = self.DealReject(dvh, "Don't like this")
                else:
                    newdvh = self.DealPickup(dvh, "<PrivateData/>")
            elif newState == SWDS_PendingDirectDealWithCpty:
                if random() < 0.05:
                    newdvh = self.DealWithdraw(dvh)
            elif newState == SWDS_AwaitingMyAction:
                newdvh = self.DealAffirm(dvh, "", "<PrivateData/>", "Affirmed by Deal Processor")
            elif newState == SWDS_AffirmedDeal:
                newdvh = self.DealRelease(dvh, "<PrivateData/>")

            if random() < 0.1:
                dealId, maj, prov, side = self.DealGetIDVersionsAndSide(newdvh)
                if prov > 0:
                    newdvh = self.uniamend(newdvh)
        except APIError,ex:
            if ex.return_code != SWERR_HandleNotLatest:
                raise

        return newdvh

    def submit(self, recips):
        privateData="<PrivateData/>"
        who = recips[recips.keys()[randint(0, len(recips)-1)] ]
        recipXML = GetRecipientXml("partyA", who.participantId, sample(who.users, randint(1, len(who.users))))
        tradeXml = PyAPITestCase.parseSrcFile('sample_trades/valid/swdml/3.0/SingleCurrencyInterestRateSwap/Notifications_IRS_3_0.xml.swdml.xml')

        tradeXml = ReaddressDirectDeal(tradeXml, self, who)

        return self.SubmitNewDirectDeal(tradeXml, privateData, recipXML, "")

    def process(self, duration, recips):
        startTime = time.time()
        while time.time() - startTime < duration:
            activeDeals = self.GetActiveDealIDs().split()
            for dealId in activeDeals:
                if random() < 0.3:
                    dvh = self.DealGetVersionHandle(int(dealId), SWS_LATESTVERSION, SWS_LATESTVERSION, SWS_MYSIDE)
                    newdvh = self.action(dvh, self.DealGetDealState(dvh))

            if len(recips) > 0 and random() < 1 - (len(activeDeals) / 50):
                self.submit(recips)

            for notification in self.notifications:
                print ">>>>", notification
                dvh = notification["dvh"]
                newdvh = self.action(dvh, notification["newState"])
                while newdvh != dvh:
                    dvh = newdvh
                    newdvh = self.action(dvh, self.DealGetDealState(dvh))

            self.notifications.clear()
            self.poll(100,100)

def main(host, username, password, duration, recips):

    session = Session(host)
    session.Login(username, password)

    for (pid, part) in recips.iteritems():
        legalEntityQueryXml = GetLegalEntityQueryXml(pid)
        legalEntityInfo = Parse(session.GetLegalEntities(legalEntityQueryXml))
        legalEntityElems = EvalXPath(legalEntityInfo, "//fpml:LegalEntity")
        part.legalEntities = [GetValue(leElem, "LegalEntityBIC") for leElem in legalEntityElems]

    session.process(duration, recips)

    session.Logout()
    session.Disconnect()

if __name__ == "__main__":
    try:
        opts, args = getopt.getopt(sys.argv[1:], "s:t:r:")
    except getopt.GetoptError, err:
        # print help information and exit:
        print str(err) # will print something like "option -a not recognized"
        usage()
        sys.exit(2)


    host = ""
    duration = 30
    recips = {}
    for o, a in opts:
        if o == "-s":
            host = a
        elif o == "-t":
            duration = int(a)
        elif o == "-r":
            (participantId, notused, userName) = a.partition(":")
            recips.setdefault(participantId, Participant(participantId)).users.append(userName)
        else:
            assert False, "unhandled option"
    username = password = args[0]
    if len(args) > 1:
        password = args[1]
    main(host, username, password, duration, recips)
