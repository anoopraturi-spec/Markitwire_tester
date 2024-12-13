import logging
import datetime

from pyapi.util import APIError
from pyapi.swxml import GetValue, EvalXPath
from pyapi.mwxml.mwSinkQuery import sqPrivateData, SinkQuery
from pyapi.mwxml.mwTransferRecipient import TransferRecipient
from pyapi.mwxml.mwPrivateData import PrivateData
from pyapi.session import APISession
import swig_pyapi

class TransferAndRelease(object):
    def __init__(self, args):
        dateTag = datetime.datetime.now().strftime("%Y-%b-%d_%H-%M-%S")
        logging.basicConfig(filename=dateTag + "_" + args.filename, format='%(asctime)s %(message)s', level=logging.INFO)
        self.logger = logging.getLogger()
        self.logger.info('START')

        # the details of the super user who will transfer the deals
        self.super_user = [args.superuser_username, args.superuser_password]

        # the details of the user who will have the deals transfered to, who in turn will release those deals
        self.transfer_to_user = [args.username, args.password]

        # Login
        self.session = APISession()
        self.session.Connect(args.server, 240, None)
        self.session.Login(self.super_user[0], self.super_user[1] )
        
        self.transfer_to_session = APISession()
        self.transfer_to_session.Connect(args.server, 240, None)
        self.transfer_to_session.Login(self.transfer_to_user[0], self.transfer_to_user[1])

    def should_process_trade(self, trade):
        return GetValue(trade, "swTradeStatus") == "New" and GetValue(trade, "swPrivateBookingState") == "Done"
    
    def should_action_trade(self, trade):
        return GetValue(trade, "/DealStateInfo/Deal[1]/BrokeredDeal") == "true"

    def action_goldman_sachs_deal(self, tradeId):
        dvh = self.session.DealGetVersionHandle(int(tradeId), swig_pyapi.SWS_LATESTVERSION, swig_pyapi.SWS_LATESTVERSION, swig_pyapi.SWS_MYSIDE)
        xml = self.session.DealGetXML(dvh, swig_pyapi.SW_DEAL_STATE_INFO_1_0, swig_pyapi.SWX_DealStateInfo)
        
        if(self.should_action_trade(xml)):

            self.logger.info('Super transfer user %s about to transfer deal with trade Id: %s to user: %s', self.super_user[0], tradeId, self.transfer_to_user[0])

            recipXML = TransferRecipient(UserId=self.transfer_to_user[0])

            dvh = self.session.DealTransfer(dvh, "<PrivateData/>", recipXML, "")
            self.logger.info('Deal with trade Id: %s has been transferred to user: %s', tradeId, self.transfer_to_user[0])
            # will block until the transferee is able to pick up the deal
            transfer_dvh = self.transfer_to_session.waitFor({'dealId': int(tradeId), 'newState': swig_pyapi.SWDS_IncomingTransfer})['dvh']

            pd = PrivateData(self.transfer_to_session)
            transfer_dvh = self.transfer_to_session.DealPickup(transfer_dvh, pd)
            self.logger.info('Deal with trade Id: %s has been been picked up by user: %s', tradeId, self.transfer_to_user[0])
            transfer_dvh = self.transfer_to_session.DealRelease(transfer_dvh, pd)
            self.transfer_to_session.waitFor({'dealId': int(tradeId), 'newStateStr': 'Released'})

            self.logger.info('Deal with trade Id: %s has been been released by user: %s', tradeId, self.transfer_to_user[0])
            self.logger.info('#######################################################################################')
        else:
            self.logger.info('Deal with trade Id: %s has NOT been actioned because it is not a brokered trade', tradeId)
     
    def process_goldman_sachs_deals(self):
        self.logger.info('Retrieve ALL the brokered "CDS Matrix and Index "Done" trades where the contract State is "New"')
    
        xml =  self.session.QueryDeals(SinkQuery(sqPrivateData(swPrivateBookingState='Done'), ContractState='New'))
        rows  = EvalXPath(xml, "//QueryRow")
        number_of_rows = len(rows)
        self.logger.info('Number of deals retrieved - Those that are "Done and NEW": %s', number_of_rows)
        if number_of_rows != 0:
            for row in rows:
                # just to make sure the QueryDeals filtered results as specified (perhaps a redundant call)
                if self.should_process_trade(row):
                    try:
                        self.action_goldman_sachs_deal(GetValue(row, "tradeId"))
                    except APIError as e:
                        self.logger.error('Actioning Trade: %s has caused an API exception: %s', GetValue(row, "tradeId"), e)
                        continue
                    except Exception as e:
                        self.logger.error('Actioning Trade: %s has caused an exception %s - will have to STOP processing !!!', GetValue(row, "tradeId"), e)
                        raise
        else:
            self.logger.warning('NOTHING TO DO as Sink query returned NO trades')
    

if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser()
    parser.add_argument('-su',  action='store', dest='superuser_username', required=True, help='superUserName')
    parser.add_argument('-sup', action='store', dest='superuser_password', required=False, help='Password for super user API login (defaults to super username)')
    parser.add_argument('-u',   action='store', dest='username', required=True, help='userName')
    parser.add_argument('-p',   action='store', dest='password', required=False, help='Password for API login (defaults to username)')
    parser.add_argument('-s',   action='store', dest='server', required=False, default=None, help='TMS server hostname:port (by default attempts to connect to your local dev server)')
    parser.add_argument('-f',   action='store', dest='filename', required=False, default=None, help='The name of the log file (by default it is DatTime_log.log)')

    args =  parser.parse_args()
   
    if args.password is None:
        args.password = args.username

    if args.superuser_password is None:
        args.superuser_password = args.superuser_username
    
    if args.filename is None:
        args.filename = 'log.log'
 
    obj = TransferAndRelease(args)
    obj.process_goldman_sachs_deals()
    
