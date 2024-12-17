""" Script to submit all swdml files in a dir modifying tradeDate prior to submission """

import glob
from pyapi.util import *
from pyapi.deal import CompleteDirectDeal
from pyapi.swxml import SetValue, PrivateData, NodeDoesNotExist, RemoveNode, GetValue, Print
from datetime import date, timedelta, datetime
import calendar
from mwtest_libs.db_ops import change_db, executeSQL

debug = False
overrideDate = date.today()

directory = ['M:\MarkitWire_QTP\TradeData\SWDML\ClearingEligibilityRules\ICE\D2C\PROD\US\PyAPI',
             'M:\MarkitWire_QTP\TradeData\SWDML\ClearingEligibilityRules\ICE\matching\PROD\Europe\PyAPI',
             'M:\MarkitWire_QTP\TradeData\SWDML\ClearingEligibilityRules\ICE\matching\PROD\US\PyAPI',]

extension = '.xml.swdml.xml'

def buildTradeList(dir, extension):
    """ Build list of all trades in a dir """
    trades = []
    trades.extend(glob.glob(os.path.join(dir, '*' + extension)))
    return trades

cdsIndex= ["CDS Index",]
cdsMatrix = ["CDS Matrix",]

def outputToFile(fileName, output):
    global debug
    with open(fileName, 'a') as f:
        if debug:
            print str(output),
        f.write(str(output) + '\n')


holidayDates = list()

def adjustDateForIncrement(Nowday):
    ##print repr(Nowday)
    ##print 'adjustDateForIncrement'
    day = Nowday.weekday()
    d = Nowday
    #Run the loop 3 times to add 3 business days
    #Check if the next day is a holiday, adjust the day and return a day that is NOT a holiday
    #Check if the day is a weekend and return the next working business day
    for x in range(0, 3):
        ##print 'DBG-1 Entering For Loop: testDate={0}'.format(x)
        d += timedelta(1)        
        d = adjustDateForHoliday(d)
        d = adjustDateForWeekend(d)
    return d              
     
def getDate(date_in):
    return date_in[0].date()

def getDBHolidayDates(dbName, holidayCentre):
    #Acess the database to retrieve the holiday dates
    global holidayDates
    change_db(dbName)
    sql = """
        SELECT hol.holiday_date
        FROM swref_owner.holiday_centres hc
            ,swref_owner.holidays hol
        WHERE hol.hc_id = hc.id
        AND hc.code IN ('{holidayCentre}')
        ORDER BY 1
        """.format(holidayCentre=holidayCentre)
    ## print 'DBG-getDBHolidayDates: sql={0}'.format(sql)
    dbHolidayDates = executeSQL(sql)
    ## print 'DBG-getDBHolidayDates: dbHolidayDates={0}'.format(dbHolidayDates)
    #Holiday dates are returned in a list that contain tuples.
    #For each tuple, get the first item (which contains the holiday date)
    holidayDates = map(getDate, dbHolidayDates)
    ## print 'DBG-getDBHolidayDates: holidayDates={0}'.format(holidayDates)
    ##print holidayDates
    ##print "holiday dates"

def adjustDateForWeekend(Nowday):
    day = Nowday.weekday()
    if day is 5:        
        ##print 'Saturday'        
        Nowday += timedelta(2)
    elif day is 6:
        ##print 'Sunday'
        Nowday += timedelta(1)
    #Check if the next business day returned is a holiday
    Nowday = adjustDateForHoliday(Nowday)
    return Nowday
                   
def isDateOnHoliday(Nowday):
    global holidayDates
    ##print 'DBG-isDateOnHoliday: Nowday={0}'.format(Nowday)
    if Nowday in holidayDates:
        ##print 'DBG-isDateOnHoliday: returning True'
        return True
    ##print 'DBG-isDateOnHoliday: returning False'
    return False

def isDateOnWeekend(Nowday):
    global holidayDates
    ##print 'DBG-isDateOnWeekend: Nowday={0}'.format(Nowday)
    if Nowday in [5,6]:
        ##print 'DBG-isDateOnWeekend: returning True'
        return True
    ##print 'DBG-isDateOnWeekendy: returning False'
    return False

def adjustDateForHoliday(Nowday):
    ## print 'DBG-adjustDateForHoliday: Nowday={0}'.format(Nowday)
    while isDateOnHoliday(Nowday):
        ##print 'DBG-adjustDateForHoliday: Adding a day'
        Nowday += timedelta(1)
        #Check if the adjusted day is a weekend
        while isDateOnWeekend(Nowday):
            Nowday += timedelta(1)
            ##print 'check weekends'
        return Nowday
        ## print 'DBG-adjustDateForHoliday: Nowday={0}'.format(Nowday)
    return Nowday
        
def checkDates(testDate,holidayCentre):
    # 1. Get list of holiday dates from DB
    getDBHolidayDates('TST05MSV', holidayCentre)
    
    # Whats our start date
    print '-'*50
    print 'STARTING WITH DATE={0}'.format(testDate)
    #2. Add the date increment
    testDate = adjustDateForIncrement(testDate)         
    print 'FINAL ADJUSTED DATE={0}'.format(testDate)
    print '-'*50
    return testDate


class ModifyDates(PyAPITestCase):

    users = {'sender':            'CLR001bankAdapi1',
             'receiver':         'CLR001bankBdapi1'}

    def test_ModifyDates(self):   
        global tradeDate
        global overrideDate
            
        print '\ntestModifyDates:'

        basePath = 'X:\_AutomatedTesting'
        successFile = os.path.join(basePath, 'success.log')
        failureFile = os.path.join(basePath, 'failure.log')
        tempFile = os.path.join(basePath, 'temp.xml')

        def override(swdml):
            global overrideDate
                   
            #1.Update tradeDate
            tradeDate = overrideDate
            swdml = SetValue(swdml, '//fpml:tradeHeader/fpml:tradeDate', overrideDate)

            #2.Change Unadjusted date for CDS Matrix
            unadjustedDate = tradeDate + timedelta(1)
            product = GetValue(swdml, '//fpml:swProductType')
            if product in cdsMatrix:
                swdml = SetValue(swdml, '//fpml:effectiveDate//fpml:unadjustedDate', unadjustedDate.strftime('%Y-%m-%d'))

            #3.Calculate initial payment date
            #Find the initial payment currency to determine the holiday centre
            currencyValue = GetValue(swdml,'//fpml:paymentAmount/fpml:currency')
            print (currencyValue)
            if currencyValue == 'USD':
                holidayCentre = 'USNY'
                ##print (holidayCentre)
            elif currencyValue == 'EUR':
                holidayCentre = 'GBLO'
                ##print (holidayCentre)
            else:
                print 'Check test trade - no initial payment or a different holiday centre'                     

            #tradeDate = date(2014, 10, 8)
            initialPaymentDate = checkDates(tradeDate, holidayCentre)
            swdml = SetValue(swdml, '//fpml:initialPayment/fpml:adjustablePaymentDate', initialPaymentDate)
            swdml = SetValue(swdml, '//fpml:initialPayment/fpml:adjustedPaymentDate', initialPaymentDate)
                                
            outputToFile(tempFile, Print(swdml))
            return swdml
                      
        outputToFile(successFile, '-'*60)
        outputToFile(failureFile, '-'*60)


        ### Set required tradeDate
        ##overrideDate = date.today()        outputToFile(successFile, 'using tradeDate: ' + overrideDate.strftime('%Y-%m-%d'))
        ##outputToFile(failureFile, 'using tradeDate: ' + overrideDate.strftime('%Y-%m-%d'))

        self.sender.defaultLE, self.receiver.defaultLE = 'CLR001BKLEA3', 'CLR001BKLEB3'
        self.sender.pd = PrivateData(swTradingBookId='Book1').toxml()
        self.receiver.pd = PrivateData(swTradingBookId='Book1').toxml()

        for dir in directory:
            for trade in buildTradeList(dir, extension):
                try:
                    deal = CompleteDirectDeal(self.sender, self.receiver, '{{' + trade + '}}', override=override)[0]
                    print 'success'
                    outputToFile(successFile, str(deal['dealId']) + ': ' + trade)
                except Exception, e:
                    outputToFile(failureFile, 'FAILED: ' + trade)
                    print 'failure'
                    outputToFile(failureFile, e)
            
if __name__ == '__main__':   

    main_test()
