"""Stuff used by example scripts"""


import pyscal
import _pyscal
import datetime

def AdjustDate(holidayCalendar, dateIn, convention='MODF'):
    """Adjust a python date using a given holiday calender and convention"""
    d = _pyscal._sw_comn_Date(dateIn.day, dateIn.month, dateIn.year)
    holidayCalendar.AdjustDate(d, convention)
    return datetime.date(d.GetYear(), d.GetMonthNo(), d.GetDay())

def AddBusinessDays(holidayCalendar, dateIn, n, convention='MODF'):
    """Add n business days to a python date using a given holiday calender and convention"""
    d = AdjustDate(holidayCalendar, dateIn, convention)
    day_delta, convention = n >= 0 and (1, "FOLL") or (-1, "PREC")
    for i in xrange(abs(n)):
        d = AdjustDate(holidayCalendar, d + datetime.timedelta(days=day_delta), convention)

    return d

class CollisionDescription(object):

    def __init__(self, view, page, rect1, rect2, control1, control2, type1, type2):

        self.view = view
        self.page = page
        self.rect1 = rect1
        self.rect2 = rect2
        self.control1 = control1
        self.control2 = control2
        self.type1 = type1
        self.type2 = type2
        if self.type1 == 'control':
            self.type1 = '%s control' % self.control1.GetControlType()
        if self.type2 == 'control':
            self.type2 = '%s control' % self.control2.GetControlType()

    def description(self):

        return "Collision on page %s.%s between %s for %s %s and %s for %s %s" % (
                self.view.GetName(), self.page.GetName(), self.type1, self.control1.GetName(),
                self.rect1, self.type2, self.control2.GetName(), self.rect2)


def validateViews(entity, sideId):
    """Iterate through the views in an entity checking for control collisions"""

    env = _pyscal.ExpressionEnvironment(entity.entity, sideId)

    collisions = []
    for view in entity.entityType.Views:
        for page in view.Pages:
            coords = []
            for control in page.Controls:
                rowHeights = _pyscal.std_vector_int()
                page.GetRowHeights(env, rowHeights)
                if control.IsShownFor(env):
                    controlRect = _pyscal.ViewRect()
                    promptRect = _pyscal.ViewRect()
                    control.GetRect(env, rowHeights, controlRect)
                    control.GetPromptRect(env, rowHeights, promptRect)

                    # Not interested in group boxes, they don't collide
                    if control.GetControlType() != _pyscal.CT_GroupBox:
                        coords.append(((controlRect.m_left, controlRect.m_right), (controlRect.m_top, controlRect.m_bottom), control, 'control'))

                    # Prompt
                    boundControl = _pyscal.ControlDefToBoundControlDef(control)
                    if not boundControl or boundControl.IsPromptShown():
                        # Checkboxes are a bit different in that their prompts
                        # are 'built-in' as part of the control, hence the
                        # prompt rect isn't relevant
                        if control.GetControlType() != _pyscal.CT_CheckBox:
                            # Have to eliminate zero size prompts which abound
                            if promptRect.m_left != promptRect.m_right and promptRect.m_top != promptRect.m_bottom:
                                coords.append(((promptRect.m_left, promptRect.m_right), (promptRect.m_top, promptRect.m_bottom), control, 'prompt'))

            # Sort everything by its left x coordinate to avoid N^2
            # behaviour. I'm sure there are better solutions
            sorter = lambda c1, c2: cmp(c1[0][0], c2[0][0])
            coords.sort(sorter)

            # Shorthand to make the following logic more readable
            left = lambda coord: coord[0][0]
            right = lambda coord: coord[0][1]
            top = lambda coord: coord[1][0]
            bottom = lambda coord: coord[1][1]

            # Reinvent wheel
            for index in range(len(coords)):
                lookAhead = 1
                while index + lookAhead < len(coords) and left(coords[index + lookAhead]) < right(coords[index]):
                    assert(left(coords[index]) <= left(coords[index + lookAhead]) and left(coords[index + lookAhead]) < right(coords[index]))
                    # Have overlap in x, check y
                    if bottom(coords[index + lookAhead]) <= top(coords[index]) or top(coords[index + lookAhead]) >= bottom(coords[index]):
                        pass
                    else:
                        # Have collision
                        collisions.append(CollisionDescription(view, page, coords[index][:2], coords[index + lookAhead][:2], coords[index][2], coords[index + lookAhead][2], coords[index][3], coords[index + lookAhead][3]))
                    lookAhead = lookAhead + 1

    return collisions

import re
errorMessageTrailers = [
    re.compile('(.*)( \(Failed rule was: .+\))'),
    re.compile('(.*)( \(Entity:.+\))'),
    ]

def normaliseErrorMessage(message):
    """Remove any trailing ' (Failed rule was: X)' string from message

    In debug builds PDF appends ' (Failed rule was: name_of_rule)' to
    error/warning messages. Using this function tests can be written
    that pass using debug and optimised builds.
    """
    for messageTrailer in errorMessageTrailers:
        sub = messageTrailer.match(message)
        if sub:
            message = sub.group(1)
    return message


def applyToEntity(entity, applyList, operationsList):
    """Recursively apply a list of potentially wildcarded attribute to an entity.

    entity is the prototype entity to use
    applyList is a list of lists of (attribute, values) to apply
    operationsList is a list of lists of (attribute, values) that have already been applied

    Return a list of lists of possible operations
    """
    # If there's nothing left to do, bail out
    if len(applyList) == 0:
        return [operationsList,]

    # Operate on the first item in applyList
    attribute, values = applyList[0]

    # If the attribute name starts with '*' it means "apply overlays
    # before applying this attribute"
    if attribute.startswith('*'):
        entity.nextButton()

    # Our whole raison d'etre: expand wildcard in context of entity (which
    # has already had previous attributes applied)
    if values == '*':
        values = entity.getValidValuesForAttribute(attribute.replace('*', ''))

    # myLists is the return value. Generally it is a list of N lists
    # where N is the number of values
    myLists = []

    initial = entity[attribute.replace('*', '')]
    for value in values:
        entity[attribute.replace('*', '')] = value
        myLists.extend(applyToEntity(entity, applyList[1:], operationsList + [[attribute, value],]))

    # Reset attribute to leave entity as we found it
    entity[attribute.replace('*', '')] = initial

    return myLists

def generateEntities(fw, entityTypeName, *params):
    """Generate list of entities.

    The entity type name can be either a regular expression or a filter
    function for entity type names.

    params is a list of tuples specifiying attribute name/values pairs
    to populate the entities with. The values can be either a list of
    possible values or "*" which specifies all possible values for the
    attribute.
    Prefixing an attribute name with an asterisk causes overlays to be
    applied after applying the value for that attribute.

    The entity list is generated by iterating through all possibly entity
    types and then walking through the attribute name/values list forking
    the entity for each possible value.

    example:

    generateEntities(fw, 'Equity (Index|Share) Swap', ('Docs Type', '*'), ('Tenor', ('1y','2y','5y')), ('*Docs Sub Type', '*'))
    """

    types = fw.getProductTypes(_pyscal.TC_AllTypeClassifications)
    if callable(entityTypeName):
        types = [type for type in types if entityTypeName(type)]
    else:
        types = [type for type in types if re.match(entityTypeName + '$', type)]

    operationsLists = []
    for type in types:
        entity = pyscal.Entity(type, fw.factories)
        operationsLists = applyToEntity(entity, params, [])
        for operationsList in operationsLists:
            entity = pyscal.Entity(type, fw.factories)
            for attribute, value in operationsList:
                if attribute.startswith('*'):
                    attribute = attribute[1:]
                    entity[attribute] = value
                    # Pressing nextButton() has to be after setting values
                    # for attributes otherwise it would be invalid
                    entity.nextButton()
                else:
                    entity[attribute] = value
            yield entity

