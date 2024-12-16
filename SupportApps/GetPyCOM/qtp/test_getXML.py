import os
import json

import pyapi_com

def test():

    reload(pyapi_com)
    utils = pyapi_com.PyapiCom()
    
    # Test 1: 2 standard fields
    print 'Test1--------------------------------------------------------'
    pd = 'PrivateData(swSalesCredit=\'100\', swTradingBookId=\'Book1\')'
    ret = utils.GetXML(pd)
    print 'GetXML(%s) returned: %s' % (str(pd), str(ret))

    # Test 2: Same 2 standard fields but in different order
    print 'Test2--------------------------------------------------------'
    pd = 'PrivateData(swTradingBookId=\'Book1\', swSalesCredit=\'100\')'
    ret = utils.GetXML(pd)
    print 'GetXML(%s) returned: %s' % (str(pd), str(ret))

    # Test 3: DF Reporting section
    print 'Test3--------------------------------------------------------'
    pd = 'PrivateData(swDFReporting(swUSINamespace=\'101AAAAAAA\'))'
    ret = utils.GetXML(pd)
    print 'GetXML(%s) returned: %s' % (str(pd), str(ret))

    # Test 4: Combined DF Reporting section adn standard field
    print 'Test4--------------------------------------------------------'
    pd = 'PrivateData(swDFReporting(swUSINamespace=\'101AAAAAAA\'), swTradingBookId=\'Book2\')'
    ret = utils.GetXML(pd)
    print 'GetXML(%s) returned: %s' % (str(pd), str(ret))

    # Test 5: Error Handling when invalid tag is specified
    print 'Test5--------------------------------------------------------'
    pd = 'PrivateData(swDFReporting(Invalid=\'101AAAAAAA\'), Invalid=\'Book2\')'
    ret = utils.GetXML(pd)
    print 'GetXML(%s) returned: %s' % (str(pd), str(ret))

    # Test 6: Can also use this method to get SinkQuery
    print 'Test6--------------------------------------------------------'
    sq = 'SinkQuery(ActivityStartDate=\'2012-01-01\', ActivityEndDate=\'2013-02-02\', ContractState=\'New\')'
    ret = utils.GetXML(sq)
    print 'GetXML(%s) returned: %s' % (str(sq), str(ret))
        
test()
#test_pycparser()
