"""
API test script for submitting direct deals via a csv file

#FIXME: take trades to clearing house
#FIXME: perform negative tests

"""

from swig_pyapi import *
from pyapi.util import *
from pyapi.swxml import ReaddressDirectDeal, PrivateData
from pyapi.deal import CompleteDirectDeal
import glob
import os
import stat

class TestCSVToXMLSubmit(PyAPITestCase):

    users = { 'sender'      : 'SWDWS042bankAdapi1',
              'receiver'    : 'SWDWS042bankBdapi1'}

    # args.csvFile = r'C:\\PyCom\\sample_trades\\csv\\Backload\\dataRows.csv'
    
    def testCSVToXML(self):
        """ 
        """
        from __main__ import args
        
        f = file(args.csvFile, 'r').readlines()
        cols = f[0]
        data = f[1:]
        for row in data:
            try:
                if not os.path.exists(args.xmlOutPath):
                    os.makedirs(args.xmlOutPath)
                key = row.split(',')
                xmlFilename = os.path.join(args.xmlOutPath, key[0] + '.xml.swdml.xml')
                xml = self.sender.CSVToXML('LongSWDML', '4-2', swig_pyapi.SW_CSV_FAMILY_BACKLOAD, cols, row)
                
                try:
                    #Open file for writing
                    with open(xmlFilename, 'w') as f:
                        print 'INFO    : CREATING File %s' % xmlFilename
                        f.write(xml)
                except IOError as e:
                    print 'ERROR   : %s' % e
                    
                #print xml
                #xml = ReaddressDirectDeal(xml, self.sender, self.receiver)
                #deal = CompleteDirectDeal(self.sender, self.receiver, xml)[0]
                #print deal['dealId']
            except Exception, e:
                print '***', e

if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser()
    parser.add_argument('--csvFile', help='Full path to csv file')
    parser.add_argument('--xmlOutPath', help='Full path to xml output directory')
    
    args = parser.parse_args()
    main_test(argv=[sys.argv[0]])
