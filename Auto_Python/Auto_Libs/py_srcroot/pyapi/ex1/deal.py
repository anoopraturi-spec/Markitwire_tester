#! /usr/bin/env python
"""Code for actions on deals
"""

from pyapi.util import *
from swig_pyapi import SWS_LATESTVERSION, SWS_MYSIDE, SWML_RECOMMENDED, \
    SW_DEAL_STATE_INFO_1_0, SWX_DealStateInfo
from pyapi import swxml
from notifications import Pattern
from expectation import Expectation

import os
import string
import sys
import types
from contextlib import contextmanager
import traceback
import logging
import pyapi.ex1.logger

logger = logging.getLogger(__name__)
log = logger.debug


class Deal(object):
    """API functions taking DVHs conceptually are methods acting on
deals. By wrapping up a dvh and a session we can create a proxy
object for a deal. By intercepting get attr requests we can bind up
the dvh and pass calls through to the session. Now we can do stuff
like:

deal = Deal(sess, sess.SubmitNewDirectDeal(...))
deal.DealWithdraw()

What should deal refer to after this operation? The old or the new
version? Here is my reasoning for choosing the former.

1) This avoids mutating state by side effect which is undesirable in
   a language that holds objects by reference.

2) A Deal object refers to a specific version of a deal not to the
   latest version. Therefore creating a new version should not
   change the version being refered to. If we did it would make it
   impossible to use a Deal object to keep track of an old version.

3) If we really want the Deal object to be updated when we perform
   an action we can say:

   deal = deal.DealPull()

   There isn't an easy way of getting the old version back if we'd
   built this into the call mechanism.

As well as the method forwarding Deal allows construction either
from a DVH or pretty ids and provides easy conversion between the
two representations."""

    @classmethod
    def submit(cls, fun, *args, **kwargs):
        log("submit: %s, %s", args, kwargs)
        return cls(fun.im_self, fun(*args, **kwargs))

    def __init__(
        self, sess, id,
        mv=SWS_LATESTVERSION,
        pv=SWS_LATESTVERSION,
        side=SWS_MYSIDE,
        dvh=None,
        *args, **kwargs):
        """
        Requires a Session object as the first the param. If the
        second param looks like an int then it's taken to be a
        tradeId. The DVH will then be obtained lazily when required by
        calling DealGetVersionHandle. Otherwise the second param is
        taken to be a DVH and the other identifiers are obtained by
        calling DealGetIDVersionAndSide. If sess is a method then
        expect it to be a method of a session which creates a deal -
        SubmitNewDirectDeal for instance. In this case id is a tuple
        representing the args to the call.

        Alternatively the dvh, tradeId, side, major and minor versions
        may be given explicitly.
        """
        if isinstance(sess, types.MethodType):
            id = sess(*id)
            sess = sess.im_self
        self.sess = sess
        if hasattr(id, "tradeId"):
            id = id.tradeId
        if type(id) in [int, long]:
            (self.tradeId, self.mv, self.pv, self.side) = (id, mv, pv, side)
            self.dvh = dvh
        elif self.looksLikeDVH(id):
            self.tradeId, self.mv, self.pv, self.side = \
                sess.DealGetIDVersionsAndSide(id)
            self.dvh = id

    def __str__(self):
        """Get a pretty looking "informal" representation."""
        return ("%s.%s/%s<%s>-%s" %
                (self.sess.userId, self.tradeId, self.mv, self.pv, self.side))

    mgr = None

    @classmethod
    def setMgr(cls, mgr):
        """Set a function to use as a context manager when making API
        calls. This function most take a Deal object as it's
        argument"""
        cls.mgr = mgr

    @staticmethod
    def looksLikeDVH(s):
        result = isinstance(s, basestring) and len(s) == 64
        return result

    def _getId(self):
        """Abstract out the deal identifier used when making API
        calls. For dealer deals this will be the DVH but for brokers
        this will be some combination of the broker deal id and
        version. In general an id is a tuple."""
        return (self.toDVH(), )

    def _wrapAPICall(self, func, idFun, *args):
        #
        # Wrap API calls in a definable context manager. Who knows
        # what we might need this for but so far we have one that does
        # logout/login and another that automatically waits for an
        # action to become available.
        #
        # Any context manager should yield the deal to be operated
        # on. This gives an opportunity to do things like automatically
        # wait for a newer version of the deal.
        #
        with (self.mgr and self.mgr(func, args)) or NoOp(self) as deal:
            #
            # Operate on the deal returned by the context manager.
            #
            result = func(*(idFun(deal) + args))
            #
            # If result looks like a DVH make it into a Deal.
            #
            if self.looksLikeDVH(result):
                result = deal.__class__(deal.sess, result)
            return result

    def __getattr__(self, name):
        """Pass on methods to session and bind the dvh."""

        return lambda *args: self._wrapAPICall(
            getattr(self.sess, name), self.__class__._getId, *args)

    def toDVH(self):
        """Allow lazy access to DVH."""
        if self.dvh is None:
            self.dvh = self.sess.DealGetVersionHandle(
                self.tradeId, self.mv, self.pv, self.side)
            #
            # If any of the id componets are not determined look them up.
            #
            if ({SWS_LATESTVERSION, SWS_MYSIDE, None} &
                    {self.mv, self.pv, self.side}):
                self.tradeId, self.mv, self.pv, self.side = \
                    self.sess.DealGetIDVersionsAndSide(self.dvh)

        return self.dvh

    def getRelated(self, mv=None, pv=None, side=None):
        return self.__class__(
            self.sess,
            self.tradeId,
            mv=(mv or self.mv),
            pv=(pv or self.pv),
            side=(side or self.side))

    def latest(self):
        return self.getRelated(mv=SWS_LATESTVERSION, pv=SWS_LATESTVERSION)

    #
    # These API functions take a DVH but not as the second parameter.
    #
    def DealGetSWML(self, v=SWML_RECOMMENDED):
        return self.sess.DealGetSWML(v, self.toDVH())

    def DealGetSWDML(self, v=SWML_RECOMMENDED):
        return self.sess.DealGetSWDML(v, self.toDVH())

    def DealGetUnderlyingDealSWDML(self, v=SWML_RECOMMENDED):
        return self.sess.DealGetUnderlyingDealSWDML(v, self.toDVH())

    def makeCriteria(self):
        """Create notification criteria to match this deal."""
        result = {"dealId": self.tradeId}
        #
        # Only match on side if we have a real value for it.
        #
        if self.side != SWS_MYSIDE:
            result["side"] = self.side
        return result

    def waitFor(self, criteria=Pattern(), **kwargs):
        log("waitFor: criteria: %s", criteria)
        criteria = criteria.instantiate(self)
        return self.dealFromNotification(self.sess, criteria, **kwargs)

    def waitForN(self, criteria=Pattern(), n=1, *args, **kwargs):
        for _ in xrange(0, n):
            result = self.waitFor(criteria, *args, **kwargs)

        return result

    @classmethod
    def dealFromNotification(cls, sess, criteria, **kwargs):
        kwargs = dict(kwargs)

        try:
            log("dealFromNotification: %s", criteria)

            n = sess.waitFor(criteria, maxtime=10, timeout=10, **kwargs)

            result = cls(
                sess,
                n["dealId"],
                dvh=n["dvh"],
                mv=n["majorVer"],
                py=n["privateVer"],
                side=n["side"])
#            result = cls(sess, n["tradeId"], n['dvh'])
            result.notification = n

            return result
        except Exception, ex:
            log("dealFromNotification: exception: %s, criteria: %s, q: %s",
                ex, criteria, sess.notifications)
            raise

    def expect(self, *args, **kwargs):
        return Expectation(self, *args, **kwargs)

    def info(self, msg=''):
        xml = self.DealGetXML(SW_DEAL_STATE_INFO_1_0, SWX_DealStateInfo)
        print msg, xml
        sys.stdout.flush()
        return self

    def dbg(self, msg=''):
        print msg, self
        return self

    def apply(self, f, *args, **kwargs):
        """Apply a function to a deal."""
        return f(self, *args, **kwargs) or self

    def __call__(self, *args, **kwargs):
        """Syntactic sugar for apply."""
        return self.apply(*args, **kwargs)

    def sample(self, v, f=None, *args, **kwargs):
        """Call f on self and assign the result to v. v must be
        callable, either a function of a future."""
        if f is None:
            v(self)
        else:
            v(f(self, *args, **kwargs))
        return self
    #
    # Useful for semi-verbose debugging of notifications.
    #
    terse = {'newState', 'newStateStr', 'dealId', 'majorVer',
         'minorVer', 'side', 'privateVer'}


@contextmanager
def Mgr(mgr):
    """Manage the Deal.__getattr__ context manager."""
    (mgr, Deal.mgr) = (Deal.mgr, mgr)
    yield
    (mgr, Deal.mgr) = (Deal.mgr, mgr)


@contextmanager
def OutIn(d, *args, **kwargs):
    """Log the session out and back in again before an operation."""
    d.sess.Logout()
    d.sess.Login(d.sess.loginName, d.sess.loginName)
    yield d


@contextmanager
def NoOp(deal, *args):
    yield deal
