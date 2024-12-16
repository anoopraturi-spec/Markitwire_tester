'''
compare_DFReportCSVs.py
Used to compare two DF Report History files exported as csv's. 
'''
import csv
import os
import sys
from xml.etree import ElementTree
from copy import deepcopy
from lxml import etree
import shutil

class HeaderException(Exception):
    pass

class filterReports(set):
    """ Class to filter reports to only those we are interested in, namely:
        Those for the reporting venue we are testing """

    def __init__(self, regime, regulator, venue, assetclass, gateway, skip):
        self.regime = regime    #DF, ODRF, JFSA, ...
        self.regulator = regulator  #CFTC, Rates, ...
        self.venue = venue  #DTCC SDR, DTCC GTR, ...
        self.assetclass = assetclass    #InterestRates, Equity, ...
        self.gateway = gateway.lower()  # Is gateway On(true) or Off(false)
        self.skip = skip.lower()    # Skip filtering of reports

    def __contains__(self, report):
        if self.skip == "true":
            # Skipping filtering regardless of gateway status
            return False
        if self.gateway == "true":
            # If relevant gateway is On then no skipping required so return False
            return False
        self.report = report
        # Support EU and TC/API dict keys
        if report.has_key("Status"):
            # TC/API keys
            repStatus = report["Status"]
            repVenue = report["Venue"]
            repAsset = report["AssetClass"]
            repMajor = report["MajorVersion"]
            repType = report["Type"]
            repVerify = report["Verification"]
            repTransType = report['TransactionType']
        elif report.has_key("Report Status"):
            # EU keys
            repStatus = report["Report Status"]
            repVenue = report["Reporting Venue"]
            repAsset = report["Asset Class"]
            repMajor = report["MW Version"]
            repType = report["Report Type"]
            repVerify = report["Verification Type"]
            repTransType = report['Transaction Type']
        if repStatus <> "Requested" and report["Regime"] == self.regime and report["Regulator"] == self.regulator and repVenue == self.venue and repAsset == self.assetclass:
            # got report of same regime details
            return True # Filter out all reports that are not requested when gateway is off
        return False

def genkvs(d, keys, joiner):
    for key in keys:
        yield '%s%s%s' % (key, joiner, d[key])

def dictjoin(_dict, joiner, sep):
    
    keys = sorted(_dict.iterkeys())
    return sep.join(genkvs(_dict, keys, joiner))

def RepresentsInt(s):
    try:
        int(s)
        return True
    except:
        return False
    
class pyCompare():
    headerConversionMapping = {'Report ID Context'          : 'IDContext',
                               'IDContext'                  : 'IDContext',
                               'DVH'                        : 'DVH',
                               'MW Version'                 : 'MajorVersion',
                               'MajorVersion'               : 'MajorVersion',
                               'Report Facet'               : 'Facet',
                               'Facet'                      : 'Facet',
                               'Report Message Type'        : 'MsgType',
                               'MsgType'                    : 'MsgType',
                               'Verification Type'          : 'Verification',
                               'Verification'               : 'Verification',
                               'Report ID'                  : 'ID',
                               'ID'                         : 'ID',
                               'Transaction Mode'           : 'TransactionMode',
                               'TransactionMode'            : 'TransactionMode',
                               'Error Reason'               : 'Error',
                               'Error'                      : 'Error',
                               'Asset Class'                : 'AssetClass',
                               'AssetClass'                 : 'AssetClass',
                               'Reporter ID'                : 'ReporterLE',
                               'ReporterLE'                 : 'ReporterLE',
                               'Report Initiated Timestamp' : 'InitiatedAt',
                               'InitiatedAt'                : 'InitiatedAt',
                               'Report Status'              : 'Status',
                               'Status'                     : 'Status',
                               'Transaction Type'           : 'TransactionType',
                               'TransactionType'            : 'TransactionType',
                               'MW Minor'                   : 'MinorVersion',
                               'MinorVersion'               : 'MinorVersion',                               
                               'Report Type'                : 'Type',
                               'Type'                       : 'Type',
                               'Counterparty ID'            : 'CptyLEID',
                               'CptyLEID'                   : 'CptyLEID',
                               'Report Initiator ID'        : 'InitiatorLE',
                               'InitiatorLE'                : 'InitiatorLE',
                               'Regulator'                  : 'Regulator',
                               'Response Received Timestamp': 'ResponseReceivedAt',
                               'ResponseReceivedAt'         : 'ResponseReceivedAt',
                               'MW Trade ID'                : 'TradeID',
                               'TradeID'                    : 'TradeID',
                               'Our ID'                     : 'OurLEID',
                               'OurLEID'                    : 'OurLEID',
                               'Reporting Venue'            : 'Venue',
                               'Venue'                      : 'Venue',
                               'Report Event ID'            : 'EventID',
                               'EventID'                    : 'EventID',
                               'Regime'                     : 'Regime'}

    def transform(self, xmlPath, xslPath):
        xslRoot = etree.fromstring(open(xslPath).read())
        transform = etree.XSLT(xslRoot)
        xmlRoot = etree.fromstring(open(xmlPath).read())
        transRoot = transform(xmlRoot)
        return etree.tostring(transRoot)

    def CreateHTMLFile(self, xmlFile, xslFile, htmlFile):
        try:
            f = open(htmlFile, "w")
            f.write(self.transform(xmlFile, xslFile))
            f.close()
        except Exception as e:
            print e
            pass

    def _ConvertEUHeaderToAPIHeader(self, tag):
        if tag in self.headerConversionMapping:
            tag = self.headerConversionMapping[str(tag)]
        else:
            raise HeaderException("Unknown Report Column Header: %s" % (tag))
        return tag
            
    def _ConvertDictToXmlRecurse(self, parent, dictitem):
        assert type(dictitem) is not type([])

        if isinstance(dictitem, dict):
            for (tag, child) in dictitem.iteritems():
                if str(tag) == '_text':
                    parent.text = str(child)
                elif RepresentsInt(str(tag)):
                    elem = ElementTree.Element('report')
                    elem.attrib['id'] = str(tag)
                    parent.append(elem)
                    self._ConvertDictToXmlRecurse(elem, child)
                elif type(child) is type([]):
                    # iterate through the array and convert
                    for listchild in child:
                        elem = ElementTree.Element(tag)
                        parent.append(elem)
                        self._ConvertDictToXmlRecurse(elem, listchild)
                else:
                    elem = ElementTree.Element(tag)
                    parent.append(elem)
                    self._ConvertDictToXmlRecurse(elem, child)
        else:
            parent.text = str(dictitem)
            
    def ConvertDictToXml(self, xmldict):
        roottag = xmldict.keys()[0]
        root = ElementTree.Element(roottag)
        self._ConvertDictToXmlRecurse(root, xmldict[roottag])
        return root

    def CreateXMLFile(self, xmldict, xmlFile):
        header = "<?xml version=\"1.0\"?><?xml-stylesheet type=\"text/xsl\" href=\"file:///M:\\MarkitWire_QTP\\SupportApps\\pyCompare\\xmlReports\\pyCompareDiff.xsl\"?>"

        root = self.ConvertDictToXml(xmldict)
        tree = ElementTree.ElementTree(root)
        with open(xmlFile, 'w') as f:
            f.write(header)
            tree.write(f)
        return xmlFile
    
    def test_compare_DFReportCSVs(self, args):
        '''
        test function for compare_DFReportCSVs function
        '''
        global pcname
        #csv_basepath = 'C:\\perforce\\testing\\MarkitWire_QTP\\SupportApps\\pyCompare\\test_files\\reports'
        csv_basepath = 'N:\\perforce\\testing\\MarkitWire_QTP\\SupportApps\\pyCompare\\test_files\\reports'
        
        '''Test 1: Comparison should pass'''
        args.logFile = 'test1'
        args.defaultLogFile = r'\\lon7netappdv01-cifs2\robots\Logs\%s\Reports\%s.csv' % (pcname, args.logFile)
        sys.stdout = open(args.defaultLogFile, 'w')
        print 'Test 1: Comparison should pass'
        args.csv2 = os.path.join(csv_basepath, 'Test1_Actual.csv')
        args.csv1 = os.path.join(csv_basepath, 'Test1_Baseline.csv')
        self.compare_DFReportCSVs(args)

        '''Test 2: Comparison should pass - diff order'''
        args.logFile = 'test2'
        args.defaultLogFile = r'\\lon7netappdv01-cifs2\robots\Logs\%s\Reports\%s.csv' % (pcname, args.logFile)
        sys.stdout = open(args.defaultLogFile, 'w')
        print 'Test 2: Comparison should pass - diff order'
        args.csv2 = os.path.join(csv_basepath, 'Test2_Actual.csv')
        args.csv1 = os.path.join(csv_basepath, 'Test2_Baseline.csv')
        self.compare_DFReportCSVs(args)
        
        '''Test 3: Comparison should fail - diff values'''
        args.logFile = 'test3'
        args.defaultLogFile = r'\\lon7netappdv01-cifs2\robots\Logs\%s\Reports\%s.csv' % (pcname, args.logFile)
        sys.stdout = open(args.defaultLogFile, 'w')
        print 'Test 3: Comparison should fail - diff values'
        args.csv2 = os.path.join(csv_basepath, 'Test3_Actual.csv')
        args.csv1 = os.path.join(csv_basepath, 'Test3_Baseline.csv')
        self.compare_DFReportCSVs(args)
        
        '''Test 4: Comparison should fail - extra rows in Baseline'''
        args.logFile = 'test4'
        args.defaultLogFile = r'\\lon7netappdv01-cifs2\robots\Logs\%s\Reports\%s.csv' % (pcname, args.logFile)
        sys.stdout = open(args.defaultLogFile, 'w')
        print 'Test 4: Comparison should fail - extra rows in Baseline'
        args.csv2 = os.path.join(csv_basepath, 'Test4_Actual.csv')
        args.csv1 = os.path.join(csv_basepath, 'Test4_Baseline.csv')
        self.compare_DFReportCSVs(args)
        
        '''Test 5: Comparison should fail - extra rows in Actual'''
        args.logFile = 'test5'
        args.defaultLogFile = r'\\lon7netappdv01-cifs2\robots\Logs\%s\Reports\%s.csv' % (pcname, args.logFile)
        sys.stdout = open(args.defaultLogFile, 'w')
        print 'Test 5: Comparison should fail - extra rows in Actual'
        args.csv2 = os.path.join(csv_basepath, 'Test5_Actual.csv')
        args.csv1 = os.path.join(csv_basepath, 'Test5_Baseline.csv')
        self.compare_DFReportCSVs(args)
        
        '''Test 6: Comparison should fail - file does not exist'''
        args.logFile = 'test6'
        args.defaultLogFile = r'\\lon7netappdv01-cifs2\robots\Logs\%s\Reports\%s.csv' % (pcname, args.logFile)
        sys.stdout = open(args.defaultLogFile, 'w')
        print 'Test 6: Comparison should fail - file does not exist. QTP will not compare if baseline does not exist'
        args.csv2 = os.path.join(csv_basepath, 'Test6_Actual.csv')
        args.csv1 = os.path.join(csv_basepath, 'Test6_Baseline.csv')
        self.compare_DFReportCSVs(args)

        '''Test 7: Comparison should pass - actual enduser headers, baseline api headers'''
        args.logFile = 'test7'
        args.defaultLogFile = r'\\lon7netappdv01-cifs2\robots\Logs\%s\Reports\%s.csv' % (pcname, args.logFile)
        sys.stdout = open(args.defaultLogFile, 'w')
        print 'Test 7: Comparison should pass - actual enduser headers, baseline api headers'
        args.csv2 = os.path.join(csv_basepath, 'Test7_Actual.csv')
        args.csv1 = os.path.join(csv_basepath, 'Test7_Baseline.csv')
        self.compare_DFReportCSVs(args)

        '''Test 8: Comparison should pass - actual api headers, baseline enduser headers'''
        args.logFile = 'test8'
        args.defaultLogFile = r'\\lon7netappdv01-cifs2\robots\Logs\%s\Reports\%s.csv' % (pcname, args.logFile)
        sys.stdout = open(args.defaultLogFile, 'w')
        print 'Test 8: Comparison should pass - actual api headers, baseline enduser headers'
        args.csv2 = os.path.join(csv_basepath, 'Test8_Actual.csv')
        args.csv1 = os.path.join(csv_basepath, 'Test8_Baseline.csv')
        self.compare_DFReportCSVs(args)

        '''Test 9: Comparison should fail - invalid header in Actual'''
        args.logFile = 'test9'
        args.defaultLogFile = r'\\lon7netappdv01-cifs2\robots\Logs\%s\Reports\%s.csv' % (pcname, args.logFile)
        sys.stdout = open(args.defaultLogFile, 'w')
        print 'Test 9: Comparison should fail - invalid header in Actual'
        args.csv2 = os.path.join(csv_basepath, 'Test9_Actual.csv')
        args.csv1 = os.path.join(csv_basepath, 'Test9_Baseline.csv')
        self.compare_DFReportCSVs(args)

        '''Test 10: Comparison should fail - invalid header in Baseline'''
        args.logFile = 'test10'
        args.defaultLogFile = r'\\lon7netappdv01-cifs2\robots\Logs\%s\Reports\%s.csv' % (pcname, args.logFile)
        sys.stdout = open(args.defaultLogFile, 'w')
        print 'Test 10: Comparison should fail - invalid header in Baseline'
        args.csv2 = os.path.join(csv_basepath, 'Test10_Actual.csv')
        args.csv1 = os.path.join(csv_basepath, 'Test10_Baseline.csv')
        self.compare_DFReportCSVs(args)

        '''Test 11: Comparison should pass - all gateways off'''
        args.logFile = 'test11'
        args.defaultLogFile = r'\\lon7netappdv01-cifs2\robots\Logs\%s\Reports\%s.csv' % (pcname, args.logFile)
        sys.stdout = open(args.defaultLogFile, 'w')
        print 'Test 11: Comparison should pass - all gateways off'
        args.ODRFRatesGateway = 'False'
        args.ODRFEquityGateway = 'False'
        args.ODRFCreditGateway = 'False'
        args.DFRatesGateway = 'False'
        args.DFEquityGateway = 'False'
        args.DFCreditGateway = 'False'
        args.JFSARatesGateway = 'False'
        args.csv2 = os.path.join(csv_basepath, 'Test11_Actual.csv')
        args.csv1 = os.path.join(csv_basepath, 'Test11_Baseline.csv')
        self.compare_DFReportCSVs(args)

        '''Test 12: Comparison should pass - Rates gateways off only'''
        args.logFile = 'test12'
        args.defaultLogFile = r'\\lon7netappdv01-cifs2\robots\Logs\%s\Reports\%s.csv' % (pcname, args.logFile)
        sys.stdout = open(args.defaultLogFile, 'w')
        print 'Test 12: Comparison should pass - Rates gateways off only'
        args.ODRFRatesGateway = 'False'
        args.ODRFEquityGateway = 'True'
        args.ODRFCreditGateway = 'True'
        args.DFRatesGateway = 'False'
        args.DFEquityGateway = 'True'
        args.DFCreditGateway = 'True'
        args.JFSARatesGateway = 'False'
        args.csv2 = os.path.join(csv_basepath, 'Test12_Actual.csv')
        args.csv1 = os.path.join(csv_basepath, 'Test12_Baseline.csv')
        self.compare_DFReportCSVs(args)

        '''Test 13: Comparison should pass - credit reports [Ignore gateway]'''
        args.logFile = 'test13'
        args.defaultLogFile = r'\\lon7netappdv01-cifs2\robots\Logs\%s\Reports\%s.csv' % (pcname, args.logFile)
        sys.stdout = open(args.defaultLogFile, 'w')
        print 'Test 13: Comparison should fail - credit reports [Ignore gateway]'
        args.skipFilter = 'True'
        args.ODRFCreditGateway = 'False'
        args.DFCreditGateway = 'False'
        args.csv2 = os.path.join(csv_basepath, 'Test13_Actual.csv')
        args.csv1 = os.path.join(csv_basepath, 'Test13_Baseline.csv')
        self.compare_DFReportCSVs(args)
        args.skipFilter = 'False'
        
        ''' Test 14: Comparison should fail - Single Repository Received & Completed reports not in Actual even though gateways are on'''
        args.logFile = 'test14'
        args.defaultLogFile = r'\\lon7netappdv01-cifs2\robots\Logs\%s\Reports\%s.csv' % (pcname, args.logFile)
        sys.stdout = open(args.defaultLogFile, 'w')
        args.lateFile = 'test14_late'
        args.defaultLateFile = r'\\lon7netappdv01-cifs2\robots\Logs\%s\Reports\%s.csv' % (pcname, args.lateFile)
        print 'Test 14: Comparison should fail - Single Repository Received & Completed reports not in Actual even though gateways are on'
        args.ODRFRatesGateway = 'True'
        args.ODRFEquityGateway = 'True'
        args.ODRFCreditGateway = 'True'
        args.DFRatesGateway = 'True'
        args.DFEquityGateway = 'True'
        args.DFCreditGateway = 'True'
        args.JFSARatesGateway = 'True'
        args.ESMARatesGateway = 'True'
        args.csv2 = os.path.join(csv_basepath, 'Test14_Actual.csv')
        args.csv1 = os.path.join(csv_basepath, 'Test14_Baseline.csv')
        self.compare_DFReportCSVs(args)

        ''' Test 15: Comparison should fail - Multiple Repository Received & Completed reports not in Actual even though gateways are on'''
        args.logFile = 'test15'
        args.defaultLogFile = r'\\lon7netappdv01-cifs2\robots\Logs\%s\Reports\%s.csv' % (pcname, args.logFile)
        sys.stdout = open(args.defaultLogFile, 'w')
        args.lateFile = 'test15_late'
        args.defaultLateFile = r'\\lon7netappdv01-cifs2\robots\Logs\%s\Reports\%s.csv' % (pcname, args.lateFile)
        print 'Test 15: Comparison should fail - Multiple Repository Received & Completed reports not in Actual even though gateways are on'
        args.ODRFRatesGateway = 'True'
        args.ODRFEquityGateway = 'True'
        args.ODRFCreditGateway = 'True'
        args.DFRatesGateway = 'True'
        args.DFEquityGateway = 'True'
        args.DFCreditGateway = 'True'
        args.JFSARatesGateway = 'True'
        args.ESMARatesGateway = 'True'
        args.csv2 = os.path.join(csv_basepath, 'Test15_Actual.csv')
        args.csv1 = os.path.join(csv_basepath, 'Test15_Baseline.csv')
        self.compare_DFReportCSVs(args)

        ''' Test 16: Missing repo rec and completed and other reports. '''
        ''' Note: The idea here is that DTCC reports are not in yet and we have a missing MW report.
        By returning code=5 we will loop waiting for DTCC reports. If we get them comparison will still show failure for missing MW report.'''
        args.logFile = 'test16'
        args.defaultLogFile = r'\\lon7netappdv01-cifs2\robots\Logs\%s\Reports\%s.csv' % (pcname, args.logFile)
        sys.stdout = open(args.defaultLogFile, 'w')
        args.lateFile = 'test16_late'
        args.defaultLateFile = r'\\lon7netappdv01-cifs2\robots\Logs\%s\Reports\%s.csv' % (pcname, args.lateFile)
        print 'Test 16: Comparison should fail - Missing repo rec and completed and other reports.'
        args.ODRFRatesGateway = 'True'
        args.ODRFEquityGateway = 'True'
        args.ODRFCreditGateway = 'True'
        args.DFRatesGateway = 'True'
        args.DFEquityGateway = 'True'
        args.DFCreditGateway = 'True'
        args.JFSARatesGateway = 'True'
        args.ESMARatesGateway = 'True'
        args.csv2 = os.path.join(csv_basepath, 'Test16_Actual.csv')
        args.csv1 = os.path.join(csv_basepath, 'Test16_Baseline.csv')
        self.compare_DFReportCSVs(args)

        ''' Test 17: TSF-4330 Filter out major>1 reports whe gateway is off. '''
        args.logFile = 'test17'
        args.defaultLogFile = r'\\lon7netappdv01-cifs2\robots\Logs\%s\Reports\%s.csv' % (pcname, args.logFile)
        sys.stdout = open(args.defaultLogFile, 'w')
        args.lateFile = 'test17_late'
        args.defaultLateFile = r'\\lon7netappdv01-cifs2\robots\Logs\%s\Reports\%s.csv' % (pcname, args.lateFile)
        print 'Test 17: Comparison should fail - Missing repo rec and completed and other reports.'
        args.ODRFRatesGateway = 'False'
        args.ODRFEquityGateway = 'False'
        args.ODRFCreditGateway = 'False'
        args.DFRatesGateway = 'False'
        args.DFEquityGateway = 'False'
        args.DFCreditGateway = 'False'
        args.JFSARatesGateway = 'False'
        args.ESMARatesGateway = 'False'
        args.csv2 = os.path.join(csv_basepath, 'Test17_Actual.csv')
        args.csv1 = os.path.join(csv_basepath, 'Test17_Baseline.csv')
        self.compare_DFReportCSVs(args)

        ''' Test 18: TSF-4584 Skip checking of USINamespace. '''
        args.logFile = 'test18'
        args.defaultLogFile = r'\\lon7netappdv01-cifs2\robots\Logs\%s\Reports\%s.csv' % (pcname, args.logFile)
        sys.stdout = open(args.defaultLogFile, 'w')
        args.lateFile = 'test18_late'
        args.defaultLateFile = r'\\lon7netappdv01-cifs2\robots\Logs\%s\Reports\%s.csv' % (pcname, args.lateFile)
        print 'Test 18: TSF-4584 Skip checking of USINamespace'
        args.csv2 = os.path.join(csv_basepath, 'Test18_Actual.csv')
        args.csv1 = os.path.join(csv_basepath, 'Test18_Baseline.csv')
        self.compare_DFReportCSVs(args)
        
    def compare_DFReportCSVs(self, args):
        '''
        We compare the contents of the csv files.
        Assuming csv2 is baseline so always correct, we see if the lines in csv1 are present in csv.
        Each line in the csv is made up of several keys | values.
        We compare each key's value to see if its the same. We do skip certain key's which are known to differ..
        If a match is found we skip to next csv line. If a match is not found then report it.

        Return (exitcode) values
            0 = Success
            1 = csv1 not found
            2 = csv2 not found
            3 = reports differ
            4 = invalid csv headers
            5 = late repo rec or completed reports
        '''
        self.csv1, self.csv2 = args.csv1, args.csv2
        self.dict1 = {}
        self.dict2 = {}
        self.dict1_filtered = {}
        self.dict2_filtered = {}
        
        #EU Keys
        self.removeKeys = ('MW Trade ID', 'Report ID', 'Reporter ID', 'Report Initiator ID', 'Our ID', 'Counterparty ID', 'Report Initiated Timestamp', 'Response Received Timestamp', 'DVH', 'MW Minor', 
                            'TradeID', 'ID', 'ReporterLE', 'InitiatorLE', 'OurLEID', 'CptyLEID', 'InitiatedAt', 'ResponseReceivedAt', 'DVH', 'MinorVersion', 'IDContext')
        global exitcode
        global pcname
        exitcode = 0
        xmlReport = {'reportComparison': ''}
        xmlReport_csv1 = {}
        xmlReport_csv1filtered = {}
        xmlReport_csv2 = {}
        xmlReport_csv2filtered = {}
        xmlReport_result = {}
        xmlReport_extracsv1 = {}
        xmlReport_extracsv2 = {}
        xmlReport_csv1filteredreps = {}
        xmlReport_csv2filteredreps = {}
        
        # Store csv1 lines in a dict
        lineNum = 0
        if not os.path.isfile(self.csv1):
            print 'Error=File %s not found' % (self.csv1)
            exitcode = 1
            return False
        with open(self.csv1) as file_object:
            print 'csv1=%s' % (self.csv1)
            for line in csv.DictReader(file_object, delimiter=','):
                filterReport = False
                print line
                lineNum += 1
                data = [(args.ODRFRatesGateway, "ODRF", "Rates", "DTCC GTR", "InterestRate"),
                        (args.ODRFEquityGateway, "ODRF", "Equity", "DTCC GTR", "Equity"),
                        (args.ODRFCreditGateway, "ODRF", "Credit", "DTCC GTR", "Credit"),
                        (args.DFRatesGateway, "DF", "CFTC", "DTCC SDR", "InterestRate"),
                        (args.DFEquityGateway, "DF", "CFTC", "DTCC SDR", "Equity"),
                        (args.DFEquityGateway, "DF ODRF", "CFTC", "DTCC SDR", "Equity"),
                        (args.DFCreditGateway, "DF", "CFTC", "DTCC SDR", "Credit"),
                        (args.JFSARatesGateway, "JFSA", "JFSA", "JTR", "InterestRate"),
                        (args.ESMARatesGateway, "EMIR", "ESMA", "DTCC ETR", "InterestRate")]

                for single in data:
                    self.gateway, self.regime, self.regulator, self.venue, self.assetClass = single
                    if line in filterReports(self.regime, self.regulator, self.venue, self.assetClass, self.gateway, args.skipFilter):
                        filterReport = True
                if filterReport:
                    self.dict1_filtered[str(lineNum)] = line
                    # Convert EU headers into same as API
                    for tag in self.dict1_filtered[str(lineNum)].keys():
                        try:
                            key = self._ConvertEUHeaderToAPIHeader(tag)
                            self.dict1_filtered[str(lineNum)][key] = self.dict1_filtered[str(lineNum)][tag]
                            if key <> tag:
                                del self.dict1_filtered[str(lineNum)][tag]
                        except HeaderException, e:
                            print 'Caught HeaderException in csv1: ', e
                            exitcode = 4
                else:
                    self.dict1[str(lineNum)] = line
                    # Convert EU headers into same as API
                    for tag in self.dict1[str(lineNum)].keys():
                        try:
                            key = self._ConvertEUHeaderToAPIHeader(tag)
                            self.dict1[str(lineNum)][key] = self.dict1[str(lineNum)][tag]
                            if key <> tag:
                                del self.dict1[str(lineNum)][tag]
                        except HeaderException, e:
                            print 'Caught HeaderException in csv1: ', e
                            exitcode = 4

        # if invalid headers detected then exit
        if exitcode == 4:
            return
        
        # Construct XML Dict for csv1 reports
        xmlReport_csv1['csv1'] = {
            'filePath': self.csv1,
            'reports': deepcopy(self.dict1)}

        # Construct XML Dict for csv1_filtered reports
        xmlReport_csv1filtered['csv1'] = {
            'filePath': self.csv1,
            'reports': deepcopy(self.dict1_filtered)}

        # Store csv2 lines in dict
        lineNum = 0
        if not os.path.isfile(self.csv2):
            print 'Error=File %s not found' % (self.csv2)
            exitcode = 2
            return False
        with open(self.csv2) as file_object:
            print 'csv2=%s' % (self.csv2)
            for line in csv.DictReader(file_object, delimiter=','):
                filterReport = False 
                print line
                lineNum += 1
                
                for single in data:
                    self.gateway, self.regime, self.regulator, self.venue, self.assetClass = single
                    if line in filterReports(self.regime, self.regulator, self.venue, self.assetClass, self.gateway, args.skipFilter):
                        filterReport = True
                if filterReport:
                    self.dict2_filtered[str(lineNum)] = line
                    # Convert EU headers into same as API
                    for tag in self.dict2_filtered[str(lineNum)].keys():
                        try:
                            key = self._ConvertEUHeaderToAPIHeader(tag)
                            self.dict2_filtered[str(lineNum)][key] = self.dict2_filtered[str(lineNum)][tag]
                            if key <> tag:
                                del self.dict2_filtered[str(lineNum)][tag]
                        except HeaderException, e:
                               print 'Caught HeaderException in csv2: ', e
                               exitcode = 4
                else:
                    self.dict2[str(lineNum)] = line
                    # Convert EU headers into same as API
                    for tag in self.dict2[str(lineNum)].keys():
                        try:
                            key = self._ConvertEUHeaderToAPIHeader(tag)
                            self.dict2[str(lineNum)][key] = self.dict2[str(lineNum)][tag]
                            if key <> tag:
                                del self.dict2[str(lineNum)][tag]
                        except HeaderException, e:
                            print 'Caught HeaderException in csv1: ', e
                            exitcode = 4
                    

        # if invalid headers detected then exit
        if exitcode == 4:
            return
        
        # Construct XML Dict for csv2 reports
        xmlReport_csv2['csv2'] = {
            'filePath': self.csv2,
            'reports': deepcopy(self.dict2)}

        # Construct XML Dict for csv1_filtered reports
        xmlReport_csv2filtered['csv2'] = {
            'filePath': self.csv2,
            'reports': deepcopy(self.dict2_filtered)}

        
        # Iterate first dictionary
        for line1 in self.dict1.keys():
            # Get single report dictionary
            report1 = self.dict1[line1]
            # Iterate second dictionary
            for line2 in self.dict2.keys():
                # Get single report dictionary
                report2 = self.dict2[line2]
                # Need to remove keys we dont want to test
                for k in self.removeKeys:
                    if report1.has_key(k):
                        del report1[k]
                    if report2.has_key(k):
                        del report2[k]

                # Convert each single report dictionary into a string for easy comparison
                detail2 = dictjoin(report2, '=', ';')
                detail1 = dictjoin(report1, '=', ';')
                if detail1 == detail2:
                    # Match Found so delete matching records from both report dictionaries
                    del self.dict1[line1]
                    del self.dict2[line2]
                    # Break out of loops to start testing next report
                    break

        # Make sure file is empty
        open(args.defaultLateFile, 'w+').close()
        bLatesFound = False
        bExtraFound = False
        for line in self.dict1.keys():
            import ast
            report = ast.literal_eval(str(self.dict1[line]))
            if report.has_key('Status') and (report['Status'] == 'Completed' or report['Status'] == 'Repository Received'):
                bLatesFound = True
                # Detect if the reports have repo rec or completed as Status
                with open(args.defaultLateFile, 'a+') as f:
                    f.write(str(report) + '\n')
            else:
                bExtraFound = True
                # Create XML dictionary
            xmlReport_extracsv1['csv1ExcessReports'] = {'reason': 'Missing reports in Actual csv file'}
            xmlReport_extracsv1['csv1ExcessReports'].update(self.dict1)
            if bExtraFound:
                print 'Result=Extra Report in csv1 %s' % self.dict1[line]
                exitcode = 3
            elif bLatesFound:
                print 'Result=Possibly late reports from DTCC'
                
        xmlReport_csv1filteredreps['csv1FilteredReports'] = xmlReport_csv1filtered

        for line2 in self.dict2.keys():
            print 'Result=Extra Report in csv2 %s' % self.dict2[line2]
            exitcode = 3
            # Create XML dictionary
            xmlReport_extracsv2['csv2ExcessReports'] = {'reason': 'Excess reports in Actual csv file'}
            xmlReport_extracsv2['csv2ExcessReports'].update(self.dict2)

        xmlReport_csv2filteredreps['csv2FilteredReports'] = xmlReport_csv2filtered

            
        xmlReport_result['result'] = {'code': exitcode}
        xmlReport_result['result'].update({'filePath': args.defaultLogFile})
        xmlReport_result['result'].update(xmlReport_extracsv1)
        xmlReport_result['result'].update(xmlReport_csv1filteredreps)
        xmlReport_result['result'].update(xmlReport_extracsv2)
        xmlReport_result['result'].update(xmlReport_csv2filteredreps)
        
        
        xmlReport['reportComparison'] = xmlReport_csv1
        xmlReport['reportComparison'].update(xmlReport_csv2)
        xmlReport['reportComparison'].update(xmlReport_result)

        base = os.path.splitext(args.defaultLogFile)[0]
        xmlFile = base + ".xml"
        xslFile = r'M:\MarkitWire_QTP\SupportApps\pyCompare\xmlReports\pyCompareDiff.xsl'
        htmlFile = base + ".htm"
        self.CreateXMLFile(xmlReport, xmlFile)
        self.CreateHTMLFile(xmlFile, xslFile, htmlFile)
        
        if bLatesFound:
            exit(5)
        
def main(args):
    # Make dir for log output
    logDir = os.path.dirname(args.defaultLogFile)
    if not os.path.exists(logDir):
        os.makedirs(logDir)

    # Make dir for late report file
    lateDir = os.path.dirname(args.defaultLateFile)
    if not os.path.exists(lateDir):
        os.makedirs(lateDir)
        
    # Redirect stdout to our log file.
    sys.stdout = open(args.defaultLogFile, 'w')
    # Detect which type of comparison is required
    if (args.compare == 'DFReportCSV'):
        DFReportCSVCompare = pyCompare()
        if (args.runTest == 'True'):
            # Run internal tests
            DFReportCSVCompare.test_compare_DFReportCSVs(args)
        else:        
            DFReportCSVCompare.compare_DFReportCSVs(args)
    else:
        print 'Error=Unsupported compare method %s' % (args.compare)
        return False
    print exitcode
    sys.exit(exitcode)

if __name__ == '__main__':
    import argparse
    pcname= os.environ['COMPUTERNAME']
    parser = argparse.ArgumentParser()
    parser.add_argument('--compare', default='DFReportCSV', help='what to compare')
    parser.add_argument('--csv1', default='\\\\filerc-wyn\\robots\\Logs\\LON14MSTST064\\Reports\\baseline.csv', help='full path of csv file 1')
    parser.add_argument('--csv2', default='\\\\filerc-wyn\\robots\\Logs\\LON14MSTST064\\Reports\\932AF460-3A33-4603-8A0C-31C3FA33667B.csv', help='full path of csv file 2')
    parser.add_argument('--runTest', default='False', choices=['True', 'False'], help='Set to true to run function tests')
    parser.add_argument('--logFile', default='pyCompare2', help='output log file name')
    parser.add_argument('--lateFile', default='pyCompare2', help='output late reports file name. TSF-3473')
    parser.add_argument('--ODRFRatesGateway', default='True', help='Is the ODRF Rates Gateway On?')
    parser.add_argument('--ODRFEquityGateway', default='True', help='Is the ODRF Equity Gateway On?')
    parser.add_argument('--ODRFCreditGateway', default='True', help='Is the ODRF Credit Gateway On?')
    parser.add_argument('--DFRatesGateway', default='True', help='Is the DF Gateway On for Rates?')
    parser.add_argument('--DFEquityGateway', default='True', help='Is the DF Gateway On for Equity?')
    parser.add_argument('--DFCreditGateway', default='True', help='Is the DF Gateway On for Credit?')
    parser.add_argument('--JFSARatesGateway', default='True', help='Is the JFSA Gateway On for Rates?')
    parser.add_argument('--ESMARatesGateway', default='True', help='Is the ESMA Gateway On for Rates?')
    parser.add_argument('--skipFilter', default='False', help='Skip the filtering of reports')

    args = parser.parse_args()
    args.defaultLogFile = r'\\lon7netappdv01-cifs2\robots\Logs\%s\Reports\%s.csv' % (pcname,args.logFile)
    args.defaultLateFile = r'\\lon7netappdv01-cifs2\robots\Logs\%s\Reports\%s.csv' % (pcname,args.lateFile)
    main(args)
    

