import _pyscal
import pyscal
import pyapi
from pyapi.util import *
from pyapi.swxml import GetRecipientXml
import pyscal.factoryplus

import datetime

fw = pyscal.factoryplus.FactoriesWrapper()

def createEntity(sender, receiver, entityTypeName, preOverlayAttributes, postOverlayAttributes):
    """Return a pyscal entity given an entity type name and two lists of attribute
    name, value tuples representing attributes to set before and after nextButton
    """
    entity = pyscal.Entity(entityTypeName, fw.factories)

    for attr, value in preOverlayAttributes:
        entity[attr] = value
    entity.nextButton()

    # Provide defaults for attributes that are fairly predictable...
    entity['Party A'] = sender['LE']
    entity['Party B'] = receiver['LE']
    entity['Trade Date'] = datetime.date.today()

    # .. but they can be overridden if required
    for attr, value in postOverlayAttributes:
        entity[attr] = value

    return entity

def getEntitySWML(sender, receiver, entity):
    """Return SWML for a trade with chat info inserted"""
    return entity.generateSWML(sender=sender, receiver=receiver)

def submitEntityDirect(sender, receiver, entity, privateData, message):
    """Submit a pyscal entity using pyapi"""
    swml = getEntitySWML(sender, receiver, entity)

    # password defaults to username for convenience
    if 'password' not in sender:
        sender['password'] = sender['username']

    # Log in to pyapi and submit the trade
    session = APITestSession()
    session.Login(sender['username'], sender['password'])
    try:
        swdml = session.GetSWDMLfromSWML(swml)
        session.SubmitNewDirectDeal(swdml, privateData, GetRecipientXml('_0', receiver['participant'], receiver['username']), message)
    finally:
        session.Logout()

def sendTrade(sender, receiver, entityTypeName, preOverlayAttributes, postOverlayAttributes, privateData='</PrivateData>', message=""):
    """Constructs an entity using pyscal of the specified type, applying preOverlayAttributes
    before invoking 'nextButton' and postOverlayAttributes afterwards, then connects to pyapi
    to send the trade from sender to receiver.
    """
    entity = createEntity(sender, receiver, entityTypeName, preOverlayAttributes, postOverlayAttributes)

    # At this point the entity must validate
    validity = entity.validate()
    if validity != (_pyscal.ErrorSeverity.ES_NoError, []):
        raise Exception('Entity invalid: %s' % str(validity))

    submitEntityDirect(sender, receiver, entity, privateData, message)
