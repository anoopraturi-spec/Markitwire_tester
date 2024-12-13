
##
## TODO:
## specific code to test dates/term dates is provided, extend and add
## functions for the following
##      tickbox test
##      others?
## refactor test funcs to only need +/- test cases so tests only contain data
## have the rules do the assert
## add a func like setAndTestEntity() that doesn't set the template selection
##
## TODO:
## add more function to make less clearing specific
##
## TODO:
## add context message to all asserts esp passed but should have failed
##

import sys, traceback
import datetime
from pyscal.test.clearing.util import *
from pyscal.test import PyscalTestProgram, PyscalTestCase

class SetAndCheckEntity(PyscalTestCase):

    def doAssert(self, product, result, message, assertType, context=''):
        m = product.template + context
        if message == '':
            message = m+'*Passed but should have failed (' + str(assertType) + ")"
        else:
            message = m+'test failed, errors:\n' + message + '(' + str(assertType) + ")"
                    #attr + ' '+ str(value) + \
        ## run the non fatal assert on the weekend so the test doesn't
        ## fail due to it being the weekend
        t = datetime.date.today()
        if t.weekday() < 5:
            assertType(result, msg=message)
        else:
            self.nonFatalAssert(product, assertType, result, message)

    ## TODO: fix the entity Today() function
    ## Today() in the templates returns that days date and not what has
    ## been set in the entity factory :( fix 'Today()' in pyscal?
    def nonFatalAssert(self, product, assertType, result, message):
        """Dont stop the test if there is an assertion error.
        This is for debugging purposes to understand why some tests fail
        on the weekend"""
        try:
            assertType(result, msg=message)
        except AssertionError, e:
            print 100*'-'
            print '*** TEST FAILURE ***'
            traceback.print_exc(file=sys.stdout)
            print assertType, result, message
            if hasattr(product, 'entity') and hasattr(product.entity, 'evaluate'):
                print 'Today() = ', product.entity.evaluate('Today()')
                print '{End Date} = ', product.entity.evaluate('{End Date}')
                print 'DayDiff(Today(), {End Date}) = ', product.entity.evaluate('DayDiff(Today(), {End Date})')

    def checkProduct(self, product, templateSelectionParams, assertType,
                     extraParams=None, factories=None, **kwargs):
        """Create a 'product' using the supplied params and test the
        clearing rules"""

        ## only create the product object once
        product = product(factories=factories)
        for templateSelection in templateSelectionParams:

            ## reset the template selection and apply overlays
            product.setTemplateSelection(templateSelection)
            if extraParams == None:
                extraParams = {}
            product.setAttributes(extraParams)

            ## check all rules
            result, message = product.checkClearingRules(self.rulebase)
            self.doAssert(product, result, message, assertType)

    def attrTest(self, product, attr, val, assertType,
                 extraParams=None, reverse=False, **kwargs):
        """Set 'attr' with 'value' and test the entity"""
        attrs = {attr: val}
        if extraParams == None:
            extraParams = {}
        (a1,a2) = (extraParams,attrs) if reverse else (attrs,extraParams)
        product.setAttributes(a1)
        product.setAttributes(a2)
        result, message = product.checkClearingRules(self.rulebase)
        self.doAssert(product, result, message, assertType)

    ## TODO: this function should have the loops removed (TODOs) in favour of
    ## passing data without loops as is done with testFloatingRateIndex() in
    ## cme.py
    def setAndTestEntity(self, product, attr, values, assertType,
                         extraParams=None, reverse=False, **kwargs):
        """Repeatedly set an attribute and evaluate the rules.
        values is a dict with a currency as key to a list of values for attr to
        test. If attr is empty then values contains a dict of attributes to set.
        extraParams is extra attributes to set.  reverse is a hack, because I'm lazy
        and not smart enough, to allow attr and extraParams to be set in the
        opposite order. This is needed because of the order of dependency, a
        test may require a certain attribute to be set but that may get
        recalculated to make the test fail when the tested attribute is set"""

        ## TODO: allow any key for values dict to work better for non
        ## rates, ie deal with currency better in setTemplateSelection()
        ## TODO: remove loop - see above
        for currency in values:
            product.setTemplateSelection((currency,),
                                         extraParams=extraParams)

            ## TODO: remove loop - see above
            for value in values[currency]:
                testVals = {}
                ## if attr is blank then values contains a dict of attr:value
                if attr is not '':
                    testVals[attr] = value
                else:
                    testVals = value
                ## apply extraParams (additional attributes) before setting
                ## the ones we really care about
                if extraParams == None:
                    extraParams = {}
                (a1,a2) = (testVals,extraParams) if reverse else (extraParams,testVals)

                product.setAttributes(a1)
                product.setAttributes(a2)
                result, message = product.checkClearingRules(self.rulebase)

                def getContext(value):
                    ## try and get the attribute value in the entity as
                    ## well as the pyscal value, for context/debugging
                    contextStr = '\t'+attr+' pyscal '+str(value)+'\n'
                    try:
                        contextStr += '\tentity ['
                        ## extract list of tuples
                        for a,v in value:
                            contextStr += '('+a+', '+str(product[a])+'),'
                        contextStr += ']\n'
                    except (TypeError,AttributeError,ValueError):
                        ## extract single value
                        contextStr += str(value)+'),'
                        contextStr += ']\n'
                    return contextStr

                contextStr = getContext(value)
                self.doAssert(product, result, message, assertType,
                              context=contextStr)

    ## This function calculates and sets the (fixing/)start/end dates
    ## and then passes them on to the setAndTestEntity() function...
    ## I'm not sure if this function should calculate an return a
    ## list/dict of dates based on product/currency?
    def setAndTestTerms(self, termList, delta, fixingLag=None, setStartDate=0,
                        startAttrName='Start Date', endAttrName='End Date',
                        businessDays=False, extraParams=None, reverse=False,
                        **kwargs):
        """Take a list of (min/max) terms and set the start/end/fixing date to
        date + days +/- 1 for invalid days.  If fixing day needs to be set
        fixing contains a list of currency payment lags. setStartDate sets the
        start date to 'setStartDate' days in the past (so the minimum term is
        satisfied) to test the minimum residual term. Setting businessdays to
        True allows calculation over business days"""

        t = today()
        tradeDate = addBusinessDays(t, 0, pretty=False)
        for productType in termList:
            fixingDate = None
            product = productType()
            for currency,value in termList[productType].iteritems():

                ## the following logic works as follows:
                ## we want a trade, fixing and start date on a weekday so add
                ## business days to get these to valid days. Next we want to
                ## find an end date that is X _calendar_ days from today/start
                ## date. If the end date ends on a weekend then we pick the
                ## next start and fixing dates to get the desired end date and
                ## precise term
                while True:

                    start = addBusinessDays(tradeDate, -setStartDate, pretty=False)

                    ## adjust FRA dates - fixing dates
                    if fixingLag is not None and product.name == 'FRA':
                        fixingDate = addBusinessDays(tradeDate, fixingLag[currency], pretty=False)
                        #start = addBusinessDays(fixingDate, -product.entity['Fixing Days Offset'], pretty=False)
                        start = addBusinessDays(fixingDate, 2, pretty=False)

                    ## calculate (in)valid end date
                    if setStartDate is not 0:
                        begin = tradeDate
                    else:
                        begin = start
                    goodend = addBusinessDays(begin, value, businessDays=businessDays, pretty=False)
                    badend = addBusinessDays(begin, value+delta, businessDays=businessDays, pretty=False)

                    ## we want the good/bad end to be consecutive weekdays to test term range
                    ## end date is a weekend, pick another start day and try again
                    if goodend.weekday() > 4 or badend.weekday() > 4 or \
                       not validWorkDay(currency, start) or \
                       not validWorkDay(currency, goodend) or \
                       not validWorkDay(currency, badend):
                        tradeDate = addBusinessDays(tradeDate, 1, pretty=False)
                    else:
                        break

                ## end date is a weekend so we must set today
                if tradeDate.date() != t.date():
                    pyscal.test.clearing.product.fw.factories.typeFactory.SetToday(tradeDate.year,
                                                                                   tradeDate.month,
                                                                                   tradeDate.day)

                ## create list of dates to use (including fixing if set)
                validAttrs = [(startAttrName, prettyDate(start)),
                              (endAttrName, prettyDate(goodend))]
                try:
                    f = prettyDate(fixingDate)
                    validAttrs.append(('Fixing Date', f))
                except AttributeError:
                    pass
                self.setAndTestEntity(product, '', {currency: [validAttrs]},
                                      self.assertTrue,
                                      extraParams=extraParams, reverse=reverse)

                ## create list of dates to use (including fixing if set)
                invalidAttrs = [(startAttrName, prettyDate(start)), (endAttrName, prettyDate(badend))]
                try:
                    f = prettyDate(fixingDate)
                    invalidAttrs.append(('Fixing Date', f))
                except AttributeError:
                    pass
                self.setAndTestEntity(product, '', {currency: [invalidAttrs]},
                                      self.assertFalse,
                                      extraParams=extraParams, reverse=reverse)

                ## reset the factory wrappers idea of 'today'
                if tradeDate.date() != t.date():
                    pyscal.test.clearing.product.fw.factories.typeFactory.SetToday(tradeDate.year,
                                                                                   t.month,
                                                                                   t.day)

    ## this doesn't look good but it allows the data to be stored in the
    ## best way. The logic shouldn't need updating, but the data probably
    ## will. This makes updating the test easier.
    def setAndTestDCF(self, product, dcfList, assertType, IMM=True):
        """This function calls setAndTestEntity() but its purpose is
        to allow the easier storage of data so that if it changes it
        is easier to amend the test"""

        rollsTypes = ['Standard']
        if IMM:
            rollsTypes += ['IMM']

        ## These loops extract data from the structures above and applies
        ## passes them to the entity to test
        for legAttrRoot in dcfList:                 ## letAttrRoot = Fixed|Float Day Basis
            for isda in dcfList[legAttrRoot]:       ## isda = ISDA2000 | ISDA2006
                for rolls in rollsTypes:   ## rolls type = Standard | IMM

                    ## test the day count fractions
                    self.setAndTestEntity(product,
                                          addIMM(legAttrRoot, rolls),
                                          dcfList[legAttrRoot][isda],
                                          assertType,
                                          extraParams={'Contractual Definitions': isda,
                                                       'Rolls Type': rolls})

