
##
## NOTE:
##    construct a product as follows:
##        irs = IRS() or
##        irs = IRS(('USD','1y')) or
##        irs = IRS({'Currency:'USD',
##                   'Tenor':'1y'}) or
##        irs = IRS([('Currency,'USD'),
##                   ('Tenor','1y')]) or
##        irs = IRS(('USD','1y'), extraParams= {'Direction A':'Pay',
##                                              'Notional':'1000000'})
## the first creates a default entity, the second an entity with the
## template selection parameters set and overlays applied. The third
## is the same as the second and the attributes 'Direction A' and
## 'Notional' are set
##
## makeMinimalEntity() is useful for setting vanilla options that are
## needed in the entity
##

##
## TODO:
##   1) validate that attributes are editable before setting them
##   2) get template selection parameters from the entity
##

from pyscal.wrappers import *
from pyscal.test.clearing.util import *
import pyscal
import pyscal.factoryplus

import os, time

## create a factory wrapper that all the products can share
fw = pyscal.factoryplus.FactoriesWrapper()
g_factories = fw.factories

## TODO: this may not be needed or desired
## the clearing house updates this dict with clearing attributes ie ch bic
clearingHouseData = {}

## default values for currency so we don't have to set them for each test
defaults = {}

## base class for products
class Product(EntityWrapper):
    """This class extends the a pyscal entity adding a number of functions to
    help with mark pascal unittests.
    Each product inherits from this class and defines 'product' - the product
    name used to create the entity, 'templateSelectionStrings' and
    'templateSelectionParams' - the first allows only the template selection
    values to be passed when creating a product rather than attr name and value
    the second are defaults that will be used if value are not supplied. Each
    product can also over-write makeMinimalEntity() that is called after the
    template selection parameter to set and additionaly attributes.
    """

    def __init__(self, templateSelectionParams=None, extraParams=None, factories=None, **kwargs):
        """Create an entity and argument list to test. If template
        selection parameters are provided they are set and the
        overlays are applied"""

        self.name = self.product
        self.productType = self.__class__

        ## create a factory is one is not provided
        self.factories = factories or fw.factories

        ## create our entity
        EntityWrapper.__init__(self, self.product, self.factories)

        ## also setup the basic template
        self.setTemplateSelection(templateSelectionParams=templateSelectionParams,
                                  extraParams=extraParams,
                                  **kwargs)

    def setTemplateSelection(self, templateSelectionParams=None, extraParams=None, **kwargs):
        """Set template selection parameters and apply overlays also
        apply the attributes determined to make a minimal entity
        clearable.
        Usage:
            templateSelectionParams are a tuple of template selection
            parameters without attribute name in the order seen in
            tc_client. If a full list isn't provided the remaining
            attributes are filled out with defaults. extraParams is a
            dict of additional attributes to set after overlays are
            applied where the key is the attribute name
        """

        ## convert templateSelectionParams tuple into a dictionary
        templateSelectionAttrs = self._getArgs(templateSelectionParams)

        ## set the attributes, apply overlays and set specific attributes
        self.setAttributes(templateSelectionAttrs)
        self.nextButton()
        ## set additional params needed for this CH
        self.addPartyData()
        self.makeMinimalEntity()
        ## set defaults - currently only product and currency are
        ## checked as keys
        currency = templateSelectionAttrs[0][1]
        try:
            for attr,val in defaults[self.productType].iteritems():
                try: self[attr] = val
                except KeyError: pass
        except KeyError:
            pass
        try:
            for attr,val in defaults[currency].iteritems():
                try: self[attr] = val
                except KeyError: pass
        except KeyError:
            pass
        ## set additional attributes after overlays are applied
        if extraParams == None:
            extraParams = {}
        self.setAttributes(extraParams)

    def _getArgs(self, templateSelectionParams):
        """Create a list of attr name - value pairs (to pass to
        setAttributes). If an incomplete list of template selection
        params is provided the default is used for that attribute.
        Return template selection parameters and a dict of additional
        parameters"""
        ##
        ## input:
        ##     ()
        ##     ('val',)                 (order dependent)
        ##     ('val','val')            (order dependent)
        ##     {'attr':val, ...}
        ##     [(attr,val), ...]
        ##
        ## output;
        ##     [('attr', val)]
        ##

        ## copy the default template selection parameters
        tsp_temp = dict(self.templateSelectionParams)

        ## nothing was selected return the defaults
        if templateSelectionParams != None:

            ## determine if templateSelectionParams is a:
            ##    tuple of values
            ##    list of tuple key,value pairs
            ##    dict of key,value pairs
            try:
                if isinstance(templateSelectionParams[0], basestring):
                    ## replace the default with user specified - requires corect position
                    for i,val in enumerate(templateSelectionParams):
                        if val is not None and val is not '':
                            tsp_temp[self.templateSelectionStrings[i]] = val
                else:
                    ## this is a list of tuples
                    tsp_temp.update(templateSelectionParams)
            except KeyError:
                ## this is a dict
                tsp_temp.update(templateSelectionParams)

        ## make a string of template selection for errors
        self.template = self.name + \
                '(' + ', '.join(map(str,dict(tsp_temp).values())) + ')\n'
        return tsp_temp.items()

    def addPartyData(self):
        """Add party and clearing attributes"""

        self.setAttributes(clearingHouseData)

        ## some dummy values
        attrs = {
            'Party A': 'AAA12345',
            'Party B': 'METRO123',
            'Notional': 1000000
        }
        self.setAttributes(attrs)

        ## if the class provides a dict called clearingHouseData add
        ## that to the static data
        try:
            attrs = {
                'Party A Is Clearing Member': True,
                'Party B Is Clearing Member': False,
                'Private Clearing Broker': 'BIC1',
            }
            self.setAttributes(attrs)
            ## set the clearing workflow and any other static data
            chList = {'Clearing Houses': ( {}, {
                clearingHouseData['Intended Clearing House']: \
                    {'client clearing workflow': 'BilateralBrokerHidden'} })
            }
            setMultiListValues(self.factories, self.entityType, chList)
        except KeyError:
            ## we don't require clearing
            pass

    def makeMinimalEntity(self):
        pass

##
## define all products here:
## products must provide
##  product = ..... - product name to pass to create entity
##  templateSelectionParams = {...} - dict of default attributes and values
##  templateSelectionStrings = [...] - list of attributes used to
##                                     create the full entity
## def makeMinimalEntity(self) - needed to set default attributes
##                               in the entity
## TODO: add more products
## TODO: get template selection params from reflection
##   - while this is possible it is a bit awkward to know how to use
##      them, non rates products have a *lot*
##
##
##        ## get the template selection params from the entity
##        #import pdb;pdb.set_trace()
##        for templateParam in list(self.entity.entityType.
##                                  FindList('Template Parameters', True).
##                                  Values):
##            print templateParam.GetName()
##            print '\t'*2, 'enabled', self.isEnabled(templateParam.GetName())
##            print '\t'*2, 'relevant', self.isRelevant(templateParam.GetName())
##            print '\t'*2, 'mandatory', self.isMandatory(templateParam.GetName())
##
##

## RATES ##

class IRS(Product):
    product = 'Single Currency Interest Rate Swap'
    templateSelectionParams = {'Currency': 'USD',
                               'Tenor': '1y',
                               'Zero Coupon Fixed': False,
                               'Zero Coupon Float': False}
    templateSelectionStrings = ['Currency', 'Tenor',
                                'Zero Coupon Fixed',
                                'Zero Coupon Float']

    def makeMinimalEntity(self):
        """Some currencies require special treatment"""

        ## cad and jpy requires special treatment!
        currency = self['Currency']
        if currency == 'CAD':
            self['Float Roll Freq'] = '3m'
        elif currency == 'JPY' or currency == 'CHF' or \
                currency == 'CZK' or currency == 'DKK' or \
                currency == 'HUF' or currency == 'NOK' or \
                currency == 'PLN' or currency == 'SGD':
            self['Designated Maturity'] = '6m'
            self['Float Roll Freq'] = '6m'
            self['Float Payment Freq'] = '6m'
            self['IMM Float Roll Freq'] = '6m'
            self['IMM Float Payment Freq'] = '6m'
        self['Fixed Rate'] = 1
        self['First Fixing Different'] = False

class BasisSwap(Product):
    product = 'Single Currency Basis Swap'
    templateSelectionParams = {'Currency':'USD',
                               'Tenor':'1y'}
    templateSelectionStrings = ['Currency', 'Tenor']

    def makeMinimalEntity(self):
        ## the order attributes are set matters
        self['Fixed Day Basis'] = 'ACT/360'
        self['Float Payment Freq'] = '3m'
        self['Float Payment Freq 2'] = '3m'
        self['Designated Maturity'] = '3m'
        self['Designated Maturity 2'] = '3m'
        self['Interp Index Tenor 1'] = '3m'
        self['Interp Index Tenor 2'] = '6m'
        self['Float Reset Freq'] = '3m'
        self['Float Reset Freq 2'] = '3m'
        self['Float Roll Freq'] = '3m'
        self['Float Roll Freq 2'] = '3m'
        self['First Fixing Different'] = False
        self['First Fixing Different 2'] = False

class BS(BasisSwap):
    # short name for Basis Swap, keeping it consistent with other products
    pass

class FRA(Product):
    product = 'FRA'
    templateSelectionParams = {'Currency': 'USD',
                               'Start Date Tenor': '1m',
                               'End Date Tenor': '7m',
                               'Start Date Day':'spot'}
    templateSelectionStrings = ['Currency','Start Date Tenor',
                                'End Date Tenor','Start Date Day']

    def makeMinimalEntity(self):
        attrs = {
            'Fixed Rate': 1,
            'Index Tenor 1': '6m'
        }
        self.setAttributes(attrs)

class OIS(Product):
    product = 'OIS'
    templateSelectionParams = {'Currency': 'USD',
                               'Tenor': '1y'}
    templateSelectionStrings = ['Currency','Tenor']

    def makeMinimalEntity(self):
        self['Fixed Rate'] = 1
        currency = self['Currency']
        if currency == 'AUD':
            self['Fixed Payment Freq'] = '1y'
            self['Float Payment Freq'] = '1y'
        if currency == 'CAD':
            self['Fixed Payment Freq'] = '1y'

class Swaption(Product):
    product = 'Swaption'
    templateSelectionParams = {'Currency': 'USD',
                               'Option Expiration Tenor': '1m',
                               'Tenor': '1y',
                               'Option Type': 'Payers'}
    templateSelectionStrings = ['Currency','Option Expiration Tenor', 'Tenor', 'Option Type']

    def makeMinimalEntity(self):
        self['Option Style'] = 'European'

class  CCIRS(Product):
    product = 'Cross Currency IRS'
    templateSelectionParams = {'Currency': 'USD',
                               'Currency 2': 'EUR',
                               'Tenor': '1y'}
    templateSelectionStrings = ['Currency', 'Currency 2', 'Tenor']

class  CCBS(Product):
    product = 'Cross Currency Basis Swap'
    templateSelectionParams = {'Currency': 'USD',
                               'Currency 2': 'EUR',
                               'Tenor': '1y'}
    templateSelectionStrings = ['Currency', 'Currency 2', 'Tenor']

class  CF(Product):
    product = 'CapFloor'
    templateSelectionParams = {'Currency': 'USD',
                               'Option Type': 'Cap',
                               'Tenor': '1y'}
    templateSelectionStrings = ['Currency', 'Option Type', 'Tenor']

class  ZCIS(Product):
    product = 'ZC Inflation Swap'
    templateSelectionParams = {'Currency': 'USD',
                               'Tenor': '1y'}
    templateSelectionStrings = ['Currency', 'Tenor']

    def makeMinimalEntity(self):
        self['Initial Index Level'] = '6'
        self['Inflation Lag'] = '5m'

## CREDIT ##

class CDSIndex(Product):
    product = 'CDS Index'
    templateSelectionParams = {'Index Name': 'CDX.NA.IG.13',
                               'Index Series': '13',
                               'Index Version': '1',
                               'Index Annex Date': '21 Sep 2009',
                               'Fixed Rate': '1',
                               'End Date': '20 Dec 2019',
                               'Currency': 'USD',
                               'Index Family': 'CDX'}
    templateSelectionStrings = ['Index Name',
                                'Index Series',
                                'Index Version',
                                'Index Annex Date',
                                'Fixed Rate',
                                'End Date',
                                'Currency',
                                'Index Family']

    def makeMinimalEntity(self):
        if self["Currency"] == "EUR":
            holidayCalendar = self.factories.typeFactory.GetCalendarForCurrency('EUR;GBP')
        else:
            holidayCalendar = self.factories.typeFactory.GetCalendarForCurrency('USD;GBP')
        tradeDate = pyscal.util.AddBusinessDays(holidayCalendar, today(), 0)
        self['Upfront Fee'] = True
        self['Upfront Fee Amount'] = 10.00
        self['Trade Date'] = tradeDate.strftime('%d %b %Y')
        self['Upfront Fee Date'] = pyscal.util.AddBusinessDays(holidayCalendar,tradeDate, 3)

        self['Index Source'] = 'RED Index'
        self['Index Std ID'] = '2I666VBX2'
        self['Index Term'] = '10Y'

class CDSMatrix(Product):
    product = 'CDS Matrix'
    templateSelectionParams = {'Ref Ent Name': 'VODAFONE GROUP PUBLIC LIMITED COMPANY',
                               'Ref Ent Jurisdiction': 'England and Wales',
                               'Ref Ent Region': 'Europe',
                               'Currency': 'EUR',
                               'Docs Type': 'Standard European Corporate',
                               'Tenor': '5y',
                               'Ref Obl Security ID Type': 'ISIN',
                               'Ref Obl Security ID': 'XS0169888558'}
    templateSelectionStrings = ['Ref Ent Name',
                                'Ref Ent Jurisdiction',
                                'Ref Ent Region',
                                'Currency',
                                'Docs Type',
                                'Tenor',
                                'Ref Obl Security ID Type',
                                'Ref Obl Security ID']

    def makeMinimalEntity(self):
        attrs = {
            'Upfront Fee Amount': 1.0,
            'RE/RO Source': "RED",
            'Ref Ent Std ID': '16B9CT',
        }
        self.setAttributes(attrs)

## EQUITIES ##

class EIO(Product):
    product = 'Equity Index Option'
    templateSelectionParams = {'Equity Name': 'S&P 500 INDEX',
                               'Equity RIC': '.SPX',
                               'Equity Exchange': 'WCB',
                               'Docs Type': 'AmericasMaster',
                               'Option Style': 'European'}
    templateSelectionStrings = ['Equity Name',
                                'Equity RIC',
                                'Equity Exchange',
                                'Docs Type',
                                'Option Style']

    def makeMinimalEntity(self):
        attrs = {
            'Option Quantity': '1',
            'Option Type': 'C',
            'Strike': '10',
            'Premium': '1000',
            'Option Expiration Date': today(),
            'Netting String': 'foo',
        }
        self.setAttributes(attrs)

class ESO(Product):
    product = 'Equity Share Option'
    templateSelectionParams = {'Equity Name': 'IBM ORD',
                               'Equity RIC': 'IBM.DE',
                               'Equity Exchange': 'GER',
                               'Equity ISIN': 'US4592001014',
                               'Docs Type': 'European Master',
                               'Option Style': 'American'}
    templateSelectionStrings = ['Equity Name',
                                'Equity RIC',
                                'Equity Exchange',
                                'Equity ISIN',
                                'Docs Type',
                                'Option Style']

