from os import getenv
from pyapi.util import *
from pyapi.swxml import *
from pyapi.deal import *
from pyapi.mwxml.mwPrivateData import *
from swig_pyapi import *
from test_common import gen_curried_tests
from pyapi.session import *

class Test__BrokerSEF_GetEndedDealInfo(PyAPITestCase):
    users = {'broker':            'CLR001brokerAbr1_SEF',
             'receiverA':         'CLR001bankAdapi1_SEF',
             'receiverB':         'CLR001bankBdapi1_SEF'}
          


    negQueryXML = {'<EndedDealInfoQuery><StartTimestamp>17 Jun 2014 00:00:00</StartTimestamp></EndedDealInfoQuery>','<EndedDealInfoQuery><StartTimestamp>19 Jan 2014 00:00:00</StartTimestamp><AutoProcessed>true</AutoProcessed><ExecutionVenue>SEF</ExecutionVenue></EndedDealInfoQuery>',
                   '<EndedDealInfoQuery><EndTimestamp>18 Feb 2014 23:59:59</EndTimestamp></EndedDealInfoQuery>','<EndedDealInfoQuery><EndTimestamp>18 Feb 2014 23:59:59</EndTimestamp><AutoProcessed>true</AutoProcessed><ExecutionVenue>SEF</ExecutionVenue></EndedDealInfoQuery>',
                   '<EndedDealInfoQuery><EndTimestamp>18 Feb 2014 23:59:59</EndTimestamp><StartTimestamp>19 Jan 2014 00:00:00</StartTimestamp></EndedDealInfoQuery>','<EndedDealInfoQuery><EndTimestamp>18 Feb 2014 23:59:59</EndTimestamp><StartTimestamp>19 Jan 2014 00:00:00</StartTimestamp><AutoProcessed>true</AutoProcessed><ExecutionVenue>SEF</ExecutionVenue></EndedDealInfoQuery>',
                   
                   '<EndedDealInfoQuery><StartTimestamp>19 Jan 1800 00:00:00</StartTimestamp><StartTimestamp>19 Jan 1800 00:00:00</StartTimestamp><EndTimestamp>18 Feb 3500 23:59:59</EndTimestamp></EndedDealInfoQuery>','<EndedDealInfoQuery><StartTimestamp>19 Jan 1800 00:00:00</StartTimestamp><EndTimestamp>18 Feb 3500 23:59:59</EndTimestamp><AutoProcessed>true</AutoProcessed><ExecutionVenue>SEF</ExecutionVenue><ExecutionVenue>SEF</ExecutionVenue></EndedDealInfoQuery>',
                 
                  '<EndedDealInfoQuery><StartTimestamp>19 Jan 2000 00:00:00</StartTimestamp><EndTimestamp>18 Feb 2015 23:59:59</EndTimestamp><ExecutionVenue>SEF</ExecutionVenue><AutoProcessed>true</AutoProcessed></EndedDealInfoQuery>','<EndedDealInfoQuery><StartTimestamp>19 Jan 2000 00:00:00</StartTimestamp><AutoProcessed>true</AutoProcessed><EndTimestamp>18 Feb 2015 23:59:59</EndTimestamp><ExecutionVenue>SEF</ExecutionVenue></EndedDealInfoQuery>',
                }
    posQueryXML = { '<EndedDealInfoQuery><StartTimestamp>17 Jun 2014 00:00:00</StartTimestamp><EndTimestamp></EndTimestamp></EndedDealInfoQuery>', '<EndedDealInfoQuery><StartTimestamp>19 Jan 2014 00:00:00</StartTimestamp><EndTimestamp></EndTimestamp><AutoProcessed>true</AutoProcessed><ExecutionVenue>SEF</ExecutionVenue></EndedDealInfoQuery>',
                    '<EndedDealInfoQuery><StartTimestamp></StartTimestamp><EndTimestamp>18 Feb 2014 23:59:59</EndTimestamp></EndedDealInfoQuery>', '<EndedDealInfoQuery><StartTimestamp></StartTimestamp><EndTimestamp>18 Feb 2014 23:59:59</EndTimestamp><AutoProcessed>true</AutoProcessed><ExecutionVenue>SEF</ExecutionVenue></EndedDealInfoQuery>' ,
                    '<EndedDealInfoQuery><StartTimestamp>19 Jan 2015 00:00:00</StartTimestamp><EndTimestamp>18 Feb 2011 23:59:59</EndTimestamp></EndedDealInfoQuery>', '<EndedDealInfoQuery><StartTimestamp>19 Jan 2015 00:00:00</StartTimestamp><EndTimestamp>18 Feb 2011 23:59:59</EndTimestamp><AutoProcessed>true</AutoProcessed><ExecutionVenue>SEF</ExecutionVenue></EndedDealInfoQuery>',
                    '<EndedDealInfoQuery><StartTimestamp>19 Jan 1800 00:00:00</StartTimestamp><EndTimestamp>18 Feb 3500 23:59:59</EndTimestamp></EndedDealInfoQuery>','<EndedDealInfoQuery><StartTimestamp>19 Jan 1800 00:00:00</StartTimestamp><EndTimestamp>18 Feb 3500 23:59:59</EndTimestamp><AutoProcessed>true</AutoProcessed><ExecutionVenue>SEF</ExecutionVenue></EndedDealInfoQuery>',
                    '<EndedDealInfoQuery><StartTimestamp>17 Jun 2014 00:00:00</StartTimestamp><EndTimestamp>17 Jun 2014 23:59:59</EndTimestamp></EndedDealInfoQuery>',
                    '<EndedDealInfoQuery><StartTimestamp>17 Jun 2014 00:00:00</StartTimestamp><EndTimestamp>17 Jun 2014 23:59:59</EndTimestamp><AutoProcessed>true</AutoProcessed></EndedDealInfoQuery>','<EndedDealInfoQuery><StartTimestamp>17 Jun 2014 00:00:00</StartTimestamp><EndTimestamp>17 Jun 2014 23:59:59</EndTimestamp><AutoProcessed>true</AutoProcessed><ExecutionVenue></ExecutionVenue></EndedDealInfoQuery>',
                    '<EndedDealInfoQuery><StartTimestamp>17 Jun 2014 00:00:00</StartTimestamp><EndTimestamp>17 Jun 2014 23:59:59</EndTimestamp><ExecutionVenue>SEF</ExecutionVenue></EndedDealInfoQuery>','<EndedDealInfoQuery><StartTimestamp>17 Jun 2014 00:00:00</StartTimestamp><EndTimestamp>17 Jun 2014 23:59:59</EndTimestamp><AutoProcessed></AutoProcessed><ExecutionVenue>SEF</ExecutionVenue></EndedDealInfoQuery>',
                    '<EndedDealInfoQuery><StartTimestamp>17 Jun 2014 00:00:00</StartTimestamp><EndTimestamp>17 Jun 2014 23:59:59</EndTimestamp><AutoProcessed>true</AutoProcessed><ExecutionVenue>SEF</ExecutionVenue></EndedDealInfoQuery>','<EndedDealInfoQuery><StartTimestamp>17 Jun 2014 00:00:00</StartTimestamp><EndTimestamp>17 Jun 2014 23:59:59</EndTimestamp><AutoProcessed></AutoProcessed><ExecutionVenue>SEF</ExecutionVenue></EndedDealInfoQuery>',
                    '<EndedDealInfoQuery><StartTimestamp>17 Jun 2014 00:00:00</StartTimestamp><EndTimestamp>17 Jun 2014 23:59:59</EndTimestamp><ExecutionVenue>SEF</ExecutionVenue></EndedDealInfoQuery>','<EndedDealInfoQuery><StartTimestamp>17 Jun 2014 00:00:00</StartTimestamp><EndTimestamp>17 Jun 2014 23:59:59</EndTimestamp><AutoProcessed>true</AutoProcessed><ExecutionVenue>QMTF</ExecutionVenue></EndedDealInfoQuery>',
                    '<EndedDealInfoQuery><StartTimestamp>17 Jun 2014 00:00:00</StartTimestamp><EndTimestamp>17 Jun 2014 23:59:59</EndTimestamp><AutoProcessed>true</AutoProcessed><ExecutionVenue></ExecutionVenue></EndedDealInfoQuery>','<EndedDealInfoQuery><StartTimestamp>17 Jun 2014 00:00:00</StartTimestamp><EndTimestamp>17 Jun 2014 23:59:59</EndTimestamp><AutoProcessed></AutoProcessed><ExecutionVenue>DCM</ExecutionVenue></EndedDealInfoQuery>',
                }


    
    @gen_curried_tests(queryXML=negQueryXML)
    def testBrokerSEF_GetEndedDealInfo_Negative(self, queryXML):
        
        print "\nTest__BrokerSEF_GetEndedDealInfo_Negative"
        
        
        try:
            self.broker.resultXML = self.broker.GetEndedDealInfoEx(queryXML)
                       
        except APIError, ex:
            
            if ex.return_code == SWERR_InvalidXML:
                print "As Expected the incorrect query xml not submitted"
            else:
                print ex
                print "Query XML used is " + queryXML
   
       
    
    @gen_curried_tests(queryXML=posQueryXML)
    def testBrokerSEF_GetEndedDealInfo_Positive(self, queryXML):
        
        print "\nTest__BrokerSEF_GetEndedDealInfo_Positive"
        
                
        try:
            self.broker.resultXML = self.broker.GetEndedDealInfoEx(queryXML)
            print "The valid XML query submitted successfully"
            
                        
        except APIError, ex:
            print ex
            print "Query XML used is " + queryXML
            
    

if __name__ == "__main__":
  main_test()
