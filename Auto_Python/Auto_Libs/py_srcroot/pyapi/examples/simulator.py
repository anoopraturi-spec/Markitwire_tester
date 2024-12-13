"""Simulate the behaviour of an actor processing deals."""

from pyapi.util import APITestSession,APIError
from swig_pyapi import *
from pyapi.swxml import *
from pyapi.mwxml.mwSinkUpdate import *

class Session(APITestSession):

    def action(self, dvh, newState, options):
        """Try to perform an action on a deal to move it along"""
        updXml = SinkUpdate(swPrivateData(swPrivateDealSinkConfirmation=1))
        try:
            if newState in [SWDS_PendingDirectDealWithMe, SWDS_PendingBrokeredDeal]:
                print 'DealPickup'
                return self.DealPickup(dvh, "<PrivateData/>")
            elif newState == SWDS_AwaitingMyAction:
                print 'DealAffirm'
                return self.DealAffirm(dvh, "", "<PrivateData/>", "Affirmed by Deal Processor")
            elif newState == SWDS_AffirmedDeal:
                print 'DealRelease'
                dvh = self.DealUpdate(dvh, updXml)
                return self.DealRelease(dvh, "<PrivateData/>")
            elif newState == SWDS_BrokeredPickedUp:
                print 'DealAccept'
                return self.DealAccept(dvh, "<PrivateData/>")
            elif newState == SWDS_AwaitingAcknowledgement:
                print 'DealAcknowledge'
                return self.DealAcknowledge(dvh)
            else if options.uniamend:
                try:
                    print 'SinkUpdate'
                    return self.DealUpdate(dvh, updXml)
                except APIError, ex:
                    pass
        except APIError, ex:
            if ex.return_code == SWERR_HandleNotLatest:
                try:
                    dealId = self.DealGetIDVersionsAndSide(dvh)[0]
                    latestDVH = self.DealGetVersionHandle(dealId, SWS_LATESTVERSION, SWS_LATESTVERSION, SWS_MYSIDE)
                    return self.action(latestDVH, newState, options)
                except APIError, ex:
                    pass

        return dvh

    def doAction(self, dvh, state, options):
            """Perform as many actions on a deal as we can"""
            newdvh = self.action(dvh, state, options)
            while newdvh != dvh:
                dvh = newdvh
                newdvh = self.action(dvh, self.DealGetDealState(newdvh), options)

    def processNotifications(self, options):
        """Poll and act on all notifications received"""
        while options.count is None or options.count > 0:
            for n in self.notifications:
                if options.verbose:
                    print n
                self.doAction(n["dvh"], n["newState"], options)
            self.notifications = []
            self.Poll(100,100)
            if options.count is not None:
                options.count -= 1

    def processActiveDeals(self, options):
        """Progress all active deals as far as possible"""
        dealInfo = self.GetActiveDealInfo()
        dvhs = [e.text for e in EvalXPath(dealInfo, "/DealStateInfo/Deal/DealVersionHandle")]
        print 'User has %d active deals' % len(dvhs)
        for dvh in dvhs:
            self.doAction(dvh, self.DealGetDealState(dvh), options)
        print 'Completed processing active deals'

def run(options, username, password):

    session = Session()
    session.Login(username, password)

    if options.verbose:
        print session.GetMyUserInfo()

    if options.active:
        session.processActiveDeals(options)

    session.processNotifications(options)

    session.Logout()
    session.Disconnect()

if __name__ == "__main__":
    from optparse import OptionParser

    parser = OptionParser(usage='%prog [options] user [password]...', description=__doc__)
    parser.add_option('--count', dest='count')
    parser.add_option('--uniamend', dest='uniamend', action='store_true', default=False)
    parser.add_option('--active', dest='active', action='store_true', default=False)
    parser.add_option('--verbose', dest='verbose', action='store_true', default=False)
    parser.add_option('--hostname', dest='hostname')
    (options, args) = parser.parse_args()

    if options.hostname is not None:
        from os import setenv
        setenv('SW_UNIT_TEST_HOST', options.hostname)

    username = password = args[0]
    if len(args) > 1:
        password = args[1]
    run(options, username, password)
