"""Implementation of a simple server which holds entities
on behalf of clients and provides notifications of changes.
Intended as a back-end for a web service.
"""
from __future__ import with_statement

import copy
import hashlib
import threading
import uuid
import os
import sys
import urllib
import uuid

from time import time

from functools import wraps
# pyscal
import pyscal
import pyscal.util
import pyscal.factoryplus

import _pyscal
import xml.dom.minidom

def attributeValidValues(entity, attribute, sideId=None):

    if sideId is None:
        sideId = entity.sideId

    env = _pyscal.ExpressionEnvironment(entity.entity, sideId)
    dt = entity.entity.GetAttributeDataType(attribute, sideId, True)
    return dt.GetValidValuesStrings(env)

def _trace(s):
    pass
    #print s

def trace_call(f):
    @wraps(f)
    def wrapper(*args, **kwargs):
        _trace('%s%s%s' % (f.__name__, args, kwargs))
        return f(*args, **kwargs)

    return wrapper

# entityCache is a dict of unique identifiers to entities
# that the server is holding
entityCache = {}

# snapshotCache is a dict of hashes of strings describing the
# state of entities to the strings
# When a client asks for some information about an entity,
# for example a description of a page, as well as returning
# the information (as a dict) the server also stores it in
# this "snapshot cache" keyed by a token identifying it.
# When the client later asks for an update, it passes the
# token associated with its current view back to the server
# which can then look up the old snapshot and compare it to
# the current snapshot to create a diff. This allows the
# server to support multiple clients with different current
# views of the entity.
snapshotCache = {}

# There is a special snapshot - the null snapshot, which
# is an empty dict. I suppose there's a theoretical chance
# of a collision with a real snapshot, but I'm not worried
# about that
snapshotCache["0"] = {}

# Dict of entity id to condition variable for change
# notification
condition_vars = {}

# Various things that are calculated from the PDF entity
# are cached. The cached values are flushed when the entity
# changed (for example because the value of an attribute
# gets set)
# These caches are dicts of dicts which contain hash values
# that refer to the snapshot cache, for example
# pagesCache[entityId][viewId] is the snapshot id of the dict
# describing the pages of a view of an entity.
# controlsCache[entityId][viewId][pageId] is the snapshot id
# of the dict describing the controls on a page of a view of
# an entity
viewsCache = {}
pagesCache = {}
controlsCache = {}
swmlCache = {}
validityCache = {}

def _entityChanged(entityId):
    cv = condition_vars[entityId]
    cv.acquire()
    try:
        # Forget everything we thought we knew about the entity
        for cache in (swmlCache, validityCache):
            if entityId in cache:
                del cache[entityId]

        viewsCache[entityId] = {}
        pagesCache[entityId] = {}
        controlsCache[entityId] = {}
    finally:
        # Notify anything that's been waiting for a change
        # in the entity state
        cv.notifyAll()
        cv.release()

# PDF has names with spaces and other horrible characters
# in them. To avoid imposing the burden of normalising these
# horrible symbols in all of our clients, perform normalisation
# here
# TODO: I'm not sure this is actually a good idea, it might be
# better for the client to deal with it. In that case
# normaliseName and denormaliseName are no-ops
reverseNameMap = {}
def normaliseName(name):
    #normalised = hashlib.md5(name).hexdigest()
    normalised = urllib.quote_plus(name)
    reverseNameMap[normalised] = name
    return normalised

def denormaliseName(normalised):
    return urllib.unquote_plus(normalised)
    #return reverseNameMap[normalised]

# Make access to a nested dict generic by providing
# dictGet and dictSet. This allows you to do things
# like:
"""
>>> d = {}
>>> dictSet(d, 'foo', ('a', 'b', 'c'))
>>> d
{'a': {'b': {'c': 'foo'}}}
>>> dictGet(d, ('a', 'b', 'd'))
>>> dictGet(d, ('a', 'b', 'c'))
'foo'
"""
def dictGet(d, keys):
    tmp = d
    for key in keys:
        try:
            tmp = tmp[key]
        except KeyError:
            return None
    return tmp

def dictSet(d, val, keys):
    tmp = d
    for key in keys[:-1]:
        tmp = tmp.setdefault(key, {})
    tmp[keys[-1]] = val

timings = {}
timing_runs = {}
def print_timing(func):
    def wrapper(*arg):
        t1 = time()
        res = func(*arg)
        t2 = time()
        if func.func_name not in timings:
            timings[func.func_name] = (t2-t1)
            timing_runs[func.func_name] = 1
        else:
            timings[func.func_name] += (t2-t1)
            timing_runs[func.func_name] += 1
        #print '%s took %0.3f ms' % (func.func_name, (t2-t1)*1000.0)
        return res
    return wrapper

def print_timing_summary():
    for k, v in timings.iteritems():
        print '%s run %i times avg %0.3f ms' % (k, timing_runs[k], (1000*timings[k])/timing_runs[k])

#@print_timing
def makeHash(value):
    """It's important that this is fast, but not that it's secure"""
    return hashlib.md5(str(value)).hexdigest()

def _cachedGetter(cache, getter, *keys):
    """Return a value from a cache, updating the cache if necessary.

    cache - dict implementing a cache
    getter - function which, if passed keys, gets the required value
    keys - list of keys to reference the required value
    """
    snapshot = dictGet(cache, keys)
    if snapshot is None:
        value = getter(*keys)
        snapshot = makeHash(value)
        snapshotCache[snapshot] = value
        dictSet(cache, snapshot, keys)
    return snapshot, snapshotCache[snapshot]

#@print_timing
def _diffDict(original, new):
    """Produce a description of the changes needed to morph
    one dict (of dicts) into another. The diffs are used to describe
    the changing state of entities.
    """
    diffs = {}
    for key in original:
        if key not in new:
            # Use empty dict to indicate 'deleted'
            diffs[key] = {}
        else:
            if type(original[key]) == dict:
                # Special case: if the value is itself a dict perform
                # another dict compare (this is an optimisation for
                # the common case where a subset of values in the dict
                # have changed)
                #
                # Shouldn't ever be asked to compare a dict to
                # something that's not a dict
                assert type(new[key]) == dict
                diff = _diffDict(original[key], new[key])
                if diff:
                    diffs[key] = diff
            else:
                # For non-dict values a simple comparison will do
                if original[key] != new[key]:
                    diffs[key] = new[key]
    for key in new:
        if key not in original:
            diffs[key] = new[key]
    return diffs

def _waitForDiffs(cache, getter, snapshotId, timeout, *keys):
    """Wait for a change in an entity and return the resultant diffs.

    If there is no change in the entity after timeout, return an empty
    changeset.
    """
    assert snapshotId is not None
    entityId = keys[0]
    cv = condition_vars[entityId]
    cv.acquire()
    if snapshotId == dictGet(cache, keys):
        cv.wait(timeout)
    try:
        _trace('escaped from cv wait')
        t0 = time()
        newSnapshotId, value = _cachedGetter(cache, getter, *keys)
        assert newSnapshotId is not None
        t1 = time()
        diffs = _diffDict(snapshotCache[snapshotId], value)
        return str(newSnapshotId), diffs
    finally:
        cv.release()

def applyOverlays(entityId):
    entityCache[entityId].nextButton()
    _entityChanged(entityId)

def nextButton(entityId):
    return applyOverlays(entityId)

def getNewUUID():
    return uuid.uuid1().hex

nextEntityId = 0
def getNewIncrementingID():
    global nextEntityId
    nextEntityId = nextEntityId + 1
    return str(nextEntityId)

fw = pyscal.factoryplus.FactoriesWrapper()
factories = fw.factories
pyscal.static_data.setCurrentUser(fw)

def registerEntity(entity):
    #entityId = getNewUUID()
    entityId = getNewIncrementingID()
    entityCache[entityId] = entity
    condition_vars[entityId] = threading.Condition()
    _entityChanged(entityId) # Just in case
    return entityId

def setUsername(username):
    pyscal.util.username = _pyscal.UserName(username)

def createEntity(entityTypeName, factories=factories):
    trans = _pyscal.ComnTransaction(_pyscal.DBTM_READONLY)
    return registerEntity(pyscal.Entity(entityTypeName, factories))

class AddressBook(object):
    """Wrapper around API address book"""

    def __init__(self, session):
        self.session = session
        self.addressBook = _pyscal._sw_api_AddressBookWrapper(session)

    def addParticipantToAddressBook(self, participantId, shortName,
                                    longName, description):
        participantInfo = _pyscal._sw_user_PartyInfo(
                _pyscal.RT_PARTICIPANT,
                _pyscal.TIT_NA, _pyscal.GroupId(participantId),
                shortName, longName, description,
                _pyscal.GroupId(participantId)
                )
        self.addressBook.AddParticipant(participantInfo)

    def addRecipientToAddressBook(self, participantId, recipientId,
                                  shortName, longName, description):
        recipientInfo = _pyscal._sw_user_PartyInfo(
                _pyscal.RT_USER,
                _pyscal.TIT_AI,
                _pyscal.UserId(recipientId),
                shortName, longName, description,
                _pyscal.GroupId(participantId)
                )
        self.addressBook.AddRecipient(_pyscal.GroupId(participantId), recipientInfo)

    def addToAddressBook(self, participantPid, participantShortName, usernames):
        self.addParticipantToAddressBook(participantPid, participantShortName,
                    "this string is irrelevant", "This is also irrelevant")
        userIds = []
        for username in usernames:
            userId = uuid.uuid1().hex
            userIds.append(userId)
            self.addRecipientToAddressBook(participantPid, userId,
                participantShortName, username, "User description - irrelevant")
        return participantPid, userIds

g_mock_api_session = _pyscal._sw_api_NewMockSession()
g_mock_api_session.SetEntityFactory(factories.entityFactory)

addressBook = AddressBook(g_mock_api_session)

def parseRecipientXml(recipientXml):
    """Return map of short name to user id from recipient xml"""
    dom = xml.dom.minidom.parseString(recipientXml)
    retval = {}
    participantElem = dom.documentElement.getElementsByTagName('ParticipantId')[0]
    participantId = str(participantElem.firstChild.nodeValue)
    retval[participantId] = []
    for userIdElem in dom.documentElement.getElementsByTagName('UserId'):
        userId = str(userIdElem.firstChild.nodeValue)
        retval[participantId].append(userId)
    return retval

def getPartyNameBicMap(swdml):
    """Return a map of short (party) name to bic from swdml"""
    dom = xml.dom.minidom.parseString(swdml)
    partyElems = dom.documentElement.getElementsByTagName('party')
    retval = {}
    for partyElem in partyElems:
        partyIdElem, partyNameElem = [partyElem.getElementsByTagName(name)[0] for name in 'partyId', 'partyName']
        partyId, partyName = [elem.firstChild.nodeValue for elem in partyIdElem, partyNameElem]
        retval[partyName] = partyId
    return retval

participantIdFromBic = None
def getParticipantIdFromBic(bic):
    """Return the participant id for a BIC (from Global Data)"""
    global participantIdFromBic
    if participantIdFromBic is None:
        globalData = pyscal.Entity('Global Data', factories)
        participantIdFromBic = {}
        legalEntitiesList = globalData.entityType.FindList('Legal Entities', True)
        for val in legalEntitiesList.Values:
            participantIdFromBic[val.GetName()] = str(val.GetParticipant())
    return participantIdFromBic[bic]

def createEntityFromSwdml(swdml, recipientXml, privateData, messageText=''):

    # We're using the API code to do something it was never designed to do.
    # In order to make this work we need to introspect the request data
    # and fool the API code into thinking that the recipients specified
    # therein really exist. That's what this bit of code does...
    participantInfo = parseRecipientXml(recipientXml)
    partyNameBicMap = getPartyNameBicMap(swdml)
    for participantShortName, users in participantInfo.iteritems():
        bic = str(partyNameBicMap[participantShortName])
        participantId = getParticipantIdFromBic(bic)
        addressBook.addToAddressBook(participantId, participantShortName, users)

    entity = _pyscal._sw_api_SubmitNewDeal(addressBook.session, swdml, privateData, recipientXml, messageText, _pyscal.SWDT_New)
    return registerEntity(pyscal.Entity(entity, factories))

#@print_timing
def _getControl(control, entity, env, rowHeights, rect):
    controlType = control.GetControlType()
    name = normaliseName(control.GetName())

    # Get the control's rect as a string which is easy for
    # a client to digest: "left,top,right,bottom"
    #@print_timing
    def rectToString(rect):
        return '%i,%i,%i,%i' % (rect.m_left, rect.m_top, rect.m_right, rect.m_bottom)
    control.GetRect(env, rowHeights, rect)

    # Simple properties that all controls have
    retval = {
        'prompt': str(control.GetPrompt(env)),
        'rect': rectToString(rect),
        'type': str(controlType),
        'shown': control.IsShownFor(env),
        }

    # Bound controls have extra properties
    boundControl = _pyscal.ControlDefToBoundControlDef(control)
    if boundControl:

        attributeName = boundControl.GetAttributeName()

        data_type = entity.entityType.FindAttribute(attributeName)
        if data_type is None:
            return None

        retval['vtype'] = str(data_type.GetTypeTag())

        attribute_id = data_type.GetAttrId()

        value = entity.entity.GetAttributeAsString(attribute_id, entity.sideId, "", -1, _pyscal.std_locale(), _pyscal.FPV_InAnyMajorVersion)
        if value is None:
            # Sending None doesn't work very well
            value = ""
        else:
            value = str(value)
        retval['val'] = value

        # Readonlyness
        retval['readonly'] = control.IsReadOnly() or not boundControl.IsEnabledFor(env)

        # Prompt rect
        control.GetPromptRect(env, rowHeights, rect)
        retval['prect'] = rectToString(rect)

        # Validity
        validation = _pyscal.FieldValidation(env, data_type, entity.sideId, attribute_id, -1, _pyscal.ML_SendReference)
        validity = validation.GetResult()
        messages = validation.GetMessages('\n', '').splitlines()
        retval['validity'] = validity.name
        retval['messages'] = [message.encode('utf-8') for message in messages]

        # Mandatoriness
        retval['mandatory'] = data_type.IsMandatoryIn(env, _pyscal.ML_SendReference)

        # Tab order
        retval['taborder'] = control.GetTabOrder()

        # Comboboxes need a list of valid values
        if controlType == _pyscal.CT_ComboBox:

            # Don't calculate list of values for controls that aren't shown
            # because it's really expensive
            if retval['shown']:

                comboControl = _pyscal.ControlDefToComboboxDef(control)
                assert comboControl

                def filterComboValue(value):
                    return comboControl.PassesFilter(entity.entity, entity.sideId, attribute_id, value)

                # Unfortunately the code here replicates a bunch of logic in
                # pdv lib (which is also coded seperately in pdh lib). Ideally
                # it'd be refactored and shared but it's a pretty messy job
                # so I've gone for the low risk approach for now
                if comboControl.HasValues():
                    # 'values' attached to the control
                    values = [v for v in comboControl.GetValues(env) if filterComboValue(v)]
                else:
                    # 'values' attached to the attribute
                    values = []
                    env = _pyscal.ExpressionEnvironment(entity.entity, entity.sideId)
                    dt = entity.entity.GetAttributeDataType(attributeName, entity.sideId, True)
                    vv_wrapper = _pyscal._pyscal_ValidValuesWrapper(dt, env)
                    for i in range(vv_wrapper.Size()):
                        v = vv_wrapper.Get(i).GetValue()
                        if filterComboValue(v):
                            values.append(v)

                retval['values'] = values

    return name, retval

# Non-cached getter functions. These get called on a cache miss
#
#@print_timing
def _getControls(entityId, view, page):
    """Return a dict representing the current view of the page
    according to PDF.
    """
    entity = entityCache[entityId]
    env = _pyscal.ExpressionEnvironment(entity.entity, entity.sideId)
    page = entity.entityType.FindViewDef(view).FindPage(denormaliseName(page))
    rowHeights = _pyscal.std_vector_int()
    page.GetRowHeights(env, rowHeights)
    rect = _pyscal.ViewRect()
    controls = {}
    for control in page.Controls:
        x = _getControl(control, entity, env, rowHeights, rect)
        if x is not None:
            name, d = x
            controls[name] = d
    return controls

def _getPages(entityId, view):
    pages = {}
    entity = entityCache[entityId]
    env = _pyscal.ExpressionEnvironment(entity.entity, entity.sideId)
    for page in entity.entityType.FindViewDef(view).Pages:
        pages[normaliseName(page.GetName())] = {
            'label': page.GetLabel(),
            'shown': page.IsShownFor(env),
            'seqno': page.GetSequenceNo(),
            }
    return pages

@print_timing
def _getView(entityId, view):
    """Same as _getPages but with controls for each
    page embedded allowing clients to have a single
    diffs request per entity (view)
    """
    pages = {}
    entity = entityCache[entityId]
    env = _pyscal.ExpressionEnvironment(entity.entity, entity.sideId)
    for page in entity.entityType.FindViewDef(view).Pages:
        pageid = normaliseName(page.GetName())
        pages[pageid] = {
            'label': page.GetLabel(),
            'shown': page.IsShownFor(env),
            'seqno': page.GetSequenceNo(),
            'controls': _getControls(entityId, view, pageid),
            }
    return pages

def _getSwml(entityId, destdir):
    entity = entityCache[entityId]
    entity.entity.SetState(_pyscal.EntityState(_pyscal.ES_Transient), True)
    return entity.generateSWML()

def _getValidity(entityId):
    return entityCache[entityId].validate()[1]

def getControlDiffs(entityId, view, page, snapshotId, timeout):
    snapshot, diffs = _waitForDiffs(controlsCache, _getControls, snapshotId, int(timeout), entityId, view, page)
    return snapshot, diffs

def getPageDiffs(entityId, view, snapshotHash, timeout):
    snapshot, diffs = _waitForDiffs(pagesCache, _getPages, snapshotHash, int(timeout), entityId, view)
    return snapshot, diffs

def getViewDiffs(entityId, view, snapshotHash, timeout):
    return _waitForDiffs(viewsCache, _getView, snapshotHash, int(timeout), entityId, view)

def getSnapshotDiffs(snapshot1, snapshot2):
    """Return the diffs required to get from snapshot1 to snapshot 2"""
    # TODO: Handle case where either snapshot doesn't exist in the cache
    return _diffDict(snapshotCache[snapshot1], snapshotCache[snapshot2])

def getSwml(entityId):
    return _cachedGetter(swmlCache, _getSwml, entityId, None)

def getSwdml(entityId):
    ss, swml = getSwml(entityId)
    return _pyscal._sw_api_GetSWDMLfromSWML(swml, g_mock_api_session)

def getValidity(entityId):
    return _cachedGetter(validityCache, _getValidity, entityId)

def listEntities():
    return entityCache.keys()

#@print_timing
def getCurrentViewSnapshot(entityId, view):
    return _cachedGetter(viewsCache, _getView, entityId, view)[0]

def getCurrentControlsSnapshot(entityId, view, page):
    return _cachedGetter(controlsCache, _getControls, entityId, view, page)[0]

def getCurrentPagesSnapshot(entityId, view):
    return _cachedGetter(pagesCache, _getPages, entityId, view)[0]

# Entity mutators
#
#@print_timing
def postViewChange(entityId, view, page, control, value, snapshot):
    """Same as postChange except that snapshot is interpreted
    as a view snapshot (from getViewDiffs) rather than a controls
    snapshot"""

    current = copy.deepcopy(snapshotCache[snapshot])
    current[page]['controls'][control]['val'] = str(value)
    newSnapshot = makeHash(current)
    snapshotCache[newSnapshot] = current
    _changeEntity(entityId, view, page, control, value)

    return newSnapshot, getCurrentViewSnapshot(entityId, view)

#@print_timing
def postPageChange(entityId, view, page, control, value, snapshot):
    """A bit like setAttribute but takes control names rather
    than PDF attribute names thus allowing the client to remain
    relatively dumb.
    """

    def fast_deep_copy(d):
        """copy.deepcopy is really slow, optimise for our special case"""
        retval = dict().fromkeys(d)
        for k, v in d.iteritems():
            retval[k] = v.copy()
        return retval

    current = fast_deep_copy(snapshotCache[snapshot])
    current[control]['val'] = str(value)
    newSnapshot = makeHash(current)
    snapshotCache[newSnapshot] = current

    _changeEntity(entityId, view, page, control, value)

    return newSnapshot, getCurrentControlsSnapshot(entityId, view, page), getCurrentPagesSnapshot(entityId, view)

def _changeEntity(entityId, view, page, control, value):
    entity = entityCache[entityId]
    control = entity.entityType.FindViewDef(view).FindPage(denormaliseName(page)).FindControl(denormaliseName(control))
    boundControl = _pyscal.ControlDefToBoundControlDef(control)
    if boundControl:
        entity[boundControl.GetAttributeName()] = value
        _entityChanged(entityId)
    else:
        trace('WARNING: postChange failed to find a bound control')

def setAttribute(entityId, attributeName, value):
    entityCache[entityId][attributeName] = value
