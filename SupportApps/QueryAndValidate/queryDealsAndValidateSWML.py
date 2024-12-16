""" A little script to query deals for today and validate the swml for them """

import datetime
import subprocess
import os.path
from pyapi.util import *
from pyapi.swxml import EvalXPath, Parse, SaveXml, GetValue

GlobalSessions = []
startDate = datetime.now().strftime('%Y%m%d')
query = '<SinkQuery><ActivityStartDate>%s</ActivityStartDate><ActivityEndDate>%s</ActivityEndDate><ExtendedInfo>1</ExtendedInfo><activityType>All</activityType></SinkQuery>' % (startDate, startDate)
xsdrootpath = 'X:\\perforce\\dev92patch\\api\\files'
outputfile = 'C:\\MSTestConfig\Validation_Output.txt'
xalanpath = 'X:\\QTPEnv\\MarkitWire_QTP\\SupportApps\\XMLValidation\\Xalan\\xalan.exe'

#                         Product                            SWML Version         XSD Filename
swmlVersionsByProduct = {'SingleCurrencyInterestRateSwap': [(swig_pyapi.SWML_3_1, ''),
                                                            (swig_pyapi.SWML_4_2, 'swml-ird-main-4-2.xsd')],
                         'OIS'                           : [(swig_pyapi.SWML_3_1, ''),
                                                            (swig_pyapi.SWML_4_2, 'swml-ird-main-4-2.xsd')],
                         'FRA'                           : [(swig_pyapi.SWML_3_1, ''),
                                                            (swig_pyapi.SWML_4_2, 'swml-ird-main-4-2.xsd')],
                         'CapFloor'                      : [(swig_pyapi.SWML_3_1, ''),
                                                            (swig_pyapi.SWML_4_2, 'swml-ird-main-4-2.xsd')],
                         'Swaption'                      : [(swig_pyapi.SWML_3_1, ''),
                                                            (swig_pyapi.SWML_4_2, 'swml-ird-main-4-2.xsd')]
                        }

def main(username):
    """ main executing function to log users in, query deals and validate SWML """  
    def _getQueryResult(session, query):
        """ Perform api query and return result """
        xml = session.QueryDeals(query)
        return [int(node.text) for node in EvalXPath(xml, '//tradeId')]
    
    def _validateSWML(session, tradeIds=[]):
        """ validate SWML versions """
        if not tradeIds:
            print "No deals found for user:", session.userName
        for tradeId in tradeIds:
            print "For DealID: ", tradeId
            # Get DVH of latest
            dvh = session.DealGetVersionHandle(tradeId, swig_pyapi.SWS_LATESTVERSION, swig_pyapi.SWS_LATESTVERSION, swig_pyapi.SWS_MYSIDE)
            print "    - dvh = ", dvh
            print "    - getting swml using recommended version: ", swig_pyapi.SWML_RECOMMENDED
            swml = session.DealGetSWML(swig_pyapi.SWML_RECOMMENDED, dvh)
            product = GetValue(Parse(swml), '//fpml:swProductType')
            try:
                for ver, xsd in swmlVersionsByProduct[product]:
                    print "    - getting swml using version: ", ver
                    swml = session.DealGetSWML(ver, dvh)
                    if xsd == '':
                        print "    - skipping swml validation using xsd"
                    else:
                        filename = os.path.join(xsdrootpath, dvh + '.xml.swml.xml')
                        SaveXml(swml, file_=filename)
                        if os.path.isfile(outputfile):
                            os.remove(outputfile)
                        xalan_cmd = xalanpath + ' -v -o ' + outputfile + ' ' + filename + ' ' + os.path.join(xsdrootpath, xsd)
                        p = subprocess.Popen(xalan_cmd, stdout=subprocess.PIPE, shell=True)
                        return_code = p.wait()
                        if os.path.isfile(outputfile):
                            print '    - validation = PASSED'
                        else:
                            print '    - validation = FAILED'
            except KeyError as e:
                print "    - UNSUPPORTED Product. Please update the swmlVersionsByProduct dict for product: ", product

    try:
        password = username
        session = APITestSession()
        session.Login(username, password)
        GlobalSessions.append(session)
        _validateSWML(session, _getQueryResult(session, query))
    finally:
        for session in GlobalSessions:
            session.Logout()
            session.Disconnect()

if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(usage = """ %prog [options] <Username> """)

    parser.add_argument('-u', '--username',
                      help = 'username. E.g. SWDWS001bankAdapi1')
    args = parser.parse_args()
    if args.username:
        print "Using username: " + args.username
        main(args.username)
    else:
        print "Please supply a username"
