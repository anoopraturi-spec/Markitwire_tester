
import datetime as d
import pyscal
import pyscal.factoryplus
from _pyscal import ListParams
from pyscal import Entity

## create a factory wrapper
fw = pyscal.factoryplus.FactoriesWrapper()
g_factories = fw.factories

def today(days=0):
    """return "todays" date, or any date and pretend its today to run
    the tests on that day"""
    #days = 1

    ## massage "today" to test date related tests on any day
    ## days is the following business day from that many days after today
    date = addBusinessDays(d.datetime.today(), days, businessDays=False, pretty=False)
    wd = date.weekday()
    date = addBusinessDays(date, 0, pretty=False)
    ## only change today in templates if its a weekend or we
    ## specifically want to
    if ( days is not 0 ) or ( wd > 4 ) :
        pyscal.test.clearing.factories.fw.factories.typeFactory.SetToday(date.year,
                                                                         date.month,
                                                                         date.day)
    return date

def date_by_adding_business_days(from_date, add_days):
    delta = 1 if add_days > 0 else -1

    business_days_to_add = add_days
    current_date = from_date
    while business_days_to_add != 0:
        current_date += delta*d.timedelta(days=1)
        weekday = current_date.weekday()
        if weekday >= 5: # sunday = 6
            continue
        business_days_to_add -= delta
    return current_date

def addBusinessDays(start, delta, businessDays=True, pretty=True):
    """Add 'days' business days to 'date'. If businessDays is False calendar
    days are added to the start date.
    NOTE: returns an formatted date"""

    ## start day is weekend so shift to monday
    startWd = start.weekday()
    if startWd >= 5:
        start = start + d.timedelta(days=7-startWd)

    if not businessDays:
        end = start + d.timedelta(days=delta)
    else:
        end = date_by_adding_business_days(start, delta)

    if pretty is True:
        end = end.strftime("%d %b %Y")
    return end

def validWorkDay(currency, date):
    """Add 0d to the date to test, if it is not the same it is a bank
    holiday and we must find other dates."""

    holidayCalendar = g_factories.typeFactory.GetCalendarForCurrency(currency)
    testDate = pyscal.util.AddBusinessDays(holidayCalendar, date, 0)
    return date.date() == testDate

def slicedict(d, s):
    """Take a slice of a dict based on the contents of s"""
    return {k:v for k,v in d.iteritems() if k in s}

## convert {a: { b: [1,2,3,4] } } to {a: {1:b, 2:b, 3:b, 4:b } }
## because the first looks neater to write and I wanted to :P
def invertMapList(m):
    a = {}
    for p, d in m.items():
        b = {}
        for k, vl in d.items():
            for v in vl:
                b[v] = k
        a[p] = b
    return a

def prettyDate(date):
    """Take a datetime date and make it pretty, ie return it in the
    format dd mmm yyyy"""
    return date.strftime('%d %b %Y')

## TODO: refactor the crap below
## need a way to call the func and with what args
## this function will run 'fn' on the list of lists passed to insert.
## it passes the key for each part of the embedded dict or list
def insert(l, fn):
    for listType in l:
        for c in listType:
            for l in listType[c]:
                fn(l,c, listType)

def addIMM(attr, rolls):
    """Convert a normal attribute to an IMM one by inserting 'IMM '
    at the front"""
    return 'IMM '+ attr if rolls == 'IMM' else attr

def defArgs(funcName, numArgs):
    return tuple([funcName] + ['*'] * numArgs)

_internalSurrogateIndex = 0

def setMultiListValues(factories, entityType, values):
    """Sets the values of a named list in an entity type
    values - dict of dicts containing list details
    """
    assert len(values)
    global _internalSurrogateIndex
    _internalSurrogateIndex += 1

    # Create a string repesentation of a surrogate entity type which
    # contains all of the lists that need to be injected
    surrogateEntityTypeName = 'ListSurrogate%i;1' % _internalSurrogateIndex
    surrogateEntityDefn = """\
name: %s
type: Product Type
""" % surrogateEntityTypeName

    for list_name, (list_properties, list_values) in values.iteritems():
        surrogateEntityDefn += """
list: %s
{
""" % list_name

        for property_name, property_value in list_properties.iteritems():
            surrogateEntityDefn += "    %s: %s\n" % (property_name, property_value)

        for value_name, value_properties in list_values.iteritems():
            if len(value_properties) == 0:
                surrogateEntityDefn += "    value: %s\n{\n}\n" % value_name
            else:
                surrogateEntityDefn += "    value: %s\n" % value_name
                surrogateEntityDefn += "    {\n"
                for property in value_properties.iteritems():
                    surrogateEntityDefn += "        %s: %s\n" % property
                surrogateEntityDefn += "    }\n"
        surrogateEntityDefn += '}'

    factories.typeFactory.CreateEntityTypeFromString(surrogateEntityDefn, True)
    surrogateEntity = Entity(surrogateEntityTypeName, factories)

    for list_name in values.keys():
        params = ListParams()
        surrogateEntity.entityType.FindList(list_name, True).GetParams(params)
        entityType.Refresh(factories.typeFactory.GetTimeStamp(), params)

