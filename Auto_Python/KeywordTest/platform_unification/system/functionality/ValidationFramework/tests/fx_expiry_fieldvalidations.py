import os
import random
from nose.tools import istest, nottest
from ddt import data
from core.test_decorators import test_level, timed, log_per_test
from platform_unification.common.base import FunctionalLevelBase
from platform_unification.common.pu_test_decorators import (story, epic, system_type, system_function, submission,
    system_workflow, transaction_lifecycle ,disabled, jira_issue, scenario_type, validation)
from platform_unification.common.matching_tools import matching_data, DataCombinations, generate_deal_rate
from core.utils import read_file_contents, AutoAssertionError
from platform_unification.common.env_config import env_config
from platform_unification.trade_messages.trade_messages import get_product
from core.utils import assertEqual

base_dir = os.path.join(env_config.trade_msg_base_path, 'fx')


@istest
@matching_data
class ExpiryFieldValidation(FunctionalLevelBase):
    trade_data = [
      {'tradeIndex': 'FxOption_1',
       'tradeFile': os.path.join(base_dir, 'fxoption', 'py_FXOPTION_TRADE_New_A_To_MarkitSERV_Submit_European.xml')}]

    trade_updates = [
        {'dataIndex': 1, 'dataUpdates': {}}]

    combined_ = DataCombinations(trade_data, trade_updates)

    def __init__(self):
        super(ExpiryFieldValidation, self).__init__()

    @istest
    @test_level('Functional')
    @epic(['MCPC-218'])
    @story(['MCPC-219'])
    @system_type('Matching')
    @system_workflow('Matching')
    @system_function('PTE: Exercise')
    @scenario_type('Negative')
    @validation('Data Fields')
    @submission('MQ')
    @log_per_test
    @timed
    @data(*combined_.combinations)
    def PTE_Expiry_Transaction_Type_Incorrect(self, data_):
        """
        Verify that when doing FX Expiry PTE, there is a field Transaction Type which will pe populated as Expiry
        """
        self.log.info('Step 1: Party A does FX Expiry on a trade with the FPML having Transaction Type as '
                      'something else than value "Expiry"')

        self.log.info('Expected : Error is thrown from Markit that Value cannot be other than "Expiry"')

    @istest
    @test_level('Functional')
    @epic(['MCPC-218'])
    @story(['MCPC-219'])
    @system_type('Matching')
    @system_workflow('Matching')
    @system_function('PTE: Expiry')
    @scenario_type('Negative')
    @validation('Data Fields')
    @submission('MQ')
    @log_per_test
    @timed
    @data(*combined_.combinations)
    def PTE_Expiry_Transaction_Type_Mandatory(self, data_):
        """
        Verify that when doing FX Expiry PTE, there is a field Transaction Type which is mandatory
        """
        self.log.info('Step 1: Party A does FX Expiry on a trade with the FPML without the Transaction Type Field')

        self.log.info('Expected : Error is thrown as Transaction Type is mandatory')

    @istest
    @test_level('Functional')
    @epic(['MCPC-218'])
    @story(['MCPC-219'])
    @system_type('Matching')
    @system_workflow('Matching')
    @system_function('PTE: Expiry')
    @scenario_type('Negative')
    @validation('Data Fields')
    @submission('MQ')
    @log_per_test
    @timed
    @data(*combined_.combinations)
    def PTE_Expiry_Trade_Reference_Number_Validations(self, data_):
        """
        Verify that Trade Reference Number is alphanumeric no more than 40 char long
        """
        self.log.info('Step 1: Party A Do FX Expiry on a trade with the FPML having Trade Reference number as a '
                      '41 alphanumeric character value')
        self.log.info('Expected : Error is thrown as Trade Reference is only 40 digits long')

        self.log.info('Step 2: Party A Do FX Expiry on a trade with the FPML having Trade Reference number as a'
                      ' 39 character long value with special characters')
        self.log.info('Expected : Error is thrown as Trade Reference is alphanumeric and special chars not allowed')

    @istest
    @test_level('Functional')
    @epic(['MCPC-218'])
    @story(['MCPC-219'])
    @system_type('Matching')
    @system_workflow('Matching')
    @system_function('PTE: Expiry')
    @scenario_type('Negative')
    @validation('Data Fields')
    @submission('MQ')
    @log_per_test
    @timed
    @data(*combined_.combinations)
    def PTE_Expiry_Match_ID_Validations(self):
        """
        Verify that Match ID is alphanumeric no more than 24 char long
        """
        self.log.info('Step 1: Party A Do FX Expiry on a trade with the FPML having Match ID as a 25 alphanumeric '
                      'character value')
        self.log.info('Expected : Error is thrown as Match ID is only 24 digits long')

        self.log.info('Step 2: Do FX Expiry on a trade with the FPML having Match ID as a 23 character long value with '
                      'special characters')
        self.log.info('Expected : Error is thrown as Match ID is alphanumeric and special chars not allowed')

    @istest
    @test_level('Functional')
    @epic(['MCPC-218'])
    @story(['MCPC-219'])
    @system_type('Matching')
    @system_workflow('Matching')
    @system_function('PTE: Expiry')
    @scenario_type('Negative')
    @validation('Data Fields')
    @submission('MQ')
    @log_per_test
    @timed
    @data(*combined_.combinations)
    def PTE_Expiry_Trade_Reference_Number_Or_Match_ID(self):
        """
        Verify that when doing FX Expiry PTE, either Trade Reference Number field or Match ID fields must be populated
        """
        self.log.info('Step 1: Party A does FX Expiry on a trade with the FPML with both Match ID and '
                      'Trade Reference number fields as blank')
        self.log.info('Expected : Error is thrown as either of the fields are required')

        self.log.info('Step 2: Party A does FX Expiry on a trade with the FPML with Match ID populated and '
                      'Trade Reference number field as blank')
        self.log.info('Expected : PTE is submitted')

        self.log.info('Step 3: Party A does FX Expiry on a trade with the FPML with Match ID as blank and '
                      'Trade Reference number field as populated')
        self.log.info('Expected : PTE is submitted')

    @istest
    @test_level('Functional')
    @epic(['MCPC-218'])
    @story(['MCPC-219'])
    @system_type('Matching')
    @system_workflow('Matching')
    @system_function('PTE: Expiry')
    @scenario_type('Negative')
    @validation('Data Fields')
    @submission('MQ')
    @log_per_test
    @timed
    @data(*combined_.combinations)
    def PTE_Expiry_Trade_Reference_Number_Supplement_Validations(self):
        """
        Verify that when doing FX Expiry PTE Trade Reference Number supplement is alphanumeric 16 digits
        """

        self.log.info('Step 1: Party A Do FX Expiry on a trade with the FPML having Trade Reference number supplement '
                      'as a 17 alphanumeric character value')
        self.log.info('Expected : Error is thrown as its only 16 digit long')

        self.log.info('Step 2: Party A Do FX Expiry on a trade with the FPML having Trade Reference number supplement '
                      'as a 15 character long value with special characters')
        self.log.info('Expected : Error is thrown as its only alphanumeric')

    @istest
    @test_level('Functional')
    @epic(['MCPC-218'])
    @story(['MCPC-219'])
    @system_type('Matching')
    @system_workflow('Matching')
    @system_function('PTE: Expiry')
    @scenario_type('Negative')
    @validation('Data Fields')
    @submission('MQ')
    @log_per_test
    @timed
    @data(*combined_.combinations)
    def PTE_Expiry_Trade_Reference_Number_Supplement_Mandatory(self):
        """
        Verify that when doing FX Expiry PTE Trade Reference Number supplement is a mandatory field
        """

        self.log.info('Do FX Expiry on a trade with the FPML not having Trade Reference number Supplement')
        self.log.info('Expected : Error is thrown as its a mandatory field')

    @istest
    @test_level('Functional')
    @epic(['MCPC-218'])
    @story(['MCPC-219'])
    @system_type('Matching')
    @system_workflow('Matching')
    @system_function('PTE: Expiry')
    @scenario_type('Negative')
    @validation('Data Fields')
    @submission('MQ')
    @log_per_test
    @timed
    @data(*combined_.combinations)
    def PTE_Expiry_Trade_Reference_Number_Supplement_Unique(self):
        """
        Verify that when doing FX Expiry PTE Trade Reference Number supplement is unique for the
        Party - Trade Reference - Transaction Type
        """

        self.log.info('Step 1: PartyA  Do FX Expiry on a trade with the FPML having a Trade Reference supplement')
        self.log.info('Expected : PTE is submitted')

        self.log.info('Step 2: PartyA Do another FX Expiry on another trade having the same Trade Reference as the '
                      'previous trade and with the same Trade Reference supplement as the previous trade')
        self.log.info('Expected : Error is thrown as the TRS is unique for each transaction type')

        self.log.info('Step 3: Do another PTE with same trade Reference as previous trade and the same '
                      'Trade Reference supplement as the previous trade')
        self.log.info('Expected : PTE is submitted as the TRS is unique within the transaction type only')

    @istest
    @test_level('Functional')
    @epic(['MCPC-218'])
    @story(['MCPC-219'])
    @system_type('Matching')
    @system_workflow('Matching')
    @system_function('PTE: Expiry')
    @scenario_type('Negative')
    @validation('Data Fields')
    @submission('MQ')
    @log_per_test
    @timed
    @data(*combined_.combinations)
    def PTE_Expiry_Post_Trade_effective_Date_Mandatory(self):
        """
        Verify that Post Trade Effective Date is a mandatory field
        """

        self.log.info('Step 1: Submit an FX Expiry without the Post Trade Effective Date')
        self.log.info('Expected : Error is thrown')

    @istest
    @test_level('Functional')
    @epic(['MCPC-218'])
    @story(['MCPC-219'])
    @system_type('Matching')
    @system_workflow('Matching')
    @system_function('PTE: Expiry')
    @scenario_type('Negative')
    @validation('Data Fields')
    @submission('MQ')
    @log_per_test
    @timed
    @data(*combined_.combinations)
    def PTE_Expiry_Expiry_Time_Mandatory(self):
        """
        Verify that Expiry Time is a mandatory field
        """

        self.log.info('Step 1: Submit an FX Expiry without the Expiry Time')
        self.log.info('Expected : Error is thrown')