from pyapi.ex1.notifications import *
from pyapi.mwxml.mwPrivateData import PrivateData
from pyapi.ex1.mtsession import KillEx

from pyapi.swxml import ReaddressDirectDeal

from threading import Thread

import traceback
import sys


class Flow(object):
    def __init__(self, d, f):
        self.deal = d
        self.fun = f

    def run(self):
        return self.deal.apply(self.fun)

    def kill(self):
        """Call the session notify CB to wake up the potentially
        waiting flow."""
        try:
            self.deal.sess.dealStateCB(
                {"lh": self.deal.sess.lh,
                 "dvh": self.deal.toDVH(),
                 "dealId": self.deal.tradeId,
                 "side": self.deal.side,
                 "newState": -1,
                 "contractState": "error",
                 "newStateStr": "error"})
        except Exception as ex:
#            print "traceback (kill)\n%s" % traceback.format_exc()
#            print "Passing on ex: %s" % ex
            pass


def run(*flows):
    exception = {'value': None}

    def makeWrap(f):
        def wrap():
            try:
                f.run()
            except KillEx:
                return
            except Exception, ex:
#                print "flow.run ex: %s" % ex
#                print "traceback\n%s" % traceback.format_exc()
                exception['value'] = ex
                for other in flows:
                    if other == f:
                        continue
                    other.kill()
        return wrap

    threads = [Thread(target=makeWrap(f)) for f in flows]
    [t.start() for t in threads]
    [t.join() for t in threads]

    if exception['value'] is not None:
        raise exception['value']


def argsToSubmit(a, b, xml):
    return (
        ReaddressDirectDeal(xml, a, b),
        PrivateData(a),
        b.getRecipientXml('partyA'),
        '')


def originate(verbose=False):
    """Originate a direct deal."""
    return lambda deal: (
        deal.
        expect(DealSinkSent, AwaitingCptyAction, AffirmedDeal, verbose=verbose).
        DealRelease(PrivateData()).
        expect(DealSinkDone, DealSinkReleased, verbose=verbose))


def receive(pd=PrivateData(), verbose=False):
    """Receive a direct deal."""
    return lambda deal: (
        deal.
        expect(PendingDirectDealWithMe, verbose=verbose).
        DealPickup(pd).
        expect(DealSinkPickedUp, verbose=verbose).
        DealAffirm("", PrivateData(), "").
        expect(DealSinkDone, verbose=verbose).
        DealRelease(PrivateData()).
        expect(DealSinkReleased, verbose=verbose))


def euOriginate(verbose=False):
    """Originate a direct deal."""
    return lambda deal: (
        deal.
        expect(
            DealSinkSent,
            AwaitingCptyAction,
            AffirmedDeal,
            DealSinkDone,
            Released,
            DealSinkReleased,
            verbose=verbose))


def euReceive(pd=PrivateData(), verbose=False):
    """Receive a direct deal."""
    return lambda deal: (
        deal.
        expect(PendingDirectDealWithMe,
               verbose=verbose).
        DealPickup(pd).
        expect(DealSinkPickedUp,
               verbose=verbose).
        DealAffirm("", PrivateData(), "").
        expect(Released, DealSinkDone, DealSinkReleased,
               verbose=verbose))
