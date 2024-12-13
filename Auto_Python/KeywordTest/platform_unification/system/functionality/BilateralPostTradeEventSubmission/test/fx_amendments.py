import os
import random
from nose.tools import istest, nottest
from ddt import data
from core.test_decorators import test_level, timed, log_per_test
from platform_unification.common.base import FunctionalLevelBase
from platform_unification.common.pu_test_decorators import (story, epic, system_type, system_function, submission,
    system_workflow, transaction_lifecycle ,disabled, jira_issue, scenario_type)
from platform_unification.common.matching_tools import matching_data, DataCombinations, generate_deal_rate
from core.utils import read_file_contents, AutoAssertionError
from platform_unification.common.env_config import env_config
from platform_unification.trade_messages.trade_messages import get_product
from core.utils import assertEqual

base_dir = os.path.join(env_config.trade_msg_base_path, 'fx')

@istest
@matching_data
class GenericAmendments(FunctionalLevelBase):
    trade_data = [
      {'tradeIndex': 'FxOption_1',
       'tradeFile': os.path.join(base_dir, 'fxoption', 'py_FXOPTION_TRADE_New_A_To_MarkitSERV_Submit_European.xml')},

      {'tradeIndex': 'FxOption_2',
      'tradeFile': os.path.join(base_dir, 'fxoption', 'py_FXOPTION_TRADE_New_A_To_MarkitSERV_Submit_American.xml')},

       {'tradeIndex': 'FXNDO_1',
      'tradeFile': os.path.join(base_dir, 'fxndo', 'py_FXNDOPTION_TRADE_New_A_To_MarkitSERV_Submit_American.xml')},

      {'tradeIndex': 'FXNDO_2',
     'tradeFile': os.path.join(base_dir, 'fxndo', 'py_FXNDOPTION_TRADE_New_A_To_MarkitSERV_Submit_European.xml')},

      {'tradeIndex': 'FXBarrier_1',
      'tradeFile': os.path.join(base_dir, 'fxbarrier','py_FXBARRIEROPTION_TRADE_New_A_To_MarkitSERV_Submit_American.xml')},

      {'tradeIndex': 'FXBarrier_2',
       'tradeFile': os.path.join(base_dir, 'fxbarrier','py_FXBARRIEROPTION_TRADE_New_A_To_MarkitSERV_Submit_European.xml')},

     {'tradeIndex': 'FXNDBarrier_1',
       'tradeFile': os.path.join(base_dir, 'fxndbarrier','py_FXNDBARRIEROPTION_TRADE_New_A_To_MarkitSERV_Submit_American.xml')},

      {'tradeIndex': 'FXNDBarrier_2',
       'tradeFile': os.path.join(base_dir, 'fxndbarrier','py_FXNDBARRIEROPTION_TRADE_New_A_To_MarkitSERV_Submit_European.xml')},

     {'tradeIndex': 'FXDigitalOption_1',
       'tradeFile': os.path.join(base_dir, 'fxdigital','py_FXDIGITALOPTION_TRADE_New_A_To_MarkitSERV_Submit_American.xml')},

      {'tradeIndex': 'FXDigitalOption_2',
      'tradeFile': os.path.join(base_dir, 'fxdigital','py_FXDIGITALOPTION_TRADE_New_A_To_MarkitSERV_Submit_European.xml')},

      {'tradeIndex': 'FXSpot_1',
       'tradeFile': os.path.join(base_dir, 'fxspot', 'py_FXSPOT_TRADE_New_A_To_MarkitSERV_Submit.xml')},

      {'tradeIndex': 'FXForward_1',
       'tradeFile': os.path.join(base_dir, 'fxforward', 'py_FXFORWARD_TRADE_New_A_To_MarkitSERV_Submit.xml')},

      {'tradeIndex': 'FXNDForward_1',
       'tradeFile': os.path.join(base_dir, 'fxndf', 'py_FXNDF_TRADE_New_A_To_MarkitSERV_Submit.xml')},


    ]

    trade_updates = [
        {'dataIndex': 1, 'dataUpdates': {}},
    ]


    trade_updates_generic_matching = [
        {'dataIndex': 1, 'dataUpdates': {'Settlement Date': '2013-04-20'}},
        {'dataIndex': 2, 'dataUpdates': {'Trade Date': '2012-05-02'}},
        {'dataIndex': 3, 'dataUpdates': {'Master Agreement Type': 'IFXCO'}},
        {'dataIndex': 4, 'dataUpdates': {'Master Agreement Date': '2010-12-12'}},

    ]

    trade_updates_generic_nonmatching = [
        {'dataIndex': 1, 'dataUpdates': {'Master Agreement Version': '1992'}},
        {'dataIndex': 2, 'dataUpdates': {'Contractual Definitions': 'ISDA1998FX'}},

    ]

    combined_ = DataCombinations(trade_data, trade_updates)

    combined_1 = DataCombinations(trade_data, trade_updates_generic_matching)

    combined_2 = DataCombinations(trade_data, trade_updates_generic_nonmatching)


    def __init__(self):
        super(GenericAmendments, self).__init__()

    @istest
    @test_level('Functional')
    @epic(['MCPD-556'])
    @story(['MCPD-559'])
    @system_type('Matching')
    @system_workflow('Matching')
    @system_function('PTE: Amendment')
    @submission('MQ')
    @log_per_test
    @timed
    @data(*combined_1.combinations)
    def PTE_AmendmentGenericMatchingFields_MQ(self, data_):

        """
        Party A submits an amendment to party B for all common fields that are matching

        Pre-Requisites:
        a) User should be able to access MQ
        b) User should have MQ details for submission
        c) Confirmed trade with FpMl
        """

        self.log.info('Step 1: PartyA: Submits Amendment with fee on confirmed FX trade to PartyB for below generic fields:'
                      'TradeDate , SettlementDate , MasterAgreementType , Master Agreement Date')

        t1, t2, c1, c2 = self.Submit_Confirmed_New_Trade(data_['tradeFile'])


        a1 = self.Submit_Amendment_Trade_To_MQ(t1, self.Get_Trade_Ref_Number(c1) , self.Get_Match_id(c1),
                                               updates=data_['dataUpdates'])


        self.log.info('Expected Result: Amendment on confirmed FX option trade should be submitted successfully and trade goes in Unconfirmed status')
        response_data = {'status': 'Unconfirmed',
                         'sendTo': self.Get_Value_From_Message(a1, 'SentBy'),
                         'amendment_assertedEvent_tradeId_TradeRefNbr': self.Get_Value_From_Message(a1, 'tradeId_TradeRefNbr'),
                         'trade_type':'amendment'}

        r1 = self.Get_Response_Message_From_MQ(**response_data)
        r1.validate_xml_message()


        self.log.info('Step 2: PartyB : Submits  PTE on FX trade with all field details matching to PTE trade submitted by PartyA ')
        self.log.info('Expected Result: PTE Trade should be submitted successfully')
        a2 = self.Submit_Amendment_Trade_To_MQ(a1, self.Get_Trade_Ref_Number(c2), self.Get_Match_id(c2),
                                               switch_party=True)

        self.log.info('Step 3: PartyA : Verify that trade is in Confirmed state.')
        self.log.info('Expected Result: Trades should be in Confirmed state.')

        response_data = {'status': 'Confirmed',
                         'sendTo': self.Get_Value_From_Message(a1, 'SentBy'),
                         'amendment_assertedEvent_tradeId_TradeRefNbr': self.Get_Value_From_Message(a1,
                                                                                                    'tradeId_TradeRefNbr'),
                         'amendment_proposedMatch_tradeId_TradeRefNbr': self.Get_Value_From_Message(a2,
                                                                                                    'tradeId_TradeRefNbr'),
                         'trade_type': 'amendment'}

        r2 = self.Get_Response_Message_From_MQ(**response_data)
        r2.validate_xml_message()

        self.log.info('Step 4: PartyB : Verify that trade is in Confirmed state.')
        self.log.info('Expected Result: Trades should be in Confirmed state.')

        response_data = {'status': 'Confirmed',
                         'sendTo': self.Get_Value_From_Message(a2, 'SentBy'),
                         'amendment_assertedEvent_tradeId_TradeRefNbr': self.Get_Value_From_Message(a2,
                                                                                                    'tradeId_TradeRefNbr'),
                         'amendment_proposedMatch_tradeId_TradeRefNbr': self.Get_Value_From_Message(a1,
                                                                                                    'tradeId_TradeRefNbr'),
                         'trade_type': 'amendment'}

        r3 = self.Get_Response_Message_From_MQ(**response_data)
        r3.validate_xml_message()


    @istest
    @test_level('Functional')
    @epic(['MCPD-556'])
    @story(['MCPD-559'])
    @system_type('Matching')
    @system_workflow('Matching')
    @system_function('PTE: Amendment')
    @submission('MQ')
    @log_per_test
    @timed
    @data(*combined_2.combinations)
    def PTE_AmendmentGenericNonMatchingFields_MQ(self, data_):
        """
        Party A submits an amendment to party B for all fields that are non matching

        Pre-Requisites:
        a) User should be able to access MQ
        b) User should have MQ details for submission
        c) Confirmed trade with FpMl
        """

        self.log.info('Step 1: PartyA: Submits Amendment with fee on confirmed FX trade to PartyB for below generic fields:'
                        'Master Agreement Version , Contractual Definitions')
        t1, t2, c1, c2 = self.Submit_Confirmed_New_Trade(data_['tradeFile'])
        a1 = self.Submit_Amendment_Trade_To_MQ(t1, self.Get_Trade_Ref_Number(c1) , self.Get_Match_id(c1), updates=data_['dataUpdates'])

        self.log.info('Expected Result: Amendment on confirmed FX option trade should be submitted successfully and trade goes in Unconfirmed status')
        response_data = {'status': 'Unconfirmed',
                         'sendTo': self.Get_Value_From_Message(a1, 'SentBy'),
                         'amendment_assertedEvent_tradeId_TradeRefNbr': self.Get_Value_From_Message(a1,'tradeId_TradeRefNbr'),
                         'trade_type': 'amendment'}

        r1 = self.Get_Response_Message_From_MQ(**response_data)
        r1.validate_xml_message()


        self.log.info('Step 2: PartyB : Submits  PTE on FX trade with all field details matching to PTE trade submitted by PartyA ')
        self.log.info('Expected Result: PTE Trade should be submitted successfully')
        a2 = self.Submit_Amendment_Trade_To_MQ(a1, self.Get_Trade_Ref_Number(c2), self.Get_Match_id(c2), switch_party=True)

        self.log.info('Step 3: PartyA : Verify that trade is in Confirmed state.')
        self.log.info('Expected Result: Trades should be in Confirmed state.')
        response_data = {'status': 'Confirmed',
                         'sendTo': self.Get_Value_From_Message(a1, 'SentBy'),
                         'amendment_assertedEvent_tradeId_TradeRefNbr': self.Get_Value_From_Message(a1,
                                                                                                    'tradeId_TradeRefNbr'),
                         'amendment_proposedMatch_tradeId_TradeRefNbr': self.Get_Value_From_Message(a2,
                                                                                                    'tradeId_TradeRefNbr'),
                         'trade_type': 'amendment'}

        r2 = self.Get_Response_Message_From_MQ(**response_data)
        r2.validate_xml_message()


        self.log.info('Step 4: PartyB : Verify that trade is in Confirmed state.')
        self.log.info('Expected Result: Trades should be in Confirmed state.')
        response_data = {'status': 'Confirmed',
                         'sendTo': self.Get_Value_From_Message(a2, 'SentBy'),
                         'amendment_assertedEvent_tradeId_TradeRefNbr': self.Get_Value_From_Message(a2,
                                                                                                    'tradeId_TradeRefNbr'),
                         'amendment_proposedMatch_tradeId_TradeRefNbr': self.Get_Value_From_Message(a1,
                                                                                                    'tradeId_TradeRefNbr'),
                         'trade_type': 'amendment'}

        r3 = self.Get_Response_Message_From_MQ(**response_data)
        r3.validate_xml_message()



    @istest
    @test_level('Functional')
    @epic(['MCPD-556'])
    @story(['MCPD-559'])
    @system_type('Matching')
    @system_workflow('Matching')
    @system_function('PTE: Amendment')
    @submission('MQ')
    @log_per_test
    @timed
    @data(*combined_1.combinations)
    def PTE_AmendmentGenericMatchingFields_DiffValues_MQ(self, data_):
        """
        Party A submits an amendment to party B for all fields that are matching but Party B doesn't submits a matching PTE

        Pre-Requisites:
        a) User should be able to access MQ
        b) User should have MQ details for submission
        c) Confirmed trade with FpMl
        """

        self.log.info('Step 1: PartyA: Submits Amendment with fee on confirmed FX trade to PartyB for below generic fields:'
                        'TradeDate , SettlementDate , MasterAgreementType , Master Agreement Date')
        t1, t2, c1, c2 = self.Submit_Confirmed_New_Trade(data_['tradeFile'])
        a1 = self.Submit_Amendment_Trade_To_MQ(t1, self.Get_Trade_Ref_Number(c1) , self.Get_Match_id(c1))

        self.log.info('Expected Result: Amendment on confirmed FX  trade should be submitted successfully and trade goes in Unconfirmed status')
        response_data = {'status': 'Unconfirmed',
                         'sendTo': self.Get_Value_From_Message(a1, 'SentBy'),
                         'amendment_assertedEvent_tradeId_TradeRefNbr': self.Get_Value_From_Message(a1,
                                                                                                    'tradeId_TradeRefNbr'),
                         'trade_type': 'amendment'}

        r1 = self.Get_Response_Message_From_MQ(**response_data)
        r1.validate_xml_message()


        self.log.info('Step 2: PartyB : Submits  PTE on FX trade with all field details matching to PTE trade submitted by PartyA but diff values in fields submitted above ')
        self.log.info('Expected Result: PTE Trade should be submitted successfully')
        a2 = self.Submit_Amendment_Trade_To_MQ(a1, self.Get_Trade_Ref_Number(c2), self.Get_Match_id(c2), switch_party=True ,
                                               updates=data_['dataUpdates'])

        self.log.info('Step 3: PartyA : Verify that trade is in UnConfirmed state.')
        self.log.info('Expected Result: Trades should be in UnConfirmed state.')
        response_data = {'status': 'Unconfirmed',
                         'sendTo': self.Get_Value_From_Message(a1, 'SentBy'),
                         'amendment_assertedEvent_tradeId_TradeRefNbr': self.Get_Value_From_Message(a1,
                                                                                                    'tradeId_TradeRefNbr'),
                         'trade_type': 'amendment'}

        r2 = self.Get_Response_Message_From_MQ(**response_data)
        r2.validate_xml_message()


        self.log.info('Step 4: PartyB : Verify that trade is in UnConfirmed state.')
        self.log.info('Expected Result: Trades should be in UnConfirmed state.')
        response_data = {'status': 'Unconfirmed',
                         'sendTo': self.Get_Value_From_Message(a2, 'SentBy'),
                         'amendment_assertedEvent_tradeId_TradeRefNbr': self.Get_Value_From_Message(a2,
                                                                                                    'tradeId_TradeRefNbr'),
                         'trade_type': 'amendment'}

        r3 = self.Get_Response_Message_From_MQ(**response_data)
        r3.validate_xml_message()


    @istest
    @test_level('Functional')
    @epic(['MCPD-556'])
    @story(['MCPD-559'])
    @system_type('Matching')
    @system_workflow('Matching')
    @system_function('PTE: Amendment')
    @submission('MQ')
    @log_per_test
    @timed
    @data(*combined_2.combinations)
    def PTE_AmendmentGenericNonMatchingFields_DiffValues_MQ(self, data_):
        """
        Party A submits an amendment to party B for all fields that are non matching but Party B doesn't submits a matching PTE

        Pre-Requisites:
        a) User should be able to access MQ
        b) User should have MQ details for submission
        c) Confirmed trade with FpMl
        """

        self.log.info('Step 1: PartyA: Submits Amendment with fee on confirmed FX trade to PartyB for below generic fields:'
                    'Master Agreement Version , Contractual Definitions')
        t1, t2, c1, c2 = self.Submit_Confirmed_New_Trade(data_['tradeFile'])
        a1 = self.Submit_Amendment_Trade_To_MQ(t1, self.Get_Trade_Ref_Number(c1) , self.Get_Match_id(c1))

        self.log.info('Expected Result: Amendment on confirmed FX trade should be submitted successfully and trade goes in Unconfirmed status')
        response_data = {'status': 'Unconfirmed',
                         'sendTo': self.Get_Value_From_Message(a1, 'SentBy'),
                         'amendment_assertedEvent_tradeId_TradeRefNbr': self.Get_Value_From_Message(a1,
                                                                                                    'tradeId_TradeRefNbr'),
                         'trade_type': 'amendment'}

        r1 = self.Get_Response_Message_From_MQ(**response_data)
        r1.validate_xml_message()



        self.log.info('Step 2: PartyB : Submits  PTE on FX trade with all field details matching to PTE trade submitted by PartyA but diff values in fields mentioned above')
        self.log.info('Expected Result: PTE Trade should be submitted successfully')
        a2 = self.Submit_Amendment_Trade_To_MQ(a1, self.Get_Trade_Ref_Number(c2), self.Get_Match_id(c2), switch_party=True,
                                               updates=data_['dataUpdates'])

        self.log.info('Step 3: PartyA : Verify that trade is in Confirmed state.')
        self.log.info('Expected Result: Trades should be in Confirmed state.')
        response_data = {'status': 'Confirmed',
                         'sendTo': self.Get_Value_From_Message(a1, 'SentBy'),
                         'amendment_assertedEvent_tradeId_TradeRefNbr': self.Get_Value_From_Message(a1,
                                                                                                    'tradeId_TradeRefNbr'),
                         'amendment_proposedMatch_tradeId_TradeRefNbr': self.Get_Value_From_Message(a2,
                                                                                                    'tradeId_TradeRefNbr'),
                         'trade_type': 'amendment'}

        r2 = self.Get_Response_Message_From_MQ(**response_data)
        r2.validate_xml_message()


        self.log.info('Step 4: PartyB : Verify that trade is in Confirmed state.')
        self.log.info('Expected Result: Trades should be in Confirmed state.')
        response_data = {'status': 'Confirmed',
                         'sendTo': self.Get_Value_From_Message(a2, 'SentBy'),
                         'amendment_assertedEvent_tradeId_TradeRefNbr': self.Get_Value_From_Message(a2,
                                                                                                    'tradeId_TradeRefNbr'),
                         'amendment_proposedMatch_tradeId_TradeRefNbr': self.Get_Value_From_Message(a1,
                                                                                                    'tradeId_TradeRefNbr'),
                         'trade_type': 'amendment'}

        r3 = self.Get_Response_Message_From_MQ(**response_data)
        r3.validate_xml_message()


    # TODO : Once DK Functionality is implemented
    @istest
    @disabled
    @test_level('Functional')
    @epic(['MCPD-556'])
    @story(['MCPD-559'])
    @system_type('Matching')
    @system_workflow('Matching')
    @system_function('PTE: Amendment')
    @submission('MQ')
    @log_per_test
    @timed
    @data(*combined_1.combinations)
    def PTE_Amendment_ClearDKFlag_MQ(self, data_):
        """
        Party should be able to clear the DK flag of a Dked trade by the counterparty during the PTE Amendment

        Pre-Requisites:
        a) User should be able to access MQ
        b) User should have MQ details for submission
        c) Confirmed trade with FpMl
        """

        self.log.info('Step 1: PartyA: Submits Amendment with fee on confirmed FX trade to PartyB for settlement Date')
        self.log.info('Expected Result: Amendment on confirmed FX  trade should be submitted successfully ')

        self.log.info('Step 2: PartyA: Verify that trade is in Unconfirmed state.')
        self.log.info('Expected Result: Trades should be in Unconfirmed state. ')

        self.log.info('Step 3: PartyB : Mark DK, the alleged trade submitted by PartyA')
        self.log.info('Expected Result: PTE Trade should be marked as DK and PartyA gets the DK notification')

        self.log.info('Step 4: PartyA : Verify that trade status of the DKed trade is DK.')
        self.log.info('Expected Result: Trade status should be DK')

        self.log.info('Step 5: PartyA : Submit the PTE on same trade again after modifying the trade details')
        self.log.info('Expected Result: PTE trade should be submitted again by PartyA with some modification.')

        self.log.info('Step 5: PartyA : Verify that DK flag is removed and trade is in Unconfirmed state.')
        self.log.info('Expected Result: Trades should be in Unconfirmed state..')

    @istest
    @test_level('Functional')
    @epic(['MCPD-556'])
    @story(['MCPD-559'])
    @system_type('Matching')
    @system_workflow('Matching')
    @system_function('PTE: Amendment')
    @submission('MQ')
    @log_per_test
    @timed
    @data(*combined_.combinations)
    def PTE_Amendment_CounterpartyInitiated_MQ(self, data_):
        """
        Amendment PTE trades initiated by Counterparty with same trade details should be matched successfully

        Pre-Requisites:
        a) User should be able to access MQ
        b) User should have MQ details for submission
        c) Confirmed trade with FpMl
        """

        self.log.info('Step 1: PartyB : Submits Amendment with fee  on Confirmed FX trade with trade date')
        t1, t2, c1, c2 = self.Submit_Confirmed_New_Trade(data_['tradeFile'])
        modifications={'Trade Date':'2015-01-14'}
        a1 = self.Submit_Amendment_Trade_To_MQ(t2, self.Get_Trade_Ref_Number(c2), self.Get_Match_id(c2),updates=modifications)

        self.log.info('Expected Result: Amendment on confirmed FX  trade should be submitted successfully and trade goes in Unconfirmed status')

        response_data = {'status': 'Unconfirmed',
                         'sendTo': self.Get_Value_From_Message(a1, 'SentBy'),
                         'amendment_assertedEvent_tradeId_TradeRefNbr': self.Get_Value_From_Message(a1,
                                                                                                    'tradeId_TradeRefNbr'),
                         'trade_type': 'amendment'}

        r1 = self.Get_Response_Message_From_MQ(**response_data)
        r1.validate_xml_message()



        self.log.info('Step 2: PartyA : Submits  PTE on FX trade with all field details matching to PTE trade submitted by PartyB')
        self.log.info('Expected Result: PTE Trade should be submitted successfully')
        a2 = self.Submit_Amendment_Trade_To_MQ(a1, self.Get_Trade_Ref_Number(c1) , self.Get_Match_id(c1),
                                               switch_party=True, updates=modifications)

        self.log.info('Step 3: PartyA : Verify that trade is in Confirmed state.')
        self.log.info('Expected Result: Trades should be in Confirmed state.')
        response_data = {'status': 'Confirmed',
                         'sendTo': self.Get_Value_From_Message(a1, 'SentBy'),
                         'amendment_assertedEvent_tradeId_TradeRefNbr': self.Get_Value_From_Message(a1,
                                                                                                    'tradeId_TradeRefNbr'),
                         'amendment_proposedMatch_tradeId_TradeRefNbr': self.Get_Value_From_Message(a2,
                                                                                                    'tradeId_TradeRefNbr'),
                         'trade_type': 'amendment'}

        r2 = self.Get_Response_Message_From_MQ(**response_data)
        r2.validate_xml_message()


        self.log.info('Step 4: PartyB : Verify that trade is in Confirmed state.')
        self.log.info('Expected Result: Trades should be in Confirmed state.')

        response_data = {'status': 'Confirmed',
                         'sendTo': self.Get_Value_From_Message(a2, 'SentBy'),
                         'amendment_assertedEvent_tradeId_TradeRefNbr': self.Get_Value_From_Message(a2,
                                                                                                    'tradeId_TradeRefNbr'),
                         'amendment_proposedMatch_tradeId_TradeRefNbr': self.Get_Value_From_Message(a1,
                                                                                                    'tradeId_TradeRefNbr'),
                         'trade_type': 'amendment'}

        r3 = self.Get_Response_Message_From_MQ(**response_data)
        r3.validate_xml_message()



    @istest
    @test_level('Functional')
    @epic(['MCPD-556'])
    @story(['MCPD-559'])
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
        modifications = {'Trade Date': '2015-01-03'}
        a1 = self.Submit_Amendment_Trade_To_MQ(t1, self.Get_Trade_Ref_Number(c1) , self.Get_Match_id(c1),updates=modifications)

        self.log.info('Step 2: PartyB: Search the Alleged trade for above submitted PTE trade by PartyA')
        self.log.info('Expected Result: PartyB should be able to search the Alleged trade')
        response_data = {'status': 'Alleged',
                         'sendTo': self.Get_Value_From_Message(a1, 'SendTo'),
                         'amendment_allegedEvent_tradeId_TradeRefNbr': self.Get_Value_From_Message(a1, 'tradeId_TradeRefNbr'),
                         'trade_type': 'amendment'}

        r1 = self.Get_Response_Message_From_MQ(**response_data)
        r1.validate_xml_message()


        self.log.info('Step 3: PartyB: Validate the above trade and submit a non matching amendment to PartyA with diff value in settlement Date')
        self.log.info('Expected Result: PartyB should be able to submit the trade')
        modifications_1= {'Trade Date': '2015-01-11'}
        a2 = self.Submit_Amendment_Trade_To_MQ(a1, self.Get_Trade_Ref_Number(c2), self.Get_Match_id(c2),
                                               updates=modifications_1, switch_party=True)

        self.log.info('Step 4: PartyA: Verify that trade is in Unconfirmed state.')
        self.log.info('Expected Result: Trades should be in Unconfirmed state.')
        response_data = {'status': 'Unconfirmed',
                         'sendTo': self.Get_Value_From_Message(a1, 'SentBy'),
                         'amendment_assertedEvent_tradeId_TradeRefNbr': self.Get_Value_From_Message(a1,
                                                                                                    'tradeId_TradeRefNbr'),
                         'trade_type': 'amendment'}

        r2 = self.Get_Response_Message_From_MQ(**response_data)
        r2.validate_xml_message()

        self.log.info('Step 5: PartyB: Verify that trade is in Unconfirmed state.')
        self.log.info('Expected Result: Trades should be in Unconfirmed state.')
        response_data = {'status': 'Unconfirmed',
                         'sendTo': self.Get_Value_From_Message(a2, 'SentBy'),
                         'amendment_assertedEvent_tradeId_TradeRefNbr': self.Get_Value_From_Message(a2,
                                                                                                    'tradeId_TradeRefNbr'),
                         'trade_type': 'amendment'}

        r3 = self.Get_Response_Message_From_MQ(**response_data)
        r3.validate_xml_message()


        self.log.info('Step 6: PartyA: Submit a Cancellation on the unconfirmed amendment trade')
        self.log.info('Expected Result: Cancellation should be submitted by PartyA.')
        a3=self.Submit_Cancelled_Trade_To_MQ(a1)

        self.log.info('Step 7: PartyA: Verify that trade is in Cancelled state.')
        self.log.info('Expected Result: Trade should be in Cancelled state.')
        response_data = {'status': 'Cancelled',
                         'sendTo': self.Get_Value_From_Message(a3, 'SentBy'),
                         'amendment_assertedEvent_tradeId_TradeRefNbr': self.Get_Value_From_Message(a3, 'tradeId_TradeRefNbr')}

        r4 = self.Get_Response_Message_From_MQ(**response_data)
        r4.validate_xml_message()


    #TODO : Bug MCPC-332
    @istest
    @disabled
    @test_level('Functional')
    @epic(['MCPD-556'])
    @story(['MCPD-559'])
    @system_workflow('Matching')
    @system_type('Matching')
    @system_function('PTE: Amendment')
    @submission('MQ')
    @log_per_test
    @timed
    @data(*combined_.combinations)
    def PTE_Amendment_MatchingPTEonUnconfirmedUnderlyer_MQ(self, data_):
        """
            Matching amended trades should not be confirmed unless underlying trades are confirmed.

            Pre-Requisites:
            a) User should be able to access MQ
            b) User should have MQ details for submission
            c) Initial trade with FpMl for submission
            """
        self.log.info('Step 1: PartyA: Submit a trade (NT1a) to PartyB via MQ')
        self.log.info('Expected Result: PartyA should be able to compose and submit the trade.')
        t1 = self.Submit_New_Trade_To_MQ(data_['tradeFile'])

        self.log.info('Step 2: PartyB: Submit a non matching trade (NT1b) to PartyA via MQ')
        self.log.info('Expected Result: PartyB should be able to compose and submit the trade.')
        modifications = {'Rate': 1.26}
        t2 = self.Submit_New_Trade_To_MQ(t1,modifications,switch_party_=True)

        self.log.info('Step 3: PartyA: Verify that trade is in Unconfirmed state.')
        self.log.info('Expected Result: Trades should be in Unconfirmed state.')

        r1 = self.GetUnconfirmedMessage(t1)

        self.log.info('Step 4: PartyB: Verify that trade is in Unconfirmed state.')
        self.log.info('Expected Result: Trades should be in Unconfirmed state.')
        r2 = self.GetUnconfirmedMessage(t2)

        self.log.info('Step 5: PartyA: Submits an amendment with fee on unconfirmed trade to PartyB with amended trade date')
        self.log.info('Expected Result: Amendment on unconfirmed trade should be submitted successfully')
        modifications_1 = {'Trade Date': '2015-01-03'}
        a1 = self.Submit_Amendment_Trade_To_MQ(t1, self.Get_Trade_Ref_Number(t1),updates=modifications_1)



        self.log.info('Step 6: PartyB: Validate the above trade and submit a matching amendment to PartyA')
        self.log.info('Expected Result: PartyB should be able to submit the trade')
        a2 = self.Submit_Amendment_Trade_To_MQ(a1, self.Get_Trade_Ref_Number(t2),switch_party=True)

        self.log.info('Step 7: PartyA: Verify that amended trade is in Pending state.')
        self.log.info('Expected Result: Trades should be in Pending state.')
      #  response_data = {'status': 'Pending',
      #                  'sendTo': self.Get_Value_From_Message(a1, 'SendBy'),
       #                 'tradeId_TradeRefNbr': self.Get_Value_From_Message(a1, 'tradeId_TradeRefNbr')}

       # r3 = self.Get_Response_Message_From_MQ(**response_data)
       # r3.validate_xml_message()

        self.log.info('Step 8: PartyB: Verify that amended trade is in Pending-Alleged state.')
        self.log.info('Expected Result: Trades should be in Pending-Alleged state.')
      #  response_data = {'status': 'Pending-Alleged',
       #                  'sendTo': self.Get_Value_From_Message(a1, 'SendTo'),
       #                  'tradeId_TradeRefNbr': self.Get_Value_From_Message(a1, 'tradeId_TradeRefNbr')}

       # r4 = self.Get_Response_Message_From_MQ(**response_data)
       # r4.validate_xml_message()

        self.log.info('Step 10: PartyA: Modify the unconfirmed new trade (NT1a) so that it matches with unconfirmed new trade(NT1b) submitted by partyB')
        self.log.info('Expected Result: Trade should be modified by PartyA and both trade should auto match')
        modifications_3 = {'Rate': 1.26}
        t3 = self.Submit_Modified_Trade_To_MQ(t1, modifications_3)

        self.log.info('Step 11: PartyA: Verify that new trade is in confirmed state.')
        self.log.info('Expected Result: New trades should be in confirmed state.')
        r5=self.GetConfirmedMessage(t1,t2)

        self.log.info('Step 12: PartyB: Verify that new trade is in confirmed state.')
        self.log.info('Expected Result: New trades should be in confirmed state.')
        r6 = self.GetConfirmedMessage(t2,t1)

        self.log.info('Step 13: PartyA: Verify that unconfirmed amended trade is in confirmed state now.')
        self.log.info('Expected Result: Amended trade should be in confirmed state.')
        response_data = {'status': 'Confirmed',
                         'sendTo': self.Get_Value_From_Message(a1, 'SentBy'),
                         'amendment_assertedEvent_tradeId_TradeRefNbr': self.Get_Value_From_Message(a1,
                                                                                                    'tradeId_TradeRefNbr'),
                         'amendment_proposedMatch_tradeId_TradeRefNbr': self.Get_Value_From_Message(a2,
                                                                                                    'tradeId_TradeRefNbr')}

        r7 = self.Get_Response_Message_From_MQ(**response_data)


        self.log.info('Step 14: PartyB: Verify that unconfirmed amended trade is in confirmed state now.')
        self.log.info('Expected Result: Amended trade should be in confirmed state.')
        response_data = {'status': 'Confirmed',
                         'sendTo': self.Get_Value_From_Message(a2, 'SentBy'),
                         'amendment_assertedEvent_tradeId_TradeRefNbr': self.Get_Value_From_Message(a2,
                                                                                                    'tradeId_TradeRefNbr'),
                         'amendment_proposedMatch_tradeId_TradeRefNbr': self.Get_Value_From_Message(a1,
                                                                                                    'tradeId_TradeRefNbr')}

        r8 = self.Get_Response_Message_From_MQ(**response_data)


    # TODO : Bug MCPC-332
    @istest
    @disabled
    @test_level('Functional')
    @epic(['MCPD-556'])
    @story(['MCPD-559'])
    @system_workflow('Matching')
    @system_type('Matching')
    @system_function('PTE: Amendment')
    @submission('MQ')
    @log_per_test
    @timed
    @data(*combined_.combinations)
    def PTE_Amendment_NonMatchingPTEonUnconfirmedUnderlyer_MQ(self, data_):
        """
            Non matching amended trades should not be confirmed even after underlying trades are confirmed.

            Pre-Requisites:
            a) User should be able to access MQ
            b) User should have MQ details for submission
            c) Initial trade with FpMl for submission
            """
        self.log.info('Step 1: PartyA: Submit a trade (NT1a) to PartyB via MQ')
        self.log.info('Expected Result: PartyA should be able to compose and submit the trade.')
        t1 = self.Submit_New_Trade_To_MQ(data_['tradeFile'])

        self.log.info('Step 2: PartyB: Submit a non matching trade (NT1b) to PartyA via MQ')
        self.log.info('Expected Result: PartyB should be able to compose and submit the trade.')
        modifications = {'Rate': 1.26}
        t2 = self.Submit_New_Trade_To_MQ(t1,modifications ,switch_party_=True)

        self.log.info('Step 3: PartyA: Verify that trade is in Unconfirmed state.')
        self.log.info('Expected Result: Trades should be in Unconfirmed state.')
        r1 = self.GetUnconfirmedMessage(t1)

        self.log.info('Step 4: PartyB: Verify that trade is in Unconfirmed state.')
        self.log.info('Expected Result: Trades should be in Unconfirmed state.')
        r2 = self.GetUnconfirmedMessage(t2)

        self.log.info('Step 5: PartyA: Submit an amendment with fee on unconfirmed trade to PartyB with amended trade date')
        self.log.info('Expected Result: Amendment on unconfirmed trade should be submitted successfully')
        modifications_1 = {'Trade Date': '2015-01-03'}
        a1 = self.Submit_Amendment_Trade_To_MQ(t1, self.Get_Trade_Ref_Number(t1), updates=modifications_1)

        self.log.info('Step 8: PartyA: Verify that amended trade is in Pending state.')
        self.log.info('Expected Result: Trades should be in Pending state.')
       # response_data = {'status': 'Pending',
       #                  'sendTo': self.Get_Value_From_Message(a1, 'SendBy'),
       #                  'tradeId_TradeRefNbr': self.Get_Value_From_Message(a1, 'tradeId_TradeRefNbr')}

        #r3 = self.Get_Response_Message_From_MQ(**response_data)
       # r3.validate_xml_message()

        self.log.info('Step 9: PartyB: Verify that amended trade is in Pending alleged state.')
        self.log.info('Expected Result: Trades should be in Pending alleged state.')
       # response_data = {'status': 'Pending-Alleged',
       #                  'sendTo': self.Get_Value_From_Message(a1, 'SendTo'),
       #                  'tradeId_TradeRefNbr': self.Get_Value_From_Message(a1, 'tradeId_TradeRefNbr')}

       # r4 = self.Get_Response_Message_From_MQ(**response_data)
       # r4.validate_xml_message()

        self.log.info('Step 7: PartyB: Validate the above trade and submit a non matching amendment to PartyA')
        self.log.info('Expected Result: PartyB should be able to submit the trade')
        modifications_2 = {'Trade Date': '2015-01-02'}
        a2 = self.Submit_Amendment_Trade_To_MQ(a1, self.Get_Trade_Ref_Number(t2), switch_party=True,updates=modifications_2)

        self.log.info('Step 10: PartyA: Modify the unconfirmed new trade (NT1a) so that it matches with unconfirmed new trade(NT1b) submitted by partyB')
        self.log.info('Expected Result: Trade should be modified by PartyA and both trade should auto match')
        modifications_3 = {'Rate': 1.26}
        t3 = self.Submit_Modified_Trade_To_MQ(t1, modifications_3)

        self.log.info('Step 11: PartyA: Verify that new trade is in confirmed state.')
        self.log.info('Expected Result: New trades should be in Unconfirmed state.')
        r5 = self.GetConfirmedMessage(t1, t2)

        self.log.info('Step 12: PartyB: Verify that new trade is in confirmed state.')
        self.log.info('Expected Result: New trades should be in Unconfirmed state.')
        r6 = self.GetConfirmedMessage(t2, t1)

        self.log.info('Step 13: PartyA: Verify that unconfirmed amended trade is still in unconfirmed state.')
        self.log.info('Expected Result: Amended trade should be in Unconfirmed state.')
        response_data = {'status': 'Unconfirmed',
                         'sendTo': self.Get_Value_From_Message(a1, 'SentBy'),
                         'amendment_assertedEvent_tradeId_TradeRefNbr': self.Get_Value_From_Message(a1,
                                                                                                    'tradeId_TradeRefNbr')}

        r7 = self.Get_Response_Message_From_MQ(**response_data)
        r7.validate_xml_message()

        self.log.info('Step 14: PartyB: Verify that unconfirmed amended trade is still in alleged state.')
        self.log.info('Expected Result: Amended trade should be in alleged state.')
        response_data = {'status': 'Unconfirmed',
                         'sendTo': self.Get_Value_From_Message(a2, 'SentBy'),
                         'amendment_assertedEvent_tradeId_TradeRefNbr': self.Get_Value_From_Message(a2,
                                                                                                    'tradeId_TradeRefNbr')}


        r8 = self.Get_Response_Message_From_MQ(**response_data)
        r8.validate_xml_message()

    # TODO : Bug  MCPC-332
    @istest
    @disabled
    @test_level('Functional')
    @epic(['MCPD-556'])
    @story(['MCPD-559'])
    @system_workflow('Matching')
    @system_type('Matching')
    @system_function('PTE: Amendment')
    @submission('MQ')
    @log_per_test
    @timed
    @data(*combined_.combinations)
    def PTE_Amendment_ModifyPTEonUnconfirmedUnderlyer_MQ(self, data_):
        """
        Unconfirmed amended trades should not be confirmed even after modifying it when underlying trades are still in unconfirmed state

            Pre-Requisites:
            a) User should be able to access MQ
            b) User should have MQ details for submission
            c) Initial trade with FpMl for submission
        """

        self.log.info('Step 1: PartyA: Submit a trade (NT1a) to PartyB via MQ')
        self.log.info('Expected Result: PartyA should be able to compose and submit the trade.')
        t1 = self.Submit_New_Trade_To_MQ(data_['tradeFile'])

        self.log.info('Step 2: PartyA: Verify that trade is in Unconfirmed state.')
        self.log.info('Expected Result: Trades should be in Unconfirmed state.')
        r1 = self.GetUnconfirmedMessage(t1)

        self.log.info('Step 3: PartyA: Submit an amendment with fee on unconfirmed trade to PartyB for Trade date')
        self.log.info('Expected Result: Amendment on unconfirmed FX trade should be submitted successfully')
        modifications_1 = {'Trade Date': '2015-01-03'}
        a1 = self.Submit_Amendment_Trade_To_MQ(t1, self.Get_Trade_Ref_Number(t1), updates=modifications_1)

        self.log.info('Step 4: PartyA: Verify that amended trade is in Pending state.')
        self.log.info('Expected Result: Trades should be in Pending state.')
      #  response_data = {'status': 'Pending',
       #                  'sendTo': self.Get_Value_From_Message(a1, 'SendBy'),
       #                  'tradeId_TradeRefNbr': self.Get_Value_From_Message(a1, 'tradeId_TradeRefNbr')}

      #  r2 = self.Get_Response_Message_From_MQ(**response_data)
       # r2.validate_xml_message()

        self.log.info('Step 5: PartyA: Modify and submit the unconfirmed amended trade')
        self.log.info('Expected Result: Trade should be modified by PartyA')
        modifications_2 = {'Trade Date': '2015-01-04'}
        a2=self.Submit_Modified_Trade_To_MQ(a1,modifications_2)


        self.log.info('Step 6: PartyA: Verify that unconfirmed amended trade is still in Pending state.')
        self.log.info('Expected Result: Amended trade should be in Pending state.')
        response_data = {'status': 'Pending',
                         'sendTo': self.Get_Value_From_Message(a2, 'SendBy'),
                        'tradeId_TradeRefNbr': self.Get_Value_From_Message(a2, 'tradeId_TradeRefNbr')}

        r3 = self.Get_Response_Message_From_MQ(**response_data)
        r3.validate_xml_message()

        assertEqual(modifications_2, self.Get_Value_From_Message(r3, 'Trade Date'),

                    msg='Unconfirmed response does not contain expected Trade date')

    # TODO : Bug  MCPC-332
    @istest
    @disabled
    @test_level('Functional')
    @epic(['MCPD-556'])
    @story(['MCPD-559'])
    @system_workflow('Matching')
    @system_type('Matching')
    @system_function('PTE: Amendment')
    @submission('MQ')
    @log_per_test
    @timed
    @data(*combined_.combinations)
    def PTE_Amendment_CancelPTEonUnconfirmedUnderlyer_MQ(self, data_):
        """
        All PTEs should be cancelled first before cancelling a base Unconfirmed trade

            Pre-Requisites:
            a) User should be able to access MQ
            b) User should have MQ details for submission
            c) Initial trade with FpMl for submission
        """

        self.log.info('Step 1: PartyA: Submit a trade (NT1a) to PartyB via MQ')
        self.log.info('Expected Result: PartyA should be able to compose and submit the trade.')
        t1 = self.Submit_New_Trade_To_MQ(data_['tradeFile'])

        self.log.info('Step 2: PartyA: Verify that trade is in Unconfirmed state.')
        self.log.info('Expected Result: Trades should be in Unconfirmed state.')
        r1 = self.GetUnconfirmedMessage(t1)

        self.log.info('Step 3: PartyA: Submit an amendment with fee on unconfirmed trade to PartyB for Trade date')
        self.log.info('Expected Result: Amendment on unconfirmed FX trade should be submitted successfully')
        modifications_1 = {'Trade Date': '2015-01-03'}
        a1 = self.Submit_Amendment_Trade_To_MQ(t1, self.Get_Trade_Ref_Number(t1), updates=modifications_1)

        self.log.info('Step 4: PartyA: Verify that amended trade is in Pending state.')
        self.log.info('Expected Result: Trades should be in Pending state.')

        self.log.info('Step 5: PartyA: Cancel the pending PTE trade submitted by it')
        self.log.info('Expected Result: Trade should be cancelled')
        c1=self.Submit_Cancelled_Trade_To_MQ(a1)

        self.log.info('Step 6: PartyB: Verify it receives cancel-alleged')
        self.log.info('Expected Result: Trade should be in Cancel -Alleged State')
        response_data = {'status': 'Cancel-Alleged',
                         'sendTo': self.Get_Value_From_Message(c1, 'SentTo'),
                         'tradeId_TradeRefNbr': self.Get_Value_From_Message(c1, 'tradeId_TradeRefNbr')}

        r3 = self.Get_Response_Message_From_MQ(**response_data)
        r3.validate_xml_message()

        self.log.info('Step 7: Cancel the Unconfirmed new trade')
        self.log.info('Expected Result: Unconfirmed Pnew trade is cancelled')
        c2 = self.Submit_Cancelled_Trade_To_MQ(t1)

    # TODO : Bug  MCPC-332
    @istest
    @disabled
    @test_level('Functional')
    @epic(['MCPD-556'])
    @story(['MCPD-559'])
    @system_workflow('Matching')
    @system_type('Matching')
    @system_function('PTE: Amendment')
    @submission('MQ')
    @log_per_test
    @timed
    @data(*combined_.combinations)
    def PTE_Amendment_CancelNewUnconfirmedUnderlyer_MQ(self, data_):
            """
            Error should be thrown if user tries to cancel a base unconfirmed trade while it has pending PTE's

                Pre-Requisites:
                a) User should be able to access MQ
                b) User should have MQ details for submission
                c) Initial trade with FpMl for submission
            """

            self.log.info('Step 1: PartyA: Submit a trade (NT1a) to PartyB via MQ')
            self.log.info('Expected Result: PartyA should be able to compose and submit the trade.')
            t1 = self.Submit_New_Trade_To_MQ(data_['tradeFile'])

            self.log.info('Step 2: PartyA: Verify that trade is in Unconfirmed state.')
            self.log.info('Expected Result: Trades should be in Unconfirmed state.')
            r1 = self.GetUnconfirmedMessage(t1)

            self.log.info('Step 3: PartyA: Submit an amendment with fee on unconfirmed trade to PartyB for Trade date')
            self.log.info('Expected Result: Amendment on unconfirmed FX trade should be submitted successfully')
            modifications_1 = {'Trade Date': '2015-01-03'}
            a1 = self.Submit_Amendment_Trade_To_MQ(t1, self.Get_Trade_Ref_Number(t1), updates=modifications_1)

            self.log.info('Step 4: PartyA: Verify that amended trade is in Pending state.')
            self.log.info('Expected Result: Trades should be in Pending state.')

            self.log.info('Step 5: PartyA: Cancel the new unconfirmed trade submitted by it')
            c1 = self.Submit_Cancelled_Trade_To_MQ(t1)
            # Check for error : type":"MCPEnvError","code":"3A004","message":"WorkflowValidationError","detail":"Unable to withdraw Trade : MSERV_PARTYA_01$$Trade$$311f047889c6431fbddd767c6d7ba41465311032 because Pending PTE exist."}

            self.log.info('Expected Result: Trade should not be cancelled and Error thrown')



    # TODO : Bug MCPC-332 ,MCPC-333
    @istest
    @disabled
    @test_level('Functional')
    @epic(['MCPD-556'])
    @story(['MCPD-559'])
    @system_workflow('Matching')
    @system_type('Matching')
    @system_function('PTE: Amendment')
    @submission('MQ')
    @log_per_test
    @timed
    @data(*combined_.combinations)
    def PTE_Amendment_ModifyErrorPTEonUnconfirmedUnderlyer_MQ(self, data_):
        """
        Unconfirmed amended trades in Error should not be confirmed even after modifying and correcting it when underlying trades are still in unconfirmed state

            Pre-Requisites:
            a) User should be able to access MQ
            b) User should have MQ details for submission
            c) Initial trade with FpMl for submission
        """

        self.log.info('Step 1: PartyA: Submit a trade (NT1a) to PartyB via MQ')
        self.log.info('Expected Result: PartyA should be able to compose and submit the trade.')
        t1 = self.Submit_New_Trade_To_MQ(data_['tradeFile'])

        self.log.info('Step 2: PartyA: Verify that trade is in Unconfirmed state.')
        self.log.info('Expected Result: Trades should be in Unconfirmed state.')
        r1 = self.GetUnconfirmedMessage(t1)

        self.log.info('Step 3: PartyA: Submit an amendment with fee on unconfirmed trade to PartyB for Trade date')
        self.log.info('Expected Result: Amendment on unconfirmed FX trade should be submitted successfully')
        modifications_1 = {'Trade Date': '2015-01-03'}
        a1 = self.Submit_Amendment_Trade_To_MQ(t1, self.Get_Trade_Ref_Number(t1), updates=modifications_1)

        self.log.info('Step 4: PartyA: Verify that amended trade is in Pending state.')
        self.log.info('Expected Result: Trades should be in Pending state.')

        self.log.info('Step 5: PartyA: Modify amendment with some invalid data and submit the unconfirmed  amended trade submitted by it.')
        self.log.info('Expected Result: Trade should go in Error state')
        modifications_2 = {'Trade Date': '03-01-2015'}
        a2 = self.Submit_Modified_Trade_To_MQ(a1, modifications_2)

        self.log.info('Step 6: PartyA : Modify error trade and correct the invalid data and submit the error trade submitted by it.')
        self.log.info('Expected Result: Trade should be submitted successfully')
        modifications_3 = {'Trade Date': '2015-02-04'}
        a3 = self.Submit_Modified_Trade_To_MQ(a2, modifications_3)

        self.log.info('Step 7: PartyA : Verify that modified amendment  trade is in Pending state')
        self.log.info('Expected Result: Modified trade should be in Pending state.')
        r3='pending response'
        assertEqual(modifications_3, self.Get_Value_From_Message(r3, 'Trade Date'),

                    msg='Unconfirmed response does not contain expected Trade date')

    @istest
    @test_level('Functional')
    @epic(['MCPD-556'])
    @story(['MCPD-559'])
    @system_workflow('Matching')
    @system_type('Matching')
    @system_function('PTE: Amendment')
    @submission('MQ')
    @log_per_test
    @timed
    @data(*combined_.combinations)
    def PTE_Amendment_ModifyOnModify_MQ(self, data_):
        """
            Party must be able to modify multiple times, the submitted amendment

                Pre-Requisites:
                a) User should be able to access MQ
                b) User should have MQ details for submission
                c) Confirmed trade with FpMl
        """

        self.log.info('Step 1: PartyA : Submits amendment with fee on  confirmed trade (PT1a) with amended Trade date')

        t1, t2, c1, c2 = self.Submit_Confirmed_New_Trade(data_['tradeFile'])
        modifications = {'Trade Date': '2015-01-14'}
        a1 = self.Submit_Amendment_Trade_To_MQ(t1, self.Get_Trade_Ref_Number(c1) , self.Get_Match_id(c1), updates=modifications)

        self.log.info('Expected Result: Amendment should be submitted successfully ')


        self.log.info('Step 2: PartyA: Search and select the submitted unconfirmed amended trade(PT1a)')
        self.log.info('Expected Result: Unconfirmed amended trade submitted by PartyA should be searched and selected successfully.')
        response_data = {'status': 'Unconfirmed',
                         'sendTo': self.Get_Value_From_Message(a1, 'SentBy'),
                         'amendment_assertedEvent_tradeId_TradeRefNbr': self.Get_Value_From_Message(a1,
                                                                                                    'tradeId_TradeRefNbr'),
                         'trade_type':'amendment'}

        r1 = self.Get_Response_Message_From_MQ(**response_data)
        r1.validate_xml_message()

        response_data = {'status': 'Alleged',
                         'sendTo': self.Get_Value_From_Message(a1, 'SendTo'),
                         'amendment_allegedEvent_tradeId_TradeRefNbr': self.Get_Value_From_Message(a1,
                                                                                                   'tradeId_TradeRefNbr'),
                         'trade_type': 'amendment'}

        r2 = self.Get_Response_Message_From_MQ(**response_data)
        r2.validate_xml_message()


        self.log.info('Step 3: PartyA : Modify the amended trade(PT1a) and submit')
        self.log.info('Expected Result: Amended trade should be modified and submitted successfully')
        modifications_1 = {'Master Agreement Version': '1992'}
        a2 = self.Submit_Modified_Trade_To_MQ(a1, modifications_1)

        self.log.info('Step 4: PartyA , PartyB: Verify that it receives the notifications for modified amended trade')
        self.log.info('Expected Result: Party A , PartyB should get the notification (Unconfirmed and alleged) for  modified amended trade')
        response_data = {'status': 'Unconfirmed',
                         'sendTo': self.Get_Value_From_Message(a2, 'SentBy'),
                         'amendment_assertedEvent_tradeId_TradeRefNbr': self.Get_Value_From_Message(a2,
                                                                                                    'tradeId_TradeRefNbr'),
                         'trade_type': 'amendment'}

        r3 = self.Get_Response_Message_From_MQ(**response_data)
        r3.validate_xml_message()

        assertEqual(modifications_1['Master Agreement Version'], self.Get_Value_From_Message(r3, 'Master Agreement Version'))

        response_data = {'status': 'Alleged',
                         'sendTo': self.Get_Value_From_Message(a2, 'SendTo'),
                         'amendment_allegedEvent_tradeId_TradeRefNbr': self.Get_Value_From_Message(a2, 'tradeId_TradeRefNbr'),
                         'trade_type': 'amendment'}

        r4 = self.Get_Response_Message_From_MQ(**response_data)
        r4.validate_xml_message()

        assertEqual(modifications_1['Master Agreement Version'], self.Get_Value_From_Message(r4, 'Master Agreement Version'))

        self.log.info('Step 5: PartyA : Modify the already modified amended trade(PT2a) and submit')
        self.log.info('Expected Result: Trade should be modified successfully')
        modifications_2 = {'Settlement Date': '2016-04-25'}
        a3=self.Submit_Modified_Trade_To_MQ(a2, modifications_2)

        self.log.info('Step 6: PartyA: Search the modified  amended trade(PT3a) and verify that status is unconfirmed')
        self.log.info('Expected Result: Modified trade(PT3a) should be in Unconfirmed state')
        response_data = {'status': 'Unconfirmed',
                         'sendTo': self.Get_Value_From_Message(a3, 'SentBy'),
                         'amendment_assertedEvent_tradeId_TradeRefNbr': self.Get_Value_From_Message(a3,
                                                                                                    'tradeId_TradeRefNbr'),
                         'trade_type': 'amendment'}

        r5 = self.Get_Response_Message_From_MQ(**response_data)
        assertEqual(modifications_2['Settlement Date'],self.Get_Value_From_Message(r5, 'Settlement Date'))
        r5.validate_xml_message()



        self.log.info('Step 7: PartyB: Verify that it receives the notification for modified amended trade')
        self.log.info('Expected Result: PartyB should get the notification for  modified amended trade')
        response_data = {'status': 'Alleged',
                         'sendTo': self.Get_Value_From_Message(a3, 'SendTo'),
                         'amendment_allegedEvent_tradeId_TradeRefNbr': self.Get_Value_From_Message(a3,
                                                                                                   'tradeId_TradeRefNbr'),
                         'trade_type': 'amendment'}

        r6 = self.Get_Response_Message_From_MQ(**response_data)
        assertEqual(modifications_2['Settlement Date'], self.Get_Value_From_Message(r6, 'Settlement Date'))
        r6.validate_xml_message()




    @istest
    @test_level('Functional')
    @epic(['MCPD-556'])
    @story(['MCPD-559'])
    @system_workflow('Matching')
    @system_type('Matching')
    @system_function('PTE: Amendment')
    @submission('MQ')
    @log_per_test
    @timed
    @data(*combined_.combinations)
    def PTE_Amendment_CancelOnModify_MQ(self, data_):
        """
            Party must be able to submit cancellation on modified amendment

                Pre-Requisites:
                a) User should be able to access MQ
                b) User should have MQ details for submission
                c) Confirmed trade with FpMl
        """

        self.log.info('Step 1: PartyA : Submits amendment on  confirmed trade (PT1a) with fee  with amended trade date')
        self.log.info('Expected Result: Amendment should be submitted successfully ')
        t1, t2, c1, c2 = self.Submit_Confirmed_New_Trade(data_['tradeFile'])
        modifications = {'Trade Date': '2013-01-14'}
        a1 = self.Submit_Amendment_Trade_To_MQ(t1, self.Get_Trade_Ref_Number(c1) , self.Get_Match_id(c1), updates=modifications)

        self.log.info('Step 2: PartyA: Search and select the submitted unconfirmed amended trade(PT1a)')
        self.log.info('Expected Result: Unconfirmed amended trade submitted by PartyA should be searched and selected successfully.')
        response_data = {'status': 'Unconfirmed',
                         'sendTo': self.Get_Value_From_Message(a1, 'SentBy'),
                         'amendment_assertedEvent_tradeId_TradeRefNbr': self.Get_Value_From_Message(a1,
                                                                                                    'tradeId_TradeRefNbr'),
                         'trade_type':'amendment'}

        r1 = self.Get_Response_Message_From_MQ(**response_data)
        r1.validate_xml_message()

        response_data = {'status': 'Alleged',
                         'sendTo': self.Get_Value_From_Message(a1, 'SendTo'),
                         'amendment_allegedEvent_tradeId_TradeRefNbr': self.Get_Value_From_Message(a1,
                                                                                                   'tradeId_TradeRefNbr'),
                         'trade_type': 'amendment'}

        r2 = self.Get_Response_Message_From_MQ(**response_data)
        r2.validate_xml_message()

        self.log.info('Step 3: PartyA : Modify the amended trade(PT1a) and submit')
        self.log.info('Expected Result: Amended trade should be modified and submitted successfully')
        modifications_1 = {'Master Agreement Version': '1992'}
        a2 = self.Submit_Modified_Trade_To_MQ(a1, modifications_1)

        self.log.info('Step 4: PartyA , PartyB: Verify that it receives the notification for modified amended trade')
        self.log.info('Expected Result: Party A and PartyB should get the notification (Unconfirmed and alleged) for  modified amended trade')
        response_data = {'status': 'Unconfirmed',
                         'sendTo': self.Get_Value_From_Message(a2, 'SentBy'),
                         'amendment_assertedEvent_tradeId_TradeRefNbr': self.Get_Value_From_Message(a2,
                                                                                                    'tradeId_TradeRefNbr'),
                         'trade_type': 'amendment'}

        r3 = self.Get_Response_Message_From_MQ(**response_data)
        r3.validate_xml_message()

        assertEqual(modifications_1['Master Agreement Version'], self.Get_Value_From_Message(r3, 'Master Agreement Version'))

        response_data = {'status': 'Alleged',
                         'sendTo': self.Get_Value_From_Message(a2, 'SendTo'),
                         'amendment_allegedEvent_tradeId_TradeRefNbr': self.Get_Value_From_Message(a2,
                                                                                                   'tradeId_TradeRefNbr'),
                         'trade_type':'amendment'}

        r4 = self.Get_Response_Message_From_MQ(**response_data)
        r4.validate_xml_message()

        assertEqual(modifications_1['Master Agreement Version'], self.Get_Value_From_Message(r4, 'Master Agreement Version'))

        self.log.info('Step 5: PartyA : Cancel the already modified amended trade(PT2a) and submit')
        self.log.info('Expected Result: Trade should be cancelled successfully')
        a3=self.Submit_Cancelled_Trade_To_MQ(a2)

        self.log.info('Step 6: PartyA: Search the cancelled  amended trade(PT3a) and verify that status is cancelled')
        self.log.info('Expected Result: Cancelled trade(PT3a) should be in cancelled state')
        response_data = {'status': 'Cancelled',
                         'sendTo': self.Get_Value_From_Message(a3, 'SentBy'),
                         'amendment_assertedEvent_tradeId_TradeRefNbr': self.Get_Value_From_Message(a3, 'tradeId_TradeRefNbr')}

        r5 = self.Get_Response_Message_From_MQ(**response_data)
        r5.validate_xml_message()


        self.log.info('Step 7: PartyB: Verify that it receives the notification for cancelled alleged trade')
        self.log.info('Expected Result: PartyB should get the notification for  cancelled alleged trade')
        response_data = {'status': 'Cancel-Alleged',
                         'sendTo': self.Get_Value_From_Message(a3, 'SendTo'),
                         'amendment_allegedEvent_tradeId_TradeRefNbr': self.Get_Value_From_Message(a3, 'tradeId_TradeRefNbr')}

        r6 = self.Get_Response_Message_From_MQ(**response_data)
        r6.validate_xml_message()



    @istest
    @test_level('Functional')
    @epic(['MCPD-556'])
    @story(['MCPD-559'])
    @system_type('Matching')
    @system_workflow('Matching')
    @system_function('PTE: Amendment')
    @submission('MQ')
    @log_per_test
    @timed
    @data(*combined_.combinations)
    def PTE_Amendment_WithoutFee_MQ(self, data_):
        """
        Submit Amendment on a  new trade without Fee

        Pre-Requisites:
        a) User should be able to access MQ
        b) User should have MQ details for submission
        c) Confirmed trade with FpMl
        """

        self.log.info(
            'Step 1: PartyA : Submits Amendment without fee  on Confirmed FX trade without below fields containing fee details :'
            'Post-Trade Payment: '
            'Post-Trade Payment Amount'
            'Post-Trade Payment Currency'
            'Post-Trade Payment Date'
            'Post-Trade Payment Payer'
            'Post-Trade Payment Receiver')
        t1, t2, c1, c2 = self.Submit_Confirmed_New_Trade(data_['tradeFile'])

        a1 = self.Submit_Amendment_Trade_To_MQ(t1, self.Get_Trade_Ref_Number(c1), self.Get_Match_id(c1),fee_flag=False)
        self.log.info('Expected Result: Amendment on confirmed FX option trade should be submitted successfully and trade goes in Unconfirmed status')
        response_data = {'status': 'Unconfirmed',
                         'sendTo': self.Get_Value_From_Message(a1, 'SentBy'),
                         'amendment_assertedEvent_tradeId_TradeRefNbr': self.Get_Value_From_Message(a1,
                                                                                                    'tradeId_TradeRefNbr'),
                         'trade_type': 'amendment'}

        r1 = self.Get_Response_Message_From_MQ(**response_data)
        r1.validate_xml_message()


        self.log.info('Step 2: PartyB : Submits  PTE on FX trade with all field details matching to PTE trade submitted by PartyA ')
        self.log.info('Expected Result: PTE Trade should be submitted successfully')
        a2 = self.Submit_Amendment_Trade_To_MQ(a1, self.Get_Trade_Ref_Number(c2), self.Get_Match_id(c2),
                                               switch_party=True ,fee_flag=False)

        self.log.info('Step 3: PartyA : Verify that trade is in Confirmed state.')
        self.log.info('Expected Result: Trades should be in Confirmed state.')
        response_data = {'status': 'Confirmed',
                         'sendTo': self.Get_Value_From_Message(a1, 'SentBy'),
                         'amendment_assertedEvent_tradeId_TradeRefNbr': self.Get_Value_From_Message(a1,
                                                                                                    'tradeId_TradeRefNbr'),
                         'amendment_proposedMatch_tradeId_TradeRefNbr': self.Get_Value_From_Message(a2,
                                                                                                    'tradeId_TradeRefNbr'),
                         'trade_type': 'amendment'}

        r2 = self.Get_Response_Message_From_MQ(**response_data)
        r2.validate_xml_message()


        self.log.info('Step 4: PartyB : Verify that trade is in Confirmed state.')
        self.log.info('Expected Result: Trades should be in Confirmed state.')
        response_data = {'status': 'Confirmed',
                         'sendTo': self.Get_Value_From_Message(a2, 'SentBy'),
                         'amendment_assertedEvent_tradeId_TradeRefNbr': self.Get_Value_From_Message(a2,
                                                                                                    'tradeId_TradeRefNbr'),
                         'amendment_proposedMatch_tradeId_TradeRefNbr': self.Get_Value_From_Message(a1,
                                                                                                    'tradeId_TradeRefNbr'),
                         'trade_type': 'amendment'}

        r3 = self.Get_Response_Message_From_MQ(**response_data)


    # TODO : To be executed once Regulatory fields are implemented MCPD-1186
    @istest
    @disabled
    @test_level('Functional')
    @epic(['MCPD-556'])
    @story(['MCPD-559'])
    @system_type('Matching')
    @system_workflow('Matching')
    @system_function('PTE: Amendment')
    @submission('MQ')
    @log_per_test
    @timed
    @data(*combined_.combinations)
    def PTE_Amendment_RegReportingFields_MQ(self, data_):
        """
        Matching trades with amended reg reporting fields values should be matched successfully

        Pre-Requisites:
        a) User should be able to access MQ
        b) User should have MQ details for submission
        c) Confirmed trade with FpMl
        """

        self.log.info('Step 1: PartyA : Submits Amendment with fee  on Confirmed FX trade with amended values in Reg Reporting Fields')
        self.log.info('Expected Result: Amendment on confirmed FX option trade should be submitted successfully and trade goes in Unconfirmed status')

        self.log.info('Step 2: PartyB : Submits  PTE on FX trade with all field details matching to PTE trade submitted by PartyA ')
        self.log.info('Expected Result: PTE Trade should be submitted successfully')

        self.log.info('Step 3: PartyA : Verify that trade is in Confirmed state.')
        self.log.info('Expected Result: Trades should be in Confirmed state.')

        self.log.info('Step 4: PartyB : Verify that trade is in Confirmed state.')
        self.log.info('Expected Result: Trades should be in Confirmed state.')


    @istest
    @test_level('Functional')
    @epic(['MCPD-556'])
    @story(['MCPD-559'])
    @system_type('Matching')
    @system_workflow('Matching')
    @system_function('PTE: Amendment')
    @submission('MQ')
    @log_per_test
    @timed
    @data(*combined_.combinations)
    def PTE_MultipleAmendments_MQ(self, data_):
        """
        Submit multiple Amendments on a  new confirmed trade

        Pre-Requisites:
        a) User should be able to access MQ
        b) User should have MQ details for submission
        c) Confirmed trade with FpMl
        """

        self.log.info(
            'Step 1: PartyA : Submits Amendment without fee  on Confirmed FX trade with amended values in settlement field')
        t1, t2, c1, c2 = self.Submit_Confirmed_New_Trade(data_['tradeFile'])
        modifications = {'Trade Date': '2015-01-14'}
        a1 = self.Submit_Amendment_Trade_To_MQ(t1, self.Get_Trade_Ref_Number(c1), self.Get_Match_id(c1),
                                               updates=modifications, fee_flag=False)

        self.log.info(
            'Expected Result: Amendment on confirmed FX option trade should be submitted successfully and trade goes in Unconfirmed status')
        response_data = {'status': 'Unconfirmed',
                         'sendTo': self.Get_Value_From_Message(a1, 'SentBy'),
                         'amendment_assertedEvent_tradeId_TradeRefNbr': self.Get_Value_From_Message(a1,
                                                                                                    'tradeId_TradeRefNbr'),
                         'trade_type': 'amendment'}

        r1 = self.Get_Response_Message_From_MQ(**response_data)


        self.log.info(
            'Step 2: PartyB : Submits  PTE on FX trade with all field details matching to PTE trade submitted by PartyA ')
        self.log.info('Expected Result: PTE Trade should be submitted successfully')
        a2 = self.Submit_Amendment_Trade_To_MQ(a1, self.Get_Trade_Ref_Number(c2), self.Get_Match_id(c2),
                                               switch_party=True, fee_flag=False)

        self.log.info('Step 3: PartyA : Verify that trade is in Confirmed state.')
        self.log.info('Expected Result: Trades should be in Confirmed state.')
        response_data = {'status': 'Confirmed',
                         'sendTo': self.Get_Value_From_Message(a1, 'SentBy'),
                         'amendment_assertedEvent_tradeId_TradeRefNbr': self.Get_Value_From_Message(a1,
                                                                                                    'tradeId_TradeRefNbr'),
                         'amendment_proposedMatch_tradeId_TradeRefNbr': self.Get_Value_From_Message(a2,
                                                                                                    'tradeId_TradeRefNbr'),
                         'trade_type': 'amendment'}

        r2 = self.Get_Response_Message_From_MQ(**response_data)


        self.log.info('Step 4: PartyB : Verify that trade is in Confirmed state.')
        self.log.info('Expected Result: Trades should be in Confirmed state.')
        response_data = {'status': 'Confirmed',
                         'sendTo': self.Get_Value_From_Message(a2, 'SentBy'),
                         'amendment_assertedEvent_tradeId_TradeRefNbr': self.Get_Value_From_Message(a2,
                                                                                                    'tradeId_TradeRefNbr'),
                         'amendment_proposedMatch_tradeId_TradeRefNbr': self.Get_Value_From_Message(a1,
                                                                                                    'tradeId_TradeRefNbr'),
                         'trade_type': 'amendment'}

        r3 = self.Get_Response_Message_From_MQ(**response_data)


        self.log.info('Step 5: Repeat Steps 1-4 but with PTE fees')
        self.log.info('Expected Result: Second amendment should pass successfully')

        modifications_1 = {'Master Agreement Version': '1992'}
        a3 = self.Submit_Amendment_Trade_To_MQ(a1, self.Get_Trade_Ref_Number(t1), updates=modifications_1)

        response_data = {'status': 'Unconfirmed',
                         'sendTo': self.Get_Value_From_Message(a3, 'SentBy'),
                         'amendment_assertedEvent_tradeId_TradeRefNbr': self.Get_Value_From_Message(a3,
                                                                                                    'tradeId_TradeRefNbr'),
                         'trade_type': 'amendment'}

        r4 = self.Get_Response_Message_From_MQ(**response_data)
        r4.validate_xml_message()

        a4 = self.Submit_Amendment_Trade_To_MQ(a3, self.Get_Trade_Ref_Number(t2), switch_party=True)
        response_data = {'status': 'Confirmed',
                         'sendTo': self.Get_Value_From_Message(a3, 'SentBy'),
                         'amendment_assertedEvent_tradeId_TradeRefNbr': self.Get_Value_From_Message(a3,
                                                                                                    'tradeId_TradeRefNbr'),
                         'amendment_proposedMatch_tradeId_TradeRefNbr': self.Get_Value_From_Message(a4,
                                                                                                    'tradeId_TradeRefNbr'),
                         'trade_type': 'amendment'}

        r5 = self.Get_Response_Message_From_MQ(**response_data)


        response_data = {'status': 'Confirmed',
                         'sendTo': self.Get_Value_From_Message(a4, 'SentBy'),
                         'amendment_assertedEvent_tradeId_TradeRefNbr': self.Get_Value_From_Message(a4,
                                                                                                    'tradeId_TradeRefNbr'),
                         'amendment_proposedMatch_tradeId_TradeRefNbr': self.Get_Value_From_Message(a3,
                                                                                                    'tradeId_TradeRefNbr'),
                         'trade_type': 'amendment'}

        r6 = self.Get_Response_Message_From_MQ(**response_data)


    @istest
    @test_level('Functional')
    @epic(['MCPD-556'])
    @story(['MCPD-559'])
    @system_type('Matching')
    @system_workflow('Matching')
    @system_function('PTE: Amendment')
    @submission('MQ')
    @log_per_test
    @timed
    @data(*combined_.combinations)
    def PTE_ModifyAmendment_MQ(self, data_):
        """
        Submit amendment on a  new trade and then modify it

        Pre-Requisites:
        a) User should be able to access MQ
        b) User should have MQ details for submission
        c) Confirmed trade with FpMl
        """

        self.log.info('Step 1: PartyA : Submits Amendment with fee  on Confirmed FX trade with amended values in settlement field')
        t1, t2, c1, c2 = self.Submit_Confirmed_New_Trade(data_['tradeFile'])
        modifications = {'Settlement Date': '2015-01-14'}
        a1 = self.Submit_Amendment_Trade_To_MQ(t1, self.Get_Trade_Ref_Number(c1) , self.Get_Match_id(c1), updates=modifications)
        self.log.info('Expected Result: Amendment on confirmed FX option trade should be submitted successfully ')

        self.log.info('Step 2: Party A : Receives unconfirmed amendment notification'
                      'Party B : Receives alleged amendment notification')
        response_data = {'status': 'Unconfirmed',
                         'sendTo': self.Get_Value_From_Message(a1, 'SentBy'),
                         'amendment_assertedEvent_tradeId_TradeRefNbr': self.Get_Value_From_Message(a1,
                                                                                                    'tradeId_TradeRefNbr'),
                         'trade_type':'amendment'}

        r1 = self.Get_Response_Message_From_MQ(**response_data)


        response_data = {'status': 'Alleged',
                         'sendTo': self.Get_Value_From_Message(a1, 'SendTo'),
                         'amendment_allegedEvent_tradeId_TradeRefNbr': self.Get_Value_From_Message(a1,
                                                                                                   'tradeId_TradeRefNbr'),
                         'trade_type': 'amendment'}

        r2 = self.Get_Response_Message_From_MQ(**response_data)


        self.log.info('Expected Result: Notifications received')

        self.log.info('Step 3: Party A : Submits modification on amendment trade submitted')
        self.log.info('Expected Result: Submitted')
        modifications_1 = {'Trade Date': '2016-02-15'}
        a2 = self.Submit_Modified_Trade_To_MQ(a1, modifications_1)

        self.log.info('Step 4: Party A : Receives unconfirmed trade with modified details'
                      'Party B : receives alleged trade with amended details')
        self.log.info('Expected Result: Notifications received')
        response_data = {'status': 'Unconfirmed',
                         'sendTo': self.Get_Value_From_Message(a2, 'SentBy'),
                         'amendment_assertedEvent_tradeId_TradeRefNbr': self.Get_Value_From_Message(a2,
                                                                                                    'tradeId_TradeRefNbr'),
                         'trade_type':'amendment'}

        r3 = self.Get_Response_Message_From_MQ(**response_data)

        assertEqual(modifications_1['Trade Date'], self.Get_Value_From_Message(r3, 'Trade Date'))

        response_data = {'status': 'Alleged',
                         'sendTo': self.Get_Value_From_Message(a2, 'SendTo'),
                         'amendment_allegedEvent_tradeId_TradeRefNbr': self.Get_Value_From_Message(a2,
                                                                                                   'tradeId_TradeRefNbr'),
                         'trade_type': 'amendment'}

        r4 = self.Get_Response_Message_From_MQ(**response_data)

        assertEqual(modifications_1['Trade Date'], self.Get_Value_From_Message(r4, 'Trade Date'))

        self.log.info('Step 5: Party B : submits a matching trade for modified amendment ')
        self.log.info('Expected Result: Matching trade submitted')
        a3 = self.Submit_Amendment_Trade_To_MQ(a2, self.Get_Trade_Ref_Number(c2), self.Get_Match_id(c2), switch_party=True)

        self.log.info('Step 5: Party A : Check that Party A receives confirmed notification'
                      'Party B : Receives confirmed notification')
        self.log.info('Expected Result: Confirmed notifications received')
        response_data = {'status': 'Confirmed',
                         'sendTo': self.Get_Value_From_Message(a2, 'SentBy'),
                         'amendment_assertedEvent_tradeId_TradeRefNbr': self.Get_Value_From_Message(a2,
                                                                                                    'tradeId_TradeRefNbr'),
                         'amendment_proposedMatch_tradeId_TradeRefNbr': self.Get_Value_From_Message(a3,
                                                                                                    'tradeId_TradeRefNbr'),
                         'trade_type': 'amendment'}

        r5 = self.Get_Response_Message_From_MQ(**response_data)


        response_data = {'status': 'Confirmed',
                         'sendTo': self.Get_Value_From_Message(a3, 'SentBy'),
                         'amendment_assertedEvent_tradeId_TradeRefNbr': self.Get_Value_From_Message(a3,
                                                                                                    'tradeId_TradeRefNbr'),
                         'amendment_proposedMatch_tradeId_TradeRefNbr': self.Get_Value_From_Message(a2,
                                                                                                    'tradeId_TradeRefNbr'),
                         'trade_type': 'amendment'}

        r6 = self.Get_Response_Message_From_MQ(**response_data)



    @istest
    @test_level('Functional')
    @epic(['MCPD-556'])
    @story(['MCPD-559'])
    @system_type('Matching')
    @system_workflow('Matching')
    @system_function('PTE: Amendment')
    @submission('MQ')
    @log_per_test
    @timed
    @data(*combined_.combinations)
    def PTE_Amendment_ErrorandModify_MQ(self, data_):
        """
        Submit amendment on a  new trade with error and then modify it

        Pre-Requisites:
        a) User should be able to access MQ
        b) User should have MQ details for submission
        c) Confirmed trade with FpMl
        """

        self.log.info('Step 1: PartyA : Submits Amendment with fee  on Confirmed FX trade with amended values in Settlement date field in error')
        self.log.info('Expected Result: Amendment on confirmed FX option trade should be submitted ')
        t1, t2, c1, c2 = self.Submit_Confirmed_New_Trade(data_['tradeFile'])
        modifications = {'dataUpdates':  {'Settlement Date': '11-04-2016'},
                          'response_data': {
                            'Reason Code': '2A001',
                            'Description': 'InvalidXmlError',
                            'CDATA Message Id': ''}}
        a1 = self.Submit_Amendment_Trade_To_MQ(t1, self.Get_Trade_Ref_Number(c1) , self.Get_Match_id(c1), updates=modifications['dataUpdates'])

        self.log.info('Step 2: Party A : Trade goes in Error state')
        self.log.info('Expected Result: Error trade is notified')
        m_id = self.Get_Value_From_Message(a1, 'Message Id')
        if 'response_data' in modifications:
            if 'CDATA Message Id' in modifications['response_data']:
                modifications['response_data']['CDATA Message Id'] = m_id
            response_data = modifications['response_data']
        else:
            response_data = {'Reason Code': '3A002',
                             'Description': 'Unable to handle the request Trade Event : Trade with ID : {0}'.format( m_id)}

        r1 = self.Get_Error_Response_From_MQ(**response_data)

        self.log.info('Step 3: Party A : Submit Modify on amendment submitted in Error')
        self.log.info('Expected Result: Submitted')
        modifications_1 ={'Settlement Date': '2016-04-11'}
        a2 = self.Submit_Modified_Trade_To_MQ(a1, modifications_1)

        self.log.info('Step 4: Party A : Receives unconfirmed trade with modified details'
                      'Party B : receives alleged trade with amended details')
        self.log.info('Expected Result: Notifications received')
        response_data = {'status': 'Unconfirmed',
                         'sendTo': self.Get_Value_From_Message(a2, 'SentBy'),
                         'amendment_assertedEvent_tradeId_TradeRefNbr': self.Get_Value_From_Message(a2,
                                                                                                    'tradeId_TradeRefNbr'),
                         'trade_type':'amendment'}

        r2 = self.Get_Response_Message_From_MQ(**response_data)

        assertEqual(modifications_1['Settlement Date'], self.Get_Value_From_Message(r2, 'Settlement Date'))


        response_data = {'status': 'Alleged',
                         'sendTo': self.Get_Value_From_Message(a2, 'SendTo'),
                         'amendment_allegedEvent_tradeId_TradeRefNbr': self.Get_Value_From_Message(a2,
                                                                                                   'tradeId_TradeRefNbr'),
                         'trade_type':'amendment'}

        r3 = self.Get_Response_Message_From_MQ(**response_data)

        assertEqual(modifications_1['Settlement Date'], self.Get_Value_From_Message(r3, 'Settlement Date'))



    @istest
    @test_level('Functional')
    @epic(['MCPD-556'])
    @story(['MCPD-559'])
    @system_type('Matching')
    @system_workflow('Matching')
    @system_function('PTE: Amendment')
    @submission('MQ')
    @log_per_test
    @timed
    @data(*combined_.combinations)
    def PTE_Amendment_ModifyandError_MQ(self, data_):
        """
        Submit amendment on a  new trade with error and then modify it

        Pre-Requisites:
        a) User should be able to access MQ
        b) User should have MQ details for submission
        c) Confirmed trade with FpMl
        """

        self.log.info('Step 1: PartyA : Submits Amendment without fee  on Confirmed FX trade with amended values in settlement field')
        t1, t2, c1, c2 = self.Submit_Confirmed_New_Trade(data_['tradeFile'])
        modifications = {'Settlement Date': '2015-01-14'}
        a1 = self.Submit_Amendment_Trade_To_MQ(t1, self.Get_Trade_Ref_Number(c1) , self.Get_Match_id(c1), updates=modifications)

        self.log.info('Expected Result: Amendment on confirmed FX option trade should be submitted and trade should go in Unconfirmed state ')
        response_data = {'status': 'Unconfirmed',
                         'sendTo': self.Get_Value_From_Message(a1, 'SentBy'),
                         'amendment_assertedEvent_tradeId_TradeRefNbr': self.Get_Value_From_Message(a1,'tradeId_TradeRefNbr'),
                          'trade_type' : 'amendment'}

        r1 = self.Get_Response_Message_From_MQ(**response_data)
        r1.validate_xml_message()

        self.log.info('Step 2: Party A : Submit Modify on amendment but with Error')
        self.log.info('Expected Result: Submitted')
        modifications_1 = {'dataUpdates': {'Settlement Date': '2016-04-32'},
                          'response_data': {
                                            'Reason Code': '2A001',
                                            'Description': 'InvalidXmlError',
                                            'CDATA Message Id': ''}}

        a2 = self.Submit_Modified_Trade_To_MQ(a1,modifications_1['dataUpdates'])

        self.log.info('Step 3: Party A : Check trade goes in error state')
        self.log.info('Expected Result: Trade goes in Error state')
        m_id = self.Get_Value_From_Message(a2, 'Message Id')
        if 'response_data' in modifications_1:
            if 'CDATA Message Id' in modifications_1['response_data']:
                modifications_1['response_data']['CDATA Message Id'] = m_id
            response_data = modifications_1['response_data']
        else:
            response_data = {'Reason Code': '3A002',
                             'Description': 'Unable to handle the request Trade Event : Trade with ID : {0}'.format(
                                 m_id)}

        r2 = self.Get_Error_Response_From_MQ(**response_data)
        r2.to_xml()



# TODO : MCPC-47 Bug
    @istest
    @disabled
    @test_level('Functional')
    @epic(['MCPD-556'])
    @story(['MCPD-559'])
    @system_type('Matching')
    @system_workflow('Matching')
    @system_function('PTE: Amendment')
    @submission('MQ')
    @log_per_test
    @timed
    @data(*combined_.combinations)
    def PTE_Amendment_ErrorandCancel_MQ(self, data_):
        """
        Submit amendment on a  new trade with error and then cancels it

        Pre-Requisites:
        a) User should be able to access MQ
        b) User should have MQ details for submission
        c) Confirmed trade with FpMl
        """
        self.log.info(
            'Step 1: PartyA : Submits Amendment without fee  on Confirmed FX trade with amended values in settlement field but in Error')
        self.log.info('Expected Result: Amendment on confirmed FX option trade should be submitted  ')
        t1, t2, c1, c2 = self.Submit_Confirmed_New_Trade(data_['tradeFile'])
        modifications = {'dataUpdates': {'Settlement Date': '2016-04-32'},
                          'response_data': {
                            'Reason Code': '2A001',
                            'Description': 'InvalidXmlError',
                            'CDATA Message Id': ''}}
        a1 = self.Submit_Amendment_Trade_To_MQ(t1, self.Get_Trade_Ref_Number(c1) , self.Get_Match_id(c1), updates=modifications['dataUpdates'])

        self.log.info('Step 2: Party A : Trade goes in error state')
        self.log.info('Expected Result: Trade in error')
        m_id = self.Get_Value_From_Message(a1, 'Message Id')
        if 'response_data' in modifications:
            if 'CDATA Message Id' in modifications['response_data']:
                modifications['response_data']['CDATA Message Id'] = m_id
            response_data = modifications['response_data']
        else:
            response_data = {'Reason Code': '3A002',
                             'Description': 'Unable to handle the request Trade Event : Trade with ID : {0}'.format( m_id)}

        r1 = self.Get_Error_Response_From_MQ(**response_data)

        self.log.info('Step 3: Party A : Submit Cancel on amendment submitted in Error')
        self.log.info('Expected Result: Cancel submitted')
        a2=self.Submit_Cancelled_Trade_To_MQ(a1)

        self.log.info('Step 4: Party A: Receives Cancelled trade notification'
                      'Party B: Receives Cancel alleged trade notification')
        self.log.info('Expected Result: notifications received')
        response_data = {'status': 'Cancelled',
                         'sendTo': self.Get_Value_From_Message(a2, 'SentBy'),
                         'amendment_assertedEvent_tradeId_TradeRefNbr': self.Get_Value_From_Message(a2, 'tradeId_TradeRefNbr')}

        r2 = self.Get_Response_Message_From_MQ(**response_data)
        r2.validate_xml_message()

        self.log.info('Step 6: Check that a cancel alleged message is sent back to Party B')
        self.log.info('Expected Result: Cancel Allege message sent to party B via MQ')
        response_data = {'status': 'Cancel-Alleged',
                     'sendTo': self.Get_Value_From_Message(a2, 'SendTo'),
                     'amendment_allegedEvent_tradeId_TradeRefNbr': self.Get_Value_From_Message(a2, 'tradeId_TradeRefNbr')}
        r3 = self.Get_Response_Message_From_MQ(**response_data)
        r3.validate_xml_message()


    @istest
    @test_level('Functional')
    @epic(['MCPD-556'])
    @story(['MCPD-559'])
    @system_type('Matching')
    @system_workflow('Matching')
    @system_function('PTE: Amendment')
    @submission('MQ')
    @log_per_test
    @timed
    @data(*combined_.combinations)
    def PTE_Amendments_FieldsNotEligibleForAmendmentTRN_MQ(self, data_):
        """
        Validate that amendments of fields not eligible for amendment can't be performed

        Pre-Requisites:
        a) User should be able to access MQ
        b) User should have MQ details for submission
        c) Confirmed trade with FpMl
        """

        self.log.info('Step 1: PartyA : Submits Amendment with fee  on Confirmed FX trade with amended value in  TRN')
        t1, t2, c1, c2 = self.Submit_Confirmed_New_Trade(data_['tradeFile'])
        trn_number=self.Get_Value_From_Message(t1,'tradeId_TradeRefNbr')[-6:]
        modifications={'dataupdates':{'tradeId_TradeRefNbr' : trn_number},
                       'response_data': {
                           'Reason Code': '3A002',
                           'Description': 'Unable to handle the request Trade Event : Amendment with ID : {0}'.format(
                                 trn_number)}}

        a1 = self.Submit_Amendment_Trade_To_MQ(t1, self.Get_Trade_Ref_Number(c1), self.Get_Match_id(c1), updates=modifications['dataupdates'])
        self.log.info('Expected Result: Trade created and submitted  ')

        self.log.info('Step 2: Party A : Check that amendment can not be performed on these fields and appropriate message is displayed ')
        self.log.info('Expected Result: Appropriate Message displayed')
        m_id = self.Get_Value_From_Message(a1, 'Message Id')
        if 'response_data' in modifications:
            if 'CDATA Message Id' in modifications['response_data']:
                modifications['response_data']['CDATA Message Id'] = m_id
            response_data = modifications['response_data']
        else:
            response_data = {'Reason Code': '3A002',
                             'Description': 'Unable to handle the request Trade Event : Trade with ID : {0}'.format(
                                 m_id)}

        r1 = self.Get_Error_Response_From_MQ(**response_data)

    @istest
    @test_level('Functional')
    @epic(['MCPD-556'])
    @story(['MCPD-559'])
    @system_type('Matching')
    @system_workflow('Matching')
    @system_function('PTE: Amendment')
    @submission('MQ')
    @log_per_test
    @timed
    @data(*combined_.combinations)
    def PTE_Amendments_FieldsNotEligibleForAmendmentProductType_MQ(self, data_):
        """
        Validate that amendments of fields not eligible for amendment can't be performed

        Pre-Requisites:
        a) User should be able to access MQ
        b) User should have MQ details for submission
        c) Confirmed trade with FpMl
        """

        self.log.info('Step 1: PartyA : Submits Amendment with fee  on Confirmed FX trade with amended value in Product type ')
        t1, t2, c1, c2 = self.Submit_Confirmed_New_Trade(data_['tradeFile'])

        if get_product(t1) == 'fxnondeliverableoption':
            P = 'fxdigitaloption'
        else:
            P = 'fxnondeliverableoption'

        modifications={'dataupdates':{'Product Type':P},
        'response_data': {
            'Reason Code': '2A003',
            'Description': 'BusinessValidationError',
            'CDATA Message Id': ''}}


        a1 = self.Submit_Amendment_Trade_To_MQ(t1, self.Get_Trade_Ref_Number(c1), self.Get_Match_id(c1),updates=modifications['dataupdates'])
        self.log.info('Expected Result: Trade created and submitted  ')

        self.log.info('Step 2: Party A : Check that amendment can not be performed on these fields and appropriate message is displayed ')
        self.log.info('Expected Result: Appropriate Message displayed')
        m_id = self.Get_Value_From_Message(a1, 'Message Id')
        if 'response_data' in modifications:
            if 'CDATA Message Id' in modifications['response_data']:
                modifications['response_data']['CDATA Message Id'] = m_id
            response_data = modifications['response_data']
        else:
            response_data = {'Reason Code': '3A002',
                             'Description': 'Unable to handle the request Trade Event : Trade with ID : {0}'.format(
                                 m_id)}

        r1 = self.Get_Error_Response_From_MQ(**response_data)



@istest
@matching_data
class FXOptionsAmendments(FunctionalLevelBase):
            trade_data = [
               {'tradeIndex': 'FxOption_1',
                 'tradeFile': os.path.join(base_dir, 'fxoption','py_FXOPTION_TRADE_New_A_To_MarkitSERV_Submit_European.xml')},

                {'tradeIndex': 'FxOption_2',
                 'tradeFile': os.path.join(base_dir, 'fxoption','py_FXOPTION_TRADE_New_A_To_MarkitSERV_Submit_American.xml')},

                {'tradeIndex': 'FxNDO_1',
                 'tradeFile': os.path.join(base_dir, 'fxndo','py_FXNDOPTION_TRADE_New_A_To_MarkitSERV_Submit_American.xml')},

                {'tradeIndex': 'FxNDO_2',
                 'tradeFile': os.path.join(base_dir, 'fxndo','py_FXNDOPTION_TRADE_New_A_To_MarkitSERV_Submit_European.xml')},

                {'tradeIndex': 'FxBarrier_1',
                 'tradeFile': os.path.join(base_dir, 'fxbarrier','py_FXBARRIEROPTION_TRADE_New_A_To_MarkitSERV_Submit_American.xml')},

                {'tradeIndex': 'FxBarrier_2',
                 'tradeFile': os.path.join(base_dir, 'fxbarrier','py_FXBARRIEROPTION_TRADE_New_A_To_MarkitSERV_Submit_European.xml')},

                {'tradeIndex': 'FxNDBarrier_1',
                 'tradeFile': os.path.join(base_dir, 'fxndbarrier','py_FXNDBARRIEROPTION_TRADE_New_A_To_MarkitSERV_Submit_American.xml')},

                {'tradeIndex': 'FxNDBarrier_2',
                 'tradeFile': os.path.join(base_dir, 'fxndbarrier','py_FXNDBARRIEROPTION_TRADE_New_A_To_MarkitSERV_Submit_European.xml')},

            ]

            trade_updates = [
                {'dataIndex': 1, 'dataUpdates': {}},
            ]

            data_updates = [
                 {'dataIndex': 1, 'dataUpdates': {'Premium Amount': 5000}},
                 {'dataIndex': 2, 'dataUpdates': {'Premium Currency': 'EUR'}},
                 {'dataIndex': 3, 'dataUpdates': {'Option Quote Basis': 'PutCurrencyPerCallCurrency'}},
                 {'dataIndex': 4, 'dataUpdates': {'Strike Price': 12345130.91751235}},
                 {'dataIndex': 5, 'dataUpdates': {'Premium Payment Date': '2011-02-06'}},
                 {'dataIndex': 6, 'dataUpdates': {'Premium Payment Date Business Center': 'FOLLOWING'}},
                 {'dataIndex': 7, 'dataUpdates': {'Put Currency Currency': 'USD'}},
                 {'dataIndex': 8, 'dataUpdates': {'Call Currency Currency': 'EUR'}},

            ]

            combined_ = DataCombinations(trade_data, trade_updates)
            combined_1 = DataCombinations(trade_data, data_updates)


            def __init__(self):
                super(FXOptionsAmendments, self).__init__()

            @istest
            @test_level('Functional')
            @epic(['MCPD-556'])
            @story(['MCPD-559'])
            @system_type('Matching')
            @system_workflow('Matching')
            @system_function('PTE: Amendment')
            @submission('MQ')
            @log_per_test
            @timed
            @data(*combined_.combinations)
            def PTE_AmendmentOptionsMatchingFields_PutAmount_MQ(self, data_):
                """
                Party A submits an amendment to party B for  FX Options fields Put amount that is matching field

                Pre-Requisites:
                a) User should be able to access MQ
                b) User should have MQ details for submission
                c) Confirmed trade with FpMl
                """

                self.log.info('Step 1: PartyA: Submits Amendment with fee on confirmed FX trade to PartyB for below options fields:'
                    'PutAmount')
                t1, t2, c1, c2 = self.Submit_Confirmed_New_Trade(data_['tradeFile'])
                modifications={'Put Currency Amount': 150000}
                a1 = self.Submit_Amendment_Trade_To_MQ(t1, self.Get_Trade_Ref_Number(c1) , self.Get_Match_id(c1), updates=modifications)
                self.log.info('Expected Result: Amendment on confirmed FX option trade should be submitted successfully and trade goes in Unconfirmed status')
                response_data = {'status': 'Unconfirmed',
                                 'sendTo': self.Get_Value_From_Message(a1, 'SentBy'),
                                 'amendment_assertedEvent_tradeId_TradeRefNbr': self.Get_Value_From_Message(a1,
                                                                                                            'tradeId_TradeRefNbr'),
                                 'trade_type': 'amendment'}

                r1 = self.Get_Response_Message_From_MQ(**response_data)
                r1.validate_xml_message()

                self.log.info('Step 2: PartyB : Submits  PTE on FX trade with all field details matching to PTE trade submitted by PartyA ')
                self.log.info('Expected Result: PTE Trade should be submitted successfully')
                a2 = self.Submit_Amendment_Trade_To_MQ(a1, self.Get_Trade_Ref_Number(c2), self.Get_Match_id(c2), switch_party=True)

                self.log.info('Step 3: PartyA : Verify that trade is in Confirmed state.')
                self.log.info('Expected Result: Trades should be in Confirmed state.')
                response_data = {'status': 'Confirmed',
                                 'sendTo': self.Get_Value_From_Message(a1, 'SentBy'),
                                 'amendment_assertedEvent_tradeId_TradeRefNbr': self.Get_Value_From_Message(a1,
                                                                                                            'tradeId_TradeRefNbr'),
                                 'amendment_proposedMatch_tradeId_TradeRefNbr': self.Get_Value_From_Message(a2,
                                                                                                            'tradeId_TradeRefNbr'),
                                 'trade_type': 'amendment'}

                r2 = self.Get_Response_Message_From_MQ(**response_data)
                r2.validate_xml_message()

                self.log.info('Step 4: PartyB : Verify that trade is in Confirmed state.')
                self.log.info('Expected Result: Trades should be in Confirmed state.')
                response_data = {'status': 'Confirmed',
                                 'sendTo': self.Get_Value_From_Message(a2, 'SentBy'),
                                 'amendment_assertedEvent_tradeId_TradeRefNbr': self.Get_Value_From_Message(a2,
                                                                                                            'tradeId_TradeRefNbr'),
                                 'amendment_proposedMatch_tradeId_TradeRefNbr': self.Get_Value_From_Message(a1,
                                                                                                            'tradeId_TradeRefNbr'),
                                 'trade_type': 'amendment'}

                r3 = self.Get_Response_Message_From_MQ(**response_data)
                r3.validate_xml_message()

            @istest
            @test_level('Functional')
            @epic(['MCPD-556'])
            @story(['MCPD-559'])
            @system_type('Matching')
            @system_workflow('Matching')
            @system_function('PTE: Amendment')
            @submission('MQ')
            @log_per_test
            @timed
            @data(*combined_.combinations)
            def PTE_AmendmentOptionsMatchingFields_CallAmount_MQ(self, data_):
                """
                Party A submits an amendment to party B for  FX Options field Call Amount that is matching field

                Pre-Requisites:
                a) User should be able to access MQ
                b) User should have MQ details for submission
                c) Confirmed trade with FpMl
                """

                self.log.info(
                    'Step 1: PartyA: Submits Amendment with fee on confirmed FX trade to PartyB for below options fields:'
                    'CallAmount')
                t1, t2, c1, c2 = self.Submit_Confirmed_New_Trade(data_['tradeFile'])
                modifications = {'Call Currency Amount': 160000}
                a1 = self.Submit_Amendment_Trade_To_MQ(t1, self.Get_Trade_Ref_Number(c1) , self.Get_Match_id(c1), updates=modifications)
                self.log.info('Expected Result: Amendment on confirmed FX option trade should be submitted successfully and trade goes in Unconfirmed status')
                response_data = {'status': 'Unconfirmed',
                                 'sendTo': self.Get_Value_From_Message(a1, 'SentBy'),
                                 'amendment_assertedEvent_tradeId_TradeRefNbr': self.Get_Value_From_Message(a1,
                                                                                                            'tradeId_TradeRefNbr'),
                                 'trade_type': 'amendment'}

                r1 = self.Get_Response_Message_From_MQ(**response_data)
                r1.validate_xml_message()

                self.log.info('Step 2: PartyB : Submits  PTE on FX trade with all field details matching to PTE trade submitted by PartyA ')
                self.log.info('Expected Result: PTE Trade should be submitted successfully')
                a2 = self.Submit_Amendment_Trade_To_MQ(a1, self.Get_Trade_Ref_Number(c2), self.Get_Match_id(c2), switch_party=True)

                self.log.info('Step 3: PartyA : Verify that trade is in Confirmed state.')
                self.log.info('Expected Result: Trades should be in Confirmed state.')
                response_data = {'status': 'Confirmed',
                                 'sendTo': self.Get_Value_From_Message(a1, 'SentBy'),
                                 'amendment_assertedEvent_tradeId_TradeRefNbr': self.Get_Value_From_Message(a1,
                                                                                                            'tradeId_TradeRefNbr'),
                                 'amendment_proposedMatch_tradeId_TradeRefNbr': self.Get_Value_From_Message(a2,
                                                                                                            'tradeId_TradeRefNbr'),
                                 'trade_type': 'amendment'}

                r2 = self.Get_Response_Message_From_MQ(**response_data)
                r2.validate_xml_message()

                self.log.info('Step 4: PartyB : Verify that trade is in Confirmed state.')
                self.log.info('Expected Result: Trades should be in Confirmed state.')
                response_data = {'status': 'Confirmed',
                                 'sendTo': self.Get_Value_From_Message(a2, 'SentBy'),
                                 'amendment_assertedEvent_tradeId_TradeRefNbr': self.Get_Value_From_Message(a2,
                                                                                                            'tradeId_TradeRefNbr'),
                                 'amendment_proposedMatch_tradeId_TradeRefNbr': self.Get_Value_From_Message(a1,
                                                                                                            'tradeId_TradeRefNbr'),
                                 'trade_type': 'amendment'}

                r3 = self.Get_Response_Message_From_MQ(**response_data)
                r3.validate_xml_message()

            @istest
            @test_level('Functional')
            @epic(['MCPD-556'])
            @story(['MCPD-559'])
            @system_type('Matching')
            @system_workflow('Matching')
            @system_function('PTE: Amendment')
            @submission('MQ')
            @log_per_test
            @timed
            @data(*combined_.combinations)
            def PTE_AmendmentOptionsMatchingFields_ExpirationDate_MQ(self, data_):
                """
                Party A submits an amendment to party B for  FX Options fields Expiration Date that is matching field

                Pre-Requisites:
                a) User should be able to access MQ
                b) User should have MQ details for submission
                c) Confirmed trade with FpMl
                """

                self.log.info(
                    'Step 1: PartyA: Submits Amendment with fee on confirmed FX trade to PartyB for below options fields:'
                    'ExpirationDate')
                t1, t2, c1, c2 = self.Submit_Confirmed_New_Trade(data_['tradeFile'])
                modifications = {'Expiration Date': '2013-01-02'}
                a1 = self.Submit_Amendment_Trade_To_MQ(t1, self.Get_Trade_Ref_Number(c1) , self.Get_Match_id(c1), updates=modifications)
                self.log.info('Expected Result: Amendment on confirmed FX option trade should be submitted successfully and trade goes in Unconfirmed status')
                response_data = {'status': 'Unconfirmed',
                                 'sendTo': self.Get_Value_From_Message(a1, 'SentBy'),
                                 'amendment_assertedEvent_tradeId_TradeRefNbr': self.Get_Value_From_Message(a1,
                                                                                                            'tradeId_TradeRefNbr'),
                                 'trade_type': 'amendment'}

                r1 = self.Get_Response_Message_From_MQ(**response_data)
                r1.validate_xml_message()

                self.log.info('Step 2: PartyB : Submits  PTE on FX trade with all field details matching to PTE trade submitted by PartyA ')
                self.log.info('Expected Result: PTE Trade should be submitted successfully')
                a2 = self.Submit_Amendment_Trade_To_MQ(a1, self.Get_Trade_Ref_Number(c2), self.Get_Match_id(c2), switch_party=True)

                self.log.info('Step 3: PartyA : Verify that trade is in Confirmed state.')
                self.log.info('Expected Result: Trades should be in Confirmed state.')
                response_data = {'status': 'Confirmed',
                                 'sendTo': self.Get_Value_From_Message(a1, 'SentBy'),
                                 'amendment_assertedEvent_tradeId_TradeRefNbr': self.Get_Value_From_Message(a1,'tradeId_TradeRefNbr'),
                                 'amendment_proposedMatch_tradeId_TradeRefNbr': self.Get_Value_From_Message(a2,'tradeId_TradeRefNbr'),
                                 'trade_type': 'amendment'}

                r2 = self.Get_Response_Message_From_MQ(**response_data)
                r2.validate_xml_message()

                self.log.info('Step 4: PartyB : Verify that trade is in Confirmed state.')
                self.log.info('Expected Result: Trades should be in Confirmed state.')
                response_data = {'status': 'Confirmed',
                                 'sendTo': self.Get_Value_From_Message(a2, 'SentBy'),
                                 'amendment_assertedEvent_tradeId_TradeRefNbr': self.Get_Value_From_Message(a2,'tradeId_TradeRefNbr'),
                                 'amendment_proposedMatch_tradeId_TradeRefNbr': self.Get_Value_From_Message(a1,'tradeId_TradeRefNbr'),
                                 'trade_type': 'amendment'}

                r3 = self.Get_Response_Message_From_MQ(**response_data)
                r3.validate_xml_message()

            @istest
            @test_level('Functional')
            @epic(['MCPD-556'])
            @story(['MCPD-559'])
            @system_type('Matching')
            @system_workflow('Matching')
            @system_function('PTE: Amendment')
            @submission('MQ')
            @log_per_test
            @timed
            @data(*combined_.combinations)
            def PTE_AmendmentOptionsMatchingFields_CutCentre_MQ(self, data_):
                """
                Party A submits an amendment to party B for  FX Options field Cut Center that is  matching field

                Pre-Requisites:
                a) User should be able to access MQ
                b) User should have MQ details for submission
                c) Confirmed trade with FpMl
                """

                self.log.info(
                    'Step 1: PartyA: Submits Amendment with fee on confirmed FX trade to PartyB for below options fields:'
                    'CutCentre')
                t1, t2, c1, c2 = self.Submit_Confirmed_New_Trade(data_['tradeFile'])
                modifications = {'Expiration Time Business Center': 'GBLO'}
                a1 = self.Submit_Amendment_Trade_To_MQ(t1, self.Get_Trade_Ref_Number(c1) , self.Get_Match_id(c1), updates=modifications)
                self.log.info('Expected Result: Amendment on confirmed FX option trade should be submitted successfully and trade goes in Unconfirmed status')
                response_data = {'status': 'Unconfirmed',
                                 'sendTo': self.Get_Value_From_Message(a1, 'SentBy'),
                                 'amendment_assertedEvent_tradeId_TradeRefNbr': self.Get_Value_From_Message(a1,
                                                                                                            'tradeId_TradeRefNbr'),
                                 'trade_type': 'amendment'}

                r1 = self.Get_Response_Message_From_MQ(**response_data)
                r1.validate_xml_message()

                self.log.info('Step 2: PartyB : Submits  PTE on FX trade with all field details matching to PTE trade submitted by PartyA ')
                self.log.info('Expected Result: PTE Trade should be submitted successfully')
                a2 = self.Submit_Amendment_Trade_To_MQ(a1, self.Get_Trade_Ref_Number(c2), self.Get_Match_id(c2), switch_party=True)

                self.log.info('Step 3: PartyA : Verify that trade is in Confirmed state.')
                self.log.info('Expected Result: Trades should be in Confirmed state.')
                response_data = {'status': 'Confirmed',
                                 'sendTo': self.Get_Value_From_Message(a1, 'SentBy'),
                                 'amendment_assertedEvent_tradeId_TradeRefNbr': self.Get_Value_From_Message(a1,'tradeId_TradeRefNbr'),
                                 'amendment_proposedMatch_tradeId_TradeRefNbr': self.Get_Value_From_Message(a2,'tradeId_TradeRefNbr'),
                                 'trade_type': 'amendment'}

                r2 = self.Get_Response_Message_From_MQ(**response_data)
                r2.validate_xml_message()

                self.log.info('Step 4: PartyB : Verify that trade is in Confirmed state.')
                self.log.info('Expected Result: Trades should be in Confirmed state.')
                response_data = {'status': 'Confirmed',
                                 'sendTo': self.Get_Value_From_Message(a2, 'SentBy'),
                                 'amendment_assertedEvent_tradeId_TradeRefNbr': self.Get_Value_From_Message(a2,'tradeId_TradeRefNbr'),
                                 'amendment_proposedMatch_tradeId_TradeRefNbr': self.Get_Value_From_Message(a1,'tradeId_TradeRefNbr'),
                                 'trade_type': 'amendment'}

                r3 = self.Get_Response_Message_From_MQ(**response_data)
                r3.validate_xml_message()

            @istest
            @test_level('Functional')
            @epic(['MCPD-556'])
            @story(['MCPD-559'])
            @system_type('Matching')
            @system_workflow('Matching')
            @system_function('PTE: Amendment')
            @submission('MQ')
            @log_per_test
            @timed
            @data(*combined_.combinations)
            def PTE_AmendmentOptionsMatchingFields_CutTime_MQ(self, data_):
                """
                Party A submits an amendment to party B for  FX Options field Cut time  that is matching field

                Pre-Requisites:
                a) User should be able to access MQ
                b) User should have MQ details for submission
                c) Confirmed trade with FpMl
                """

                self.log.info(
                    'Step 1: PartyA: Submits Amendment with fee on confirmed FX trade to PartyB for below options fields:'
                    'CutTime')
                t1, t2, c1, c2 = self.Submit_Confirmed_New_Trade(data_['tradeFile'])
                modifications = {'Expiration Time': '12:00:00'}
                a1 = self.Submit_Amendment_Trade_To_MQ(t1, self.Get_Trade_Ref_Number(c1) , self.Get_Match_id(c1), updates=modifications)

                self.log.info('Expected Result: Amendment on confirmed FX option trade should be submitted successfully and trade goes in Unconfirmed status')
                response_data = {'status': 'Unconfirmed',
                                 'sendTo': self.Get_Value_From_Message(a1, 'SentBy'),
                                 'amendment_assertedEvent_tradeId_TradeRefNbr': self.Get_Value_From_Message(a1,
                                                                                                            'tradeId_TradeRefNbr'),
                                 'trade_type': 'amendment'}

                r1 = self.Get_Response_Message_From_MQ(**response_data)
                r1.validate_xml_message()

                self.log.info('Step 2: PartyB : Submits  PTE on FX trade with all field details matching to PTE trade submitted by PartyA ')
                self.log.info('Expected Result: PTE Trade should be submitted successfully')
                a2 = self.Submit_Amendment_Trade_To_MQ(a1, self.Get_Trade_Ref_Number(c2), self.Get_Match_id(c2), switch_party=True)

                self.log.info('Step 3: PartyA : Verify that trade is in Confirmed state.')
                self.log.info('Expected Result: Trades should be in Confirmed state.')
                response_data = {'status': 'Confirmed',
                                 'sendTo': self.Get_Value_From_Message(a1, 'SentBy'),
                                 'amendment_assertedEvent_tradeId_TradeRefNbr': self.Get_Value_From_Message(a1,
                                                                                                            'tradeId_TradeRefNbr'),
                                 'amendment_proposedMatch_tradeId_TradeRefNbr': self.Get_Value_From_Message(a2,
                                                                                                            'tradeId_TradeRefNbr'),
                                 'trade_type': 'amendment'}

                r2 = self.Get_Response_Message_From_MQ(**response_data)
                r2.validate_xml_message()

                self.log.info('Step 4: PartyB : Verify that trade is in Confirmed state.')
                self.log.info('Expected Result: Trades should be in Confirmed state.')
                response_data = {'status': 'Confirmed',
                                 'sendTo': self.Get_Value_From_Message(a2, 'SentBy'),
                                 'amendment_assertedEvent_tradeId_TradeRefNbr': self.Get_Value_From_Message(a2,
                                                                                                            'tradeId_TradeRefNbr'),
                                 'amendment_proposedMatch_tradeId_TradeRefNbr': self.Get_Value_From_Message(a1,
                                                                                                            'tradeId_TradeRefNbr'),
                                 'trade_type': 'amendment'}

                r3 = self.Get_Response_Message_From_MQ(**response_data)
                r3.validate_xml_message()

            @istest
            @test_level('Functional')
            @epic(['MCPD-556'])
            @story(['MCPD-559'])
            @system_type('Matching')
            @system_workflow('Matching')
            @system_function('PTE: Amendment')
            @submission('MQ')
            @log_per_test
            @timed
            @data(*combined_1.combinations)
            def PTE_AmendmentOptionsMatchingFields_MQ(self, data_):
                """
                Party A submits an amendment to party B for  FX Options fields that are matching fields

                Pre-Requisites:
                a) User should be able to access MQ
                b) User should have MQ details for submission
                c) Confirmed trade with FpMl
                """

                self.log.info(
                    'Step 1: PartyA: Submits Amendment with fee on confirmed FX trade to PartyB for below options fields:'
                    'Strike Price , Put Currency , Call Currency ,  Option quote Basis , Premium amount , Premium Currency , Premium payment date Premium Payment Date Buisness Centre , Premium payment date ')
                t1, t2, c1, c2 = self.Submit_Confirmed_New_Trade(data_['tradeFile'])



                a1 = self.Submit_Amendment_Trade_To_MQ(t1, self.Get_Trade_Ref_Number(c1), self.Get_Match_id(c1),
                                                       updates=data_['dataUpdates'])

                self.log.info('Expected Result: Amendment on confirmed FX option trade should be submitted successfully and trade goes in Unconfirmed status')
                response_data = {'status': 'Unconfirmed',
                                 'sendTo': self.Get_Value_From_Message(a1, 'SentBy'),
                                 'amendment_assertedEvent_tradeId_TradeRefNbr': self.Get_Value_From_Message(a1,
                                                                                                            'tradeId_TradeRefNbr'),
                                 'trade_type': 'amendment'}

                r1 = self.Get_Response_Message_From_MQ(**response_data)
                r1.validate_xml_message()

                self.log.info(
                    'Step 2: PartyB : Submits  PTE on FX trade with all field details matching to PTE trade submitted by PartyA ')
                self.log.info('Expected Result: PTE Trade should be submitted successfully')
                a2 = self.Submit_Amendment_Trade_To_MQ(a1, self.Get_Trade_Ref_Number(c2), self.Get_Match_id(c2), switch_party=True)

                self.log.info('Step 3: PartyA : Verify that trade is in Confirmed state.')
                self.log.info('Expected Result: Trades should be in Confirmed state.')
                response_data = {'status': 'Confirmed',
                                 'sendTo': self.Get_Value_From_Message(a1, 'SentBy'),
                                 'amendment_assertedEvent_tradeId_TradeRefNbr': self.Get_Value_From_Message(a1,
                                                                                                            'tradeId_TradeRefNbr'),
                                 'amendment_proposedMatch_tradeId_TradeRefNbr': self.Get_Value_From_Message(a2,
                                                                                                            'tradeId_TradeRefNbr'),
                                 'trade_type': 'amendment'}

                r2 = self.Get_Response_Message_From_MQ(**response_data)
                r2.validate_xml_message()

                self.log.info('Step 4: PartyB : Verify that trade is in Confirmed state.')
                self.log.info('Expected Result: Trades should be in Confirmed state.')
                response_data = {'status': 'Confirmed',
                                 'sendTo': self.Get_Value_From_Message(a2, 'SentBy'),
                                 'amendment_assertedEvent_tradeId_TradeRefNbr': self.Get_Value_From_Message(a2,
                                                                                                            'tradeId_TradeRefNbr'),
                                 'amendment_proposedMatch_tradeId_TradeRefNbr': self.Get_Value_From_Message(a1,
                                                                                                            'tradeId_TradeRefNbr'),
                                 'trade_type': 'amendment'}

                r3 = self.Get_Response_Message_From_MQ(**response_data)
                r3.validate_xml_message()

            @istest
            @test_level('Functional')
            @epic(['MCPD-556'])
            @story(['MCPD-559'])
            @system_type('Matching')
            @system_workflow('Matching')
            @system_function('PTE: Amendment')
            @submission('MQ')
            @log_per_test
            @timed
            @data(*combined_.combinations)
            def PTE_AmendmentOptionsMatchingFields_parties_MQ(self, data_):
                """
                Party A submits an amendment to party B for  FX Options fields that are matching fields

                Pre-Requisites:
                a) User should be able to access MQ
                b) User should have MQ details for submission
                c) Confirmed trade with FpMl
                """

                self.log.info(
                    'Step 1: PartyA: Submits Amendment with fee on confirmed FX trade to PartyB for below options fields:'
                    ' Option Buyer , Option seller ,Premium payer , Premium Receiver ')
                t1, t2, c1, c2 = self.Submit_Confirmed_New_Trade(data_['tradeFile'])

                data_['dataupdates']= { 'Option Buyer': self.Get_Value_From_Message(t1,'Option Seller'),
                                        'Option Seller': self.Get_Value_From_Message(t1,'Option Buyer'),
                                        'Premium Payer': self.Get_Value_From_Message(t1,'Option Seller'),
                                        'Premium Receiver': self.Get_Value_From_Message(t1,'Option Buyer')
                                        }

                a1 = self.Submit_Amendment_Trade_To_MQ(t1, self.Get_Trade_Ref_Number(c1), self.Get_Match_id(c1), updates=data_['dataupdates'])

                self.log.info(
                    'Expected Result: Amendment on confirmed FX option trade should be submitted successfully and trade goes in Unconfirmed status')
                response_data = {'status': 'Unconfirmed',
                                 'sendTo': self.Get_Value_From_Message(a1, 'SentBy'),
                                 'amendment_assertedEvent_tradeId_TradeRefNbr': self.Get_Value_From_Message(a1,
                                                                                                            'tradeId_TradeRefNbr'),
                                 'trade_type': 'amendment'}

                r1 = self.Get_Response_Message_From_MQ(**response_data)
                r1.validate_xml_message()

                self.log.info(
                    'Step 2: PartyB : Submits  PTE on FX trade with all field details matching to PTE trade submitted by PartyA ')
                self.log.info('Expected Result: PTE Trade should be submitted successfully')
                a2 = self.Submit_Amendment_Trade_To_MQ(a1, self.Get_Trade_Ref_Number(c2), self.Get_Match_id(c2),
                                                       switch_party=True)

                self.log.info('Step 3: PartyA : Verify that trade is in Confirmed state.')
                self.log.info('Expected Result: Trades should be in Confirmed state.')
                response_data = {'status': 'Confirmed',
                                 'sendTo': self.Get_Value_From_Message(a1, 'SentBy'),
                                 'amendment_assertedEvent_tradeId_TradeRefNbr': self.Get_Value_From_Message(a1,
                                                                                                            'tradeId_TradeRefNbr'),
                                 'amendment_proposedMatch_tradeId_TradeRefNbr': self.Get_Value_From_Message(a2,
                                                                                                            'tradeId_TradeRefNbr'),
                                 'trade_type': 'amendment'}

                r2 = self.Get_Response_Message_From_MQ(**response_data)
                r2.validate_xml_message()

                self.log.info('Step 4: PartyB : Verify that trade is in Confirmed state.')
                self.log.info('Expected Result: Trades should be in Confirmed state.')
                response_data = {'status': 'Confirmed',
                                 'sendTo': self.Get_Value_From_Message(a2, 'SentBy'),
                                 'amendment_assertedEvent_tradeId_TradeRefNbr': self.Get_Value_From_Message(a2,
                                                                                                            'tradeId_TradeRefNbr'),
                                 'amendment_proposedMatch_tradeId_TradeRefNbr': self.Get_Value_From_Message(a1,
                                                                                                            'tradeId_TradeRefNbr'),
                                 'trade_type': 'amendment'}

                r3 = self.Get_Response_Message_From_MQ(**response_data)
                r3.validate_xml_message()


@istest
@matching_data
class FXOptionsAmendmentsExerciseStylesEuropeantoAmerican(FunctionalLevelBase):
                    trade_data = [
                        {'tradeIndex': 'FxOption_1',
                         'tradeFile': os.path.join(base_dir, 'fxoption',
                                                   'py_FXOPTION_TRADE_New_A_To_MarkitSERV_Submit_European.xml')},

                       {'tradeIndex': 'FxNDO_2',
                         'tradeFile': os.path.join(base_dir, 'fxndo',
                                                   'py_FXNDOPTION_TRADE_New_A_To_MarkitSERV_Submit_European.xml')},

                        {'tradeIndex': 'FxBarrier_2',
                         'tradeFile': os.path.join(base_dir, 'fxbarrier','py_FXBARRIEROPTION_TRADE_New_A_To_MarkitSERV_Submit_European.xml')},

                        {'tradeIndex': 'FxNDBarrier_2',
                         'tradeFile': os.path.join(base_dir, 'fxndbarrier',
                                                   'py_FXNDBARRIEROPTION_TRADE_New_A_To_MarkitSERV_Submit_European.xml')},

                    ]

                    trade_updates = [
                        {'dataIndex': 1, 'dataUpdates': {}},
                    ]

                    combined_ = DataCombinations(trade_data, trade_updates)

                    def __init__(self):
                        super(FXOptionsAmendmentsExerciseStylesEuropeantoAmerican, self).__init__()

                    @istest
                    @test_level('Functional')
                    @epic(['MCPD-556'])
                    @story(['MCPD-559'])
                    @system_type('Matching')
                    @system_workflow('Matching')
                    @system_function('PTE: Amendment')
                    @submission('MQ')
                    @log_per_test
                    @timed
                    @data(*combined_.combinations)
                    def PTE_AmendmentOptionsMatchingFields_ExerciseStyleEuropeantoAmerican_MQ(self, data_):
                        """
                        Party A submits an amendment to party B for  FX Options field Exercise style

                        Pre-Requisites:
                        a) User should be able to access MQ
                        b) User should have MQ details for submission
                        c) Confirmed trade with FpMl
                        """

                        self.log.info(
                            'Step 1: PartyA: Submits Amendment with fee on confirmed FX trade to PartyB for below options fields:'
                            'Exercise Style = American , Commencement Date')
                        t1, t2, c1, c2 = self.Submit_Confirmed_New_Trade(data_['tradeFile'])
                        fragment="""
                                <commencementDate>
								<adjustableDate>
									<unadjustedDate>2011-01-01</unadjustedDate>
									<dateAdjustments>
										<businessDayConvention>NotApplicable</businessDayConvention>
									</dateAdjustments>
								</adjustableDate>
							</commencementDate>
							"""
                        xml = self.get_msg(from_=t1)
                        xml.rename_node('//fpml:europeanExercise','americanExercise')
                        xml.import_fragment_before('//fpml:expiryDate',fragment)
                        xml.rename_node('//fpml:valueDate', 'latestValueDate')

                        m1=xml.to_xml()
                        a1 = self.Submit_Amendment_Trade_To_MQ(m1, self.Get_Trade_Ref_Number(c1) , self.Get_Match_id(c1))

                        self.log.info('Expected Result: Amendment on confirmed FX option trade should be submitted successfully and trade goes in Unconfirmed status')
                        response_data = {'status': 'Unconfirmed',
                                         'sendTo': self.Get_Value_From_Message(a1, 'SentBy'),
                                         'amendment_assertedEvent_tradeId_TradeRefNbr': self.Get_Value_From_Message(a1,
                                                                                                                    'tradeId_TradeRefNbr'),
                                         'trade_type':'amendment'}

                        r1 = self.Get_Response_Message_From_MQ(**response_data)
                        r1.validate_xml_message()

                        self.log.info('Step 2: PartyB : Submits  PTE on FX trade with all field details matching to PTE trade submitted by PartyA ')
                        self.log.info('Expected Result: PTE Trade should be submitted successfully')
                        a2 = self.Submit_Amendment_Trade_To_MQ(a1, self.Get_Trade_Ref_Number(c2), self.Get_Match_id(c2), switch_party=True)

                        self.log.info('Step 3: PartyA : Verify that trade is in Confirmed state.')
                        self.log.info('Expected Result: Trades should be in Confirmed state.')
                        response_data = {'status': 'Confirmed',
                                         'sendTo': self.Get_Value_From_Message(a1, 'SentBy'),
                                         'amendment_assertedEvent_tradeId_TradeRefNbr': self.Get_Value_From_Message(a1,
                                                                                                                    'tradeId_TradeRefNbr'),
                                         'amendment_proposedMatch_tradeId_TradeRefNbr': self.Get_Value_From_Message(a2,
                                                                                                                    'tradeId_TradeRefNbr'),
                                         'trade_type': 'amendment'}

                        r2 = self.Get_Response_Message_From_MQ(**response_data)
                        r2.validate_xml_message()

                        self.log.info('Step 4: PartyB : Verify that trade is in Confirmed state.')
                        self.log.info('Expected Result: Trades should be in Confirmed state.')
                        response_data = {'status': 'Confirmed',
                                         'sendTo': self.Get_Value_From_Message(a2, 'SentBy'),
                                         'amendment_assertedEvent_tradeId_TradeRefNbr': self.Get_Value_From_Message(a2,
                                                                                                                    'tradeId_TradeRefNbr'),
                                         'amendment_proposedMatch_tradeId_TradeRefNbr': self.Get_Value_From_Message(a1,
                                                                                                                    'tradeId_TradeRefNbr'),
                                         'trade_type': 'amendment'}

                        r3 = self.Get_Response_Message_From_MQ(**response_data)
                        r3.validate_xml_message()


                    @istest
                    @test_level('Functional')
                    @epic(['MCPD-556'])
                    @story(['MCPD-559'])
                    @system_type('Matching')
                    @system_workflow('Matching')
                    @system_function('PTE: Amendment')
                    @submission('MQ')
                    @log_per_test
                    @timed
                    @data(*combined_.combinations)
                    def PTE_AmendmentOptionsMatchingFields_DiffExerciseStyle_MQ(self, data_):
                        """
                        Party A submits an amendment to party B for  FX Options field Exercise style but Party B submits a different value in this field

                        Pre-Requisites:
                        a) User should be able to access MQ
                        b) User should have MQ details for submission
                        c) Confirmed trade with FpMl
                        """

                        self.log.info('Step 1: PartyA: Submits Amendment with fee on confirmed FX trade to PartyB for below options fields:'
                            'Exercise Style')
                        t1, t2, c1, c2 = self.Submit_Confirmed_New_Trade(data_['tradeFile'])

                        fragment = """
                                                  <commencementDate>
                        								<adjustableDate>
                        									<unadjustedDate>2011-01-01</unadjustedDate>
                        									<dateAdjustments>
                        										<businessDayConvention>NotApplicable</businessDayConvention>
                        									</dateAdjustments>
                        								</adjustableDate>
                        							</commencementDate>
                        							"""

                        xml = self.get_msg(from_=t1)
                        xml.rename_node('//fpml:europeanExercise', 'americanExercise')
                        xml.import_fragment_before('//fpml:expiryDate', fragment)
                        xml.rename_node('//fpml:valueDate', 'latestValueDate')

                        m1 = xml.to_xml()
                        a1 = self.Submit_Amendment_Trade_To_MQ(m1, self.Get_Trade_Ref_Number(c1), self.Get_Match_id(c1))
                        self.log.info(
                            'Expected Result: Amendment on confirmed FX option trade should be submitted successfully and trade goes in Unconfirmed status')
                        response_data = {'status': 'Unconfirmed',
                                         'sendTo': self.Get_Value_From_Message(a1, 'SentBy'),
                                         'amendment_assertedEvent_tradeId_TradeRefNbr': self.Get_Value_From_Message(a1,
                                                                                                                    'tradeId_TradeRefNbr'),
                                         'trade_type':'amendment'}

                        r1 = self.Get_Response_Message_From_MQ(**response_data)
                        r1.validate_xml_message()

                        self.log.info(
                            'Step 2: PartyB : Submits  PTE on FX trade with all field details matching to PTE trade submitted by PartyA but diff exercise style value ')
                        self.log.info('Expected Result: PTE Trade should be submitted successfully')
                        a2 = self.Submit_Amendment_Trade_To_MQ(t2, self.Get_Trade_Ref_Number(c2) , self.Get_Match_id(c2))

                        self.log.info('Step 3: PartyA : Verify that trade is in Alleged state.')
                        self.log.info('Expected Result: Trades should be in UnConfirmed state.')
                        response_data = {'status': 'Alleged',
                                         'sendTo': self.Get_Value_From_Message(a2, 'SendTo'),
                                         'amendment_allegedEvent_tradeId_TradeRefNbr': self.Get_Value_From_Message(a2,
                                                                                                                    'tradeId_TradeRefNbr'),
                                         'trade_type': 'amendment'}

                        r2 = self.Get_Response_Message_From_MQ(**response_data)
                        r2.validate_xml_message()

                        self.log.info('Step 4: PartyB : Verify that trade is in UnConfirmed state.')
                        self.log.info('Expected Result: Trades should be in UnConfirmed state.')
                        response_data = {'status': 'Unconfirmed',
                                         'sendTo': self.Get_Value_From_Message(a2, 'SentBy'),
                                         'amendment_assertedEvent_tradeId_TradeRefNbr': self.Get_Value_From_Message(a2,
                                                                                                                    'tradeId_TradeRefNbr'),
                                         'trade_type': 'amendment'}

                        r3 = self.Get_Response_Message_From_MQ(**response_data)
                        r3.validate_xml_message()


@istest
@matching_data
class FXOptionsAmendmentsExerciseStylesAmericantoEuropean(FunctionalLevelBase):
                            trade_data = [

                                {'tradeIndex': 'FxOption_2',
                                 'tradeFile': os.path.join(base_dir, 'fxoption','py_FXOPTION_TRADE_New_A_To_MarkitSERV_Submit_American.xml')},

                                {'tradeIndex': 'FxNDO_1',
                                 'tradeFile': os.path.join(base_dir, 'fxndo','py_FXNDOPTION_TRADE_New_A_To_MarkitSERV_Submit_American.xml')},

                                {'tradeIndex': 'FxBarrier_1',
                                 'tradeFile': os.path.join(base_dir, 'fxbarrier','py_FXBARRIEROPTION_TRADE_New_A_To_MarkitSERV_Submit_American.xml')},

                                {'tradeIndex': 'FxNDBarrier_1',
                                 'tradeFile': os.path.join(base_dir, 'fxndbarrier','py_FXNDBARRIEROPTION_TRADE_New_A_To_MarkitSERV_Submit_American.xml')},



                            ]

                            trade_updates = [
                                {'dataIndex': 1, 'dataUpdates': {}},

                            ]

                            combined_ = DataCombinations(trade_data, trade_updates)

                            def __init__(self):
                                super(FXOptionsAmendmentsExerciseStylesAmericantoEuropean, self).__init__()


                            @istest
                            @test_level('Functional')
                            @epic(['MCPD-556'])
                            @story(['MCPD-559'])
                            @system_type('Matching')
                            @system_workflow('Matching')
                            @system_function('PTE: Amendment')
                            @submission('MQ')
                            @log_per_test
                            @timed
                            @data(*combined_.combinations)
                            def PTE_AmendmentOptionsMatchingFields_ExerciseStyleAmericanToEuropean_MQ(self, data_):
                                """
                                Party A submits an amendment to party B for  FX Options field Exercise style

                                Pre-Requisites:
                                a) User should be able to access MQ
                                b) User should have MQ details for submission
                                c) Confirmed trade with FpMl
                                """

                                self.log.info(
                                    'Step 1: PartyA: Submits Amendment with fee on confirmed FX trade to PartyB for below options fields:'
                                    'Exercise Style = European  and remove Commencement Date')
                                t1, t2, c1, c2 = self.Submit_Confirmed_New_Trade(data_['tradeFile'])

                                xml = self.get_msg(from_=t1)
                                xml.remove_node('//fpml:commencementDate')
                                xml.rename_node('//fpml:americanExercise', 'europeanExercise')
                                xml.rename_node('//fpml:latestValueDate', 'valueDate')
                                m1 = xml.to_xml()
                                a1 = self.Submit_Amendment_Trade_To_MQ(m1, self.Get_Trade_Ref_Number(c1) , self.Get_Match_id(c1),updates=data_['dataUpdates'])

                                self.log.info('Expected Result: Amendment on confirmed FX option trade should be submitted successfully and trade goes in Unconfirmed status')
                                response_data = {'status': 'Unconfirmed',
                                                 'sendTo': self.Get_Value_From_Message(a1, 'SentBy'),
                                                 'amendment_assertedEvent_tradeId_TradeRefNbr': self.Get_Value_From_Message(a1,'tradeId_TradeRefNbr'),
                                                 'trade_type':'amendment'}

                                r1 = self.Get_Response_Message_From_MQ(**response_data)
                                r1.validate_xml_message()

                                self.log.info('Step 2: PartyB : Submits  PTE on FX trade with all field details matching to PTE trade submitted by PartyA ')
                                self.log.info('Expected Result: PTE Trade should be submitted successfully')
                                a2 = self.Submit_Amendment_Trade_To_MQ(a1, self.Get_Trade_Ref_Number(c2), self.Get_Match_id(c2), switch_party=True)

                                self.log.info('Step 3: PartyA : Verify that trade is in Confirmed state.')
                                self.log.info('Expected Result: Trades should be in Confirmed state.')
                                response_data = {'status': 'Confirmed',
                                                 'sendTo': self.Get_Value_From_Message(a1, 'SentBy'),
                                                 'amendment_assertedEvent_tradeId_TradeRefNbr': self.Get_Value_From_Message(a1,'tradeId_TradeRefNbr'),
                                                 'amendment_proposedMatch_tradeId_TradeRefNbr': self.Get_Value_From_Message(a2,'tradeId_TradeRefNbr'),
                                                 'trade_type': 'amendment'}

                                r2 = self.Get_Response_Message_From_MQ(**response_data)
                                r2.validate_xml_message()

                                self.log.info('Step 4: PartyB : Verify that trade is in Confirmed state.')
                                self.log.info('Expected Result: Trades should be in Confirmed state.')
                                response_data = {'status': 'Confirmed',
                                                 'sendTo': self.Get_Value_From_Message(a2, 'SentBy'),
                                                 'amendment_assertedEvent_tradeId_TradeRefNbr': self.Get_Value_From_Message(a2,'tradeId_TradeRefNbr'),
                                                 'amendment_proposedMatch_tradeId_TradeRefNbr': self.Get_Value_From_Message(a1,'tradeId_TradeRefNbr'),
                                                 'trade_type': 'amendment'}

                                r3 = self.Get_Response_Message_From_MQ(**response_data)
                                r3.validate_xml_message()


@istest
@matching_data
class FXCashAmendments(FunctionalLevelBase):
            trade_data = [
                {'tradeIndex': 'FxSpot_1',
                 'tradeFile': os.path.join(base_dir, 'fxspot', 'py_FXSPOT_TRADE_New_A_To_MarkitSERV_Submit_WithDealtCurrency.xml')},

               {'tradeIndex': 'FxForward_1',
                'tradeFile': os.path.join(base_dir, 'fxforward', 'py_FXFORWARD_TRADE_New_A_To_MarkitSERV_Submit_WithDealtCurrency.xml')},

               {'tradeIndex': 'FxNDForward_1',
                'tradeFile': os.path.join(base_dir, 'fxndf', 'py_FXNDF_TRADE_New_A_To_MarkitSERV_Submit_WithDealtCurrency.xml')},
            ]

            trade_updates = [
                {'dataIndex': 1, 'dataUpdates': {}},
            ]


            combined_ = DataCombinations(trade_data, trade_updates)


            def __init__(self):
                super(FXCashAmendments, self).__init__()

            @istest
            @test_level('Functional')
            @epic(['MCPD-556'])
            @story(['MCPD-559'])
            @system_type('Matching')
            @system_workflow('Matching')
            @system_function('PTE: Amendment')
            @submission('MQ')
            @log_per_test
            @timed
            @data(*combined_.combinations)
            def PTE_AmendmentCashMatchingFields_rate_MQ(self, data_):
                """
                Party A submits an amendment to party B for  FX Cash field Rate that is matching field

                Pre-Requisites:
                a) User should be able to access MQ
                b) User should have MQ details for submission
                c) Confirmed trade with FpMl
                """

                self.log.info('Step 1: PartyA: Submits Amendment with fee on confirmed FX trade to PartyB for below  fields:'
                    'rate')
                t1, t2, c1, c2 = self.Submit_Confirmed_New_Trade(data_['tradeFile'])
                modifications = {'Rate': 2.5}
                a1 = self.Submit_Amendment_Trade_To_MQ(t1, self.Get_Trade_Ref_Number(c1) , self.Get_Match_id(c1), updates=modifications)

                self.log.info('Expected Result: Amendment on confirmed FX  trade should be submitted successfully and trade goes in Unconfirmed status')
                response_data = {'status': 'Unconfirmed',
                                 'sendTo': self.Get_Value_From_Message(a1, 'SentBy'),
                                 'amendment_assertedEvent_tradeId_TradeRefNbr': self.Get_Value_From_Message(a1,
                                                                                                            'tradeId_TradeRefNbr'),
                                 'trade_type': 'amendment'}

                r1 = self.Get_Response_Message_From_MQ(**response_data)
                r1.validate_xml_message()

                self.log.info('Step 2: PartyB : Submits  PTE on FX trade with all field details matching to PTE trade submitted by PartyA ')
                self.log.info('Expected Result: PTE Trade should be submitted successfully')
                a2 = self.Submit_Amendment_Trade_To_MQ(a1, self.Get_Trade_Ref_Number(c2), self.Get_Match_id(c2), switch_party=True)

                self.log.info('Step 3: PartyA : Verify that trade is in Confirmed state.')
                self.log.info('Expected Result: Trades should be in Confirmed state.')
                response_data = {'status': 'Confirmed',
                                 'sendTo': self.Get_Value_From_Message(a1, 'SentBy'),
                                 'amendment_assertedEvent_tradeId_TradeRefNbr': self.Get_Value_From_Message(a1,
                                                                                                            'tradeId_TradeRefNbr'),
                                 'amendment_proposedMatch_tradeId_TradeRefNbr': self.Get_Value_From_Message(a2,
                                                                                                            'tradeId_TradeRefNbr'),
                                 'trade_type': 'amendment'}

                r2 = self.Get_Response_Message_From_MQ(**response_data)
                r2.validate_xml_message()

                self.log.info('Step 4: PartyB : Verify that trade is in Confirmed state.')
                self.log.info('Expected Result: Trades should be in Confirmed state.')
                response_data = {'status': 'Confirmed',
                                 'sendTo': self.Get_Value_From_Message(a2, 'SentBy'),
                                 'amendment_assertedEvent_tradeId_TradeRefNbr': self.Get_Value_From_Message(a2,
                                                                                                            'tradeId_TradeRefNbr'),
                                 'amendment_proposedMatch_tradeId_TradeRefNbr': self.Get_Value_From_Message(a1,
                                                                                                            'tradeId_TradeRefNbr'),
                                 'trade_type': 'amendment'}

                r3 = self.Get_Response_Message_From_MQ(**response_data)
                r3.validate_xml_message()

            @istest
            @test_level('Functional')
            @epic(['MCPD-556'])
            @story(['MCPD-559'])
            @system_type('Matching')
            @system_workflow('Matching')
            @system_function('PTE: Amendment')
            @submission('MQ')
            @log_per_test
            @timed
            @data(*combined_.combinations)
            def PTE_AmendmentCashMatchingFields_CCY1Amount_MQ(self, data_):
                """
                Party A submits an amendment to party B for  FX Cash field CCY1 Amount that is non matching field

                Pre-Requisites:
                a) User should be able to access MQ
                b) User should have MQ details for submission
                c) Confirmed trade with FpMl
                """

                self.log.info(
                    'Step 1: PartyA: Submits Amendment with fee on confirmed FX trade to PartyB for below  fields:'
                    'CCY1Amount')
                t1, t2, c1, c2 = self.Submit_Confirmed_New_Trade(data_['tradeFile'])
                modifications = {'Currency 1 Amount': 200000}
                a1 = self.Submit_Amendment_Trade_To_MQ(t1, self.Get_Trade_Ref_Number(c1) , self.Get_Match_id(c1), updates=modifications)
                self.log.info('Expected Result: Amendment on confirmed FX  trade should be submitted successfully and trade goes in Unconfirmed status')
                response_data = {'status': 'Unconfirmed',
                                 'sendTo': self.Get_Value_From_Message(a1, 'SentBy'),
                                 'amendment_assertedEvent_tradeId_TradeRefNbr': self.Get_Value_From_Message(a1,
                                                                                                            'tradeId_TradeRefNbr'),
                                 'trade_type': 'amendment'}

                r1 = self.Get_Response_Message_From_MQ(**response_data)
                r1.validate_xml_message()

                self.log.info('Step 2: PartyB : Submits  PTE on FX trade with all field details matching to PTE trade submitted by PartyA ')
                self.log.info('Expected Result: PTE Trade should be submitted successfully')
                a2 = self.Submit_Amendment_Trade_To_MQ(a1, self.Get_Trade_Ref_Number(c2), self.Get_Match_id(c2), switch_party=True)

                self.log.info('Step 3: PartyA : Verify that trade is in Confirmed state.')
                self.log.info('Expected Result: Trades should be in Confirmed state.')
                response_data = {'status': 'Confirmed',
                                 'sendTo': self.Get_Value_From_Message(a1, 'SentBy'),
                                 'amendment_assertedEvent_tradeId_TradeRefNbr': self.Get_Value_From_Message(a1,
                                                                                                            'tradeId_TradeRefNbr'),
                                 'amendment_proposedMatch_tradeId_TradeRefNbr': self.Get_Value_From_Message(a2,
                                                                                                            'tradeId_TradeRefNbr'),
                                 'trade_type': 'amendment'}

                r2 = self.Get_Response_Message_From_MQ(**response_data)
                r2.validate_xml_message()

                self.log.info('Step 4: PartyB : Verify that trade is in Confirmed state.')
                self.log.info('Expected Result: Trades should be in Confirmed state.')
                response_data = {'status': 'Confirmed',
                                 'sendTo': self.Get_Value_From_Message(a2, 'SentBy'),
                                 'amendment_assertedEvent_tradeId_TradeRefNbr': self.Get_Value_From_Message(a2,
                                                                                                            'tradeId_TradeRefNbr'),
                                 'amendment_proposedMatch_tradeId_TradeRefNbr': self.Get_Value_From_Message(a1,
                                                                                                            'tradeId_TradeRefNbr'),
                                 'trade_type': 'amendment'}

                r3 = self.Get_Response_Message_From_MQ(**response_data)
                r3.validate_xml_message()

            @istest
            @test_level('Functional')
            @epic(['MCPD-556'])
            @story(['MCPD-559'])
            @system_type('Matching')
            @system_workflow('Matching')
            @system_function('PTE: Amendment')
            @submission('MQ')
            @log_per_test
            @timed
            @data(*combined_.combinations)
            def PTE_AmendmentCashMatchingFields_CCY2Amount_MQ(self, data_):
                """
                Party A submits an amendment to party B for  FX Cash field CCY2Amount that is non matching field

                Pre-Requisites:
                a) User should be able to access MQ
                b) User should have MQ details for submission
                c) Confirmed trade with FpMl
                """

                self.log.info(
                    'Step 1: PartyA: Submits Amendment with fee on confirmed FX trade to PartyB for below  fields:'
                    'CCY2Amount')
                t1, t2, c1, c2 = self.Submit_Confirmed_New_Trade(data_['tradeFile'])
                modifications = {'Currency 2 Amount': 150000}
                a1 = self.Submit_Amendment_Trade_To_MQ(t1, self.Get_Trade_Ref_Number(c1) , self.Get_Match_id(c1), updates=modifications)

                self.log.info('Expected Result: Amendment on confirmed FX trade should be submitted successfully and trade goes in Unconfirmed status')
                response_data = {'status': 'Unconfirmed',
                                 'sendTo': self.Get_Value_From_Message(a1, 'SentBy'),
                                 'amendment_assertedEvent_tradeId_TradeRefNbr': self.Get_Value_From_Message(a1,
                                                                                                            'tradeId_TradeRefNbr'),
                                 'trade_type': 'amendment'}

                r1 = self.Get_Response_Message_From_MQ(**response_data)
                r1.validate_xml_message()

                self.log.info('Step 2: PartyB : Submits  PTE on FX trade with all field details matching to PTE trade submitted by PartyA ')
                self.log.info('Expected Result: PTE Trade should be submitted successfully')
                a2 = self.Submit_Amendment_Trade_To_MQ(a1, self.Get_Trade_Ref_Number(c2), self.Get_Match_id(c2), switch_party=True)

                self.log.info('Step 3: PartyA : Verify that trade is in Confirmed state.')
                self.log.info('Expected Result: Trades should be in Confirmed state.')
                response_data = {'status': 'Confirmed',
                                 'sendTo': self.Get_Value_From_Message(a1, 'SentBy'),
                                 'amendment_assertedEvent_tradeId_TradeRefNbr': self.Get_Value_From_Message(a1,'tradeId_TradeRefNbr'),
                                 'amendment_proposedMatch_tradeId_TradeRefNbr': self.Get_Value_From_Message(a2,'tradeId_TradeRefNbr'),
                                 'trade_type': 'amendment'}

                r2 = self.Get_Response_Message_From_MQ(**response_data)
                r2.validate_xml_message()

                self.log.info('Step 4: PartyB : Verify that trade is in Confirmed state.')
                self.log.info('Expected Result: Trades should be in Confirmed state.')
                response_data = {'status': 'Confirmed',
                                 'sendTo': self.Get_Value_From_Message(a2, 'SentBy'),
                                 'amendment_assertedEvent_tradeId_TradeRefNbr': self.Get_Value_From_Message(a2,'tradeId_TradeRefNbr'),
                                 'amendment_proposedMatch_tradeId_TradeRefNbr': self.Get_Value_From_Message(a1,'tradeId_TradeRefNbr'),
                                 'trade_type': 'amendment'}

                r3 = self.Get_Response_Message_From_MQ(**response_data)
                r3.validate_xml_message()

            @istest
            @test_level('Functional')
            @epic(['MCPD-556'])
            @story(['MCPD-559'])
            @system_type('Matching')
            @system_workflow('Matching')
            @system_function('PTE: Amendment')
            @submission('MQ')
            @log_per_test
            @timed
            @data(*combined_.combinations)
            def PTE_AmendmentCashMatchingFields_DealtCurrency_MQ(self, data_):
                """
                Party A submits an amendment to party B for  FX Cash field DealtCurrency that is non matching field

                Pre-Requisites:
                a) User should be able to access MQ
                b) User should have MQ details for submission
                c) Confirmed trade with FpMl
                """

                self.log.info(
                    'Step 1: PartyA: Submits Amendment with fee on confirmed FX trade to PartyB for below fields:'
                    'DealtCurrency')
                t1, t2, c1, c2 = self.Submit_Confirmed_New_Trade(data_['tradeFile'])
                modifications = {'Dealt Currency': 'ExchangedCurrency2'}
                a1 = self.Submit_Amendment_Trade_To_MQ(t1, self.Get_Trade_Ref_Number(c1) , self.Get_Match_id(c1), updates=modifications)
                self.log.info('Expected Result: Amendment on confirmed FX trade should be submitted successfully and trade goes in Unconfirmed status')
                response_data = {'status': 'Unconfirmed',
                                 'sendTo': self.Get_Value_From_Message(a1, 'SentBy'),
                                 'amendment_assertedEvent_tradeId_TradeRefNbr': self.Get_Value_From_Message(a1,'tradeId_TradeRefNbr'),
                                 'trade_type': 'amendment'
                                 }

                r1 = self.Get_Response_Message_From_MQ(**response_data)
                r1.validate_xml_message()

                self.log.info('Step 2: PartyB : Submits  PTE on FX trade with all field details matching to PTE trade submitted by PartyA ')
                self.log.info('Expected Result: PTE Trade should be submitted successfully')
                a2 = self.Submit_Amendment_Trade_To_MQ(a1, self.Get_Trade_Ref_Number(c2), self.Get_Match_id(c2), switch_party=True)

                self.log.info('Step 3: PartyA : Verify that trade is in Confirmed state.')
                self.log.info('Expected Result: Trades should be in Confirmed state.')
                response_data = {'status': 'Confirmed',
                                 'sendTo': self.Get_Value_From_Message(a1, 'SentBy'),
                                 'amendment_assertedEvent_tradeId_TradeRefNbr': self.Get_Value_From_Message(a1,
                                                                                                            'tradeId_TradeRefNbr'),
                                 'amendment_proposedMatch_tradeId_TradeRefNbr': self.Get_Value_From_Message(a2,
                                                                                                            'tradeId_TradeRefNbr'),
                                 'trade_type': 'amendment'}

                r2 = self.Get_Response_Message_From_MQ(**response_data)
                r2.validate_xml_message()

                self.log.info('Step 4: PartyB : Verify that trade is in Confirmed state.')
                self.log.info('Expected Result: Trades should be in Confirmed state.')
                response_data = {'status': 'Confirmed',
                                 'sendTo': self.Get_Value_From_Message(a2, 'SentBy'),
                                 'amendment_assertedEvent_tradeId_TradeRefNbr': self.Get_Value_From_Message(a2,
                                                                                                            'tradeId_TradeRefNbr'),
                                 'amendment_proposedMatch_tradeId_TradeRefNbr': self.Get_Value_From_Message(a1,
                                                                                                            'tradeId_TradeRefNbr'),
                                 'trade_type': 'amendment'}

                r3 = self.Get_Response_Message_From_MQ(**response_data)
                r3.validate_xml_message()

            @istest
            @test_level('Functional')
            @epic(['MCPD-556'])
            @story(['MCPD-559'])
            @system_type('Matching')
            @system_workflow('Matching')
            @system_function('PTE: Amendment')
            @submission('MQ')
            @log_per_test
            @timed
            @data(*combined_.combinations)
            def PTE_AmendmentCashMatchingFields_CashQuoteBasis_MQ(self, data_):
                """
                Party A submits an amendment to party B for  FX Cash field CashQuoteBasis  that is non matching field

                Pre-Requisites:
                a) User should be able to access MQ
                b) User should have MQ details for submission
                c) Confirmed trade with FpMl
                """

                self.log.info(
                    'Step 1: PartyA: Submits Amendment with fee on confirmed FX trade to PartyB for below fields:'
                    'CashQuoteBasis')
                t1, t2, c1, c2 = self.Submit_Confirmed_New_Trade(data_['tradeFile'])
                modifications = {'Quote Basis': 'Currency2PerCurrency1'}
                a1 = self.Submit_Amendment_Trade_To_MQ(t1, self.Get_Trade_Ref_Number(c1) , self.Get_Match_id(c1), updates=modifications)

                self.log.info('Expected Result: Amendment on confirmed FX  trade should be submitted successfully and trade goes in Unconfirmed status')
                response_data = {'status': 'Unconfirmed',
                                 'sendTo': self.Get_Value_From_Message(a1, 'SentBy'),
                                 'amendment_assertedEvent_tradeId_TradeRefNbr': self.Get_Value_From_Message(a1,
                                                                                                            'tradeId_TradeRefNbr'),
                                 'trade_type': 'amendment'}

                r1 = self.Get_Response_Message_From_MQ(**response_data)
                r1.validate_xml_message()

                self.log.info('Step 2: PartyB : Submits  PTE on FX trade with all field details matching to PTE trade submitted by PartyA ')
                self.log.info('Expected Result: PTE Trade should be submitted successfully')
                a2 = self.Submit_Amendment_Trade_To_MQ(a1, self.Get_Trade_Ref_Number(c2), self.Get_Match_id(c2), switch_party=True)

                self.log.info('Step 3: PartyA : Verify that trade is in Confirmed state.')
                self.log.info('Expected Result: Trades should be in Confirmed state.')
                response_data = {'status': 'Confirmed',
                                 'sendTo': self.Get_Value_From_Message(a1, 'SentBy'),
                                 'amendment_assertedEvent_tradeId_TradeRefNbr': self.Get_Value_From_Message(a1,
                                                                                                            'tradeId_TradeRefNbr'),
                                 'amendment_proposedMatch_tradeId_TradeRefNbr': self.Get_Value_From_Message(a2,
                                                                                                            'tradeId_TradeRefNbr'),
                                 'trade_type': 'amendment'}

                r2 = self.Get_Response_Message_From_MQ(**response_data)
                r2.validate_xml_message()

                self.log.info('Step 4: PartyB : Verify that trade is in Confirmed state.')
                self.log.info('Expected Result: Trades should be in Confirmed state.')
                response_data = {'status': 'Confirmed',
                                 'sendTo': self.Get_Value_From_Message(a2, 'SentBy'),
                                 'amendment_assertedEvent_tradeId_TradeRefNbr': self.Get_Value_From_Message(a2,
                                                                                                            'tradeId_TradeRefNbr'),
                                 'amendment_proposedMatch_tradeId_TradeRefNbr': self.Get_Value_From_Message(a1,
                                                                                                            'tradeId_TradeRefNbr'),
                                 'trade_type': 'amendment'}

                r3 = self.Get_Response_Message_From_MQ(**response_data)
                r3.validate_xml_message()

            @istest
            @test_level('Functional')
            @epic(['MCPD-556'])
            @story(['MCPD-559'])
            @system_type('Matching')
            @system_workflow('Matching')
            @system_function('PTE: Amendment')
            @submission('MQ')
            @log_per_test
            @timed
            @data(*combined_.combinations)
            def PTE_AmendmentCashNonMatchingFields_MQ(self, data_):
                """
                Party A submits an amendment to party B for cash fields that are non matching

                Pre-Requisites:
                a) User should be able to access MQ
                b) User should have MQ details for submission
                c) Confirmed trade with FpMl
                """

                self.log.info('Step 1: PartyA: Submits Amendment with fee on confirmed FX trade to PartyB for below  fields:'
                    'CCY1 , CCY1 Payer , CCY2 , CCY1 receiver , CCY2 Payer , CCY2 Receiver , ')
                t1, t2, c1, c2 = self.Submit_Confirmed_New_Trade(data_['tradeFile'])
                data_['dataUpdates'] = {'Currency 1': 'USD',
                                        'Currency 2': 'GBP' ,
                                        'Currency 1 Payer' : self.Get_Value_From_Message(t1,'Currency 1 Receiver'),
                                        'Currency 2 Payer': self.Get_Value_From_Message(t1, 'Currency 2 Receiver'),
                                        'Currency 1 Receiver': self.Get_Value_From_Message(t1, 'Currency 1 Payer'),
                                        'Currency 2 Receiver': self.Get_Value_From_Message(t1, 'Currency 2 Payer')
                                        }

                a1 = self.Submit_Amendment_Trade_To_MQ(t1, self.Get_Trade_Ref_Number(c1) , self.Get_Match_id(c1), updates=data_['dataUpdates'])
                self.log.info('Expected Result: Amendment on confirmed FX  trade should be submitted successfully and trade goes in Unconfirmed status')
                response_data = {'status': 'Unconfirmed',
                                 'sendTo': self.Get_Value_From_Message(a1, 'SentBy'),
                                 'amendment_assertedEvent_tradeId_TradeRefNbr': self.Get_Value_From_Message(a1,
                                                                                                            'tradeId_TradeRefNbr'),
                                 'trade_type': 'amendment'}

                r1 = self.Get_Response_Message_From_MQ(**response_data)
                r1.validate_xml_message()

                self.log.info('Step 2: PartyB : Submits  PTE on FX trade with all field details matching to PTE trade submitted by PartyA ')
                self.log.info('Expected Result: PTE Trade should be submitted successfully')
                a2 = self.Submit_Amendment_Trade_To_MQ(a1, self.Get_Trade_Ref_Number(c2), self.Get_Match_id(c2), switch_party=True)

                self.log.info('Step 3: PartyA : Verify that trade is in Confirmed state.')
                self.log.info('Expected Result: Trades should be in Confirmed state.')
                response_data = {'status': 'Confirmed',
                                 'sendTo': self.Get_Value_From_Message(a1, 'SentBy'),
                                 'amendment_assertedEvent_tradeId_TradeRefNbr': self.Get_Value_From_Message(a1,
                                                                                                            'tradeId_TradeRefNbr'),
                                 'amendment_proposedMatch_tradeId_TradeRefNbr': self.Get_Value_From_Message(a2,
                                                                                                            'tradeId_TradeRefNbr'),
                                 'trade_type': 'amendment'}

                r2 = self.Get_Response_Message_From_MQ(**response_data)
                r2.validate_xml_message()

                self.log.info('Step 4: PartyB : Verify that trade is in Confirmed state.')
                self.log.info('Expected Result: Trades should be in Confirmed state.')
                response_data = {'status': 'Confirmed',
                                 'sendTo': self.Get_Value_From_Message(a2, 'SentBy'),
                                 'amendment_assertedEvent_tradeId_TradeRefNbr': self.Get_Value_From_Message(a2,
                                                                                                            'tradeId_TradeRefNbr'),
                                 'amendment_proposedMatch_tradeId_TradeRefNbr': self.Get_Value_From_Message(a1,
                                                                                                            'tradeId_TradeRefNbr'),
                                 'trade_type': 'amendment'}

                r3 = self.Get_Response_Message_From_MQ(**response_data)
                r3.validate_xml_message()


@istest
@matching_data
class FXDigitalandBarrierAmendments(FunctionalLevelBase):
            trade_data = [

                {'tradeIndex': 'FxDigital_1',
                 'tradeFile': os.path.join(base_dir, 'fxdigital','py_FXDIGITALOPTION_TRADE_New_A_To_MarkitSERV_Submit_American.xml')},

                {'tradeIndex': 'FxBarrier_1',
                 'tradeFile': os.path.join(base_dir, 'fxbarrier','py_FXBARRIEROPTION_TRADE_New_A_To_MarkitSERV_Submit_American.xml')},

                {'tradeIndex': 'FxBarrier_2',
                 'tradeFile': os.path.join(base_dir, 'fxbarrier','py_FXBARRIEROPTION_TRADE_New_A_To_MarkitSERV_Submit_European.xml')},

                {'tradeIndex': 'FxNDBarrier_1',
                 'tradeFile': os.path.join(base_dir, 'fxndbarrier','py_FXNDBARRIEROPTION_TRADE_New_A_To_MarkitSERV_Submit_American.xml')},

                {'tradeIndex': 'FxNDBarrier_2',
                 'tradeFile': os.path.join(base_dir, 'fxndbarrier','py_FXNDBARRIEROPTION_TRADE_New_A_To_MarkitSERV_Submit_European.xml')},

            ]

            trade_updates = [
                {'dataIndex': 1, 'dataUpdates': {'Barrier 1 Window Start Time': '13:00:00'}},
                {'dataIndex': 2, 'dataUpdates': {'Barrier 1 Window Start Time Business Centre': 'GBLO'}},
                {'dataIndex': 3, 'dataUpdates': {'Barrier 1 Window End Date': '2015-12-12'}},
                {'dataIndex': 4, 'dataUpdates': {'Barrier 1 Window End Time': '12:00:00'}},
                {'dataIndex': 5, 'dataUpdates': {'Barrier 1 Window End Time Business Centre': 'HKHK'}},
                {'dataIndex': 6, 'dataUpdates': {'Barrier 2 Level': '2.2'}},
                {'dataIndex': 7, 'dataUpdates': {'Barrier 2 Window Start Date': '2015-02-12'}},
                {'dataIndex': 8, 'dataUpdates': {'Barrier 2 Window Start Time': '12:00:00'}},
                {'dataIndex': 9, 'dataUpdates': {'Barrier 2 Window Start Time Business Centre': 'GBLO'}},
                {'dataIndex': 10, 'dataUpdates': {'Barrier 2 Window End Date': '2010-01-12'}},
                {'dataIndex': 11, 'dataUpdates': {'Barrier 2 Window End Time': '12:00:00'}},
                {'dataIndex': 12, 'dataUpdates': {'Barrier 2 Window End Time Business Centre': 'HKHK'}},
                {'dataIndex': 13, 'dataUpdates': {'Barrier 2 Event Rate Source': 'EUR3'}},
                {'dataIndex': 14, 'dataUpdates': {'Barrier 1 Level': '2.2'}},
                {'dataIndex': 15, 'dataUpdates': {'Barrier 1 Event Rate Source': 'EUR4'}},
                {'dataIndex': 16, 'dataUpdates': {'Barrier 1 Window Start Date': '2015-02-12'}},
            ]

            combined_ = DataCombinations(trade_data, trade_updates)

            def __init__(self):
                super(FXDigitalandBarrierAmendments, self).__init__()

            @istest
            @test_level('Functional')
            @epic(['MCPD-556'])
            @story(['MCPD-559'])
            @system_type('Matching')
            @system_workflow('Matching')
            @system_function('PTE: Amendment')
            @submission('MQ')
            @log_per_test
            @timed
            @data(*combined_.combinations)
            def PTE_AmendmentDigitalandBarrierMatchingFields_MQ(self, data_):
                """
                Party A submits an amendment to party B for  FX Digital and barrier Fields

                Pre-Requisites:
                a) User should be able to access MQ
                b) User should have MQ details for submission
                c) Confirmed trade with FpMl
                """

                self.log.info('Step 1: PartyA: Submits Amendment with fee on confirmed FX trade to PartyB for below  fields:'
                              'TriggerRate1 , TriggerRate2 , RateSource1 , RateSource2 ,ObservationStartDate1 , ObservationStartDate2 ,ObservationEndDate1'
                              'ObservationEndDate2  , Observation Start Time1 , Observation Start Time 2 , Observation Start Time Buisness Center 1'
                              'Observation Start Time Business Center2 , Observation End Time1 , Observation End Time 2 , Observation End Time Buisness Center 1,'
                              'Observation End Time Business Center 2 ')
                t1, t2, c1, c2 = self.Submit_Confirmed_New_Trade(data_['tradeFile'])
                a1 = self.Submit_Amendment_Trade_To_MQ(t1, self.Get_Trade_Ref_Number(c1) , self.Get_Match_id(c1), updates=data_['dataUpdates'])

                self.log.info('Expected Result: Amendment on confirmed FX  trade should be submitted successfully and trade goes in Unconfirmed status')
                response_data = {'status': 'Unconfirmed',
                                 'sendTo': self.Get_Value_From_Message(a1, 'SentBy'),
                                 'amendment_assertedEvent_tradeId_TradeRefNbr': self.Get_Value_From_Message(a1,
                                                                                                            'tradeId_TradeRefNbr'),
                                 'trade_type': 'amendment'}

                r1 = self.Get_Response_Message_From_MQ(**response_data)
                r1.validate_xml_message()

                self.log.info('Step 2: PartyB : Submits  PTE on FX trade with all field details matching to PTE trade submitted by PartyA ')
                self.log.info('Expected Result: PTE Trade should be submitted successfully')
                a2 = self.Submit_Amendment_Trade_To_MQ(a1, self.Get_Trade_Ref_Number(c2), self.Get_Match_id(c2), switch_party=True)

                self.log.info('Step 3: PartyA : Verify that trade is in Confirmed state.')
                self.log.info('Expected Result: Trades should be in Confirmed state.')
                response_data = {'status': 'Confirmed',
                                 'sendTo': self.Get_Value_From_Message(a1, 'SentBy'),
                                 'amendment_assertedEvent_tradeId_TradeRefNbr': self.Get_Value_From_Message(a1,
                                                                                                            'tradeId_TradeRefNbr'),
                                 'amendment_proposedMatch_tradeId_TradeRefNbr': self.Get_Value_From_Message(a2,
                                                                                                            'tradeId_TradeRefNbr'),
                                 'trade_type': 'amendment'}

                r2 = self.Get_Response_Message_From_MQ(**response_data)


                self.log.info('Step 4: PartyB : Verify that trade is in Confirmed state.')
                self.log.info('Expected Result: Trades should be in Confirmed state.')
                response_data = {'status': 'Confirmed',
                                 'sendTo': self.Get_Value_From_Message(a2, 'SentBy'),
                                 'amendment_assertedEvent_tradeId_TradeRefNbr': self.Get_Value_From_Message(a2,
                                                                                                            'tradeId_TradeRefNbr'),
                                 'amendment_proposedMatch_tradeId_TradeRefNbr': self.Get_Value_From_Message(a1,
                                                                                                            'tradeId_TradeRefNbr'),
                                 'trade_type': 'amendment'}

                r3 = self.Get_Response_Message_From_MQ(**response_data)


@istest
@matching_data
class FXEuropeanDigitalAmendments(FunctionalLevelBase):
                    trade_data = [

                        {'tradeIndex': 'FxDigital_2',
                         'tradeFile': os.path.join(base_dir, 'fxdigital','py_FXDIGITALOPTION_TRADE_New_A_To_MarkitSERV_Submit_European.xml')},

                    ]

                    trade_updates = [
                        {'dataIndex': 1, 'dataUpdates': {'Barrier 1 Type': 'AtOrBelow'}},
                        {'dataIndex': 2, 'dataUpdates': {'Barrier 2 Type': 'AtOrBelow'}},
                        {'dataIndex': 3, 'dataUpdates': {'Barrier 1 Event Rate Source': 'EUR2'}},
                        {'dataIndex': 4, 'dataUpdates': {'Barrier 2 Event Rate Source': 'EUR2'}},
                        {'dataIndex': 5, 'dataUpdates': {'Barrier 1 Level': '2.0'}},
                        {'dataIndex': 6, 'dataUpdates': {'Barrier 2 Level': '2.0'}},
                    ]

                    combined_ = DataCombinations(trade_data, trade_updates)

                    def __init__(self):
                        super(FXEuropeanDigitalAmendments, self).__init__()

                    @istest
                    @test_level('Functional')
                    @epic(['MCPD-556'])
                    @story(['MCPD-559'])
                    @system_type('Matching')
                    @system_workflow('Matching')
                    @system_function('PTE: Amendment')
                    @submission('MQ')
                    @log_per_test
                    @timed
                    @data(*combined_.combinations)
                    def PTE_AmendmentEuropeanDigitalFields_MQ(self, data_):
                        """
                        Party A submits an amendment to party B for  FX Digital Fields

                        Pre-Requisites:
                        a) User should be able to access MQ
                        b) User should have MQ details for submission
                        c) Confirmed trade with FpMl
                        """

                        self.log.info('Step 1: PartyA: Submits Amendment with fee on confirmed FX trade to PartyB for below  fields:'
                            'Trigger Condition1  , Trigger Condition2 ,Trigger rate1 , Trigger Rate2 , Rate Source 1 ,Rate Source 2')
                        t1, t2, c1, c2 = self.Submit_Confirmed_New_Trade(data_['tradeFile'])
                        a1 = self.Submit_Amendment_Trade_To_MQ(t1, self.Get_Trade_Ref_Number(c1), self.Get_Match_id(c1), updates=data_['dataUpdates'])

                        self.log.info('Expected Result: Amendment on confirmed FX  trade should be submitted successfully and trade goes in Unconfirmed status')
                        response_data = {'status': 'Unconfirmed',
                                         'sendTo': self.Get_Value_From_Message(a1, 'SentBy'),
                                         'amendment_assertedEvent_tradeId_TradeRefNbr': self.Get_Value_From_Message(a1,
                                                                                                                    'tradeId_TradeRefNbr'),
                                         'trade_type': 'amendment'}

                        r1 = self.Get_Response_Message_From_MQ(**response_data)
                        r1.validate_xml_message()

                        self.log.info('Step 2: PartyB : Submits  PTE on FX trade with all field details matching to PTE trade submitted by PartyA ')
                        self.log.info('Expected Result: PTE Trade should be submitted successfully')
                        a2 = self.Submit_Amendment_Trade_To_MQ(a1, self.Get_Trade_Ref_Number(c2), self.Get_Match_id(c2), switch_party=True)

                        self.log.info('Step 3: PartyA : Verify that trade is in Confirmed state.')
                        self.log.info('Expected Result: Trades should be in Confirmed state.')
                        response_data = {'status': 'Confirmed',
                                         'sendTo': self.Get_Value_From_Message(a1, 'SentBy'),
                                         'amendment_assertedEvent_tradeId_TradeRefNbr': self.Get_Value_From_Message(a1,'tradeId_TradeRefNbr'),
                                         'amendment_proposedMatch_tradeId_TradeRefNbr': self.Get_Value_From_Message(a2,'tradeId_TradeRefNbr'),
                                         'trade_type': 'amendment'}

                        r2 = self.Get_Response_Message_From_MQ(**response_data)
                        r2.validate_xml_message()

                        self.log.info('Step 4: PartyB : Verify that trade is in Confirmed state.')
                        self.log.info('Expected Result: Trades should be in Confirmed state.')
                        response_data = {'status': 'Confirmed',
                                         'sendTo': self.Get_Value_From_Message(a2, 'SentBy'),
                                         'amendment_assertedEvent_tradeId_TradeRefNbr': self.Get_Value_From_Message(a2,'tradeId_TradeRefNbr'),
                                         'amendment_proposedMatch_tradeId_TradeRefNbr': self.Get_Value_From_Message(a1,'tradeId_TradeRefNbr'),
                                         'trade_type': 'amendment'}

                        r3 = self.Get_Response_Message_From_MQ(**response_data)
                        r3.validate_xml_message()


@istest
@matching_data
class FXBarrierAmendments(FunctionalLevelBase):
                            trade_data = [

                                {'tradeIndex': 'FxBarrier_1',
                                 'tradeFile': os.path.join(base_dir, 'fxbarrier',
                                                           'py_FXBARRIEROPTION_TRADE_New_A_To_MarkitSERV_Submit_American.xml')},

                                {'tradeIndex': 'FxBarrier_2',
                                 'tradeFile': os.path.join(base_dir, 'fxbarrier',
                                                           'py_FXBARRIEROPTION_TRADE_New_A_To_MarkitSERV_Submit_European.xml')},

                                {'tradeIndex': 'FxNDBarrier_1',
                                 'tradeFile': os.path.join(base_dir, 'fxndbarrier',
                                                           'py_FXNDBARRIEROPTION_TRADE_New_A_To_MarkitSERV_Submit_American.xml')},

                                {'tradeIndex': 'FxNDBarrier_2',
                                 'tradeFile': os.path.join(base_dir, 'fxndbarrier',
                                                           'py_FXNDBARRIEROPTION_TRADE_New_A_To_MarkitSERV_Submit_European.xml')},

                            ]


                            trade_updates_fxbarrier_fields = [
                                {'dataIndex': 1, 'dataUpdates': {'Barrier 1 Type': 'Knockout'}},
                                {'dataIndex': 2, 'dataUpdates': {'Barrier 1 Direction': 'Up'}},
                                {'dataIndex': 3, 'dataUpdates': {'Barrier 2 Type': 'Knockout'}},
                                {'dataIndex': 4, 'dataUpdates': {'Barrier 2 Direction': 'Up'}},
                                ]

                            combined_ = DataCombinations(trade_data, trade_updates_fxbarrier_fields)

                            def __init__(self):
                                super(FXBarrierAmendments, self).__init__()

                            @istest
                            @test_level('Functional')
                            @epic(['MCPD-556'])
                            @story(['MCPD-559'])
                            @system_type('Matching')
                            @system_workflow('Matching')
                            @system_function('PTE: Amendment')
                            @submission('MQ')
                            @log_per_test
                            @timed
                            @data(*combined_.combinations)
                            def PTE_AmendmentBarrierMatchingFields_MQ(self, data_):
                                """
                                Party A submits an amendment to party B for  FX Barrier Fields

                                Pre-Requisites:
                                a) User should be able to access MQ
                                b) User should have MQ details for submission
                                c) Confirmed trade with FpMl
                                """

                                self.log.info('Step 1: PartyA: Submits Amendment with fee on confirmed FX trade to PartyB for below  fields:'
                                    'BarrierType1 , BarrierType 2 , Barrier Direction1 , Barrier Direction 2 ')

                                t1, t2, c1, c2 = self.Submit_Confirmed_New_Trade(data_['tradeFile'])
                                a1 = self.Submit_Amendment_Trade_To_MQ(t1, self.Get_Trade_Ref_Number(c1) , self.Get_Match_id(c1), updates=data_['dataUpdates'])

                                self.log.info('Expected Result: Amendment on confirmed FX  trade should be submitted successfully and trade goes in Unconfirmed status')
                                response_data = {'status': 'Unconfirmed',
                                                 'sendTo': self.Get_Value_From_Message(a1, 'SentBy'),
                                                 'amendment_assertedEvent_tradeId_TradeRefNbr': self.Get_Value_From_Message(
                                                     a1, 'tradeId_TradeRefNbr'),
                                                 'trade_type': 'amendment'}

                                r1 = self.Get_Response_Message_From_MQ(**response_data)
                                r1.validate_xml_message()

                                self.log.info('Step 2: PartyB : Submits  PTE on FX trade with all field details matching to PTE trade submitted by PartyA ')
                                self.log.info('Expected Result: PTE Trade should be submitted successfully')
                                a2 = self.Submit_Amendment_Trade_To_MQ(a1, self.Get_Trade_Ref_Number(c2), self.Get_Match_id(c2), switch_party=True)

                                self.log.info('Step 3: PartyA : Verify that trade is in Confirmed state.')
                                self.log.info('Expected Result: Trades should be in Confirmed state.')
                                response_data = {'status': 'Confirmed',
                                                 'sendTo': self.Get_Value_From_Message(a1, 'SentBy'),
                                                 'amendment_assertedEvent_tradeId_TradeRefNbr': self.Get_Value_From_Message(a1,'tradeId_TradeRefNbr'),
                                                 'amendment_proposedMatch_tradeId_TradeRefNbr': self.Get_Value_From_Message(a2,'tradeId_TradeRefNbr'),
                                                 'trade_type': 'amendment'}

                                r2 = self.Get_Response_Message_From_MQ(**response_data)
                                r2.validate_xml_message()

                                self.log.info('Step 4: PartyB : Verify that trade is in Confirmed state.')
                                self.log.info('Expected Result: Trades should be in Confirmed state.')
                                response_data = {'status': 'Confirmed',
                                                 'sendTo': self.Get_Value_From_Message(a2, 'SentBy'),
                                                 'amendment_assertedEvent_tradeId_TradeRefNbr': self.Get_Value_From_Message(a2,'tradeId_TradeRefNbr'),
                                                 'amendment_proposedMatch_tradeId_TradeRefNbr': self.Get_Value_From_Message(a1, 'tradeId_TradeRefNbr'),
                                                 'trade_type': 'amendment'}

                                r3 = self.Get_Response_Message_From_MQ(**response_data)
                                r3.validate_xml_message()

@istest
@matching_data
class FXAmericanDigitalAmendments(FunctionalLevelBase):
        trade_data = [

                        {'tradeIndex': 'FxDigital_2',
                         'tradeFile': os.path.join(base_dir, 'fxdigital','py_FXDIGITALOPTION_TRADE_New_A_To_MarkitSERV_Submit_American.xml')},

                    ]

        trade_updates = [
                        {'dataIndex': 1, 'dataUpdates': {'Barrier 1 Type':'Touch'}},
                        {'dataIndex': 2, 'dataUpdates': {'Barrier 2 Type':'Touch'}}
                        ]

        combined_ = DataCombinations(trade_data, trade_updates)

        def __init__(self):
            super(FXAmericanDigitalAmendments, self).__init__()

        @istest
        @test_level('Functional')
        @epic(['MCPD-556'])
        @story(['MCPD-559'])
        @system_type('Matching')
        @system_workflow('Matching')
        @system_function('PTE: Amendment')
        @submission('MQ')
        @log_per_test
        @timed
        @data(*combined_.combinations)
        def PTE_AmendmentAmericanDigitalFields_MQ(self, data_):
         """
            Party A submits an amendment to party B for  FX Digital Fields

            Pre-Requisites:
            a) User should be able to access MQ
            b) User should have MQ details for submission
            c) Confirmed trade with FpMl
         """
         self.log.info('Step 1: PartyA: Submits Amendment with fee on confirmed FX trade to PartyB for below  fields:Touch Condition1 , Touch Condition 2')
         t1, t2, c1, c2 = self.Submit_Confirmed_New_Trade(data_['tradeFile'])
         a1 = self.Submit_Amendment_Trade_To_MQ(t1, self.Get_Trade_Ref_Number(c1) , self.Get_Match_id(c1), updates=data_['dataUpdates'])

         self.log.info('Expected Result: Amendment on confirmed FX  trade should be submitted successfully and trade goes in Unconfirmed status')
         response_data = {'status': 'Unconfirmed',
                          'sendTo': self.Get_Value_From_Message(a1, 'SentBy'),
                          'amendment_assertedEvent_tradeId_TradeRefNbr': self.Get_Value_From_Message(a1,
                                                                                                     'tradeId_TradeRefNbr'),
                          'trade_type': 'amendment'}

         r1 = self.Get_Response_Message_From_MQ(**response_data)
         r1.validate_xml_message()

         self.log.info('Step 2: PartyB : Submits  PTE on FX trade with all field details matching to PTE trade submitted by PartyA ')
         self.log.info('Expected Result: PTE Trade should be submitted successfully')
         a2 = self.Submit_Amendment_Trade_To_MQ(a1, self.Get_Trade_Ref_Number(c2), self.Get_Match_id(c2), switch_party=True)

         self.log.info('Step 3: PartyA : Verify that trade is in Confirmed state.')
         self.log.info('Expected Result: Trades should be in Confirmed state.')
         response_data = {'status': 'Confirmed',
                          'sendTo': self.Get_Value_From_Message(a1, 'SentBy'),
                          'amendment_assertedEvent_tradeId_TradeRefNbr': self.Get_Value_From_Message(a1,
                                                                                                     'tradeId_TradeRefNbr'),
                          'amendment_proposedMatch_tradeId_TradeRefNbr': self.Get_Value_From_Message(a2,
                                                                                                     'tradeId_TradeRefNbr'),
                          'trade_type': 'amendment'}

         r2 = self.Get_Response_Message_From_MQ(**response_data)
         r2.validate_xml_message()

         self.log.info('Step 4: PartyB : Verify that trade is in Confirmed state.')
         self.log.info('Expected Result: Trades should be in Confirmed state.')
         response_data = {'status': 'Confirmed',
                          'sendTo': self.Get_Value_From_Message(a2, 'SentBy'),
                          'amendment_assertedEvent_tradeId_TradeRefNbr': self.Get_Value_From_Message(a2,
                                                                                                     'tradeId_TradeRefNbr'),
                          'amendment_proposedMatch_tradeId_TradeRefNbr': self.Get_Value_From_Message(a1,
                                                                                                     'tradeId_TradeRefNbr'),
                          'trade_type': 'amendment'}

         r3 = self.Get_Response_Message_From_MQ(**response_data)
         r3.validate_xml_message()


@istest
@matching_data
class FXNonDeliverableAmendments(FunctionalLevelBase):
        trade_data = [

            {'tradeIndex': 'FxNDO_1',
            'tradeFile': os.path.join(base_dir, 'fxndo','py_FXNDOPTION_TRADE_New_A_To_MarkitSERV_Submit_American.xml')},

           {'tradeIndex': 'FxNDO_2',
           'tradeFile': os.path.join(base_dir, 'fxndo','py_FXNDOPTION_TRADE_New_A_To_MarkitSERV_Submit_European.xml')},

           {'tradeIndex': 'FxNDBarrier_1',
            'tradeFile': os.path.join(base_dir, 'fxndbarrier','py_FXNDBARRIEROPTION_TRADE_New_A_To_MarkitSERV_Submit_American.xml')},

            {'tradeIndex': 'FxNDBarrier_2',
            'tradeFile': os.path.join(base_dir, 'fxndbarrier','py_FXNDBARRIEROPTION_TRADE_New_A_To_MarkitSERV_Submit_European.xml')},
]

        trade_updates = [
         {'dataIndex': 1, 'dataUpdates': {'Settlement Currency': 'EUR'}},
         {'dataIndex': 2, 'dataUpdates': {'Settlement Rate Option for Reference Currency': 'EUR3'}},
         {'dataIndex': 3, 'dataUpdates': {'Valuation Date': '2011-01-01','Valuation Date 2': '2011-01-01'}},
         {'dataIndex': 4, 'dataUpdates':{'Valuation Date Business Center': 'HKHK' ,'Valuation Date 2 Business Center': 'HKHK'}},
         {'dataIndex': 5, 'dataUpdates': {'Valuation Date Business Day Convention': 'NEAREST','Valuation Date 2 Business Day Convention': 'NEAREST'}},
         {'dataIndex': 6, 'dataUpdates': {'Settlement Rate Option for Settlement Currency': 'EUR3'}},

                    ]

        combined_ = DataCombinations(trade_data, trade_updates)

        def __init__(self):
            super(FXNonDeliverableAmendments, self).__init__()

        @istest
        @test_level('Functional')
        @epic(['MCPD-556'])
        @story(['MCPD-559'])
        @system_type('Matching')
        @system_workflow('Matching')
        @system_function('PTE: Amendment')
        @submission('MQ')
        @log_per_test
        @timed
        @data(*combined_.combinations)
        def PTE_AmendmentNonDeliverableMatchingFields_MQ(self, data_):
            """
            Party A submits an amendment to party B for all Non Deliverable fields that are matching

            Pre-Requisites:
            a) User should be able to access MQ
            b) User should have MQ details for submission
            c) Confirmed trade with FpMl
            """

            self.log.info('Step 1: PartyA: Submits Amendment with fee on confirmed FX trade to PartyB for below generic fields:'
                        'SRO Reference Currency, Fixing Date 1 , Fixing Date 2, Fixing Business Center 1,Fixing Business Center 2, Settlement Currency ,Cross CCY SRO , Valuation Date Business Day Convention 1')
            t1, t2, c1, c2 = self.Submit_Confirmed_New_Trade(data_['tradeFile'])
            a1 = self.Submit_Amendment_Trade_To_MQ(t1,self.Get_Trade_Ref_Number(c1) ,self.Get_Match_id(c1), updates=data_['dataUpdates'])

            self.log.info('Expected Result: Amendment on confirmed FX  trade should be submitted successfully and trade goes in Unconfirmed status')
            response_data = {'status': 'Unconfirmed',
                             'sendTo': self.Get_Value_From_Message(a1, 'SentBy'),
                             'amendment_assertedEvent_tradeId_TradeRefNbr': self.Get_Value_From_Message(a1,
                                                                                                        'tradeId_TradeRefNbr'),
                             'trade_type': 'amendment'}

            r1 = self.Get_Response_Message_From_MQ(**response_data)
            r1.validate_xml_message()

            self.log.info('Step 2: PartyB : Submits  PTE on FX trade with all field details matching to PTE trade submitted by PartyA ')
            self.log.info('Expected Result: PTE Trade should be submitted successfully')
            a2 = self.Submit_Amendment_Trade_To_MQ(a1, self.Get_Trade_Ref_Number(c2), self.Get_Match_id(c2), switch_party=True)

            self.log.info('Step 3: PartyA : Verify that trade is in Confirmed state.')
            self.log.info('Expected Result: Trades should be in Confirmed state.')
            response_data = {'status': 'Confirmed',
                             'sendTo': self.Get_Value_From_Message(a1, 'SentBy'),
                             'amendment_assertedEvent_tradeId_TradeRefNbr': self.Get_Value_From_Message(a1,
                                                                                                        'tradeId_TradeRefNbr'),
                             'amendment_proposedMatch_tradeId_TradeRefNbr': self.Get_Value_From_Message(a2,
                                                                                                        'tradeId_TradeRefNbr'),
                             'trade_type': 'amendment'}
            r2 = self.Get_Response_Message_From_MQ(**response_data)
            r2.validate_xml_message()

            self.log.info('Step 4: PartyB : Verify that trade is in Confirmed state.')
            self.log.info('Expected Result: Trades should be in Confirmed state.')
            response_data = {'status': 'Confirmed',
                             'sendTo': self.Get_Value_From_Message(a2, 'SentBy'),
                             'amendment_assertedEvent_tradeId_TradeRefNbr': self.Get_Value_From_Message(a2,
                                                                                                        'tradeId_TradeRefNbr'),
                             'amendment_proposedMatch_tradeId_TradeRefNbr': self.Get_Value_From_Message(a1,
                                                                                                        'tradeId_TradeRefNbr'),
                             'trade_type': 'amendment'}

            r3 = self.Get_Response_Message_From_MQ(**response_data)
            r3.validate_xml_message()


@istest
@matching_data
class FXNonDeliverableForwardAmendments(FunctionalLevelBase):
            trade_data = [

                {'tradeIndex': 'FxNDForward_1',
                 'tradeFile': os.path.join(base_dir, 'fxndf', 'py_FXNDF_TRADE_Submit_CrossCurrency.xml')},
            ]

            trade_updates = [

                {'dataIndex': 1, 'dataUpdates': {'Settlement Currency': 'EUR'}},
                {'dataIndex': 2, 'dataUpdates': {'Settlement Rate Option for Reference Currency': 'EUR3'}},
                {'dataIndex': 3, 'dataUpdates': {'Valuation Date': '2011-01-01', 'Valuation Date 2': '2011-01-01'}},
                {'dataIndex': 4, 'dataUpdates': {'Valuation Date Business Center': 'USNY' ,'Valuation Date 2 Business Center': 'USNY'}},
                {'dataIndex': 5, 'dataUpdates': {'Valuation Date Business Day Convention': 'NEAREST','Valuation Date 2 Business Day Convention': 'NEAREST'}},
            ]

            combined_ = DataCombinations(trade_data, trade_updates)

            def __init__(self):
                super(FXNonDeliverableForwardAmendments, self).__init__()

            @istest
            @test_level('Functional')
            @epic(['MCPD-556'])
            @story(['MCPD-559'])
            @system_type('Matching')
            @system_workflow('Matching')
            @system_function('PTE: Amendment')
            @submission('MQ')
            @log_per_test
            @timed
            @data(*combined_.combinations)
            def PTE_AmendmentNonDeliverableForwardFields_MQ(self, data_):
                """
                Party A submits an amendment to party B for all Non Deliverable Forward fields that are matching

                Pre-Requisites:
                a) User should be able to access MQ
                b) User should have MQ details for submission
                c) Confirmed trade with FpMl
                """

                self.log.info(
                    'Step 1: PartyA: Submits Amendment with fee on confirmed FX trade to PartyB for below generic fields:'
                    'SettlementCurrency,SRO , Fixing Date , Fixing Business Center , Fixing Buisness Day Convention')

                t1, t2, c1, c2 = self.Submit_Confirmed_New_Trade(data_['tradeFile'])
                a1 = self.Submit_Amendment_Trade_To_MQ(t1,self.Get_Trade_Ref_Number(c1) , self.Get_Match_id(c1),updates=data_['dataUpdates'])

                self.log.info('Expected Result: Amendment on confirmed FX  trade should be submitted successfully and trade goes in Unconfirmed status')
                response_data = {'status': 'Unconfirmed',
                                 'sendTo': self.Get_Value_From_Message(a1, 'SentBy'),
                                 'amendment_assertedEvent_tradeId_TradeRefNbr': self.Get_Value_From_Message(a1,
                                                                                                            'tradeId_TradeRefNbr'),
                                 'trade_type': 'amendment'}

                r1 = self.Get_Response_Message_From_MQ(**response_data)


                self.log.info('Step 2: PartyB : Submits  PTE on FX trade with all field details matching to PTE trade submitted by PartyA ')
                self.log.info('Expected Result: PTE Trade should be submitted successfully')
                a2 = self.Submit_Amendment_Trade_To_MQ(a1,self.Get_Trade_Ref_Number(c2), self.Get_Match_id(c2), switch_party=True)

                self.log.info('Step 3: PartyA : Verify that trade is in Confirmed state.')
                self.log.info('Expected Result: Trades should be in Confirmed state.')
                response_data = {'status': 'Confirmed',
                                 'sendTo': self.Get_Value_From_Message(a1, 'SentBy'),
                                 'amendment_assertedEvent_tradeId_TradeRefNbr': self.Get_Value_From_Message(a1,
                                                                                                            'tradeId_TradeRefNbr'),
                                 'amendment_proposedMatch_tradeId_TradeRefNbr': self.Get_Value_From_Message(a2,
                                                                                                            'tradeId_TradeRefNbr'),
                                 'trade_type': 'amendment'}

                r2 = self.Get_Response_Message_From_MQ(**response_data)


                self.log.info('Step 4: PartyB : Verify that trade is in Confirmed state.')
                self.log.info('Expected Result: Trades should be in Confirmed state.')
                response_data = {'status': 'Confirmed',
                                 'sendTo': self.Get_Value_From_Message(a2, 'SentBy'),
                                 'amendment_assertedEvent_tradeId_TradeRefNbr': self.Get_Value_From_Message(a2,
                                                                                                            'tradeId_TradeRefNbr'),
                                 'amendment_proposedMatch_tradeId_TradeRefNbr': self.Get_Value_From_Message(a1,
                                                                                                            'tradeId_TradeRefNbr'),
                                 'trade_type': 'amendment'}

                r3 = self.Get_Response_Message_From_MQ(**response_data)




#TODO : ADD cases for PB/CB once this functionality is available in future sprints


#TODO : Add cases that other parties can be added apart from one involved in trade which was not allowed earlier for amendments MCPC-292



