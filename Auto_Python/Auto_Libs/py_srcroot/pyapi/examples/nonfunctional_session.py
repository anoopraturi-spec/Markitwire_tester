"""Proof of concept module modifying APITestSession for nonfunctional testing"""

from new import instancemethod
from pyapi.util import GetSession

class AnySet(set):
    """Pseudo-set returning True for any 'x in instance' call"""
    def __contains__(self, _):
        return True

def waitForAny(self, *args, **kwargs):
    if not 'dealId' in args[0]:
        # Allow calling without specifying a particular deal
        args[0]['dealId'] = AnySet()
    return self.waitFor(*args, **kwargs)

def GetNFSession(*args, **kwargs):
    session = GetSession(*args, **kwargs)
    session.waitForAny = instancemethod(waitForAny, session, session.__class__)
    return session
