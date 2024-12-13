import os
from ddt import data
from core.test_decorators import test_level, timed, log_per_test
from nose.tools import istest
from platform_unification.common.base import FunctionalLevelBase
from platform_unification.common.matching_tools import matching_data, DataCombinations, generate_deal_rate
from platform_unification.common.pu_test_decorators import (story, epic, system_type, system_function, submission,
                                                            system_workflow, transaction_lifecycle, responses, debug,
                                                            jira_issue, disabled, scenario_type)
from platform_unification.common.env_config import env_config


base_dir = os.path.join(env_config.trade_msg_base_path, 'fx')


@istest
@matching_data
class ErrorTransitions(FunctionalLevelBase):
    trade_data_business_error = [
        {'tradeIndex': 'FxSpot_1',
         'tradeFile': os.path.join(base_dir, 'fxspot', 'py_FXSPOT_TRADE_New_A_To_MarkitSERV_Submit.xml')},
        {'tradeIndex': 'FxForward_1',
         'tradeFile': os.path.join(base_dir, 'fxforward', 'py_FXFORWARD_TRADE_New_A_To_MarkitSERV_Submit.xml')},
        {'tradeIndex': 'FxNDForward_1',
         'tradeFile': os.path.join(base_dir, 'fxndf', 'py_FXNDF_TRADE_New_A_To_MarkitSERV_Submit.xml')},
    ]

    trade_updates_business_error_0 = [
        {'dataIndex': 1, 'dataUpdates': {}
         }
    ]

    trade_updates_business_error_1 = [
        {'dataIndex': 1, 'dataUpdates': {'Currency 1': 'ABC'},
         'error_details': [
                {
                    u'code': u'2A002',
                    u'message': u'Currency1 failed field validation',
                    u'detail': u'Currency1 failed field validation',
                    u'normalisedField': u'Currency1'
                }, {
                    u'code': u'2A002',
                    u'message': u'ReferenceCurrency failed field validation',
                    u'detail': u'ReferenceCurrency failed field validation',
                    u'normalisedField': u'ReferenceCurrency'
                }
            ]},
        {'dataIndex': 2, 'dataUpdates': {'Currency 2': 'XYZ'},
         'error_details': [
                {
                    u'code': u'2A002',
                    u'message': u'Currency2 failed field validation',
                    u'detail': u'Currency2 failed field validation',
                    u'normalisedField': u'Currency2'
                }, {
                    u"code" : u"2A002",
                    u"message" : u"BaseCurrency failed field validation",
                    u"detail" : u"BaseCurrency failed field validation",
                    u"normalisedField" : u"BaseCurrency"}
            ]}
    ]

    trade_updates_business_error_2 = [
        {'dataIndex': 1, 'dataUpdates': {'Currency 1': 'ABC', 'Currency 2': 'XYZ'},
         'error_details': [
                {
                    u'code': u'2A002',
                    u'message': u'Currency1 failed field validation',
                    u'detail': u'Currency1 failed field validation',
                    u'normalisedField': u'Currency1'
                },
                {
                    u"code" : u"2A002",
                    u"message" : u"Currency2 failed field validation",
                    u"detail" : u"Currency2 failed field validation",
                    u"normalisedField" : u"Currency2"
                },
                {
                    u"code" : u"2A002",
                    u"message" : u"BaseCurrency failed field validation",
                    u"detail" : u"BaseCurrency failed field validation",
                    u"normalisedField" : u"BaseCurrency"
                },
                {
                    u'code': u'2A002',
                    u'message': u'ReferenceCurrency failed field validation',
                    u'detail': u'ReferenceCurrency failed field validation',
                    u'normalisedField': u'ReferenceCurrency'
                }
            ]}]

    combinedError0_ = DataCombinations(trade_data_business_error, trade_updates_business_error_0)
    combinedError1_ = DataCombinations(trade_data_business_error, trade_updates_business_error_1)
    combinedError2_ = DataCombinations(trade_data_business_error, trade_updates_business_error_2)

    def __init__(self):
        super(ErrorTransitions, self).__init__()


    @istest
    @epic(['MCPD-75'])
    @story(['MCPD-650'])
    @test_level('Functional')
    @system_type('Matching')
    @system_workflow('Matching')
    @system_function('Bilateral Trade')
    @scenario_type(['Negative'])
    @transaction_lifecycle('New')
    @submission('MQ')
    @log_per_test
    @timed
    @data(*combinedError1_.combinations)
    def NT_NewError_MQ(self, data_):
        """
        Party should be able to submit and confirm the matching trades via MQ.
        Pre-Requisites:
        a) User should be able to access MQ
        b) User should have MQ details for submission
        c) Initial trade FpML required for submission is available
        """
        self.log.info('Step 1: Party A: Submit a new trade T1 with business errors via MQ from Party A')
        t1 = self.Submit_New_Trade_To_MQ(data_['tradeFile'], data_['dataUpdates'])

        self.log.info('Expected Result: Trade is submitted successfully')
        # TODO: Verify trade made it into system

        self.log.info('Step 2: Party A: Check the trade status')
        self.log.info('Expected Result: The trade status should be Error')
        m_id = self.Get_Value_From_Message(t1, 'Trade Reference')
        response_data = {'Reason Code':      '3A002',
                         'Description':      'Unable to handle the request Trade Event : Trade with ID : {0}'.format(m_id)}
        r1 = self.Get_Error_Response_From_MQ(**response_data)
        if 'error_details' in data_:
            self.Verify_JSON_Error_Details(r1, expected_error=data_['error_details'])
        self.log.info('Test Complete')


    @istest
    @epic(['MCPD-75'])
    @story(['MCPD-650'])
    @test_level('Functional')
    @system_type('Matching')
    @system_workflow('Matching')
    @system_function('Bilateral Trade')
    @transaction_lifecycle('Modify')
    @submission('MQ')
    @log_per_test
    @timed
    @data(*combinedError2_.combinations)
    def NT_NewErrorModifyError_MQ(self, data_):
        """
        Party should be able to submit and confirm the matching trades via MQ.
        Pre-Requisites:
        a) User should be able to access MQ
        b) User should have MQ details for submission
        c) Initial trade FpML required for submission is available
        """
        self.log.info('Step 1: Party A: Submit a new trade T1 with business errors via MQ')
        t1 = self.Submit_New_Trade_To_MQ(data_['tradeFile'], data_['dataUpdates'])

        self.log.info('Expected Result: Trade is submitted successfully')
        # TODO: Verify trade made it into system

        self.log.info('Step 2: Party A: Check the trade status')
        self.log.info('Expected Result: The trade status should be Error')
        m_id = self.Get_Value_From_Message(t1, 'Trade Reference')
        response_data = {'Reason Code':      '3A002',
                         'Description':      'Unable to handle the request Trade Event : Trade with ID : {0}'.format(m_id)}
        r1 = self.Get_Error_Response_From_MQ(**response_data)
        if 'error_details' in data_:
            self.Verify_JSON_Error_Details(r1, expected_error=data_['error_details'])

        self.log.info('Step 3: Party A: Modify the trade T1, correct some of the business errors (but not all) and submit the trade T1 again')
        self.log.info('Expected Result: Trade is submitted successfully')
        modifications = {'Currency 1': 'USD'}
        t2 = self.Submit_Modified_Trade_To_MQ(t1, modifications)

        self.log.info('Step 4: Party A: Check the trade status')
        self.log.info('Expected Result: The trade status should be Error')
        m_id = self.Get_Value_From_Message(t2, 'Trade Reference')
        response_data = {'Reason Code':      '3A002',
                         'Description':      'Unable to handle the request Trade Event : Trade with ID : {0}'.format(m_id)}
        r2 = self.Get_Error_Response_From_MQ(**response_data)
        data_['error_details'] = [{
                    u"code" : u"2A002",
                    u"message" : u"Currency2 failed field validation",
                    u"detail" : u"Currency2 failed field validation",
                    u"normalisedField" : u"Currency2"
                },
                {
                    u"code" : u"2A002",
                    u"message" : u"BaseCurrency failed field validation",
                    u"detail" : u"BaseCurrency failed field validation",
                    u"normalisedField" : u"BaseCurrency"
                }]
        if 'error_details' in data_:
            self.Verify_JSON_Error_Details(r2, expected_error=data_['error_details'])
        self.log.info('Test Complete')

    @disabled
    @istest
    @jira_issue('MCPD-1168')
    @epic(['MCPD-75'])
    @story(['MCPD-650'])
    @test_level('Functional')
    @system_type('Matching')
    @system_workflow('Matching')
    @system_function('Bilateral Trade')
    @transaction_lifecycle('Cancel')
    @submission('MQ')
    @log_per_test
    @timed
    @data(*combinedError2_.combinations)
    def NT_NewErrorModifyCancel_MQ(self, data_):
        """
        *******************Bug('MCPD-1168')************************
        Party should be able to submit and confirm the matching trades via MQ.
        Pre-Requisites:
        a) User should be able to access MQ
        b) User should have MQ details for submission
        c) Initial trade FpML required for submission is available
        """
        self.log.info('Step 1: Party A: Submit a new trade T1 with business errors via MQ')
        t1 = self.Submit_New_Trade_To_MQ(data_['tradeFile'], data_['dataUpdates'])

        self.log.info('Expected Result: Trade is submitted successfully')
        # TODO: Verify trade made it into system

        self.log.info('Step 2: Party A: Check the trade status')
        self.log.info('Expected Result: The trade status should be Error')
        m_id = self.Get_Value_From_Message(t1, 'Trade Reference')
        response_data = {'Reason Code':      '3A002',
                         'Description':      'Unable to handle the request Trade Event : Trade with ID : {0}'.format(m_id)}
        r1 = self.Get_Error_Response_From_MQ(**response_data)
        if 'error_details' in data_:
            self.Verify_JSON_Error_Details(r1, expected_error=data_['error_details'])

        self.log.info('Step 3: Party A: Modify the trade T1, correct some of the business errors (but not all) and submit the trade T1 again')
        self.log.info('Expected Result: Trade is submitted successfully')
        modifications = {'Currency 1': 'USD'}
        t2 = self.Submit_Modified_Trade_To_MQ(t1, modifications)

        self.log.info('Step 4: Party A: Check the trade status')
        self.log.info('Expected Result: The trade status should be Error')
        m_id = self.Get_Value_From_Message(t2, 'Trade Reference')
        response_data = {'Reason Code':      '3A002',
                         'Description':      'Unable to handle the request Trade Event : Trade with ID : {0}'.format(m_id)}
        r2 = self.Get_Error_Response_From_MQ(**response_data)
        data_['error_details'] = [{
                    u"code" : u"2A002",
                    u"message" : u"Currency2 failed field validation",
                    u"detail" : u"Currency2 failed field validation",
                    u"normalisedField" : u"Currency2"
                },
                {
                    u"code" : u"2A002",
                    u"message" : u"BaseCurrency failed field validation",
                    u"detail" : u"BaseCurrency failed field validation",
                    u"normalisedField" : u"BaseCurrency"
                }]
        if 'error_details' in data_:
            self.Verify_JSON_Error_Details(r2, expected_error=data_['error_details'])

        self.log.info('Step 5: Party A: Submit cancellation')
        self.log.info('Expected Result: Cancellation is submitted successfully')
        t3 = self.Submit_Cancelled_Trade_To_MQ(t2)

        self.log.info('Step 6: Party A: Verify cancellation is confirmed and trade state is updated to Cancelled')
        self.log.info('Expected Result: Trade state is Cancelled')
        response_data = {'status':              'Cancelled',
                         'sendTo':              self.Get_Value_From_Message(t3, 'SentBy'),
                         'tradeId_TradeRefNbr': self.Get_Value_From_Message(t3, 'tradeId_TradeRefNbr')}
        r3 = self.Get_Response_Message_From_MQ(**response_data)
        self.log.info('Test Complete')


    @istest
    @epic(['MCPD-75'])
    @story(['MCPD-650'])
    @test_level('Functional')
    @system_type('Matching')
    @system_workflow('Matching')
    @system_function('Bilateral Trade')
    @transaction_lifecycle('Modify')
    @submission('MQ')
    @log_per_test
    @timed
    @data(*combinedError1_.combinations)
    def NT_NewErrorModifyMatch_MQ(self, data_):
        """
        Party should be able to submit and confirm the matching trades via MQ.
        Pre-Requisites:
        a) User should be able to access MQ
        b) User should have MQ details for submission
        c) Initial trade FpML required for submission is available
        """
        self.log.info('Step 1: Party A: Submit a new trade T1 with business errors via MQ')
        t1 = self.Submit_New_Trade_To_MQ(data_['tradeFile'], data_['dataUpdates'])

        self.log.info('Expected Result: Trade is submitted successfully')
        # TODO: Verify trade made it into system

        self.log.info('Step 2: Party A: Check the trade status')
        self.log.info('Expected Result: The trade status should be Error')
        m_id = self.Get_Value_From_Message(t1, 'Trade Reference')
        response_data = {'Reason Code':      '3A002',
                         'Description':      'Unable to handle the request Trade Event : Trade with ID : {0}'.format(m_id)}
        r1 = self.Get_Error_Response_From_MQ(**response_data)
        if 'error_details' in data_:
            self.Verify_JSON_Error_Details(r1, expected_error=data_['error_details'])

        self.log.info('Step 3: Party B: Submit a matching new trade T2 via MQ')
        self.log.info('Expected Result: Trade is submitted successfully')
        data_['dataUpdates'] = {'Currency 1': 'USD', 'Currency 2': 'GBP'}
        t2 = self.Submit_New_Trade_To_MQ(t1, data_['dataUpdates'], switch_party_=True)

        self.log.info('Step 4: Party B: Check the trade state is Unconfirmed when no match exists')
        self.log.info('Expected Result: Trade state is Unconfirmed')
        response_data = {'status':                   'Unconfirmed',
                         'sendTo':                   self.Get_Value_From_Message(t2, 'SentBy'),
                         'tradeId_TradeRefNbr':      self.Get_Value_From_Message(t2, 'tradeId_TradeRefNbr')}
        r2 = self.Get_Response_Message_From_MQ(**response_data)

        self.log.info('Step 5: Party A: Modify the trade T1, correct all the business errors and submit it via MQ from Party A')
        self.log.info('Expected Result: Trade is submitted successfully')
        modifications = {'Currency 1': 'USD',
                         'Currency 2': 'GBP'}
        t3 = self.Submit_Modified_Trade_To_MQ(t1, modifications)

        self.log.info('Step 6: Party A: Check that when a match is found in match pool for modified trade by Party A confirmed trade status is displayed')
        self.log.info('Expected Result: Trades are Automatched')
        response_data = {'status':                            'Confirmed',
                         'sendTo':                            self.Get_Value_From_Message(t2, 'SentBy'),
                         'assertedEvent_tradeId_TradeRefNbr': self.Get_Value_From_Message(t2, 'tradeId_TradeRefNbr'),
                         'proposedMatch_tradeId_TradeRefNbr': self.Get_Value_From_Message(t3, 'tradeId_TradeRefNbr')}
        r3 = self.Get_Response_Message_From_MQ(**response_data)

        response_data = {'status':                            'Confirmed',
                         'sendTo':                            self.Get_Value_From_Message(t3, 'SentBy'),
                         'assertedEvent_tradeId_TradeRefNbr': self.Get_Value_From_Message(t3, 'tradeId_TradeRefNbr'),
                         'proposedMatch_tradeId_TradeRefNbr': self.Get_Value_From_Message(t2, 'tradeId_TradeRefNbr')}
        r4 = self.Get_Response_Message_From_MQ(**response_data)
        self.log.info('Test Complete')

    @disabled
    @istest
    @jira_issue('MCPD-1188')
    @epic(['MCPD-75'])
    @story(['MCPD-650'])
    @test_level('Functional')
    @system_type('Matching')
    @system_workflow('Matching')
    @system_function('Bilateral Trade')
    @transaction_lifecycle('Modify')
    @submission('MQ')
    @log_per_test
    @timed
    @data(*combinedError0_.combinations)
    def NT_NewModifyErrorMatch_MQ(self, data_):
        """
        Party should be able to submit and confirm the matching trades via MQ.
        Pre-Requisites:
        a) User should be able to access MQ
        b) User should have MQ details for submission
        c) Initial trade FpML required for submission is available
        """
        self.log.info('Step 1: Party A: Submit a new trade T1 via MQ')
        t1 = self.Submit_New_Trade_To_MQ(data_['tradeFile'], data_['dataUpdates'])

        self.log.info('Expected Result: Trade is submitted successfully')
        # TODO: Verify trade made it into system

        self.log.info('Step 2: Party A: Check the trade gets updated to Unconfirmed when no match exists')
        self.log.info('Expected Result: Trade state is updated to Unconfirmed')
        response_data = {'status':      'Unconfirmed',
                         'sendTo':      self.Get_Value_From_Message(t1, 'SentBy'),
                         'tradeId_TradeRefNbr': self.Get_Value_From_Message(t1, 'tradeId_TradeRefNbr')}
        r1 = self.Get_Response_Message_From_MQ(**response_data)

        self.log.info('Step 3: Party A: Modify the trade T1 to now contain some business errors and submit again via MQ')
        self.log.info('Expected Result: Trade is submitted')
        modifications = {'Currency 1': 'ABC',
                         'Currency 2': 'XYZ'}
        t2 = self.Submit_Modified_Trade_To_MQ(t1, modifications)

        self.log.info('Step 4: Party A: Check the trade status')
        self.log.info('Expected Result: The trade status should be Error')
        m_id = self.Get_Value_From_Message(t2, 'Trade Reference')
        data_['error_details'] = [{
                    u'code': u'2A002',
                    u'message': u'Currency1 failed field validation',
                    u'detail': u'Currency1 failed field validation',
                    u'normalisedField': u'Currency1'
                },
                {
                    u"code" : u"2A002",
                    u"message" : u"Currency2 failed field validation",
                    u"detail" : u"Currency2 failed field validation",
                    u"normalisedField" : u"Currency2"
                },
                {
                    u"code" : u"2A002",
                    u"message" : u"BaseCurrency failed field validation",
                    u"detail" : u"BaseCurrency failed field validation",
                    u"normalisedField" : u"BaseCurrency"
                },
                {
                    u'code': u'2A002',
                    u'message': u'ReferenceCurrency failed field validation',
                    u'detail': u'ReferenceCurrency failed field validation',
                    u'normalisedField': u'ReferenceCurrency'
                }]
        response_data = {'Reason Code':      '3A002',
                         'Description':      'Unable to handle the request Trade Event : Trade with ID : {0}'.format(m_id)}
        r2 = self.Get_Error_Response_From_MQ(**response_data)
        if 'error_details' in data_:
            self.Verify_JSON_Error_Details(r2, expected_error=data_['error_details'])

        self.log.info('Step 5: Party A: Modify the trade T1, correct all the business errors and submit via MQ')
        self.log.info('Expected Result: Trade is submitted successfully')
        modifications = {'Currency 1': 'GBP',
                         'Currency 2': 'USD',
                         'isCorrection': 'false'}
        t3 = self.Submit_Modified_Trade_To_MQ(t2, modifications)

        self.log.info('Step 6: Party B: Submit a matching new trade T2 via MQ')
        self.log.info('Expected Result: Trade is submitted successfully')
        t4 = self.Submit_New_Trade_To_MQ(t3, switch_party_=True)

        self.log.info('Step 7: Party B: Verify a match is found from the match pool and trade state changes to Confirmed')
        self.log.info('Expected Result: Trade state is Confirmed')
        response_data = {'status':                            'Confirmed',
                         'sendTo':                            self.Get_Value_From_Message(t4, 'SentBy'),
                         'assertedEvent_tradeId_TradeRefNbr': self.Get_Value_From_Message(t4, 'tradeId_TradeRefNbr'),
                         'proposedMatch_tradeId_TradeRefNbr': self.Get_Value_From_Message(t3, 'tradeId_TradeRefNbr')}
        r3 = self.Get_Response_Message_From_MQ(**response_data)

        response_data = {'status':                            'Confirmed',
                         'sendTo':                            self.Get_Value_From_Message(t3, 'SentBy'),
                         'assertedEvent_tradeId_TradeRefNbr': self.Get_Value_From_Message(t3, 'tradeId_TradeRefNbr'),
                         'proposedMatch_tradeId_TradeRefNbr': self.Get_Value_From_Message(t4, 'tradeId_TradeRefNbr')}
        r4 = self.Get_Response_Message_From_MQ(**response_data)
        self.log.info('Test Complete')