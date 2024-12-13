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
class NotifyParties(FunctionalLevelBase):
    trade_data = [
         {'tradeIndex': 'FxOption_1',
          'tradeFile': os.path.join(base_dir, 'fxoption', 'py_FXOPTION_TRADE_New_A_To_MarkitSERV_Submit_European.xml')},
         {'tradeIndex': 'FxOption_2',
          'tradeFile': os.path.join(base_dir, 'fxoption', 'py_FXOPTION_TRADE_New_A_To_MarkitSERV_Submit_American.xml')},
         {'tradeIndex': 'FxNDO_1',
          'tradeFile': os.path.join(base_dir, 'fxndo', 'py_FXNDOPTION_TRADE_New_A_To_MarkitSERV_Submit_American.xml')},
         {'tradeIndex': 'FxNDO_2',
          'tradeFile': os.path.join(base_dir, 'fxndo', 'py_FXNDOPTION_TRADE_New_A_To_MarkitSERV_Submit_European.xml')},
         {'tradeIndex': 'FxBarrier_1',
          'tradeFile': os.path.join(base_dir, 'fxbarrier', 'py_FXBARRIEROPTION_TRADE_New_A_To_MarkitSERV_Submit_American.xml')},
         {'tradeIndex': 'FxBarrier_2',
          'tradeFile': os.path.join(base_dir, 'fxbarrier', 'py_FXBARRIEROPTION_TRADE_New_A_To_MarkitSERV_Submit_European.xml')},
         {'tradeIndex': 'FxNDBarrier_1',
          'tradeFile': os.path.join(base_dir, 'fxndbarrier', 'py_FXNDBARRIEROPTION_TRADE_New_A_To_MarkitSERV_Submit_American.xml')},
         {'tradeIndex': 'FxNDBarrier_2',
          'tradeFile': os.path.join(base_dir, 'fxndbarrier', 'py_FXNDBARRIEROPTION_TRADE_New_A_To_MarkitSERV_Submit_European.xml')},
         {'tradeIndex': 'FxDigital_1',
          'tradeFile': os.path.join(base_dir, 'fxdigital', 'py_FXDIGITALOPTION_TRADE_New_A_To_MarkitSERV_Submit_American.xml')},
         {'tradeIndex': 'FxDigital_2',
          'tradeFile': os.path.join(base_dir, 'fxdigital', 'py_FXDIGITALOPTION_TRADE_New_A_To_MarkitSERV_Submit_European.xml')},
         {'tradeIndex': 'FxSpot_1',
          'tradeFile': os.path.join(base_dir, 'fxspot', 'py_FXSPOT_TRADE_New_A_To_MarkitSERV_Submit.xml')},
        {'tradeIndex': 'FxForward_1',
         'tradeFile': os.path.join(base_dir, 'fxforward', 'py_FXFORWARD_TRADE_New_A_To_MarkitSERV_Submit.xml')},
        {'tradeIndex': 'FxNDForward_1',
         'tradeFile': os.path.join(base_dir, 'fxndf', 'py_FXNDF_TRADE_New_A_To_MarkitSERV_Submit.xml')},
    ]

    trade_updates = [{'dataIndex': 1, 'dataUpdates': {}}]

    combined_ = DataCombinations(trade_data, trade_updates)

    def __init__(self):
        super(NotifyParties, self).__init__()

    @istest
    @test_level('Functional')
    @epic(['MCPD-75'])
    @story(['MCPD-374', 'MCPD-618'])
    @system_type('Matching')
    @system_workflow('Matching')
    @system_function('Bilateral Trade')
    @responses('SubmitterVendor')
    @submission('MQ')
    @log_per_test
    @timed
    @data(*combined_.combinations)
    def NT_NotifyNewUncnf_D2D_MQ(self, data_):
        """
        Party A submits a trade T1

        Pre-Requisites:
        a) User should be able to access Output MQ
        b) User should have MQ details for message output
        c) Initial trade FpML is available for submission
        """
        self.log.info('Step 1: Submit a new trade via MQ from Party A')
        t1 = self.Submit_New_Trade_To_MQ(data_['tradeFile'])

        self.log.info('Expected Result: Trade Submitted')
        # TODO: Verify trade made it into system

        self.log.info('Step 2: Ensure that if no match is found for that trade, a notification is sent back to Party A with status unconfirmed')
        # TODO: Verify no match was found from pod logs

        self.log.info('Expected Result: Notification sent via MQ to party A')
        r1 = self.GetUnconfirmedMessage(t1)
        r1.validate_xml_message()
        r1.compare_xml_message(test_run_data=data_,  baselinePrefix='NT_unconfirmed')


    @istest
    @test_level('Functional')
    @epic(['MCPD-75'])
    @story(['MCPD-374', 'MCPD-618'])
    @system_type('Matching')
    @system_workflow('Matching')
    @system_function('Bilateral Trade')
    @responses('SubmitterVendor')
    @log_per_test
    @timed
    @data(*combined_.combinations)
    def NT_NotifyModifyUncnf_D2D_MQ(self, data_):
        """
        Party A submits a trade T1 and then modifies the trade which is yet to be matched and confirmed

        Pre-Requisites:
        a) User should be able to access Output MQ
        b) User should have MQ details for message output
        c) Initial trade FpML is available for submission
        """
        self.log.info('Step 1: Submit a new trade via MQ from Party A')
        t1 = self.Submit_New_Trade_To_MQ(data_['tradeFile'])

        self.log.info('Expected Result: Trade Submitted')
        # TODO: Verify trade made it into system
        r1 = self.GetUnconfirmedMessage(t1)
        r1.validate_xml_message()
        r1.compare_xml_message(test_run_data=data_,  baselinePrefix='NT_unconfirmed')

        self.log.info('Step 2: Submit a modify trade via MQ from Party A for initial unconfirmed trade')
        rate = generate_deal_rate(decimal_places=4)
        modifications = {'Rate': rate}
        t1_1 = self.Submit_Modified_Trade_To_MQ(t1, modifications)

        self.log.info('Expected Result: Trade Submitted')
        # TODO: Verify trade made it into system

        self.log.info('Step 3: Ensure that if no match is found for that trade, a notification is sent back to Party A with status unconfirmed for modified trade')
        # TODO: Verify no match was found from pod logs

        self.log.info('Expected Result: Notification sent')
        response_data = {'status':                   'Unconfirmed',
                         'sendTo':                   self.Get_Value_From_Message(t1_1, 'SentBy'),
                         'tradeId_TradeRefNbr':      self.Get_Value_From_Message(t1_1, 'tradeId_TradeRefNbr')}

        r2 = self.Get_Response_Message_From_MQ(**response_data)
        r2.validate_xml_message()
        r2.compare_xml_message(test_run_data=data_,  baselinePrefix='NT_unconfirmed')

    @istest
    @test_level('Functional')
    @epic(['MCPD-75'])
    @story(['MCPD-374', 'MCPD-618'])
    @system_type('Matching')
    @system_workflow('Matching')
    @system_function('Bilateral Trade')
    @responses(['SubmitterVendor', 'Counterparty'])
    @jira_issue('MCPD-837')
    @log_per_test
    @timed
    @data(*combined_.combinations)
    def NT_NotifyNewAllege_D2D_MQ(self, data_):
        """
        Party A submits a trade and Party B (counterparty)gets an allege message

        Pre-Requisites:
        a) User should be able to access Output MQ
        b) User should have MQ details for message output
        c) Initial trade FpML is available for submission
        """
        self.log.info('Step 1: Submit a new trade via MQ from Party A')
        t1 = self.Submit_New_Trade_To_MQ(data_['tradeFile'])

        self.log.info('Expected Result: Trade Submitted')
        # TODO: Verify trade made it into system

        self.log.info('Step 2: Check trade submitted by Party A creates a unconfirmed message')
        # TODO: Verify no match was found from pod logs
        # TODO: Verify unconfirmed message generated from pod logs

        self.log.info('Expected Result: Unconfirmed message created and sent back to party A')
        r1 = self.GetUnconfirmedMessage(t1)
        r1.validate_xml_message()
        r1.compare_xml_message(test_run_data=data_,  baselinePrefix='NT_unconfirmed')

        self.log.info('Step 3: Check that an alleged message is also created for PARTY B which is an exact copy of trade submitted by PARTY A')
        # TODO: Verify alleged message generated from pod logs

        self.log.info('Expected Result: Alleged message created and sent back to Party B')
        r2 = self.GetAllegedMessage(t1)
        r2.validate_xml_message()
        r2.compare_xml_message(test_run_data=data_,  baselinePrefix='NT_alleged')

    @istest
    @test_level('Functional')
    @epic(['MCPD-75'])
    @story(['MCPD-374', 'MCPD-618'])
    @system_type('Matching')
    @system_workflow('Matching')
    @system_function('Bilateral Trade')
    @responses(['SubmitterVendor', 'Counterparty'])
    @log_per_test
    @timed
    @data(*combined_.combinations)
    def NT_NotifyModifyAllege_D2D_MQ(self, data_):
        """
        Party A submits a modified trade and Party B (counterparty)gets an allege message for modified unconfirmed trade

        Pre-Requisites:
        a) User should be able to access Output MQ
        b) User should have MQ details for message output
        c) Initial trade FpML is available for submission
        """
        self.log.info('Step 1: Submit a new trade via MQ from Party A')
        t1 = self.Submit_New_Trade_To_MQ(data_['tradeFile'], data_['dataUpdates'])

        self.log.info('Expected Result: Trade Submitted')
        # TODO: Verify trade made it into system

        self.log.info('Step 2: Check trade submitted by Party A creates a unconfirmed message')
        # TODO: Verify no match was found from pod logs
        # TODO: Verify unconfirmed message generated from pod logs

        self.log.info('Expected Result: Unconfirmed message created and sent back to party A')
        r1 = self.GetUnconfirmedMessage(t1)
        r1.validate_xml_message()
        r1.compare_xml_message(test_run_data=data_,  baselinePrefix='NT_unconfirmed')

        self.log.info('Step 3: Check that an alleged message is also created for PARTY B which is an exact copy of trade submitted by PARTY A')
        # TODO: Verify alleged message generated from pod logs

        self.log.info('Expected Result: Alleged message created and sent back to Party B')
        r2 = self.GetAllegedMessage(t1)
        r2.validate_xml_message()
        r2.compare_xml_message(test_run_data=data_,  baselinePrefix='NT_alleged')

        self.log.info('Step 4: Party A modifies the unconfirmed trade')
        rate = generate_deal_rate(decimal_places=4)
        modifications={'Rate': rate}
        t1_1 = self.Submit_Modified_Trade_To_MQ(t1, modifications)

        self.log.info('Expected Result: Trade Modified')
        # TODO: Verify modified message generated from pod logs

        self.log.info('Step 5: Check trade submitted by Party A creates a unconfirmed message')
        # TODO: Verify unconfirmed message generated from pod logs

        self.log.info('Expected Result: Unconfirmed message created and sent back to party A')
        r3 = self.GetUnconfirmedMessage(t1_1)
        r3.validate_xml_message()
        r3.compare_xml_message(test_run_data=data_,  baselinePrefix='NT_unconfirmed')

        self.log.info('Step 6: Check that an alleged message is also created for PARTY B which is an exact copy of trade submitted by PARTY A')
        # TODO: Verify alleged message generated from pod logs

        self.log.info('Expected Result: Alleged message created and sent back to Party B via MQ')

        r4 = self.GetAllegedMessage(t1_1)
        assertEqual(self.Get_Value_From_Message(r4, 'Rate'), str(rate))
        r4.validate_xml_message()
        r4.compare_xml_message(test_run_data=data_,  baselinePrefix='NT_alleged')

    @istest
    @test_level('Functional')
    @epic(['MCPD-75'])
    @story(['MCPD-374', 'MCPD-618'])
    @system_type('Matching')
    @system_workflow('Matching')
    @system_function('Bilateral Trade')
    @responses(['SubmitterVendor', 'Counterparty'])
    @log_per_test
    @timed
    @data(*combined_.combinations)
    def NT_NotifyCancelled_D2D_MQ(self, data_):
        """
        Party A submits a new trade (T1) which fails to match and withdraws it

        Pre-Requisites:
        a) User should be able to access Output MQ
        b) User should have MQ details for message output
        c) Initial trade FpML is available for submission
        """
        self.log.info('Step 1: Submit a new trade via MQ from Party A')
        t1 = self.Submit_New_Trade_To_MQ(data_['tradeFile'])

        self.log.info('Expected Result: Trade Submitted')
        # TODO: Verify trade made it into system

        self.log.info('Step 2: Check trade submitted by Party A creates an unconfirmed message')
        self.log.info('Expected Result: Unconfirmed message created and sent back to party A')
        #TODO Check and remove this test step as this is step is already covered in other test cases

        self.log.info('Step 3: Check that an alleged message is also created for PARTY B which is an exact copy of trade submitted by PARTY A')
        self.log.info('Expected Result: Alleged message created and sent back to Party B')
        r1 = self.GetUnconfirmedMessage(t1)
        r1.validate_xml_message()
        r1.compare_xml_message(test_run_data=data_,  baselinePrefix='NT_unconfirmed')

        self.log.info('Step 4: Party A submits a new cancel trade via MQ')
        self.log.info('Expected Result: Trade Submitted successfully via Party A')
        cancel_xml = self.Submit_Cancelled_Trade_To_MQ(t1)

        self.log.info('Step 5: Check that a cancelled confirmed message is created for PARTY A')
        self.log.info('Expected Result: Cancelled message created and sent back to Party A via MQ')

        r2 = self.GetCancelledMessage(cancel_xml)
        r2.validate_xml_message()
        r2.compare_xml_message(test_run_data=data_,  baselinePrefix='NT_cancelled')

    @istest
    @jira_issue('MCPD-713')
    @test_level('Functional')
    @epic(['MCPD-75'])
    @story(['MCPD-374', 'MCPD-618'])
    @system_type('Matching')
    @system_workflow('Matching')
    @system_function('Bilateral Trade')
    @responses(['SubmitterVendor', 'Counterparty'])
    @log_per_test
    @timed
    @data(*combined_.combinations)
    def NT_NotifyCancelAllege_D2D_MQ(self ,data_):
        """
        Party A submits a new trade (T1) which fails to match and withdraws it

        Pre-Requisites:
        a) User should be able to access Output MQ
        b) User should have MQ details for message output
        c) Initial trade FpML is available for submission
        """
        self.log.info('Step 1: Submit a new trade via MQ from Party A')
        self.log.info('Expected Result: Trade Submitted')
        t1 = self.Submit_New_Trade_To_MQ(data_['tradeFile'])

        self.log.info('Step 2: Check trade submitted by Party A creates a unconfirmed message')
        self.log.info('Expected Result: Unconfirmed message created and sent back to party A')
        r1 = self.GetUnconfirmedMessage(t1)
        r1.validate_xml_message()
        r1.compare_xml_message(test_run_data=data_,  baselinePrefix='NT_unconfirmed')

        self.log.info('Step 3: Check that an alleged message is also created for PARTY B which is an exact copy of trade submitted by PARTY A')
        self.log.info('Expected Result: Alleged message created and sent back to Party B')

        r2 = self.GetAllegedMessage(t1)
        r2.validate_xml_message()
        r2.compare_xml_message(test_run_data=data_,  baselinePrefix='NT_alleged')

        self.log.info('Step 4: Party A submits a new cancel trade via MQ')
        self.log.info('Expected Result: Trade Submitted successfully via Party A')

        cancel_xml = self.Submit_Cancelled_Trade_To_MQ(t1)

        self.log.info('Step 5: Check that a cancelled message is created to Party A')
        self.log.info('Expected Result: Cancelled message is created to Party A via MQ')

        r3 = self.GetCancelledMessage(cancel_xml)
        r3.validate_xml_message()
        r3.compare_xml_message(test_run_data=data_,  baselinePrefix='NT_cancelled')

        self.log.info('Step 6: Check that a cancel alleged message is sent back to Party B')
        self.log.info('Expected Result: Cancel Allege message sent to party B via MQ')

        r4 = self.GetCancelledAllegedMessage(cancel_xml)
        r4.validate_xml_message()
        r4.compare_xml_message(test_run_data=data_,  baselinePrefix='NT_cancel-alleged')

    @istest
    @test_level('Functional')
    @epic(['MCPD-75'])
    @story(['MCPD-374', 'MCPD-618'])
    @jira_issue('MCPD-674')
    @system_type('Matching')
    @system_workflow('Matching')
    @system_function('Bilateral Trade')
    @responses(['SubmitterVendor', 'Counterparty'])
    @log_per_test
    @timed
    @data(*combined_.combinations)
    def NT_NotifyNewConf_D2D_MQ(self, data_):
        """
        Party A submits a trade T1 and it matches an existing trade

        Pre-Requisites:
        a) User should be able to access Output MQ
        b) User should have MQ details for message output
        c) Initial  trade FpML is available for submission
        """
        self.log.info('Step 0: Existing trade must exist submitted by Party A')
        t1 = self.Submit_New_Trade_To_MQ(data_['tradeFile'])

        self.log.info('Step 1: Submit a new trade via MQ from Party B')
        t2 = self.Submit_New_Trade_To_MQ(t1, switch_party_=True)

        self.log.info('Expected Result: Trade Submitted')
        # TODO: Verify trade made it into system

        self.log.info('Step 2: Ensure that once match is found for that trade, a notification is sent back to Party A and Party B with status confirmed')

        r1 = self.GetConfirmedMessage(t1, t2)
        r1.validate_xml_message()
        r1.compare_xml_message(test_run_data=data_,  baselinePrefix='NT_confirmed')

        r2 = self.GetConfirmedMessage(t2, t1)
        r2.validate_xml_message()
        r2.compare_xml_message(test_run_data=data_,  baselinePrefix='NT_confirmed')

    @istest
    @smoke()
    @test_level('Functional')
    @epic(['MCPD-75'])
    @story(['MCPD-374', 'MCPD-618'])
    @system_type('Matching')
    @system_workflow('Matching')
    @system_function('Bilateral Trade')
    @responses(['SubmitterVendor', 'Counterparty'])
    @log_per_test
    @timed
    @data(*combined_.combinations)
    def NT_NotifyModifyConf_D2D_MQ(self, data_):
        """
        Party A submits a trade T1 and then modifies the trade which matches and confirmed

        Pre-Requisites:
        a) User should be able to access Output MQ
        b) User should have MQ details for message output
        c) Initial  trade FpML is available for submission
        """
        self.log.info('Step 1: Submit a new trade via MQ from Party A')
        t1 = self.Submit_New_Trade_To_MQ(data_['tradeFile'], data_['dataUpdates'])

        self.log.info('Expected Result: Trade Submitted')
        # TODO: Verify trade made it into system

        self.log.info('Step 2: Submit a modify trade via MQ from Party A for initial unconfirmed trade generated')
        r1 = self.GetUnconfirmedMessage(t1)
        r1.validate_xml_message()
        r1.compare_xml_message(test_run_data=data_,  baselinePrefix='NT_unconfirmed')

        rate = generate_deal_rate(decimal_places=4)
        modifications = {'Rate': rate}
        t1_1 = self.Submit_Modified_Trade_To_MQ(t1, modifications)
        self.log.info('Expected Result: Trade Submitted')

        self.log.info('Step 3: Ensure that if no match is found for that trade, a notification is sent back to Party A with status unconfirmed for modified trade')
        self.log.info('Expected Result: Notification sent')
        r2 = self.GetUnconfirmedMessage(t1_1)
        r2.validate_xml_message()
        r2.compare_xml_message(test_run_data=data_,  baselinePrefix='NT_unconfirmed')

        self.log.info('Step 4: Check that once Party B submits an allege trade trades get matched and confirmed notification is sent to both Party A and Party B')
        r3 = self.GetAllegedMessage(t1_1)
        r3.validate_xml_message()
        r3.compare_xml_message(test_run_data=data_,  baselinePrefix='NT_alleged')

        t2 = self.Submit_New_Trade_To_MQ(t1_1, switch_party_=True)

        self.log.info('Expected Result: Trades match and confirmed notification sent to both parties')
        r4 = self.GetConfirmedMessage(t1_1, t2)
        r4.validate_xml_message()
        r4.compare_xml_message(test_run_data=data_,  baselinePrefix='NT_confirmed')

        r5 = self.GetConfirmedMessage(t2, t1_1)
        r5.validate_xml_message()
        r5.compare_xml_message(test_run_data=data_,  baselinePrefix='NT_confirmed')