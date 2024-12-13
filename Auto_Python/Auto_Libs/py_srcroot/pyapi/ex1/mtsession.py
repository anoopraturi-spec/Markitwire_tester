from pyapi.util import *
from stablequeue import StableQueue
from notification import Notification
import logging
import pyapi.ex1.logger

logger = logging.getLogger(__name__)
log = logger.debug


def noOp(*args):
    pass


class KillEx(Exception):
    """Special exception type used to close down flows."""
    pass


class MTSession(APITestSession):
    """Standard pyapi sessions cannot be used by multiple threads
    symultaneously because of deadlocks in the notification
    code. MTSession is thread safe."""

    def __init__(self, *args, **kwargs):
        super(MTSession, self).__init__(*args, **kwargs)
        self.notifications = StableQueue()

    def dealStateCB(self, data):
        """The notification mechanism in the standard session causes
        deadlocks. Consider thread t1 requires notification n1, thread
        t2 requires notification n2. Say t1 calls waitFor, looks on
        the queue and finds n2. It puts n2 onto it's private saved
        queue then goes to look for another. In the mean time t2 comes
        in, does a waitFor and sees n1. It puts with onto it's local
        q. Now we have deadlock. t2 will never get a chance to see n2
        because t1 will never put it back onto the queue because it is
        waiting for n1 which t2 is keeping.

        The solution is not to remove notifications from the queue
        unless they are being consumed. Ideally we'd have a single
        notification queue and waitFor would read through this using
        an iterator. However in python iterators are just indexes so
        this cannot work with multiple threads modifying the queue at
        the same time. What we need is a collection with stable
        ordering and stable iterators. An OrderedDict using an
        incrementing count as key will give us this."""
        log("dealStateCB: for %s %s", self.userName, str(data))
        self.notifications.push(Notification(self, data))

    def waitFor(self, criteria, verbose=noOp, maxtime=100, timeout=100):
        for i in self.notifications.iterate():
            if i is None:
                self.Poll(maxtime, timeout)
                continue
            #
            # We got a valid iterator but other threads could be
            # working on the same iterator. The item it refers to is
            # not ours until we delete it from the queue. We don't
            # want to do that until we definitely know we want
            # it. Other threads could delete it before us. So try the
            # following operations.
            #
            try:
                #
                # Get the item from the queue.
                #
                ntf = self.notifications[i]
                if ntf != criteria:
                    continue
                #
                # We want it, remove it from the queue.
                #
                del self.notifications[i]
                #
                # Special case used to kill off flows.
                #
                if ntf['contractState'] == 'error':
                    raise KillEx()

                verbose(ntf)

                return ntf
            except KeyError:
                #
                # KeyError means someone else got i before us.
                #
                continue

    def popNotifications(self, maxtime, timeout, justOne=False):
        """Just pull off any old notification. Required for use with
        CompleteMess functions."""
        if len(self.notifications) == 0:
            self.Poll(maxtime, timeout)

        for i in self.notifications.iterate():
            if i is None:
                break
            n = self.notifications[i]
            del self.notifications[i]
            yield n

    def _pushNotifications(self, sequence):
        """Push stuff back onto the notification queue - required for
        CompleteMess functions."""
        with self.notifications:
            for i in sequence:
                self.notifications.push(i)


session_mgr, session_backend = SessionManager(MTSession), 'swig'

GetSession = session_mgr.get
CleanSessions = session_mgr.clear
sessions = session_mgr
