"""Wrappers for pdf objects.

Note that this module is generally not referenced directly, but through pyscal/__init__.py
"""

import _pyscal
from pyscal import util
import datetime
import glob
import new
import os
import re
import sys
import time

class ArrayWrapper(object):
    """Wrap a pooscal attribute which is an array. """
    def __init__(self, entity, name, value):
        self.entity = entity
        self.name = name
        self.value = value

    def __contains__(self, y):
        for x in self:
            if x == y:
                return True
        return False

    def __eq__(self, y):
        l = len(self)
        if l != len(y):
            return False

        for i in xrange(l):
            if self[i] != y[i]:
                return False

        return True

    def __adjustIndex(self, i):
        if i < 0:
            i = self.value.GetSize() + i
        if i < 0 or i >= self.value.GetSize():
            raise IndexError()
        return i

    def __getitem__(self, i):
        i = self.__adjustIndex(i)
        return toPython(self.value[i])

    def __setitem__(self, i, v):
        self.entity.setAttribute(self.name, v, self.__adjustIndex(i))

    def __iter__(self):
        for i in xrange(len(self)):
            yield toPython(self.value[i])

    def __len__(self):
        return self.value.GetSize()

    def __repr__(self):
        return '(ArrayWrapper(<entity>, ' + self.toList().__repr__() + ')'

    def __str__(self):
        return self.__repr__()

    def toList(self):
        return list(self)


class EntityWrapper(object):

    def __init__( self, entity, factories, userName=None, groupId=None, sideId=None):
        """Wrap an entity.

        Pass in the factories as well because get a core dump if we don't.
        This is because the objects get removed if we lose all references
        """
        sideId = _pyscal.SideIdType('')
        participantId = _pyscal.GroupId('')

        self.factories = factories
        if type(entity) == str:
            # FIXME: Get user and group from static
            entity = self.factories.entityFactory.CreateNewEntity(entity,
                userName or self.factories.entityFactory.GetCurrentUserName() or _pyscal.UserName('onb_swdml_send_1'),
                groupId or self.factories.entityFactory.GetCurrentParticipant() or _pyscal.GroupId('5628AE0601BC6FEFE0440003BA4739A3'),
                sideId or _pyscal.SideIdType("3"*32))

        self.entity = entity
        self.entityFactory = self.factories.entityFactory
        self.typeFactory = self.factories.typeFactory
        # Make the entity type functions available as self methods
        def closure(name):
            function = lambda *args: self.callFunction(name, *args)
            function.__name__ = name
            return function

        for f in self.entityType.GetFunctionNames():
            assert not hasattr(self, f)
            setattr(self, f, closure(f))

        self.defaultEnv = None

    # Properties are more pythonic than getters and setters
    entityType = property(fget=lambda self: self.entity.entityType)
    applicationId = property(fget=lambda self: None if self.entity.GetApplicationId().IsNull() else self.entity.GetApplicationId().GetValue(),
        fset=lambda self, id_: _pyscal.pdf_entity_SetApplicationId(self.entity, id_))
    entityId = property(fget=lambda self: self.entity.entityId)
    versionId = property(fget=lambda self: self.entity.versionId)
    sideId = property(fget=lambda self: self.entity.GetSideId())
    majorVersion = property(fget=lambda self: self.entity.GetMajorVersionNo())
    minorVersion = property(fget=lambda self: None if self.entity.GetMinorVersionNo().IsNull() else self.entity.GetMinorVersionNo().GetValue(),
        fset=lambda self, version: self.entity.SetMinorVersionNo(version))

    compoundTypeName = property(fget=lambda self: self.entityType.GetCompoundName().GetNameString())
    selectionDescription = property(fget=lambda self: self.entityType.GetSelectionDescription(self.entity))

    def setXMLExpressionEnvironment(self, xml):
        parser = _pyscal._sw_xml_XercesParser()
        self.xmlExpressionTag = parser.Parse(xml, "", "") # Need to keep alive
        self.defaultEnv = _pyscal._sw_api_XMLExpressionEnvironment(self.entity, self.sideId, self.xmlExpressionTag)

    def setAttributes(self, attr):
        """Set template attributes. Because order might be important this
        function will accept a dict or a list of tuple key,value pairs """
        try:
            attr = zip(attr, attr.values())
        except AttributeError:
            pass
        for key,value in attr:
            self[key] = value

    def save(self):
        """ Mark the entity as saved and therefore immutable. This also populates
            the entity header with the sides of the deal. """
        if self.entity.GetMinorVersionNo().IsNull():
            latest = self.entityFactory.GetVersionId(self.entityId, self.versionId, self.entity.GetMajorVersionNo(), 0, None)
            assert not latest.empty()
            latest = self.entityFactory.FindInCache(latest)
            assert latest is not None
            self.entity.SetMinorVersionNo(latest.GetMinorVersionNo().GetValue() + 1)

        if self.entity.GetState().GetValue() == _pyscal.ES_Unsaved:
            for state in (_pyscal.ES_Saving, _pyscal.ES_Uncommitted, _pyscal.ES_Saved):
                self.entity.SetState(_pyscal.EntityState(state), True)

    def purge(self):
        self.entityFactory.PurgeEntity(self.entityId)

    def callFunction(self, fnName, *args):
        """Call a pooscal function"""
        argstring = ', '.join([pooscalFmt(arg, quote=True) for arg in args])
        return self.evaluate('%s(%s)' % (fnName, argstring))

    def nextButton(self):
        """Implements pressing 'Next' to create an entity"""
        userName = self.entityFactory.GetCurrentUserName()
        participantId = _pyscal.GroupId('') # self.GetId().GetParticipant()
        #if participantId == None:
        #    participantId = self.entityFactory.GetCurrentParticipant() or groupId
        sideId = _pyscal.SideIdType('') # self.sideId

        # Create a new entity type by calling ApplyOverlays on the proto-entity
        newEntityType = self.entityType.ApplyOverlays(self.entity)

        # Create another entity of the new type and make it editable
        newEntity = self.entityFactory.CreateNewEntity(newEntityType.GetNameString(), userName, participantId, sideId)
        newEntity.SetEditableAttributes(_pyscal.EA_All)

        # Copy the template parameters from the proto-entity to the newly created one.
        newEntity.CopyTemplateParametersFrom(self.entity, False)
        self.entity = newEntity

    def duplicate(self):
        """Return a duplicate of the entity.

        Perform the operation that happens when you create a "duplicate" from
        the tc client
        """
        duplicate = self.entityFactory.CreateDuplicateEntity(
                self.entityType.GetCompoundName().GetRootName().GetNameString(),
                self.entityFactory.GetCurrentUserName(),
                self.entity,
                self.sideId,
                False,
                "Duplicate")
        return EntityWrapper(duplicate, self.factories)

    def evaluateRule(self, rulebase, ruleName, side=_pyscal.EvalThisSide):
        """Run an individual clearing rule against this side (unless
        specified) and return the error messages."""
        messages = self.entity.EvaluateRule(self.sideId,
                                            rulebase,
                                            ruleName,
                                            side,
                                            self.versionId)
        return (messages == '', messages)

    def checkClearingRules(self, rulebase, side=_pyscal.EvalThisSide, **kwargs):
        """Run the clearing rules against this side (unless specified)
        and return the error messages.
        kwargs = overridding attribute, value pairs"""
        messages = self.entity.CheckClearingRules(self.sideId,
                                                  rulebase,
                                                  side,
                                                  self.versionId,
                                                 **kwargs)
        return (messages == '', messages)

    def createNewMajorVersion(self):
        """ Return a major version of an entity. """
        self.save()
        entity = self.entity.CreateNewMajorVersion(
               self.entityFactory.GetCurrentUserName(),
               self.sideId,
               False)
        return EntityWrapper(entity, self.factories)

    def createNewMinorVersion(self, username, sideAttribute):
        self.save()
        entity = self.entity.entityFactory.CreateNewMinorVersion(
            self.entity,
            username,
            _pyscal.SideIdType(self[sideAttribute]))
        return EntityWrapper(entity, self.factories)

    def recalculateVolatile(self):
        """ Recalculate volatile attributes. """
        self.entity.RecalculateVolatile()
        return

    def setEditableAttributes(self, value):
        """ Set the editable attributes (EA_None, EA_Unilateral, EA_All)"""
        self.entity.SetEditableAttributes(value)
        return

    def checkAttributeExists(self, attribute):
        if not self.entity.HasAttribute(attribute, self.sideId):
            raise KeyError(attribute)

    def __getitem__(self, attribute):
        """Get an attribute value from an entity.

        Note, we only get the attribute value from the entity, not the
        more complex attribute with its properties etc..
        """
        self.checkAttributeExists(attribute)
        val = self.entity.GetAttributeAsValue(attribute, self.sideId, _pyscal.TT_String, -1)
        if val.IsArray():
            return ArrayWrapper(self, attribute, val)
        return toPython(val)

    def setAttribute(self, attribute, value, index):
        """Set the value of an attribute."""
        self.checkAttributeExists(attribute)
        if isinstance(value, EntityWrapper) and self.entityType.FindAttribute(attribute).GetTypeTag() == _pyscal.TT_Link:
            # Allow links to be set by passing in the entity to link to
            value = str(value.versionId)
        self.entity.SetAttribute(attribute, pooscalFmt(value, quote=False), index)

    def __setitem__(self, attribute, value):
        return self.setAttribute(attribute, value, -1)

    def isValid(self):
        return self.validate() == (_pyscal.ErrorSeverity.ES_NoError, [])

    def validate(self, viewName=None, editableAttributes=_pyscal.EA_All, mandatoryLevel=_pyscal.ML_SendReference, attribute=None):
        """Return (result code, messages) from validation"""
        env = _pyscal.ExpressionEnvironment(self.entity, self.sideId)
        if viewName is not None:
            validation = _pyscal.EntityValidation(env, viewName, editableAttributes, mandatoryLevel)
        elif attribute is not None:
            dt = self.entity.GetAttributeDataType(attribute, self.sideId, True)
            validation = _pyscal.FieldValidation(env, dt, self.sideId, attribute, -1, mandatoryLevel)
        else:
            validation = _pyscal.EntityValidation(env, editableAttributes, mandatoryLevel)
        result = validation.GetResult()
        msgs = [util.normaliseErrorMessage(msg) for msg in validation.GetMessages('\n', '').splitlines()]
        return result, msgs

    def validateAttribute(self, attribute, mandatoryLevel=_pyscal.ML_SendReference):
        """Return (result code, messages) from validation of attribute"""
        return self.validate(mandatoryLevel=_pyscal.ML_SendReference, attribute=attribute)

    def errors(self, attribute = None, severity = _pyscal.ES_Error):
        """Get a list of errors associated with an entity.

        Optionally, just return the errors associated with a particular
        attribute.

        severity is the maximum severity amongst all the errors in the
        message. This needs working on and is only here at the moment
        to allow unit testing where testing for a warning instead of an outright
        error.
        """
        if attribute:
            result, messages = self.validateAttribute(attribute)
            if messages:
                assert(severity == result)
        else:
            _, messages = self.validate()
        return messages

    def getAttributeDataType(self, attribute):
        return self.entity.GetAttributeDataType(attribute, self.sideId, True)

    def isRelevant(self, attribute):
        """True if named attribute is relevant.

        It's a right faff to check if an attribute is actually going to be viewed (see BoundControlDef::IsShownFor) since have to check if:
        1. the attribute is relevant
        2. if the view has properties such as showIrrelevant which make a nonsense of relevance.

        It's all just too painful, so we ignore the view level aspect and restrict ourselves to looking at relevance.
        """
        env = _pyscal.ExpressionEnvironment(self.entity, self.sideId)
        return self.getAttributeDataType(attribute).IsRelevantIn(env)

    def isMandatory(self, attribute, mandatoryLevel=_pyscal.ML_SendReference):
        """True if named attribute is mandatory. """
        env = _pyscal.ExpressionEnvironment(self.entity, self.sideId)
        return self.getAttributeDataType(attribute).IsMandatoryIn(env, mandatoryLevel)

    def isEnabled(self, attribute):
        env = _pyscal.ExpressionEnvironment(self.entity, self.sideId)
        return self.getAttributeDataType(attribute).IsEnabledIn(env)

    def evaluate(self, expression, env=None, convert=True):
        """Evaluate a pooscal expression in the context of current entity."""
        if env is not None:
            val = _pyscal.Expression(expression).AsValue(env)
        elif self.defaultEnv:
            val = _pyscal.Expression(expression).AsValue(self.defaultEnv)
        else:
            val = _pyscal.EvaluateableExpression(self.entityType, expression).AsValue(self.entity, self.sideId)
        if not convert:
            return val
        if val.IsArray():
            return [toPython(val[i]) for i in range(val.GetSize())]
        else:
            return toPython(val)

    def dump(self, ostream=sys.stdout, sort=True):
        """Write an entity dump to ostream.

        An entity dump consists of the list of all of the attributes in
        a readable format.
        """
        attributeIds = list(self.entity.AllAttributeIds())
        if sort:
            attributeIds.sort(lambda lhs, rhs: cmp(lhs.GetName(), rhs.GetName()))
        for attributeId in attributeIds:
            vc = self.entity.GetAttributeValueCount(attributeId, self.sideId)
            values = [self.entity.GetAttributeAsString(attributeId, self.sideId, "", i, _pyscal.std_locale(), _pyscal.FPV_InAnyMajorVersion) for i in range(vc)]
            ostream.write('\t%s[%s] %i values: (%s)\n'%(
                attributeId.GetName(),
                self.entity.GetAttributeDataType(attributeId, self.sideId, True).GetTypeTag(),
                vc,
                ', '.join(values)))

    def getValidValuesForAttribute(self, attribute_name):
        """Return a list of valid values for the attribute"""
        env = _pyscal.ExpressionEnvironment(self.entity, self.sideId)
        attribute = self.entityType.FindAttribute(attribute_name)
        if attribute is None:
            raise Exception('No attribute "%s" in entity type %s' % (attribute_name, self.compoundTypeName))
        return attribute.GetValidValuesStrings(env)

    def backloadAndNovate(self, originatorSide, user, outgoingPid, remainingPid, incomingPid):

        self.save()
        context = _pyscal.Context(self.entityFactory, self.compoundTypeName)
        link = _pyscal.Link(self.versionId, self.sideId)
        _pyscal.BackloadNovateDeal(context, link, self.entity, originatorSide,
                                   user, outgoingPid, remainingPid, incomingPid)
        ent = EntityWrapper(context.GetActiveEntity(), self.factories)
        ent.context = context # Don't let the context go out of scope and purge the active entity
        return self, ent

    def createNovationConfirmation(self, sideId=None, factories=None):
        if sideId is None:
            sideId = self.sideId
        if factories is None:
            factories = self.factories
        env = _pyscal.ExpressionEnvironment(self.entity, sideId)
        conf_type = self.entityType.GetNovationType(env)
        return self.__class__(conf_type, factories, sideId=sideId)

    def novate(self, incomingUsername, incomingParticipantId, novationConfirmation, factories=None):
        if factories is None:
            factories = self.factories
        self.save()
        new_trade = factories.entityFactory.CreateNovatedEntity(incomingUsername, incomingParticipantId, novationConfirmation.entity, self.entity, _pyscal.NIR_Transferor)
        return EntityWrapper(new_trade, factories)

    def _getChat(self, sidesAndStates, chatId):
        """Return an empty chat object for use with the entity

        The value of chatId isn't really important, it's just a GUID"""
        chat = _pyscal._sw_swl2_SWMLChat(_pyscal._sw_chat_ChatEntity())
        for sideId, states in sidesAndStates:
            sideId = _pyscal.SideIdType(sideId)
            chatMemberEntity = _pyscal._sw_chat_ChatMemberEntity()
            chatSide = _pyscal._sw_swl2_SWMLChatSide()
            chatSide.AddMember(chatMemberEntity)
            chatSide.m_entitySideId = sideId
            for state in states:
                chatSide.AddState(state)
            chat.AddSide(chatSide)
        chat.m_chatId = _pyscal._sw_chat_ChatIdType(chatId)
        return chat

    def getChat(self, sides=('Originator', 'Recipient'), chatId=32*"1"):
        """Return an empty chat object for use with the entity

        The value of chatId isn't really important, it's just a GUID"""
        sidesAndStates = (
            (self['Originator'], ()),
            (self['Recipient'], ()),
        )
        return self._getChat(sidesAndStates, chatId)

    def getNovationChat(self, sides=('Originator', 'Recipient'), chatId=32*"1"):
        """Return an empty chat object for use with the entity, suitable for a
        novation

        The value of chatId isn't really important, it's just a GUID"""
        sidesAndStates = (
            (self['Originator'],     (_pyscal.SS_AssignmentOutgoing,)),
            (self['Recipient'],      (_pyscal.SS_AssignmentIncoming,)),
            (self['Remaining Side'], (_pyscal.SS_AssignmentRemaining,)),
        )
        return self._getChat(sidesAndStates, chatId)

    def generateSWMLWithChat(self, chat, sideId=None,
                             swmlVersion='9999.0',
                             clearingXML=False):
        # Coerce the entity into a state that won't cause the swml generation
        # code to assert. Arguably the swml generation code shouldn't assert
        # the state of the entity but it does
        self.save()
        retval = _pyscal.GenerateSWMLWithChat(self.entity, sideId or
                                              self.sideId,
                                              swmlVersion, chat,
                                              clearingXML)
        return retval

    def generateSDRWithChat(self, chat, usi, workflow, messageId, fromDsMatchId, toDsMatchId, fromBic, toBic, sideId=None, swmlVersion='9999.0'):
        # Coerce the entity into a state that won't cause the swml generation
        # code to assert. Arguably the swml generation code shouldn't assert
        # the state of the entity but it does
        self.save()
        return _pyscal.GenerateSDRWithChat(self.entity, sideId or self.sideId, chat, usi, workflow, messageId, fromDsMatchId, toDsMatchId, fromBic, toBic)

    def generateSWML(self, sideId=None, swmlVersion='9999.0',
                     clearingXML=False):
        # TODO: Deprecate this in favour of generateSWMLWithChat
        if sideId is None:
            sideId = self.sideId
        return self.generateSWMLWithChat(self.getChat(), sideId,
                                         swmlVersion, clearingXML)

    def __iter__(self):

        return ( attr.GetName() for attr in self.entityType.Attributes )

class SourceFileEntityTypeFactoryWrapper( _pyscal.SourceFileEntityTypeFactoryWrap ):

    def __init__( self, entityFactory ):
        _pyscal.SourceFileEntityTypeFactoryWrap.__init__( self, entityFactory )

    def LoadProductTypes(self):

        def _getSourceProductTypes():
            # Check if a template file is a valid product template
            def isValidProductType(paths, name):
                isProduct = False
                for p in paths:
                    filename = os.path.join(p, name + ';1.entity_type')
                    if os.path.exists(filename):
                        for line in open(filename):
                            classification = re.match('classification:\s*([A-Za-z]*)', line)
                            # If we are classified then break out an exit, we have what we want
                            if classification is not None:
                                # But not before we have worked out if we are a product or novation
                                isProduct = (classification.group(1) == 'PRO') or (classification.group(1) == 'NOV') or (classification.group(1) == 'BLK')
                                break
                return isProduct

            paths = self.GetRepositoryString().split(';')
            products = []
            for line in open(os.path.join(paths[-1], 'loadtemplates.pl')):
                p = re.match('\s+doproduct\(\s"([^\$]*)"\s*\)\;$', line)
                if p is not None and isValidProductType(paths, p.group(1)):
                    products.append(p.group(1))

            return products

        products = _getSourceProductTypes()
        availibleProducts = _pyscal.Products()

        for product in products:
            entityType = self.Load( _pyscal.EntityTypeName( product + ";1" ) )
            _pyscal.AddProductForProductList( availibleProducts, entityType )

        self.SetProductTypes( availibleProducts )

def toPython(pdfValue):
    """Convert a scalar PDF value into a python primitive"""

    typeTag = pdfValue.GetTypeTag()
    if pdfValue.IsNull():
        return None
    elif typeTag == _pyscal.TT_Boolean:
        return pdfValue.AsBool()
    elif typeTag in [_pyscal.TT_String, _pyscal.TT_Link, _pyscal.TT_Duration]:
        return pdfValue.AsString()
    elif typeTag == _pyscal.TT_DateTime:
        d = pdfValue.AsDateTime().GetDatePart()
        t = pdfValue.AsDateTime().GetTimePart()
        if t.GetSeconds() == 0:
            return datetime.date(d.GetYear(), d.GetMonthNo(), d.GetDay())
        return datetime.datetime(d.GetYear(), d.GetMonthNo(), d.GetDay(), t.GetHour(), t.GetMinute(), t.GetSecond())
    elif typeTag in [ _pyscal.TT_Numeric, _pyscal.TT_Money, _pyscal.TT_Rate ]:
        return pdfValue.AsNumber()
    raise NotImplementedError('Cannot convert typeTag %s to python' % typeTag)

def pooscalFmt(value, quote):
    """Return a string that is the pooscal representation of value"""
    quotes = ('','"')
    if type(value) == str:
        return '%s%s%s' % (quotes[quote], value, quotes[quote])
    elif type(value) == bool:
        return ('false', 'true')[value]
    elif type(value) == datetime.date:
        return '%s%s%s' % (quotes[quote], value.strftime('%d %b %Y'), quotes[quote])
    elif type(value) == datetime.datetime:
        return '%s%s%s' % (quotes[quote], value.strftime('%d %b %Y %H:%M:%S'), quotes[quote])
    elif type(value) in [int, float, long]:
        return '%s' % value
    elif value == None:
        return ['','null'][quote]
    else:
        raise NotImplementedError, 'No conversion from python type %s to pooscal (%s)' % (str(type(value)), str(value))

