import os
from ddt import data
from core.test_decorators import test_level, timed, log_per_test
from nose.tools import istest, nottest
from platform_unification.common.base import FunctionalLevelBase
from platform_unification.common.matching_tools import matching_data, DataCombinations, generate_deal_rate
from platform_unification.common.pu_test_decorators import (story, epic, system_type, system_function, submission,
                                                            system_workflow, responses, jira_issue, smoke, disabled)
from platform_unification.common.env_config import env_config
from core.utils import assertEqual
from core.compare_xml import CompareXML
from core import utils

base_dir = os.path.join(env_config.trade_msg_base_path, 'fx')

@istest
@matching_data
class NotifyParties_Amendement(FunctionalLevelBase):
    trade_data = [
         #{'tradeIndex': 'FxOption_1',
          #'tradeFile': os.path.join(base_dir, 'fxoption', 'py_FXOPTION_TRADE_New_A_To_MarkitSERV_Submit_European.xml')},
          #{'tradeIndex': 'FxOption_2',
           #'tradeFile': os.path.join(base_dir, 'fxoption', 'py_FXOPTION_TRADE_New_A_To_MarkitSERV_Submit_American.xml')},
          {'tradeIndex': 'FxNDO_1',
           'tradeFile': os.path.join(base_dir, 'fxndo', 'py_FXNDOPTION_TRADE_New_A_To_MarkitSERV_Submit_American.xml')},
         # {'tradeIndex': 'FxNDO_2',
         #  'tradeFile': os.path.join(base_dir, 'fxndo', 'py_FXNDOPTION_TRADE_New_A_To_MarkitSERV_Submit_European.xml')},
         # {'tradeIndex': 'FxBarrier_1',
         #  'tradeFile': os.path.join(base_dir, 'fxbarrier', 'py_FXBARRIEROPTION_TRADE_New_A_To_MarkitSERV_Submit_American.xml')},
         # {'tradeIndex': 'FxBarrier_2',
         #  'tradeFile': os.path.join(base_dir, 'fxbarrier', 'py_FXBARRIEROPTION_TRADE_New_A_To_MarkitSERV_Submit_European.xml')},
         # {'tradeIndex': 'FxNDBarrier_1',
         #  'tradeFile': os.path.join(base_dir, 'fxndbarrier', 'py_FXNDBARRIEROPTION_TRADE_New_A_To_MarkitSERV_Submit_American.xml')},
         # {'tradeIndex': 'FxNDBarrier_2',
         #  'tradeFile': os.path.join(base_dir, 'fxndbarrier', 'py_FXNDBARRIEROPTION_TRADE_New_A_To_MarkitSERV_Submit_European.xml')},
         # {'tradeIndex': 'FxDigital_1',
         #  'tradeFile': os.path.join(base_dir, 'fxdigital', 'py_FXDIGITALOPTION_TRADE_New_A_To_MarkitSERV_Submit_American.xml')},
         # {'tradeIndex': 'FxDigital_2',
         #  'tradeFile': os.path.join(base_dir, 'fxdigital', 'py_FXDIGITALOPTION_TRADE_New_A_To_MarkitSERV_Submit_European.xml')},
         # {'tradeIndex': 'FxSpot_1',
         #  'tradeFile': os.path.join(base_dir, 'fxspot', 'py_FXSPOT_TRADE_New_A_To_MarkitSERV_Submit.xml')},
         # {'tradeIndex': 'FxForward_1',
         #  'tradeFile': os.path.join(base_dir, 'fxforward', 'py_FXFORWARD_TRADE_New_A_To_MarkitSERV_Submit.xml')},
         # {'tradeIndex': 'FxNDForward_1',
         #  'tradeFile': os.path.join(base_dir, 'fxndf', 'py_FXNDF_TRADE_New_A_To_MarkitSERV_Submit.xml')},
    ]

    trade_updates = [
        {'dataIndex': 1, 'dataUpdates': {'Settlement Date': '2015-04-20'}},
    ]

    combined_ = DataCombinations(trade_data, trade_updates)

    def __init__(self):
        super(NotifyParties_Amendement, self).__init__()

    # @istest
    # @test_level('Functional')
    # @epic(['MCPD-75'])
    # @story(['MCPD-374', 'MCPD-618'])
    # @system_type('Matching')
    # @system_workflow('Matching')
    # @system_function('Bilateral Trade')
    # @responses('SubmitterVendor')
    # @submission('MQ')
    # @log_per_test
    # @timed
    # @data(*combined_.combinations)
    # def Amendment_Uncnf_Alleg_Conf__WitD2D_MQ(self, data_):
    #
    #     """
    #     Party A submits an amendment to party B
    #
    #     Pre-Requisites:
    #     a) User should be able to access MQ
    #     b) User should have MQ details for submission
    #     c) Confirmed trade with FpMl
    #     """
    #
    #     self.log.info('Step 1: PartyA: Submits Amendment with fee on confirmed FX trade to PartyB for below generic fields:'
    #                     'SettlementDate')
    #     t1, t2, c1, c2 = self.Submit_Confirmed_New_Trade(data_['tradeFile'])
    #     a1 = self.Submit_Amendment_Trade_To_MQ(t1, self.Get_Trade_Ref_Number(c1) , self.Get_Match_id(c1),
    #                                            updates=data_['dataUpdates'])
    #     self.log.info('Expected Result: Amendment on confirmed FX trade should be submitted successfully and trade goes in Unconfirmed status')
    #     response_data = {'status': 'Unconfirmed',
    #                      'sendTo': self.Get_Value_From_Message(a1, 'SentBy'),
    #                      'amendment_assertedEvent_tradeId_TradeRefNbr': self.Get_Value_From_Message(a1, 'tradeId_TradeRefNbr'),
    #                      'trade_type':'amendment'}
    #
    #     r2 = self.GetUnconfirmedMessage(a1,**response_data )
    #     r2.validate_xml_message()
    #     r2.compare_xml_message(test_run_data=data_,  baselinePrefix='Amendment_unconfirmed')
    #
    #     response_data = {'status': 'Alleged',
    #                      'sendTo': self.Get_Value_From_Message(a1, 'SendTo'),
    #                      'amendment_assertedEvent_tradeId_TradeRefNbr': self.Get_Value_From_Message(a1, 'tradeId_TradeRefNbr'),
    #                      'trade_type':'amendment'}
    #     r3 = self.GetAllegedMessage(a1, **response_data)
    #     r3.validate_xml_message()
    #     r3.compare_xml_message(test_run_data=data_,  baselinePrefix='Amendment_alleged')
    #
    #     self.log.info('Step 2: PartyB : Submits  PTE on FX trade with all field details matching to PTE trade submitted by PartyA ')
    #     self.log.info('Expected Result: PTE Trade should be submitted successfully')
    #     a2 = self.Submit_Amendment_Trade_To_MQ(a1, self.Get_Trade_Ref_Number(c2), self.Get_Match_id(c2),
    #                                            switch_party=True)
    #
    #
    #     self.log.info('Step 3: PartyA : Verify that trade is in Confirmed state.')
    #     self.log.info('Expected Result: Trades should be in Confirmed state.')
    #     response_data = {'status': 'Confirmed',
    #                      'sendTo': self.Get_Value_From_Message(a1, 'SentBy'),
    #                      'amendment_assertedEvent_tradeId_TradeRefNbr': self.Get_Value_From_Message(a1,
    #                                                                                                 'tradeId_TradeRefNbr'),
    #                      'amendment_proposedMatch_tradeId_TradeRefNbr': self.Get_Value_From_Message(a2,
    #                                                                                                 'tradeId_TradeRefNbr'),
    #                      'trade_type': 'amendment'}
    #
    #     r5 = self.GetConfirmedMessage(a1, a2, **response_data)
    #     r5.validate_xml_message()
    #     r5.compare_xml_message(test_run_data=data_,  baselinePrefix='Amendment_confirmed')
    #
    #
    #     self.log.info('Step 4: PartyB : Verify that trade is in Confirmed state.')
    #     self.log.info('Expected Result: Trades should be in Confirmed state.')
    #     response_data = {'status': 'Confirmed',
    #                      'sendTo': self.Get_Value_From_Message(a2, 'SentBy'),
    #                      'amendment_assertedEvent_tradeId_TradeRefNbr': self.Get_Value_From_Message(a2,
    #                                                                                                 'tradeId_TradeRefNbr'),
    #                      'amendment_proposedMatch_tradeId_TradeRefNbr': self.Get_Value_From_Message(a1,
    #                                                                                                 'tradeId_TradeRefNbr')}
    #     r7 = self.GetConfirmedMessage(a2, a1, **response_data)
    #     r7.validate_xml_message()
    #     r7.compare_xml_message(test_run_data=data_,  baselinePrefix='Amendment_confirmed')

    @istest
    @test_level('Functional')
    @epic(['MCPD-75'])
    @story(['MCPD-374', 'MCPD-618'])
    @system_workflow('Matching')
    @system_type('Matching')
    @system_function('PTE: Amendment')
    @submission('MQ')
    @log_per_test
    @timed
    @data(*combined_.combinations)
    def PTE_CancelAmendment_MQ(self, data_):
        """
        Party should be able to cancel the respective unmatched amended trade.

        Pre-Requisites:
        a) User should be able to access MQ
        b) User should have MQ details for submission
        c) Confirmed trade with FpMl
        """

        self.log.info('Step 1: PartyA: Submits an amendment with fee on confirmed trade to PartyB with settlement Date')
        self.log.info('Expected Result: Amendment on confirmed trade should be submitted successfully')
        t1, t2, c1, c2 = self.Submit_Confirmed_New_Trade(data_['tradeFile'])

        a1 = self.Submit_Amendment_Trade_To_MQ(t1, self.Get_Trade_Ref_Number(c1) , self.Get_Match_id(c1),
                                                updates=data_['dataUpdates'])

        self.log.info('Step 2: PartyA: Search the Unconfirmed trade for above submitted PTE trade by PartyA')
        self.log.info('Expected Result: Amendment on confirmed FX trade should be submitted successfully and trade goes in Unconfirmed status')
        response_data = {'status': 'Unconfirmed',
                          'sendTo': self.Get_Value_From_Message(a1, 'SentBy'),
                          'amendment_assertedEvent_tradeId_TradeRefNbr': self.Get_Value_From_Message(a1, 'tradeId_TradeRefNbr'),
                          'trade_type':'amendment'}

        r1 = self.GetUnconfirmedMessage(a1,**response_data )
        r1.validate_xml_message()
        r1.compare_xml_message(test_run_data=data_,  baselinePrefix='Amendment_unconfirmed')

        self.log.info('Step 2: PartyB: Search the Alleged trade for above submitted PTE trade by PartyA')
        self.log.info('Expected Result: PartyB should be able to search the Alleged trade')
        response_data = {'status': 'Alleged',
                         'sendTo': self.Get_Value_From_Message(a1, 'SendTo'),
                         'amendment_allegedEvent_tradeId_TradeRefNbr': self.Get_Value_From_Message(a1, 'tradeId_TradeRefNbr'),
                         'trade_type': 'amendment'}

        r2 = self.GetAllegedMessage(a1, **response_data)
        r2.validate_xml_message()
        r2.compare_xml_message(test_run_data=data_,  baselinePrefix='Amendment_alleged')


        self.log.info('Step 3: PartyA: Submit a Cancellation on the unconfirmed amendment trade')
        self.log.info('Expected Result: Cancellation should be submitted by PartyA.')
        a3=self.Submit_Cancelled_Trade_To_MQ(a1)

        self.log.info('Step 4: PartyA: Verify that trade is in Cancelled state.')
        self.log.info('Expected Result: Trade should be in Cancelled state.')
        response_data = {'status': 'Cancelled',
                         'sendTo': self.Get_Value_From_Message(a3, 'SentBy'),
                         'amendment_assertedEvent_tradeId_TradeRefNbr': self.Get_Value_From_Message(a3, 'tradeId_TradeRefNbr')}


        r3 = self.GetCancelledMessage(a3, **response_data)
        r3.validate_xml_message()
        r3.compare_xml_message(test_run_data=data_,  baselinePrefix='Amendment_cancelled')

        self.log.info('Step 6: PartyB: Verify it receives cancel-alleged')
        self.log.info('Expected Result: Trade should be in Cancel-Alleged State')
        response_data = {'status': 'Cancel-Alleged',
                         'sendTo': self.Get_Value_From_Message(a3, 'sendTo'),
                         'tradeId_TradeRefNbr': self.Get_Value_From_Message(a3, 'tradeId_TradeRefNbr'),}

        r4 = self.GetCancelledAllegedMessage(a3, **response_data)
        r4.validate_xml_message()
        r4.compare_xml_message(test_run_data=data_,  baselinePrefix='Amendment_cancel-Alleged')
