import os
import random
from nose.tools import istest
from ddt import data
from core.test_decorators import timed, log_per_test
from core.utils import read_file_contents, assertNotEqual
from platform_unification.common.base import FunctionalLevelBase
from platform_unification.common.matching_tools import matching_data, DataCombinations
from platform_unification.common.pu_test_decorators import jira_issue
from platform_unification.common.env_config import env_config
from platform_unification.trade_messages.trade_messages import (FXTradeMessage, unique_message_id,
                                                                unique_trade_ref_number,
                                                                get_value_from_confirmationexception_cause)


base_dir = env_config.trade_msg_base_path


@istest
@matching_data
class MCPC_216(FunctionalLevelBase):
    trade_data = [
        {'tradeIndex': 'FxStop_1',
         'tradeFile': os.path.join(base_dir, 'fx', 'default', 'py_default_TRADE_New_A_To_MarkitSERV_Submit.xml')},
        ]

    trade_updates = [
        {'dataIndex': 1,
         'dataUpdates': {},
         'error_details': {}},
    ]

    combined_ = DataCombinations(trade_data, trade_updates)

    @istest
    @jira_issue('MCPC-216')
    @log_per_test
    @timed
    @data(*combined_.combinations)
    def InvalidProduct(self, data_):
        """
        """
        self.log.info('Step 1: PartyA submits the required FpML to the system')
        message = read_file_contents(data_['tradeFile'])
        m_id = unique_message_id()
        message = message.replace(':messageid:', m_id)
        t_trn = unique_trade_ref_number()
        message = message.replace(':tradeid_traderefnbr:', t_trn)
        t1 = FXTradeMessage(message, product='fxspot')
        self._write_msg_to_messagegateway(queue=None, message=t1.to_xml())

        self.log.info('Expected Result: System produces the error as the request FpML message references an unsupported product')
        response_data = {'reason code': '2A003',
                         'description': 'BusinessValidationError',
                         'inreplyto': m_id}
        r1 = self.Get_Error_Response_From_MQ(**response_data)
        assert get_value_from_confirmationexception_cause('Product Type', r1) == 'default'