import os
from ddt import data
from core.logs import Logger, logged
from core.test_decorators import test_level, timed, log_per_test
from nose.tools import istest, nottest
from platform_unification.common.base import FunctionalLevelBase
from platform_unification.common.matching_tools import matching_data, DataCombinations, generate_deal_rate
from platform_unification.common.pu_test_decorators import (story, epic, system_type, system_function, submission,
                                                            system_workflow, transaction_lifecycle, responses, debug,
                                                            jira_issue, disabled)

base_dir = os.path.join(os.getenv('QA_TEST_SRC', r'/opt/project'), 'platform_unification', 'trade_messages', 'fx')

@istest
@matching_data
class PTETerminations(FunctionalLevelBase):
    trade_data = [
        {'tradeIndex': '1',
         'tradeFile': os.path.join(base_dir, 'fxoption', 'py_FXOPTION_TRADE_New_A_To_MarkitSERV_Submit_European.xml')},
        {'tradeIndex': '2',
         'tradeFile': os.path.join(base_dir, 'fxoption', 'py_FXOPTION_TRADE_New_A_To_MarkitSERV_Submit_American.xml')}]

    trade_updates = [
        {'dataIndex': 1, 'dataUpdates': {}},
    ]

    combined_ = DataCombinations(trade_data, trade_updates)

    def __init__(self):
        super(PTETerminations, self).__init__()

    @disabled
    @istest
    @epic(['MCPD-75'])
    @story(['MCPD-378', 'MCPD-613'])
    @system_type('Matching')
    @system_workflow('Matching')
    @system_function('Bilateral Trade')
    @transaction_lifecycle('New')
    @submission('MQ')
    @log_per_test
    @timed
    @data(*combined_.combinations)
    def TerminationOnConfirmed(self, data_):
        """"""
        self.log.info('Step 1: PartyA submits a trade via MQ')
        t1 = self.Submit_New_Trade_To_MQ(data_['tradeFile'])
        t2 = self.Submit_New_Trade_To_MQ(t1, data_['dataUpdates'], switch_party_=True)
        self.log.info('Expected Result: Both trades are automatched')

        self.log.info('Step 3: PartyA checks for Confirmed State')
        response_data = {'status':                            'Confirmed',
                         'sendTo':                            self.Get_Value_From_Message(t1, 'SentBy'),
                         'assertedEvent_tradeId_TradeRefNbr': self.Get_Value_From_Message(t1, 'tradeId_TradeRefNbr'),
                         'proposedMatch_tradeId_TradeRefNbr': self.Get_Value_From_Message(t2, 'tradeId_TradeRefNbr')}
        r2 = self.Get_Response_Message_From_MQ(**response_data)

        self.log.info('Step 4: PartyB checks for Confirmed State')
        response_data = {'status':                            'Confirmed',
                         'sendTo':                            self.Get_Value_From_Message(t2, 'SentBy'),
                         'assertedEvent_tradeId_TradeRefNbr': self.Get_Value_From_Message(t2, 'tradeId_TradeRefNbr'),
                         'proposedMatch_tradeId_TradeRefNbr': self.Get_Value_From_Message(t1, 'tradeId_TradeRefNbr')}
        r3 = self.Get_Response_Message_From_MQ(**response_data)
        self.log.info('Trades are in Confirmed State')

        self.log.info('PartyA: Submit a Termination on the r2')
        t3 = self.Submit_PTE_Termination_Trade_To_MQ(r2, product='fxoption')
        self.log.info('Termination Done')

        self.log.info('PartyA: Submit a Termination on the r2')
        trade_ref_no = self.Get_Trade_Ref_Number(r3.to_xml())
        match_Id = self.Get_Match_id(r3.to_xml())
        t4 = self.Submit_PTE_Termination_Trade_To_MQ(t3, trade_ref_no, switch_party=True,  product='fxoption')
        self.log.info('Termination Done')


    @istest
    @epic(['MCPD-75'])
    @story(['MCPD-378', 'MCPD-613'])
    @system_type('Matching')
    @system_workflow('Matching')
    @system_function('Bilateral Trade')
    @transaction_lifecycle('New')
    @submission('MQ')
    @log_per_test
    @timed
    @data(*combined_.combinations)
    def PartialTerminationOnConfirmed(self, data_):
        """"""
        self.log.info('Step 1: PartyA submits a trade via MQ')
        t1 = self.Submit_New_Trade_To_MQ(data_['tradeFile'])
        t2 = self.Submit_New_Trade_To_MQ(t1, data_['dataUpdates'], switch_party_=True)
        self.log.info('Expected Result: Both trades are automatched')

        self.log.info('Step 3: PartyA checks for Confirmed State')
        response_data = {'status':                            'Confirmed',
                         'sendTo':                            self.Get_Value_From_Message(t1, 'SentBy'),
                         'assertedEvent_tradeId_TradeRefNbr': self.Get_Value_From_Message(t1, 'tradeId_TradeRefNbr'),
                         'proposedMatch_tradeId_TradeRefNbr': self.Get_Value_From_Message(t2, 'tradeId_TradeRefNbr')}
        r1 = self.Get_Response_Message_From_MQ(**response_data)

        self.log.info('Step 4: PartyB checks for Confirmed State')
        response_data = {'status':                            'Confirmed',
                         'sendTo':                            self.Get_Value_From_Message(t2, 'SentBy'),
                         'assertedEvent_tradeId_TradeRefNbr': self.Get_Value_From_Message(t2, 'tradeId_TradeRefNbr'),
                         'proposedMatch_tradeId_TradeRefNbr': self.Get_Value_From_Message(t1, 'tradeId_TradeRefNbr')}
        r2 = self.Get_Response_Message_From_MQ(**response_data)
        self.log.info('Trades are in Confirmed State')

        self.log.info('PartyA: Submit a Termination on the confirmed trade response r2')
        notional = self.Get_Value_From_Message(t1, 'Put Currency Amount')
        #product_ = self.
        t3 = self.Submit_PTE_Termination_Trade_To_MQ(r1, notional=notional, partial_term=True,
                                                     partial_percentage='50', product='fxoption')
        self.log.info('PartyA: Partial Termination Done, check for Unconfirmed response for Party A')
        response_data = {'status':                            'Unconfirmed',
                         'trade_type':                        'term',
                         'sendTo':                            self.Get_Value_From_Message(t1, 'SentBy'),
                         'assertedEvent_tradeId_TradeRefNbr': self.Get_Value_From_Message(t1, 'tradeId_TradeRefNbr')}
        r3 = self.Get_Response_Message_From_MQ(**response_data)

        self.log.info('PartyB: Submit a partial Termination to match the termination submitted by Party A earlier')
        #trade_ref_no = self.Get_Trade_Ref_Number(r3.to_xml())
        trade_ref_no = self.Get_Trade_Ref_Number(t2)
        #match_Id = self.Get_Match_id(r3.to_xml())
        t4 = self.Submit_PTE_Termination_Trade_To_MQ(self._load_trade_message(t3, product='fxoption'), trade_ref_no,
                                                     switch_party=True,  product='fxoption', notional=notional,
                                                     partial_term=True, partial_percentage='50')

        self.log.info('MarkitServ: Partial Termination Confirmed, check for Confirmed responses for Party A')
        response_data = {'status':                              'Confirmed',
                         'trade_type':                          'term',
                         'sendTo':                              self.Get_Value_From_Message(t2, 'SentBy'),
                         'term_assertedEvent_TradeRefNbr':      self.Get_Value_From_Message(t2, 'tradeId_TradeRefNbr')}
        r3 = self.Get_Response_Message_From_MQ(**response_data)

        response_data = {'status':                              'Confirmed',
                         'trade_type':                          'term',
                         'sendTo':                              self.Get_Value_From_Message(t1, 'SentBy'),
                         'term_assertedEvent_TradeRefNbr':      self.Get_Value_From_Message(t1, 'tradeId_TradeRefNbr')}
        r4 = self.Get_Response_Message_From_MQ(**response_data)
        self.log.info('Expected Result : Trades are in Confirmed state')
