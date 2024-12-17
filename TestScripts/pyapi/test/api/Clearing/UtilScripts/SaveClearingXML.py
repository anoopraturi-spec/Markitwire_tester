# Util Script to save Clearing XML to a file for specified trade Ids

from pyapi.util import *
import os

class Clearing_SaveClearingXML(PyAPITestCase):
    users = {'chUser': 'lch_pyapi'}

    def saveXML(self, fileName, output):
        with open(fileName, 'w') as f:
            f.write(str(output))
    
    def testSaveClearingXML(self):
        from __main__ import args

        with open(args.dealIdFile) as f:
            dealIds = f.readlines()
            print dealIds
            for dealId in dealIds:
                dealId = dealId.strip()
                print 'Processing...',dealId
                
                # GetDVH
                dvh = self.chUser.DealGetVersionHandle(int(dealId), swig_pyapi.SWS_LATESTVERSION, swig_pyapi.SWS_LATESTVERSION, swig_pyapi.SWS_MYSIDE)

                # GetClearingXML
                clearingXML = self.chUser.DealGetClearingXML(dvh, swig_pyapi.FpML_4_2)
                
                # Construct filename
                filename = os.path.join(args.storeDir, dealId + '.xml')
                print filename
                
                # Write to file
                self.saveXML(filename, clearingXML)

if __name__ == '__main__':
    import sys
    import argparse
    parser = argparse.ArgumentParser()

    parser.add_argument('--storeDir', default=r'X:\_Users\MusaP\ClearingXML', help='Directory for storing ClearingXML files.')
    parser.add_argument('--dealIdFile', default='', help='Full path to file containing DealIds. Each dealId needs to be on a separate line.')

    args = parser.parse_args()

    main_test(argv=[sys.argv[0]])
