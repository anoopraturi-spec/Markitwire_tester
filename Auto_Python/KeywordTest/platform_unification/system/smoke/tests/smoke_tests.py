import os
from ddt import data
from core.test_decorators import test_level, timed, log_per_test
from core.utils import assertEqual
from nose.tools import istest
from platform_unification.common.base import FunctionalLevelBase
from platform_unification.common.matching_tools import matching_data, DataCombinations
from platform_unification.common.pu_test_decorators import (story, epic, system_type, system_function, submission,
                                                            system_workflow, debug, disabled,smoke)
from platform_unification.common.env_config import env_config
from platform_unification.trade_messages.trade_messages import (unique_trade_rate,
                                                                get_value_from_confirmationexception_cause)


base_dir = os.path.join(env_config.trade_msg_base_path, 'fx')


@istest
@matching_data
class SubmitTradeandCheckStatus(FunctionalLevelBase):
    trade_data = [
        {'tradeIndex': 'FXOption_2',
         'tradeFile': os.path.join(base_dir, 'fxoption', 'py_FXOPTION_TRADE_New_A_To_MarkitSERV_Submit_American.xml')},
        {'tradeIndex': 'FXBarrier_1',
         'tradeFile': os.path.join(base_dir, 'fxbarrier', 'py_FXBARRIEROPTION_TRADE_New_A_To_MarkitSERV_Submit_American.xml')},
        {'tradeIndex': 'FXNDF_XCCY_1',
         'tradeFile': os.path.join(base_dir, 'fxndf', 'py_FXNDF_TRADE_Submit_CrossCurrency.xml')},
        {'tradeIndex': 'FXDigitalOption_2',
         'tradeFile': os.path.join(base_dir, 'fxdigital',
                                   'py_FXDIGITALOPTION_TRADE_New_A_To_MarkitSERV_Submit_European.xml')},
    ]

    trade_updates = [
        {'dataIndex': 1, 'dataUpdates': {}},
    ]

    combined_ = DataCombinations(trade_data, trade_updates)

    def __init__(self):
        super(SubmitTradeandCheckStatus, self).__init__()

    @istest
    @test_level('Smoke')
    @smoke()
    @epic(['MCPD-41'])
    @system_type('Matching')
    @system_workflow('Matching')
    @system_function('Bilateral Trade')
    @submission('MQ')
    @log_per_test
    @timed
    @data(*combined_.combinations)
    def NT_CheckTradestatus_D2D_MQ(self, data_):
        """
        Verify target status (confirmed) for a Unconfirmed and Alleged trade available and match found for that trade from Match pool

        Pre-Requisites:
        a) User should be able to access MQ
        b) User should have MQ details for submission
        c) A new trade is available for submission
        """
        self.log.info('Step 1: Submit a new trade via MQ from Party A a) Ensure the new trade creates an unconfirmed message for which no match exists')
        t1 = self.Submit_New_Trade_To_MQ(data_['tradeFile'], data_['dataUpdates'])
        response_data = {'status':      'Unconfirmed',
                         'sendTo':      self.Get_Value_From_Message(t1, 'SentBy'),
                         'tradeId_TradeRefNbr': self.Get_Value_From_Message(t1, 'tradeId_TradeRefNbr')}
        r1 = self.Get_Response_Message_From_MQ(**response_data)

        self.log.info('Step 2: PartyB: Search the Alleged trade for above submitted trade by PartyA')
        self.log.info('Expected Result: PartyB should be able to search the Alleged trade')
        response_data = {'status':              'Alleged',
                         'sendTo':              self.Get_Value_From_Message(t1, 'SendTo'),
                         'tradeId_TradeRefNbr': self.Get_Value_From_Message(t1, 'tradeId_TradeRefNbr')}
        r2 = self.Get_Response_Message_From_MQ(**response_data)

        self.log.info('Step 3: Check for the trade submitted by Party A for which matching trade exists from Party B(Match pool) status is displayed as confirmed')
        t2 = self.Submit_New_Trade_To_MQ(t1, switch_party_=True)

        self.log.info('Step 4: Check trade details are updated like status details')
        self.log.info('Expected Result: confirmed message status is displayed to Party A and Party B')
        response_data = {'status':                            'Confirmed',
                         'sendTo':                            self.Get_Value_From_Message(t1, 'SentBy'),
                         'assertedEvent_tradeId_TradeRefNbr': self.Get_Value_From_Message(t1, 'tradeId_TradeRefNbr'),
                         'proposedMatch_tradeId_TradeRefNbr': self.Get_Value_From_Message(t2, 'tradeId_TradeRefNbr'),}
        r3 = self.Get_Response_Message_From_MQ(**response_data)

        response_data = {'status':                            'Confirmed',
                         'sendTo':                            self.Get_Value_From_Message(t2, 'SentBy'),
                         'assertedEvent_tradeId_TradeRefNbr': self.Get_Value_From_Message(t2, 'tradeId_TradeRefNbr'),
                         'proposedMatch_tradeId_TradeRefNbr': self.Get_Value_From_Message(t1, 'tradeId_TradeRefNbr')}
        r4 = self.Get_Response_Message_From_MQ(**response_data)

        self.log.info('Trade details are updated')

        self.log.info('Step 5: Check that Trade is linked to matching allege trade by a common Match ID')
        self.log.info('Expected Result: Match ID assigned to matching trades')
        assertEqual(self.Get_Value_From_Message(r3, 'assertedEvent_tradeId_MatchID'),
                    self.Get_Value_From_Message(r4, 'assertedEvent_tradeId_MatchID'))
        self.log.info('Test Complete')


@istest
@matching_data
class SubmitTradeModifyandCheckStatus(FunctionalLevelBase):
    trade_data = [
        {'tradeIndex': 'FxOption_1',
         'tradeFile': os.path.join(base_dir, 'fxoption', 'py_FXOPTION_TRADE_New_A_To_MarkitSERV_Submit_European.xml')},
        {'tradeIndex': 'FXNDO_1',
         'tradeFile': os.path.join(base_dir, 'fxndo', 'py_FXNDOPTION_TRADE_New_A_To_MarkitSERV_Submit_European.xml')},
    ]

    trade_updates = [
        {'dataIndex': 1, 'dataUpdates': {}},
    ]

    combined_ = DataCombinations(trade_data, trade_updates)

    def __init__(self):
        super(SubmitTradeModifyandCheckStatus, self).__init__()

    @istest
    @test_level('Smoke')
    @smoke()
    @epic(['MCPD-41'])
    @system_type('Matching')
    @system_workflow('Matching')
    @system_function('Bilateral Trade')
    @submission('MQ')
    @log_per_test
    @timed
    @data(*combined_.combinations)
    def NT_ModifyTradecheckstatus_D2D_MQ(self, data_):
        """
        Verify target status Confirmed and the updated modifications for a unconfirmed trade when modify action is
        received for that trade and match found

        Pre-Requisites:
        a) User should be able to access MQ
        b) User should have MQ details for submission
        c) A new  trade is available for submission
        """
        self.log.info('Step 1: Submit a new trade from Party A')
        t1 = self.Submit_New_Trade_To_MQ(data_['tradeFile'], data_['dataUpdates'])
        response_data = {'status':              'Unconfirmed',
                         'sendTo':              self.Get_Value_From_Message(t1, 'SentBy'),
                         'tradeId_TradeRefNbr': self.Get_Value_From_Message(t1, 'tradeId_TradeRefNbr')}
        r1 = self.Get_Response_Message_From_MQ(**response_data)
        self.Verify_Raw_Message_Persisted(t1)

        self.log.info('Step 2: Perform a Modify action for new unconfirmed trade available from PARTY A')
        rate = unique_trade_rate()
        modifications = {'Rate': rate}
        self.log.info('Expected Result: Modify Trade Submitted')
        t2 = self.Submit_Modified_Trade_To_MQ(t1, modifications)

        self.log.info('Step 3: Check that trade state gets updated to Unconfirmed again for party A when no match exists')
        self.log.info('Expected Result: State updated to Unconfirmed')
        response_data = {'status':              'Unconfirmed',
                         'sendTo':              self.Get_Value_From_Message(t2, 'SentBy'),
                         'tradeId_TradeRefNbr': self.Get_Value_From_Message(t2, 'tradeId_TradeRefNbr'),}
        r2 = self.Get_Response_Message_From_MQ(**response_data)
        assertEqual(rate, self.Get_Value_From_Message(r2, 'Rate'),
                    msg='Unconfirmed response does not contain expected Rate')

        self.log.info('Step 4: Check for the trade submitted by Party A for which matching trade exists from Party B(Match pool) status is displayed as confirmed')
        t3 = self.Submit_New_Trade_To_MQ(t2, switch_party_=True)

        self.log.info('Expected Result: confirmed message status is displayed to Party A and Party B')
        response_data = {'status':                            'Confirmed',
                         'sendTo':                            self.Get_Value_From_Message(t2, 'SentBy'),
                         'assertedEvent_tradeId_TradeRefNbr': self.Get_Value_From_Message(t2, 'tradeId_TradeRefNbr'),
                         'proposedMatch_tradeId_TradeRefNbr': self.Get_Value_From_Message(t3, 'tradeId_TradeRefNbr')}
        r3 = self.Get_Response_Message_From_MQ(**response_data)

        self.log.info('Step 5: Check trade details are updated like status details')
        self.log.info('Expected Result: Trades should be in Confirmed state.')
        response_data = {'status':                            'Confirmed',
                         'sendTo':                            self.Get_Value_From_Message(t3, 'SentBy'),
                         'assertedEvent_tradeId_TradeRefNbr': self.Get_Value_From_Message(t3, 'tradeId_TradeRefNbr'),
                         'proposedMatch_tradeId_TradeRefNbr': self.Get_Value_From_Message(t2, 'tradeId_TradeRefNbr')}
        r4 = self.Get_Response_Message_From_MQ(**response_data)

        self.log.info('Step 6: Check that Trade is linked to matching allege trade by a common Match ID')
        self.log.info('Expected Result: Trade details are updated')
        assertEqual(self.Get_Value_From_Message(r3, 'assertedEvent_tradeId_MatchID'),
                    self.Get_Value_From_Message(r4, 'assertedEvent_tradeId_MatchID'))
        self.log.info('Step 7: Check Confirmed message contain modification')
        self.log.info('Expected Result: Confirmed trades contain expected modification')
        assertEqual(self.Get_Value_From_Message(r3, 'assertedEvent_rate'), rate)
        assertEqual(self.Get_Value_From_Message(r3, 'proposedMatch_rate'), rate)
        assertEqual(self.Get_Value_From_Message(r4, 'assertedEvent_rate'), rate)
        assertEqual(self.Get_Value_From_Message(r4, 'proposedMatch_rate'), rate)
        self.log.info('Test Complete')


@istest
@matching_data
class SubmitTradeCancelandCheckStatus(FunctionalLevelBase):
    trade_data = [
        {'tradeIndex': 'FxForward_1',
         'tradeFile': os.path.join(base_dir, 'fxforward', 'py_FXFORWARD_TRADE_New_A_To_MarkitSERV_Submit.xml')},
        {'tradeIndex': 'FxNDForward_1',
         'tradeFile': os.path.join(base_dir, 'fxndf', 'py_FXNDF_TRADE_New_A_To_MarkitSERV_Submit.xml')},
        {'tradeIndex': 'FXNDO_1',
         'tradeFile': os.path.join(base_dir, 'fxndo', 'py_FXNDOPTION_TRADE_New_A_To_MarkitSERV_Submit_American.xml')},
        {'tradeIndex': 'FXDigitalOption_1',
         'tradeFile': os.path.join(base_dir, 'fxdigital', 'py_FXDIGITALOPTION_TRADE_New_A_To_MarkitSERV_Submit_American.xml')},
    ]

    trade_updates = [
        {'dataIndex': 1, 'dataUpdates': {}},
    ]

    combined_ = DataCombinations(trade_data, trade_updates)

    def __init__(self):
        super(SubmitTradeCancelandCheckStatus, self).__init__()

    @istest
    @test_level('Smoke')
    @smoke()
    @epic(['MCPD-41'])
    @system_type('Matching')
    @system_workflow('Matching')
    @system_function('Bilateral Trade')
    @submission('MQ')
    @log_per_test
    @timed
    @data(*combined_.combinations)
    def NT_CancelTradecheckstatus_D2D_MQ(self, data_):
        """
        Verify target status(cancelled) for a unconfirmed trade for which cancel Action is received

        Pre-Requisites:
        a) User should be able to access MQ
        b) User should have MQ details for submission
        c) A new Cancel trade is available for submission
        """
        self.log.info('Step 1: Submit a new trade from Party A')
        t1 = self.Submit_New_Trade_To_MQ(data_['tradeFile'], data_['dataUpdates'])

        self.log.info('Step 2: Check trade submitted by Party A creates a unconfirmed message')
        self.log.info('Expected Result: Unconfirmed message created and sent back to party A')
        response_data = {'status':              'Unconfirmed',
                         'sendTo':              self.Get_Value_From_Message(t1, 'SentBy'),
                         'tradeId_TradeRefNbr': self.Get_Value_From_Message(t1, 'tradeId_TradeRefNbr')}
        r1 = self.Get_Response_Message_From_MQ(**response_data)

        self.log.info('Step 3: Check that an alleged message is also created for PARTY B which is an exact copy of trade submitted by PARTY A')
        self.log.info('Expected Result: Alleged message created and sent back to Party B')
        response_data = {'status':              'Alleged',
                         'sendTo':              self.Get_Value_From_Message(t1, 'SendTo'),
                         'tradeId_TradeRefNbr': self.Get_Value_From_Message(t1, 'tradeId_TradeRefNbr')}
        r2 = self.Get_Response_Message_From_MQ(**response_data)
        self.log.info('Expected Result: Trade Submitted')

        self.log.info('Step 4: Perform a cancel action for new unconfirmed trade available from PARTY A')
        self.log.info('Expected Result: Cancel Trade Submitted')
        t2 = self.Submit_Cancelled_Trade_To_MQ(t1)

        self.log.info('Step 5: Check that trade state gets updated from Unconfirmed to cancelled for party A')
        self.log.info('Expected Result: State updated to cancelled')
        response_data = {'status':                            'Cancelled',
                         'sendTo':                            self.Get_Value_From_Message(t2, 'SentBy'),
                         'assertedEvent_tradeId_TradeRefNbr': self.Get_Value_From_Message(t2, 'tradeId_TradeRefNbr')}
        r3 = self.Get_Response_Message_From_MQ(**response_data)

        self.log.info('Step 6: Check that trade state gets updated from Alleged to cancelled alleged for party B')
        self.log.info('Expected Result: State updated to Cancelled Alleged')
        response_data = {'status':                            'Cancel-Alleged',
                         'sendTo':                            self.Get_Value_From_Message(t2, 'SendTo'),
                         'allegedEvent_tradeId_TradeRefNbr':  self.Get_Value_From_Message(t2, 'tradeId_TradeRefNbr')}
        r4 = self.Get_Response_Message_From_MQ(**response_data)
        self.log.info('Test Complete')


@istest
@matching_data
class SmokeErrorTransitions(FunctionalLevelBase):
    trade_data_business_error = [
         {'tradeIndex': 'FxBarrier_2',
          'tradeFile': os.path.join(base_dir, 'fxbarrier', 'py_FXBARRIEROPTION_TRADE_New_A_To_MarkitSERV_Submit_European.xml')},
         {'tradeIndex': 'FxNDBarrier_1',
          'tradeFile': os.path.join(base_dir, 'fxndbarrier', 'py_FXNDBARRIEROPTION_TRADE_New_A_To_MarkitSERV_Submit_American.xml')},
    ]

    trade_updates_business_error = [
        {'dataIndex': 'PutCurrencyInvalid',
         'dataUpdates': {'Put Currency Currency': 'XYZ'},
         'error_details': [
             {
                 u'code': u'2A002',
                 u'detail': u'PutCurrency failed field validation',
                 u'message': u'PutCurrency failed field validation',
                 u'normalisedField': u'PutCurrency'
             }
         ]
        }
    ]

    trade_updates_invalidxml_error = [
        {'dataIndex':   'PutAmount_Negative',
         'dataUpdates': {'Put Currency Amount': '-100'},
        }
    ]

    combinedError1_ = DataCombinations(trade_data_business_error, trade_updates_business_error)
    combinedInvalidXMLError_  = DataCombinations(trade_data_business_error, trade_updates_invalidxml_error)

    def __init__(self):
        super(SmokeErrorTransitions, self).__init__()

    @istest
    @smoke()
    @epic(['MCPD-41'])
    @test_level('Smoke')
    @system_type('Matching')
    @system_workflow('Matching')
    @system_function('Bilateral Trade')
    @submission('MQ')
    @log_per_test
    @timed
    @data(*combinedError1_.combinations)
    def NT_Error_BusinessError_MQ(self, data_):
        """
        Party should be able to submit and confirm the matching trades via MQ.
        Pre-Requisites:
        a) User should be able to access MQ
        b) User should have MQ details for submission
        c) Initial trade FpML required for submission is available
        """
        self.log.info('Step 1: Applying data update to trade and submitting via MQ')
        t1 = self.Submit_New_Trade_To_MQ(data_['tradeFile'], data_['dataUpdates'])
        m_id = self.Get_Value_From_Message(t1, 'Message Id')

        self.log.info('Expected Result: Error Message outputted')
        m_id = self.Get_Value_From_Message(t1, 'Message Id')
        response_data = {'Reason Code': 'RespGen01',
                         'Description': "ResponseGenerator recieved an Unknown State : 'ERROR'; expecting one of UNCONFIRMED, CONFIRMED, CANCELLED, ",
                         'inReplyTo':   m_id}
        r1 = self.Get_Error_Response_From_MQ(**response_data)
        # TODO: Exception cause is currently in JSON. When its in XML format then get value and compare
        #actual = get_value_from_confirmationexception_cause('Put Currency Amount', r1)
        #assert actual, data_['dataUpdates']['Put Currency Amount']
        self.log.info('Test Complete')

    @istest
    @smoke()
    @epic(['MCPD-41'])
    @test_level('Smoke')
    @system_type('Matching')
    @system_workflow('Matching')
    @system_function('Bilateral Trade')
    @submission('MQ')
    @log_per_test
    @timed
    @data(*combinedInvalidXMLError_.combinations)
    def NT_Error_InvalidXML_MQ(self, data_):
        """
        Party should be able to submit and confirm the matching trades via MQ.
        Pre-Requisites:
        a) User should be able to access MQ
        b) User should have MQ details for submission
        c) Initial trade FpML required for submission is available
        """
        self.log.info('Step 1: Applying data update to trade and submitting via MQ')
        t1 = self.Submit_New_Trade_To_MQ(data_['tradeFile'], data_['dataUpdates'])

        self.log.info('Expected Result: Error Message outputted')
        m_id = self.Get_Value_From_Message(t1, 'Message Id')
        response_data = {'Reason Code':      '2A001',
                         'Description':      'InvalidXmlError',
                         'CDATA Message Id': m_id}
        r1 = self.Get_Error_Response_From_MQ(**response_data)
        self.log.info('Test Complete')