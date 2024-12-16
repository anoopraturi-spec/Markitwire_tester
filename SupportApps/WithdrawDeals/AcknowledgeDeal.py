# A pyapi implementation of QTP Process Sheet: d:\Perforce\testing\MarkitWire_QTP\TestProcesses\DealSink_Processes.xls


from pyapi.util import *
from pyapi.swxml import GetValue
from pyapi.deal import CompleteDirectDeal
from pyapi.mwxml.mwPrivateData import *

from time import time, localtime, strftime

class Test__AcknowledgeActiveDeals(PyAPITestCase):
    #users = {'sender':           'SWDWS042bankAdapi1',
    #         'receiver':         'SWDWS042bankBdapi1'}

    trades = ('{{M:\\MarkitWire_QTP\\TradeData\\SWDML\\OIS\\01_30_18119_Regression.xml.swdml.xml}}',)

    def testAcknowledgeActiveDeals(self):
        from __main__ import args

        def timestamp():
            now = time()
            _localtime = localtime(now)
            milliseconds = '%03d' % int((now - int(now)) * 1000)
            return strftime('%H:%M:%S.', _localtime) + milliseconds

        def AcknowledgeActiveDeal(user, dealId):
            try:
                print '%s : Acknowledging active deal id: %s' % (timestamp(), dealId)
                dvh = user.DealGetVersionHandle(int(dealId), -1, -1, -1)
                user.DealAcknowledge(dvh)
            except Exception, e:
                print e

        def WithdrawActiveDeal(user, dealId):
            try:
                print '%s : Withdrawing active deal id: %s' % (timestamp(), dealId)
                dvh = user.DealGetVersionHandle(int(dealId), -1, -1, -1)
                user.DealWithdraw(dvh)
            except Exception, e:
                print e
                
        def GetActiveDealCount(user):
            try:
                totalActiveDeals = user.GetActiveDealCount()
                print '%s has %s active deals' % (user.userName, totalActiveDeals)
                return totalActiveDeals
            except Exception, e:
                print e
                
        def GetActiveDeals(user):
            try:
                GetActiveDealCount(user)
                return user.GetActiveDealIDs()
            except Exception, e:
                print e

        users = {'user': args.user}
        if getattr(args, 'testUser', None):
            users['testUser'] = args.testUser
        users = self.loginUsers(users)
        ackUser = users[0]
        if getattr(args, 'testUser', None):
            testUser = users[1]
        
        if False:
            for _ in xrange(0, 501):
                for trade in self.trades:
                    try:
                        testUser.defaultLE, ackUser.defaultLE = 'DWS042BKLEA1', 'DWS042BKLEB1'
                        ackUser.pd = PrivateData(swTradingBookId='Book1').toxml()
                        deal = CompleteDirectDeal(testUser, ackUser, trade, submitOnly=True)
                        print trade, '-->', deal['dealId']
                        ackUser.DealPickup(deal['receiver'], ackUser.pd)
                        WithdrawActiveDeal(testUser, deal['dealId'])
                    except Exception, e:
                        print e
        if False:
            for dealId in GetActiveDeals(testUser).split():
                WithdrawActiveDeal(testUser, dealId)
        if True:
            for dealId in GetActiveDeals(ackUser).split():
                AcknowledgeActiveDeal(ackUser, dealId)
        print '-'*70
        GetActiveDealCount(ackUser)
            
            
if __name__ == "__main__":
    import sys
    import argparse
    parser = argparse.ArgumentParser()

    parser.add_argument('--testUser', default=None, help='UserName of sender user')
    parser.add_argument('--user', default=None, help='UserName of user performing the Acknowledgements')

    args = parser.parse_args()

    main_test(argv=[sys.argv[0]])
