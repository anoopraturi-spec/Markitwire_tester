""" A little script to validate xml files
Ok heres the plan
Step 1: Get XSD name from xml file and validate
Step 2: 
"""

import datetime
import subprocess
import os.path
import glob
import logging
from pyapi.util import *
from shutil import copyfile

xalanpath = 'X:\\QTPEnv\\MarkitWire_QTP\\SupportApps\\XMLValidation\\Xalan\\xalan.exe'

class pyLogging():
    def __init__(self, logname, logfile):
        self.logger = logging.getLogger(logname)
        
        self.hdlr = logging.FileHandler(logfile)
        formatter = logging.Formatter('%(asctime)s %(levelname)s %(message)s')
        self.hdlr.setFormatter(formatter)
        self.logger.addHandler(self.hdlr) 
        self.logger.setLevel(logging.INFO)
    def info(self, message):
        self.logger.info(message)
    def close_logging(self):
        self.hdlr.flush()
        self.hdlr.close()
        #self.logger.shutdown()
        #self.logger.getLogger(None).handlers = []

class XSDNotFound(Exception):
    '''A user-defined exception class.'''
    def __init__(self, xsdfile):
        Exception.__init__(self)
        self.xsdfile = xsdfile

class XMLValidation:
    def __init__(self, xmlfile, xsdpath, output, xmltype, logfile):
        self.xsdpath = xsdpath
        self.xmlfile = xmlfile
        self.outputfile = output
        self.xmlType = xmltype
        self.logger = pyLogging("xml_validation", logfile)
        self.testValidation()
        #self.logger.close_logging()

    def _setDebugValues(self):
        """ Will be replaced with ArgParser """

        # XSD File Path
        self.xsdpath = r"C:\Perforce\dev\api\files"
        #self.xsdpath = r'X:\Perforce\dev\api\files'

        # Source Directory / File
        #self.xmlfile = r'X:\QTPEnv\MarkitWire_QTP\TradeData\SWDML\SingleCurrencyInterestRateSwap\4_2\42_IRS_DKK.xml.swdml.xml'
        #self.xmlfile = r'X:\QTPEnv\MarkitWire_QTP\TradeData\SWDML\SingleCurrencyInterestRateSwap\4_2\FAIL_42_IRS_DKK.xml.swdml.xml'
        #self.xmlfile = r'X:\QTPEnv\MarkitWire_QTP\TradeData\SWDML\SingleCurrencyInterestRateSwap\4_2\XSD_42_IRS_DKK.xml.swdml.xml'
        self.xmlfile = r'X:\QTPEnv\MarkitWire_QTP\TradeData\SWDML\SingleCurrencyInterestRateSwap\4_2'

        # Validation Output File
        self.outputfile = r"C:\MSTestConfig\Validation_Output.txt"

        # Type of XML to Validate
        self.xmlType = 'SWDML'
        #self.xmlType = 'SWBML'

    def _ListXMLSourceFiles(self):
        """ """
        return glob.glob(os.path.join(self.xmlfile, '*.xml.' + self.xmlType + '.xml')) if os.path.isdir(self.xmlfile) else glob.glob(self.xmlfile)
    
    def _GetXSDFromXML(self):
        """ populates the xsdfile attribute retreived from xml """      
        for line in open(self.xmlfile, 'r'):
            if 'xsi:schemaLocation' in line:
                self.xsdfile = string.splitfields(line, sep=' ')[-1][0:-3]
                #Check self.xsd file exists
                if not os.path.isfile(os.path.join(self.xsdpath, self.xsdfile)):
                    raise XSDNotFound(os.path.join(self.xsdpath, self.xsdfile))
                break;
                
    def _PerformXMLValidation(self):
        # Save XML File into same dir as XSD's
        try: 
            copyfile(self.xmlfile, os.path.join(self.xsdpath, os.path.basename(self.xmlfile)))
            # Remove validation output file
            if os.path.isfile(self.outputfile):
                os.remove(self.outputfile)
            # Perform validation using xerces/xalan
            xalan_cmd = xalanpath + ' -v -o ' + self.outputfile + ' ' + os.path.join(self.xsdpath, os.path.basename(self.xmlfile)) + ' ' + os.path.join(self.xsdpath, self.xsdfile)
            p = subprocess.Popen(xalan_cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, shell=True)
            return_code = p.wait()
            stdout, stderr = p.communicate()
            # Output result of validation
            result = 'Passed' if os.path.isfile(self.outputfile) else 'Failed'
            self.logger.info("Validation of {0} using {1} : {2}".format(self.xmlfile, self.xsdfile, result))
            if stderr <> "":
                self.logger.info("{0}".format(stderr))
        except Exception, e:
            self.logger.log("Exception: Captured", e)

    def testValidation(self):
        try:
            for file in self._ListXMLSourceFiles():
                self.xmlfile = file
                self._GetXSDFromXML()
                self._PerformXMLValidation()
        except XSDNotFound:
            self.logger.info("Validation of {0} using {1} : {2}".format(self.xmlfile, self.xsdfile, "Failed"))
            self.logger.info("Exception: XSD file not found - " + os.path.join(self.xsdpath, self.xsdfile))
        except Exception, e:
            self.logger.info("Exception:", e)
            
def main(xmlfile, xsdpath, output, xmlType, logfile):
    """ main executing function to... """
    #xsdpath = r"C:\Perforce\dev\api\files"
    #xmlfile = r'X:\QTPEnv\MarkitWire_QTP\TradeData\SWDML\SingleCurrencyInterestRateSwap\4_2\42_IRS_DKK.xml.swdml.xml'
    #output = r"C:\MSTestConfig\Validation_Output.txt"
    #xmlType = 'SWDML'
    ValidateXML = XMLValidation(xmlfile, xsdpath, output, xmlType, logfile)

if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(usage = """ %prog [options] <filepath> <xsdpath> <outputfile> <xmltype> """)

    parser.add_argument('-f', '--filepath', help = 'filepath. E.g. C:\temp\trade1.xml.swdml.xml')
    parser.add_argument('-x', '--xsdpath', help = 'xsdpath. E.g. C:\perforce\dev\api\files')
    parser.add_argument('-o', '--output', help = 'output. E.g. C:\temp\output.txt')
    parser.add_argument('-t', '--xmltype', help = 'xmltype. E.g. swdml')
    parser.add_argument('-l', '--logfile', help = 'logfile. E.g. C:\temp\output.log')
    args = parser.parse_args()
    if args.filepath:
        main(args.filepath, args.xsdpath, args.output, args.xmltype, args.logfile)
        print "****** Please review validation output in {0} ******".format(args.logfile)
    else:
        print "Please supply an xml filepath"

