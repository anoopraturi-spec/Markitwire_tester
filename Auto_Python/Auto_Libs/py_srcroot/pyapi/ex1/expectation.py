import unittest

from pyapi.util import PyAPIError

import sys

import logging
import pyapi.ex1.logger

logger = logging.getLogger(__name__)
log = logger.debug


class Expectation(object):
    """An expectation of a set of notifications on a deal. Think of it
    as proxy to the deal version we end up with after the expected
    notifications arrive."""

    class UnexpectedNotification(AssertionError):
        """It is and error if an Expectation receives a notification
        it wasn't expecting. Exception class resulting from an
        unexpected notification. We're derived from AssertionError to
        enable use within unittest framework."""
        def __init__(self, oldDeal, expt):
            super(Expectation.UnexpectedNotification, self).__init__(
                "Deal %s, expected: %s, received: %s, %s" %
                (oldDeal, expt.criteria, expt.deal, expt.deal.notification))
            self.deal = expt.deal
            self.criteria = expt.criteria
            self.notification = expt.deal.notification

    def __init__(self, deal, *criteria, **kwargs):
        """Expectations are lazy. We defer the wait until actually requested.

        deal is the deal to wait on

        criteria is the list of notifications to wait for. These
        should be notification objects, or dictionaries.

        kwargs is a set of options on how to expect. Those not
        processed directly by Expection will be passed on to
        Deal.waitFor. For supported options see definition of
        __call__."""
        self.deal = deal
        self.criteria = list(criteria)
        self.kwargs = kwargs
        #
        # Keep track of the notifications we received.
        #
        self.received = []

    def _get(self, ntf, **kwargs):
        """Take a notifcation off the queue. Derived classes may
        specialised this to select related deals."""
        #
        # Some notifications can relate to a different target deal.
        # For instance waiting on a allocation child from a parent
        # deal or one of the related trades in a novation. The
        # notification itself knows how to make this switch. We want
        # to wait for any notification for the related deal so make a
        # vanilla version of the target notification to pass to
        # waitFor.
        #
        return self.deal.dealFromNotification(
            self.deal.sess, ntf.dealCriteria(self.deal), **kwargs)

    def __call__(self, **kwargs):
        """An expection can be thought of as a deferred method call on
        a deal. So it makes sense to define __call__ to actually
        waitFor the expected notifications and thus make the deferred
        call.

        kwargs are options about how to wait. All options are
        forwarded to Deal.waitFor."""
        #
        # Merge in these kwargs with those stored in the object.
        #
        kwargs = dict(self.kwargs, **kwargs)
        oldDeal = self.deal
        log("Expectation.__call__: expecting: %s, %s", self.deal, self.criteria)

        while len(self.criteria):
            try:
                log("%s.__call__: _get args: %s, %s", self.__class__, self.criteria[0], kwargs)
                self.deal = self._get(self.criteria[0], **kwargs)
                self.received.append(self.deal)

            except PyAPIError, ex:
                logger.error("Exception while expecting: %s %s %s",
                             self.deal, self.criteria, ex)
                raise ex

            log("Expectation._get: received: %s %s",
                self.deal, terse(self.deal.notification))

            for p in self.criteria:
                if p == self.deal.notification:
                    self.criteria.remove(p)
                    log("Expectation.__call__: consumed: %s", p)
                    break
            else:
                raise self.UnexpectedNotification(oldDeal, self)

        def version(d):
            return d.notification["majorVer"], d.notification["minorVer"]

        self.received.sort(lambda l, r: version(l) < version(r))

        return self.received[-1]

    def __getattr__(self, name):
        """Flush the expected notifications before passing method
        request to result."""
        self.deal = self()
        return getattr(self.deal, name)

    def __str__(self):
        return self().__str__()

    def expect(self, *criteria, **kwargs):
        """Compose expectations."""

        self.criteria.extend(list(criteria))
        self.kwargs.update(kwargs)

        return self


#
# For use in making reuasble expectations. The result is an
# expectation not yet bound to a deal.
#
def expect(*args, **kwargs):
    def result(d):
        return Expectation(d, *args, **kwargs)

    return result


def terse():
    fields = {'contractState', 'newState', 'minorVer', 'lh', 'dealId',
              'majorVer', 'side', 'privateVer', 'newStateStr'}

    def impl(data):
        return dict([(i, data[i]) for i in data.viewkeys() & fields])

    return impl

terse = terse()
