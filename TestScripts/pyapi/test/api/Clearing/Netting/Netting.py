#__author__='apoorv.parmar'
from pyapi.util import *
from pyapi.swxml import SetValue, GetValue, Print, ImportFragmentAfter
from pyapi.mwxml.mwPrivateData import PrivateData
from pyapi.deal import CompleteDirectDeal
import swig_pyapi
import sys
import argparse
from pyapi.util import PyAPIError


class Test_Netting_Beta_Trades(PyAPITestCase):
    users = {'sender':'NPC072BankAtrader3',
             'receiver':'NPC072bankBtrader3',
             'BOA':'baml_frosita1'}


    def testNetting(self):
        self.sender.defaultLE, self.receiver.defaultLE= 'NPC072BKLEA1', 'NPC072BKLEB1'
        self.sender.bic, self.receiver.bic= self.sender.defaultLE, self.receiver.defaultLE
        self.sender.pd = PrivateData(swTradingBookId='AutoProcessingBook').toxml()
        self.receiver.pd = PrivateData(swTradingBookId='AutoProcessingBook').toxml()
        self.BOA.pd = PrivateData(swTradingBookId='AutoProcessingBook').toxml()
        trade_list_output = args.outputFile

        
        
        #Open the List containing the Beta Id's and Create a list
        with open(args.tradeList, 'r') as f:
            deal_id_list = [line.rstrip('\n') for line in f.readlines()]
        print deal_id_list

        #Picks up the Deal Id from the List, Fetches the SWDML and Writes the SWDML to file
        for deal_id in deal_id_list:
            dvh = self.BOA.DealGetVersionHandle(int(deal_id), swig_pyapi.SWS_LATESTVERSION, swig_pyapi.SWS_LATESTVERSION, swig_pyapi.SWS_MYSIDE)
            swdml_sender = self.BOA.DealGetSWDML('4.2',dvh)
                       
                        
            #Replace the Party A detail from CCP to Bank and set the AutoSendForClearing tag to True
            swdml_sender = SetValue(swdml_sender,'//fpml:swLongFormTrade/fpml:swStructuredTradeDetails/fpml:FpML/fpml:party[@id="partyA"]/fpml:partyId', 'NPC072BKLEA1')
            swdml_sender = SetValue(swdml_sender,'//fpml:swLongFormTrade/fpml:swStructuredTradeDetails/fpml:FpML/fpml:party[@id="partyA"]/fpml:partyName', 'NPC072bklegalentityA1')
            swdml_sender = SetValue(swdml_sender,'//fpml:swLongFormTrade/fpml:swStructuredTradeDetails/fpml:FpML/fpml:party[@id="partyB"]/fpml:partyId', 'NPC072BKLEB1')
            swdml_sender = SetValue(swdml_sender,'//fpml:swLongFormTrade/fpml:swStructuredTradeDetails/fpml:FpML/fpml:party[@id="partyB"]/fpml:partyName', 'NPC072bklegalentityB1')
            swdml_sender = ImportFragmentAfter(swdml_sender, '//swml:swStandardSettlementInstructions', '<swAutoSendForClearing>true</swAutoSendForClearing>', namespace='swml')
            
            print "Party Id and Party Name Values changed for:", deal_id

            with open(r"c:\mstestconfig\{d}_swdml.xml".format(d=dvh), 'w+') as f:
                f.write(Print(swdml_sender))

            #Create New Deal
            try:             
                deal_id_new = CompleteDirectDeal(self.sender, self.receiver, swdml_sender)
            except PyAPIError as a:
                with open(trade_list_output, 'ab+') as f:
                   f.write('Original dealid: {deal_id}\t" Error Occurred while submission: " {Error)\n'.format(deal_id=deal_id,Error=str(a)))
                   continue
                               
            print "The New Trade is Released:", deal_id_new['dealId']
            
            try:
                #Get SWML for Party A trades
                dvh_a = self.sender.waitFor({'dealId':deal_id_new['dealId'], 'contractState': 'Cancelled'})['dvh']
                swml_a = self.sender.DealGetSWML(swig_pyapi.SWML_RECOMMENDED,dvh_a)
            
            
                #Get SWML for Party B trades
                dvh_b = self.receiver.waitFor({'dealId':deal_id_new['dealId'], 'contractState': 'Cancelled'})['dvh']
                swml_b = self.receiver.DealGetSWML(swig_pyapi.SWML_RECOMMENDED,dvh_b)

            
                #Get Beta ID's for both the Parties 
                beta_a = GetValue(swml_a, "//fpml:swExtendedTradeDetails/fpml:swTradeHeader/fpml:swAssociatedTrades/fpml:swAssociatedTrade")
                beta_b = GetValue(swml_b, "//fpml:swExtendedTradeDetails/fpml:swTradeHeader/fpml:swAssociatedTrades/fpml:swAssociatedTrade")

            except PyAPIError as a:
                with open(trade_list_output, 'ab+') as f:
                   f.write('Original dealid: {deal_id}\tNew dealid: {deal_id_new}\t "Error Occured while Fetching the SWML:Contract State may not be Cancelled:  "\t{error}\n'.format(deal_id=deal_id,deal_id_new=deal_id_new['dealId'],error=str(a)))
                   continue

            print "New deal written to file: ", deal_id_new['dealId']

            with open(trade_list_output, 'ab+') as f:
                f.write('Original dealid: {deal_id}\tNew dealid: {deal_id_new}\tBetaID: {beta_a}\tGammaID: {beta_b}\n'.format(deal_id=deal_id,deal_id_new=deal_id_new['dealId'], beta_a=beta_a, beta_b=beta_b))
            
if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument('--tradeList', help='Input trade file')
    parser.add_argument('--outputFile', help='Output file')
    args = parser.parse_args()
    main_test(argv=[sys.argv[0]])