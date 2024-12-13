import os
from nose.tools import istest, nottest
from ddt import data
from core.test_decorators import test_level, timed, log_per_test
from platform_unification.common.base import FunctionalLevelBase
from platform_unification.common.pu_test_decorators import (story, epic, system_type, system_function, responses ,submission, system_workflow, transaction_lifecycle,disabled)
from platform_unification.common.matching_tools import matching_data, DataCombinations
from platform_unification.common.env_config import env_config


base_dir = os.path.join(env_config.trade_msg_base_path, 'fx')

@istest
@matching_data
class FullTerminations(FunctionalLevelBase):
    trade_data = [
        {'tradeIndex': '1',
         'tradeFile': os.path.join(base_dir, 'fxoption', 'py_FXOPTION_TRADE_New_A_To_MarkitSERV_Submit_European.xml')}]
    trade_updates = [
        {'dataIndex': 1, 'dataUpdates': {}}
     ]

    combined_ = DataCombinations(trade_data, trade_updates)

    def __init__(self):
        super(FullTerminations, self).__init__()

    @istest
    @test_level('Functional')
    @epic(['MCPD-556'])
    @story(['MCPD-557'])
    @system_function('PTE: Termination (Full/Partial)')
    @responses(['SubmitterVendor'],['Counterparty'])
    @submission('MQ')
    @log_per_test
    @timed
    @data(*combined_.combinations)
    def PTE_FullTermination_Confirmed_D2D_MQ(self, data_):
        """
        To Submit a full termination over a confirmed trade via MQ which matches and gives termination confirmed as end status

        Pre-Requisites:
        1. A Confirmed trade is available for termination
        2. A New Post trade for termination is available to be submitted via MQ
        3. Underlying trade is in confirmed status and not pending status-No Pending PTE in queue

        """
        self.log.info('Step 1: Party A - A base confirmed trade  is available with Party A ')
        t1, t2, c1, c2 = self.Submit_Confirmed_New_Trade(data_['tradeFile'])
        self.log.info('Expected Result: Available')

        self.log.info("""Step 2: Party A: Submits a Partial Termination of some notional amount  via MQ with fields:
                                        Effective Date, Agreement Date, Post-Trade Payment:
                                        Post-Trade Payment Amount ,Post-Trade Payment Currency ,Post-Trade Payment Date ,Post-Trade Payment Payer ,Post-Trade Payment Receiver
                                        Affected Amount 1, Affected Currency 1, Affected Amount 2, Affected Currency 2,
                                        Outstanding Amount 1, Outstanding Currency 1, Outstanding Amount 2, Outstanding Currency 2
        								Validation = Affected Amount + Outstanding Amount= Initial trade notional amount """)
        product = self.Get_Value_From_Message(t1, 'Product Type')
        t3 = self.Submit_PTE_Termination_Trade_To_MQ(trade=self._load_trade_message(c1), product=product)
        self.log.info('Expected Result: Trade Submitted and validated')

        self.log.info('Step 3: Party A : Receives an Unconfirmed termination message notification')
        response_data = {'status': 'Unconfirmed',
                         'trade_type': 'term',
                         'sendTo': self.Get_Value_From_Message(t1, 'SentBy'),
                         'assertedEvent_tradeId_TradeRefNbr': self.Get_Value_From_Message(t1, 'tradeId_TradeRefNbr')}
        r1 = self.Get_Response_Message_From_MQ(**response_data)
        self.log.info('Expected Result: Received')

        self.log.info('Step 4: Party B: Receives a Termination alleged message notification')
        response_data = {'status': 'Alleged',
                         'trade_type': 'term',
                         'sendTo': self.Get_Value_From_Message(t2, 'SentBy'),
                         'allegedEvent_tradeId_TradeRefNbr': self.Get_Value_From_Message(t1, 'tradeId_TradeRefNbr')}
        r2 = self.Get_Response_Message_From_MQ(**response_data)
        self.log.info('Expected Result: Received')

        self.log.info('Step 5: Party B: Submits a  matching termination trade into the system')
        trade_ref_no = self.Get_Trade_Ref_Number(t2)
        t4 = self.Submit_PTE_Termination_Trade_To_MQ(self._load_trade_message(t3, product=product), trade_ref_no,
                                                     switch_party=True, product=product)
        self.log.info('Expected Result: Submitted')

        self.log.info('Step 6: Party A : Receives a  confirmed Termination notification')
        response_data = {'status': 'Confirmed',
                         'trade_type': 'term',
                         'sendTo': self.Get_Value_From_Message(t2, 'SentBy'),
                         'term_assertedEvent_TradeRefNbr': self.Get_Value_From_Message(t2, 'tradeId_TradeRefNbr')}
        r3 = self.Get_Response_Message_From_MQ(**response_data)
        self.log.info('Expected Result: Received')

        self.log.info('Step 7: Party B : Receives a confirmed termination notification')
        response_data = {'status': 'Confirmed',
                         'trade_type': 'term',
                         'sendTo': self.Get_Value_From_Message(t1, 'SentBy'),
                         'term_assertedEvent_TradeRefNbr': self.Get_Value_From_Message(t1, 'tradeId_TradeRefNbr')}
        r4 = self.Get_Response_Message_From_MQ(**response_data)
        self.log.info('Expected Result: Received')

        self.log.info('Step 8: Party A: submits Partial Termination over Full terminated trade')
        notional = self.Get_Value_From_Message(t1, 'Put Currency Amount')
        product = self.Get_Value_From_Message(t1, 'Product Type')
        t5 = self.Submit_PTE_Termination_Trade_To_MQ(trade=self._load_trade_message(c1), notional=notional,
                                                     partial_term=True, partial_percentage='50', product=product)
        m_id = self.Get_Value_From_Message(t5, 'Message Id')
        if 'response_data' in data_:
            if 'CDATA Message Id' in data_['response_data']:
                data_['response_data']['CDATA Message Id'] = m_id
            response_data = data_['response_data']
        else:
            response_data = {'Reason Code': '3A002',
                             'Description': 'Unable to handle the request Trade Event : Trade with ID : {0}'.format(
                                 m_id)}
        r5 = self.Get_Error_Response_From_MQ(**response_data)
        self.log.info('Expected Result: Partial termination should be rejected')

    @istest
    @test_level('Functional')
    @epic(['MCPD-556'])
    @story(['MCPD-557'])
    @system_function('PTE: Termination (Full/Partial)')
    @responses(['SubmitterVendor'],['Counterparty'])
    @submission('MQ')
    @log_per_test
    @timed
    @data(*combined_.combinations)
    def PTE_FullTermination_UnConfirmed_D2D_MQ(self, data_):
        """
        To Submit a full termination over a confirmed trade via MQ for which no matching trade exists and it goes into termination unconfirmed status

        Pre-Requisites:
        1. A Confirmed trade is available for termination
        2. A New Post trade for termination is available to be submitted via MQ
        3. Underlying trade is in confirmed status and not pending status-No Pending PTE in queue
        """

        self.log.info('Step 1: Party A - A base confirmed trade  is available with Party A ')
        t1, t2, c1, c2 = self.Submit_Confirmed_New_Trade(data_['tradeFile'])
        self.log.info('Expected Result: Available')

        self.log.info("""Step 2: Party A: Submits a Partial Termination of some notional amount  via MQ with fields:
                                            Effective Date, Agreement Date, Post-Trade Payment:
                                            Post-Trade Payment Amount ,Post-Trade Payment Currency ,Post-Trade Payment Date ,Post-Trade Payment Payer ,Post-Trade Payment Receiver
                                            Affected Amount 1, Affected Currency 1, Affected Amount 2, Affected Currency 2,
                                            Outstanding Amount 1, Outstanding Currency 1, Outstanding Amount 2, Outstanding Currency 2
            								Validation = Affected Amount + Outstanding Amount= Initial trade notional amount """)
        product = self.Get_Value_From_Message(t1, 'Product Type')
        t3 = self.Submit_PTE_Termination_Trade_To_MQ(trade=self._load_trade_message(c1), product=product)
        self.log.info('Expected Result: Trade Submitted and validated')

        self.log.info('Step 3: Party A : Receives an Unconfirmed termination message notification')
        response_data = {'status': 'Unconfirmed',
                         'trade_type': 'term',
                         'sendTo': self.Get_Value_From_Message(t1, 'SentBy'),
                         'assertedEvent_tradeId_TradeRefNbr': self.Get_Value_From_Message(t1, 'tradeId_TradeRefNbr')}
        r1 = self.Get_Response_Message_From_MQ(**response_data)
        self.log.info('Expected Result: Received')

        self.log.info('Step 4: Party B: Receives a Termination alleged message notification')
        response_data = {'status': 'Alleged',
                         'trade_type': 'term',
                         'sendTo': self.Get_Value_From_Message(t2, 'SentBy'),
                         'allegedEvent_tradeId_TradeRefNbr': self.Get_Value_From_Message(t1, 'tradeId_TradeRefNbr')}
        r2 = self.Get_Response_Message_From_MQ(**response_data)
        self.log.info('Expected Result: Received')

        self.log.info('Step 5: Check that no matching trade submitted by party B exists for this termination and it remains in unconfirmed until match found')
        self.log.info('Expected Result: No matching trade exists ')


    @istest
    @test_level('Functional')
    @epic(['MCPD-556'])
    @story(['MCPD-557'])
    @system_function('PTE: Termination (Full/Partial)')
    @responses(['SubmitterVendor'],['Counterparty'])
    @submission('MQ')
    @log_per_test
    @timed
    @data(*combined_.combinations)
    def PTE_FullTermination_Cancelled_D2D_MQ(self, data_):
        """
        To Submit a full termination over a confirmed trade via MQ for which cancel is submiited by submitter and end status becomes cancelled

        Pre-Requisites:
        1. A Confirmed trade is available for termination
        2. A New Post trade for termination is available to be submitted via MQ
        3. Underlying trade is in confirmed status and not pending status-No Pending PTE in queue
        4. Cancel termination trade is available to be submitted via MQ
        """

        self.log.info('Step 1: Party A - A base confirmed trade  is available with Party A ')
        t1, t2, c1, c2 = self.Submit_Confirmed_New_Trade(data_['tradeFile'])
        self.log.info('Expected Result: Available')

        self.log.info("""Step 2: Party A: Submits a Partial Termination of some notional amount  via MQ with fields:
                                                Effective Date, Agreement Date, Post-Trade Payment:
                                                Post-Trade Payment Amount ,Post-Trade Payment Currency ,Post-Trade Payment Date ,Post-Trade Payment Payer ,Post-Trade Payment Receiver
                                                Affected Amount 1, Affected Currency 1, Affected Amount 2, Affected Currency 2,
                                                Outstanding Amount 1, Outstanding Currency 1, Outstanding Amount 2, Outstanding Currency 2
                								Validation = Affected Amount + Outstanding Amount= Initial trade notional amount """)
        product = self.Get_Value_From_Message(t1, 'Product Type')
        t3 = self.Submit_PTE_Termination_Trade_To_MQ(trade=self._load_trade_message(c1), product=product)
        self.log.info('Expected Result: Trade Submitted and validated')

        self.log.info('Step 3: Party A : Receives an Unconfirmed termination message notification')
        response_data = {'status': 'Unconfirmed',
                         'trade_type': 'term',
                         'sendTo': self.Get_Value_From_Message(t1, 'SentBy'),
                         'assertedEvent_tradeId_TradeRefNbr': self.Get_Value_From_Message(t1, 'tradeId_TradeRefNbr')}
        r1 = self.Get_Response_Message_From_MQ(**response_data)
        self.log.info('Expected Result: Received')

        self.log.info('Step 4: Party B: Receives a Termination alleged message notification')
        response_data = {'status': 'Alleged',
                         'trade_type': 'term',
                         'sendTo': self.Get_Value_From_Message(t2, 'SentBy'),
                         'allegedEvent_tradeId_TradeRefNbr': self.Get_Value_From_Message(t1, 'tradeId_TradeRefNbr')}
        r2 = self.Get_Response_Message_From_MQ(**response_data)
        self.log.info('Expected Result: Received')

        self.log.info('Step 5: Party A: Submits a cancel trade for full termination submitted')
        cancel1 = self.Submit_Cancelled_Trade_To_MQ(t3)
        self.log.info('Expected Result :Cancel trade submitted')

        self.log.info('Step 6: Party A : Check a cancelled confirmed message is received by party A ')
        response_data = {'status': 'Cancelled',
                         'trade_type': 'term',
                         'sendTo': self.Get_Value_From_Message(t1, 'SentBy'),
                         'assertedEvent_tradeId_TradeRefNbr': self.Get_Value_From_Message(t1, 'tradeId_TradeRefNbr')}
        r3 = self.Get_Response_Message_From_MQ(**response_data)
        self.log.info('Cancelled notification sent to Party A')

        self.log.info('Step 7: Party B :Check a cancel-alleged message is received by Party B')
        response_data = {'status': 'Cancel-Alleged',
                         'trade_type': 'term',
                         'sendTo': self.Get_Value_From_Message(t2, 'SentBy'),
                         'allegedEvent_tradeId_TradeRefNbr': self.Get_Value_From_Message(t1, 'tradeId_TradeRefNbr')}
        r4 = self.Get_Response_Message_From_MQ(**response_data)
        self.log.info('Cancel alleged message received')

    @istest
    @test_level('Functional')
    @epic(['MCPD-556'])
    @story(['MCPD-557'])
    @system_function('PTE: Termination (Full/Partial)')
    @responses(['SubmitterVendor'],['Counterparty'])
    @submission('MQ')
    @log_per_test
    @timed
    @data(*combined_.combinations)
    def PTE_FullTermination_ModifyUnconfirmed_D2D_MQ(self, data_):
        """
        To Submit a full termination over a confirmed trade via MQ for which modify is submitted and trade remains in unconfirmed status

        Pre-Requisites:
        1. A Confirmed trade is available for termination
        2. A New Post trade for termination is available to be submitted via MQ
        3. Underlying trade is in confirmed status and not pending status-No Pending PTE in queue
        4. Modify termination trade is available to be submitted via MQ
        5. Match doesn't exist for termination trade submitted and it's in unconfirmed status
        """

        self.log.info('Step 1: Party A - A base confirmed trade  is available with Party A ')
        t1, t2, c1, c2 = self.Submit_Confirmed_New_Trade(data_['tradeFile'])
        self.log.info('Expected Result: Available')

        self.log.info("""Step 2: Party A: Submits a Partial Termination of some notional amount  via MQ with fields:
                                        Effective Date, Agreement Date, Post-Trade Payment:
                                        Post-Trade Payment Amount ,Post-Trade Payment Currency ,Post-Trade Payment Date ,Post-Trade Payment Payer ,Post-Trade Payment Receiver
                                        Affected Amount 1, Affected Currency 1, Affected Amount 2, Affected Currency 2,
                                        Outstanding Amount 1, Outstanding Currency 1, Outstanding Amount 2, Outstanding Currency 2
        								Validation = Affected Amount + Outstanding Amount= Initial trade notional amount """)
        notional = self.Get_Value_From_Message(t1, 'Put Currency Amount')
        product = self.Get_Value_From_Message(t1, 'Product Type')
        t3 = self.Submit_PTE_Termination_Trade_To_MQ(trade=self._load_trade_message(c1), product=product)
        self.log.info('Expected Result: Trade Submitted and validated')

        self.log.info('Step 3: Party A : Receives a unconfirmed termination message notification')
        response_data = {'status': 'Unconfirmed',
                         'trade_type': 'term',
                         'sendTo': self.Get_Value_From_Message(t1, 'SentBy'),
                         'assertedEvent_tradeId_TradeRefNbr': self.Get_Value_From_Message(t1, 'tradeId_TradeRefNbr')}
        r1 = self.Get_Response_Message_From_MQ(**response_data)
        self.log.info('Expected Result: Received')

        self.log.info('Step 4: Party B: Receives a Termination alleged message notification')
        response_data = {'status': 'Alleged',
                         'trade_type': 'term',
                         'sendTo': self.Get_Value_From_Message(t2, 'SentBy'),
                         'allegedEvent_tradeId_TradeRefNbr': self.Get_Value_From_Message(t1, 'tradeId_TradeRefNbr')}
        r2 = self.Get_Response_Message_From_MQ(**response_data)
        self.log.info('Expected Result: Received')

        self.log.info('Step 5: Party A : Submits a modify termination trade '
                      '-Validation = Affected Amount + Outstanding Amount= Initial trade notional amount  ')
        modifications = {'Currency': 'GBP'}
        t4 = self.Submit_Modified_Trade_To_MQ(t3, modifications)
        self.log.info('Expected Result: Submitted')

        self.log.info('Step 6: Party A : Receives a unconfirmed message for modified trade')
        response_data = {'status': 'Unconfirmed',
                         'trade_type': 'term',
                         'sendTo': self.Get_Value_From_Message(t1, 'SentBy'),
                         'assertedEvent_tradeId_TradeRefNbr': self.Get_Value_From_Message(t1, 'tradeId_TradeRefNbr')}
        r3 = self.Get_Response_Message_From_MQ(**response_data)
        self.log.info('Expected Result : Received')

        self.log.info('Step 7: Party B : Receives a alleged message for modified trade')
        response_data = {'status': 'Alleged',
                         'trade_type': 'term',
                         'sendTo': self.Get_Value_From_Message(t2, 'SentBy'),
                         'allegedEvent_tradeId_TradeRefNbr': self.Get_Value_From_Message(t1, 'tradeId_TradeRefNbr')}
        r4 = self.Get_Response_Message_From_MQ(**response_data)
        self.log.info('Expected Result : Received')


    @istest
    @test_level('Functional')
    @epic(['MCPD-556'])
    @story(['MCPD-557'])
    @system_function('PTE: Termination (Full/Partial)')
    @responses(['SubmitterVendor'],['Counterparty'])
    @submission('MQ')
    @log_per_test
    @timed
    @data(*combined_.combinations)
    def PTE_FullTermination_ModifyConfirmed_D2D_MQ(self, data_):
        """
        To Submit a full termination over a confirmed trade via MQ for which modify is submitted and trade remains moves into confirmed status once a matching trade is found
        Pre-Requisites:
        1. A Confirmed trade is available for termination
        2. A New Post trade for termination is available to be submitted via MQ
        3. Underlying trade is in confirmed status and not pending status-No Pending PTE in queue
        4. Modify termination trade is available to be submitted via MQ
        """
        self.log.info('Step 1: Party A - A base confirmed trade  is available with Party A ')
        t1, t2, c1, c2 = self.Submit_Confirmed_New_Trade(data_['tradeFile'])
        self.log.info('Expected Result: Available')

        self.log.info("""Step 2: Party A: Submits a Partial Termination of some notional amount  via MQ with fields:
                                                    Effective Date, Agreement Date, Post-Trade Payment:
                                                    Post-Trade Payment Amount ,Post-Trade Payment Currency ,Post-Trade Payment Date ,Post-Trade Payment Payer ,Post-Trade Payment Receiver
                                                    Affected Amount 1, Affected Currency 1, Affected Amount 2, Affected Currency 2,
                                                    Outstanding Amount 1, Outstanding Currency 1, Outstanding Amount 2, Outstanding Currency 2
                    								Validation = Affected Amount + Outstanding Amount= Initial trade notional amount """)
        product = self.Get_Value_From_Message(t1, 'Product Type')
        t3 = self.Submit_PTE_Termination_Trade_To_MQ(trade=self._load_trade_message(c1), product=product)
        self.log.info('Expected Result: Trade Submitted and validated')

        self.log.info('Step 3: Party A : Receives a unconfirmed termination message notification')
        response_data = {'status': 'Unconfirmed',
                         'trade_type': 'term',
                         'sendTo': self.Get_Value_From_Message(t1, 'SentBy'),
                         'assertedEvent_tradeId_TradeRefNbr': self.Get_Value_From_Message(t1, 'tradeId_TradeRefNbr')}
        r1 = self.Get_Response_Message_From_MQ(**response_data)
        self.log.info('Expected Result: Received')

        self.log.info('Step 4: Party B: Receives a Termination alleged message notification')
        response_data = {'status': 'Alleged',
                         'trade_type': 'term',
                         'sendTo': self.Get_Value_From_Message(t2, 'SentBy'),
                         'allegedEvent_tradeId_TradeRefNbr': self.Get_Value_From_Message(t1, 'tradeId_TradeRefNbr')}
        r2 = self.Get_Response_Message_From_MQ(**response_data)
        self.log.info('Expected Result: Received')

        self.log.info('Step 5: Party A : Submits a modify termination trade'
                      '-Validation = Affected Amount + Outstanding Amount= Initial trade notional amount')
        modifications = {'Currency': 'GBP'}
        t4 = self.Submit_Modified_Trade_To_MQ(t3, modifications)
        self.log.info('Expected Result: Submitted')

        self.log.info('Step 6: Party A : Receives a unconfirmed message for modified trade')
        response_data = {'status': 'Unconfirmed',
                         'trade_type': 'term',
                         'sendTo': self.Get_Value_From_Message(t1, 'SentBy'),
                         'assertedEvent_tradeId_TradeRefNbr': self.Get_Value_From_Message(t1, 'tradeId_TradeRefNbr')}
        r3 = self.Get_Response_Message_From_MQ(**response_data)
        self.log.info('Expected Result : Received')

        self.log.info('Step 7: Party B : Receives a alleged message for modified trade')
        response_data = {'status': 'Alleged',
                         'trade_type': 'term',
                         'sendTo': self.Get_Value_From_Message(t2, 'SentBy'),
                         'allegedEvent_tradeId_TradeRefNbr': self.Get_Value_From_Message(t1, 'tradeId_TradeRefNbr')}
        r4 = self.Get_Response_Message_From_MQ(**response_data)
        self.log.info('Expected Result : Received')

        self.log.info('Step 8 : Party B : Submiited a matching termination trade')
        trade_ref_no = self.Get_Trade_Ref_Number(t2)
        t5 = self.Submit_PTE_Termination_Trade_To_MQ(self._load_trade_message(t4, product=product), trade_ref_no,
                                                     switch_party=True, product=product)
        self.log.info(' Expected Result : Submitted')

        self.log.info('Step 9 : Trades matched and received below : '
                      'Party A - Receives a confirmed termination'
                      'Party B - Receives a confirmed termination')
        response_data = {'status': 'Confirmed',
                         'trade_type': 'term',
                         'sendTo': self.Get_Value_From_Message(t2, 'SentBy'),
                         'term_assertedEvent_TradeRefNbr': self.Get_Value_From_Message(t2, 'tradeId_TradeRefNbr')}
        r5 = self.Get_Response_Message_From_MQ(**response_data)
        response_data = {'status': 'Confirmed',
                         'trade_type': 'term',
                         'sendTo': self.Get_Value_From_Message(t1, 'SentBy'),
                         'term_assertedEvent_TradeRefNbr': self.Get_Value_From_Message(t1, 'tradeId_TradeRefNbr')}
        r6 = self.Get_Response_Message_From_MQ(**response_data)
        self.log.info('Notifications Received')

    @istest
    @test_level('Functional')
    @epic(['MCPD-556'])
    @story(['MCPD-557'])
    @system_function('PTE: Termination (Full/Partial)')
    @responses(['SubmitterVendor'],['Counterparty'])
    @submission('MQ')
    @log_per_test
    @timed
    @data(*combined_.combinations)
    def PTE_FullTermination_Error_D2D_MQ(self, data_):
        """
        To Submit a full termination over a confirmed trade via MQ which contains buisness errors and trade goes in Error state

        Pre-Requisites:
        1. A Confirmed trade is available for termination
        2. A New Post trade for termination is available to be submitted via MQ which contains buisness errors
        3. Underlying trade is in confirmed status and not pending status-No Pending PTE in queue

        """

        self.log.info('Step 1: Party A - A base confirmed trade  is available with Party A ')
        self.log.info('Expected Result: Available')


        self.log.info('''Step 2: Party A: Submits a Full Termination of whole notional amount  via MQ with fields (We need to submit Post Trade Payment Payer in Error that is Alphanumeric value >20 chars):
                                •Effective Date
                                •Agreement Date
                                •Post-Trade Payment:
                                Post-Trade Payment Amount ,Post-Trade Payment Currency ,Post-Trade Payment Date ,Post-Trade Payment Payer ,Post-Trade Payment Receiver
                                •Affected Amount 1
                                •Affected Currency 1
                                •Affected Amount 2
                                •Affected Currency 2
                                •Outstanding Amount 1
                                •Outstanding Currency 1
                                •Outstanding Amount 2
                                •Outstanding Currency 2

                        Validation = Affected Amount + Outstanding Amount= Initial trade notional amount ''')
        self.log.info('Expected Result: Trade Submitted and validated')

        self.log.info('Step 3: Trade goes in Error state')
        self.log.info('Expected Result : Trade in Error state')


    @istest
    @test_level('Functional')
    @epic(['MCPD-556'])
    @story(['MCPD-557'])
    @system_function('PTE: Termination (Full/Partial)')
    @responses(['SubmitterVendor'],['Counterparty'])
    @submission('MQ')
    @log_per_test
    @timed
    @data(*combined_.combinations)
    def PTE_FullTermination_ErrorModifyError_D2D_MQ(self, data_):
        """
        To Submit a full termination over a confirmed trade via MQ which contains buisness errors and trade goes in Error state. User again submits a modify to resolve errors but still some buisness errors are not resolve

        Pre-Requisites:
        1. A Confirmed trade is available for termination
        2. A New Post trade for termination is available to be submitted via MQ which contains business errors
        3. Underlying trade is in confirmed status and not pending status-No Pending PTE in queue
        4. Modify PTE is available

        """

        self.log.info('Step 1: Party A - A base confirmed trade  is available with Party A ')
        self.log.info('Expected Result: Available')


        self.log.info('''Step 2: Party A: Submits a Full Termination of whole notional amount  via MQ with fields (We need to submit Post Trade Payment Payer in Error that is Alphanumeric value >20 chars):
                                •Effective Date
                                •Agreement Date
                                •Post-Trade Payment:
                                Post-Trade Payment Amount ,Post-Trade Payment Currency ,Post-Trade Payment Date ,Post-Trade Payment Payer ,Post-Trade Payment Receiver
                                •Affected Amount 1
                                •Affected Currency 1
                                •Affected Amount 2
                                •Affected Currency 2
                                •Outstanding Amount 1
                                •Outstanding Currency 1
                                •Outstanding Amount 2
                                •Outstanding Currency 2

                        Validation = Affected Amount + Outstanding Amount= Initial trade notional amount ''')
        self.log.info('Expected Result: Trade Submitted and validated')

        self.log.info('Step 3: Trade goes in Error state')
        self.log.info('Expected Result : Trade in Error state')

        self.log.info('Step 4 :Submit a modify trade to resolve business errors but still request contains somne business errors (Post Trade Payment Receiver field >20 chars) '
                      'Validation = Affected Amount + Outstanding Amount= Initial trade notional amount')
        self.log.info('Expected Result : Trade goes in Error state')

    @istest
    @test_level('Functional')
    @epic(['MCPD-556'])
    @story(['MCPD-557'])
    @system_function('PTE: Termination (Full/Partial)')
    @responses(['SubmitterVendor'],['Counterparty'])
    @submission('MQ')
    @log_per_test
    @timed
    @data(*combined_.combinations)
    def PTE_FullTermination_ErrorConfirmed_D2D_MQ(self, data_):
        """
        To Submit a full termination over a confirmed trade via MQ which contains buisness errors and trade goes in Error state. User again submits a modify to resolve and trade goes in confirmed state once matching trade is found
        Pre-Requisites:
        1. A Confirmed trade is available for termination
        2. A New Post trade for termination is available to be submitted via MQ which contains business errors
        3. Underlying trade is in confirmed status and not pending status-No Pending PTE in queue
        4. Modify PTE is available

        """

        self.log.info('Step 1: Party A - A base confirmed trade  is available with Party A ')
        self.log.info('Expected Result: Available')


        self.log.info('''Step 2: Party A: Submits a Full Termination of whole notional amount  via MQ with fields and buisness errors:
                                •Effective Date
                                •Agreement Date
                                •Post-Trade Payment:
                                Post-Trade Payment Amount ,Post-Trade Payment Currency ,Post-Trade Payment Date ,Post-Trade Payment Payer ,Post-Trade Payment Receiver
                                •Affected Amount 1
                                •Affected Currency 1
                                •Affected Amount 2
                                •Affected Currency 2
                                •Outstanding Amount 1
                                •Outstanding Currency 1
                                •Outstanding Amount 2
                                •Outstanding Currency 2

                        Validation = Affected Amount + Outstanding Amount= Initial trade notional amount ''')
        self.log.info('Expected Result: Trade Submitted and validated')

        self.log.info('Step 3: Trade goes in Error state')
        self.log.info('Expected Result : Trade in Error state')

        self.log.info('Step 4 : Submit a modify trade to resolve business errors'
                      'Validation = Affected Amount + Outstanding Amount= Initial trade notional amount')
        self.log.info('Expected Result :Modified trade submitted ')

        self.log.info('Step 5 : Party A : Receives Unconfirmed trade notification'
                                'Party B : Receives alleged termination notification')
        self.log.info('Expected Result : Notification received')

        self.log.info('Step 6 : Party B : Submits a matching trade for termination')
        self.log.info('Expected Result: Matching trade submitted')

        self.log.info('Step 7 : Party A : Receives a confirmed notification ; Party B : Receives a confirmed notification')
        self.log.info('Expected Result :Confirmed termination notification sent to both parties ')

    @istest
    @test_level('Functional')
    @epic(['MCPD-556'])
    @story(['MCPD-557'])
    @system_function('PTE: Termination (Full/Partial)')
    @responses(['SubmitterVendor'],['Counterparty'])
    @submission('MQ')
    @log_per_test
    @timed
    @data(*combined_.combinations)
    def PTE_FullTermination_ModifyError_D2D_MQ(self, data_):
        """
        To Submit a full termination over a confirmed trade via MQ .User then submits a modify action on unconfirmed trade which goes in error as it contains buisness errors.
        Pre-Requisites:
        1. A Confirmed trade is available for termination
        2. A New Post trade for termination is available to be submitted via MQ which contains business errors
        3. Underlying trade is in confirmed status and not pending status-No Pending PTE in queue
        4. Modify PTE with business errors is available

        """

        self.log.info('Step 1: Party A - A base confirmed trade  is available with Party A ')
        self.log.info('Expected Result: Available')


        self.log.info('''Step 2: Party A: Submits a Full Termination of whole notional amount  via MQ with fields :
                                •Effective Date
                                •Agreement Date
                                •Post-Trade Payment:
                                Post-Trade Payment Amount ,Post-Trade Payment Currency ,Post-Trade Payment Date ,Post-Trade Payment Payer ,Post-Trade Payment Receiver
                                •Affected Amount 1
                                •Affected Currency 1
                                •Affected Amount 2
                                •Affected Currency 2
                                •Outstanding Amount 1
                                •Outstanding Currency 1
                                •Outstanding Amount 2
                                •Outstanding Currency 2

                        Validation = Affected Amount + Outstanding Amount= Initial trade notional amount ''')
        self.log.info('Expected Result: Trade Submitted and validated')

        self.log.info('Step 3 : Party A : Receives Unconfirmed trade notification'
                                'Party B : Receives alleged termination notification')
        self.log.info('Expected Result : Notification received')

        self.log.info('Step 4: Party A : Submits a modify termination trade which contains business errors (Submit Post Trade Payment Payer in Error that is Alphanumeric value >20 )'
                      'Validation = Affected Amount + Outstanding Amount= Initial trade notional amount')
        self.log.info('Expected Result : Modified trade submitted')

        self.log.info('Step 5 : Trade goes in Error state')
        self.log.info(' Expected Result : Trade went in Error')

    @istest
    @test_level('Functional')
    @epic(['MCPD-556'])
    @story(['MCPD-557'])
    @system_function('PTE: Termination (Full/Partial)')
    @responses(['SubmitterVendor'],['Counterparty'])
    @submission('MQ')
    @log_per_test
    @timed
    @data(*combined_.combinations)
    def PTE_FullTermination_ErrorCancel_D2D_MQ(self, data_):
        """
        To Submit a full termination over a confirmed trade via MQ .Termination submitted was in error and submitter calls a  cancel on that trade

        Pre-Requisites:
        1. A Confirmed trade is available for termination
        2. A New Post trade for termination is available to be submitted via MQ which contains business errors
        3. Underlying trade is in confirmed status and not pending status-No Pending PTE in queue
        4. Cancel PTE is available

        """

        self.log.info('Step 1: Party A - A base confirmed trade  is available with Party A ')
        self.log.info('Expected Result: Available')

        self.log.info('Step 2 : Party A : Submits a full termination over MQ which contains buisness errors (Submit Post Trade Payment Payer in Error that is Alphanumeric value >20)'
                      'Validation = Affected Amount + Outstanding Amount= Initial trade notional amount')
        self.log.info('Expected Result : Submitted')

        self.log.info('Step 3 :Trade goes in Error state ')
        self.log.info('Expected Result :Trade in Error state')

        self.log.info('Step 4: Party A : Submits a cancel for trade in Error')
        self.log.info('Expected Result: Cancel trade submitted')

        self.log.info('Step 5: Party A : Receives a cancelled trade ; Party B : Receives a cancel -allege')
        self.log.info('Expected Result : Cancelled and cancel-allege messages received')

    @istest
    @test_level('Functional')
    @epic(['MCPD-556'])
    @story(['MCPD-557'])
    @system_function('PTE: Termination (Full/Partial)')
    @responses(['SubmitterVendor'], ['Counterparty'])
    @submission('MQ')
    @log_per_test
    @timed
    @data(*combined_.combinations)
    def PTE_FullTermination_ModifyToPartialTermination_D2D_MQ(self, data_):
        """
        To Submit a full termination over a confirmed trade via MQ .Termination submitted is then modified to Partial Termination

        Pre-Requisites:
        1. A Confirmed trade is available for termination
        2. A New Post trade for termination is available to be submitted via MQ
        3. Underlying trade is in confirmed status and not pending status-No Pending PTE in queue

        """

        self.log.info('Step 1: Party A - A base confirmed trade  is available with Party A ')
        t1, t2, c1, c2 = self.Submit_Confirmed_New_Trade(data_['tradeFile'])
        self.log.info('Expected Result: Available')

        self.log.info('Step 2 : Party A : Submits a full termination over MQ '
                      'Validation = Affected Amount + Outstanding Amount= Initial trade notional amount')
        notional = self.Get_Value_From_Message(t1, 'Put Currency Amount')
        product = self.Get_Value_From_Message(t1, 'Product Type')
        t3 = self.Submit_PTE_Termination_Trade_To_MQ(trade=self._load_trade_message(c1), product=product)
        self.log.info('Expected Result : Submitted')

        self.log.info('Step 3 : Party A : Submit a modify trade with partial termination of some notional amount'
                      'Validation = Affected Amount + Outstanding Amount= Initial trade notional amount')
        modifications = {'Currency': 'GBP'}
        t3 = self._calculate_notionals_for_termination(trade=t3, partial_percentage='40', notional=notional)
        t4 = self.Submit_Modified_Trade_To_MQ(t3, modifications)
        self.log.info('Expected Result: Modified Trade Submitted')

        self.log.info('Step 4 : Party A : Receives Unconfirmed trade notification'
                              'Party B : Receives alleged termination notification')
        response_data = {'status': 'Unconfirmed',
                         'trade_type': 'term',
                         'sendTo': self.Get_Value_From_Message(t1, 'SentBy'),
                         'assertedEvent_tradeId_TradeRefNbr': self.Get_Value_From_Message(t1, 'tradeId_TradeRefNbr')}
        r1 = self.Get_Response_Message_From_MQ(**response_data)
        response_data = {'status': 'Alleged',
                         'trade_type': 'term',
                         'sendTo': self.Get_Value_From_Message(t2, 'SentBy'),
                         'allegedEvent_tradeId_TradeRefNbr': self.Get_Value_From_Message(t1, 'tradeId_TradeRefNbr')}
        r2 = self.Get_Response_Message_From_MQ(**response_data)
        self.log.info('Expected Result : Notification received')

        self.log.info('Step 5 : Party B : Submits a matching trade for termination')
        self.log.info('Expected Result: Matching trade submitted')

        self.log.info('Step 6 : Party A : Receives a confirmed notification ; Party B : Receives a confirmed notification')
        self.log.info('Expected Result :Confirmed termination notification sent to both parties ')

        self.log.info(' Step 7 : Verify Amount after performing partial termination is correct '
                       'Outstanding amount =  Trade notional amount of base trade on which Partial term performed- partial termination affected amount')
        self.log.info('Expected Result : Amount Reflected Correctly')

    @istest
    @test_level('Functional')
    @epic(['MCPD-556'])
    @story(['MCPD-557'])
    @system_function('PTE: Termination (Full/Partial)')
    @responses(['SubmitterVendor'], ['Counterparty'])
    @submission('MQ')
    @log_per_test
    @timed
    @data(*combined_.combinations)
    def PTE_FullTermination_MultipleModify_D2D_MQ(self, data_):
        """
        To Submit a full termination over a confirmed trade via MQ for which multiple modify is submitted

        Pre-Requisites:
        1. A Confirmed trade is available for termination
        2. A New Post trade for termination is available to be submitted via MQ
        3. Underlying trade is in confirmed status and not pending status-No Pending PTE in queue
        4. Modify termination trade is available to be submitted via MQ
        """
        self.log.info('Step 1: Party A - A base confirmed trade  is available with Party A ')
        t1, t2, c1, c2 = self.Submit_Confirmed_New_Trade(data_['tradeFile'])
        self.log.info('Expected Result: Available')

        self.log.info("""Step 2: Party A: Submits a Partial Termination of some notional amount  via MQ with fields:
                                        Effective Date, Agreement Date, Post-Trade Payment:
                                        Post-Trade Payment Amount ,Post-Trade Payment Currency ,Post-Trade Payment Date ,Post-Trade Payment Payer ,Post-Trade Payment Receiver
                                        Affected Amount 1, Affected Currency 1, Affected Amount 2, Affected Currency 2,
                                        Outstanding Amount 1, Outstanding Currency 1, Outstanding Amount 2, Outstanding Currency 2
        								Validation = Affected Amount + Outstanding Amount= Initial trade notional amount """)
        notional = self.Get_Value_From_Message(t1, 'Put Currency Amount')
        product = self.Get_Value_From_Message(t1, 'Product Type')
        t3 = self.Submit_PTE_Termination_Trade_To_MQ(trade=self._load_trade_message(c1), product=product)
        self.log.info('Expected Result: Trade Submitted and validated')

        self.log.info('Step 3: Party A : Receives a unconfirmed termination message notification')
        response_data = {'status': 'Unconfirmed',
                         'trade_type': 'term',
                         'sendTo': self.Get_Value_From_Message(t1, 'SentBy'),
                         'assertedEvent_tradeId_TradeRefNbr': self.Get_Value_From_Message(t1, 'tradeId_TradeRefNbr')}
        r1 = self.Get_Response_Message_From_MQ(**response_data)
        self.log.info('Expected Result: Received')

        self.log.info('Step 4: Party B: Receives a Termination alleged message notification')
        response_data = {'status': 'Alleged',
                         'trade_type': 'term',
                         'sendTo': self.Get_Value_From_Message(t2, 'SentBy'),
                         'allegedEvent_tradeId_TradeRefNbr': self.Get_Value_From_Message(t1, 'tradeId_TradeRefNbr')}
        r2 = self.Get_Response_Message_From_MQ(**response_data)
        self.log.info('Expected Result: Received')

        self.log.info('Step 5: Party A : Submits a modify termination trade '
                  '-Validation = Affected Amount + Outstanding Amount= Initial trade notional amount ')
        modifications = {'Currency': 'GBP'}
        t4 = self.Submit_Modified_Trade_To_MQ(t3, modifications)
        self.log.info('Expected Result: Submitted')

        self.log.info('Step 6: Party A : Receives a unconfirmed message for modified trade')
        response_data = {'status': 'Unconfirmed',
                         'trade_type': 'term',
                         'sendTo': self.Get_Value_From_Message(t1, 'SentBy'),
                         'assertedEvent_tradeId_TradeRefNbr': self.Get_Value_From_Message(t1, 'tradeId_TradeRefNbr')}
        r3 = self.Get_Response_Message_From_MQ(**response_data)
        self.log.info('Expected Result : Received')

        self.log.info('Step 7: Party B : Receives a alleged message for modified trade')
        response_data = {'status': 'Alleged',
                         'trade_type': 'term',
                         'sendTo': self.Get_Value_From_Message(t2, 'SentBy'),
                         'allegedEvent_tradeId_TradeRefNbr': self.Get_Value_From_Message(t1, 'tradeId_TradeRefNbr')}
        r4 = self.Get_Response_Message_From_MQ(**response_data)
        self.log.info('Expected Result : Received')

        self.log.info('Step 8 : Repeat Steps 5-7 again for the trade')
        self.log.info('Expected Result : Trade Modified successfully')

    @istest
    @test_level('Functional')
    @epic(['MCPD-556'])
    @story(['MCPD-557'])
    @system_function('PTE: Termination (Full/Partial)')
    @responses(['SubmitterVendor'], ['Counterparty'])
    @submission('MQ')
    @log_per_test
    @timed
    @data(*combined_.combinations)
    def PTE_FullTermination_CancelOverModify_D2D_MQ(self, data_):
        """
        To Submit a full termination over a confirmed trade via MQ for which modify is submitted . Once trade is modified cancel is submitted on that trade

        Pre-Requisites:
        1. A Confirmed trade is available for termination
        2. A New Post trade for termination is available to be submitted via MQ
        3. Underlying trade is in confirmed status and not pending status-No Pending PTE in queue
        4. Modify termination trade is available to be submitted via MQ
        5. Cancel termination trade is available to be submitted by MQ

        """
        self.log.info('Step 1: Party A - A base confirmed trade  is available with Party A ')
        t1, t2, c1, c2 = self.Submit_Confirmed_New_Trade(data_['tradeFile'])
        self.log.info('Expected Result: Available')

        self.log.info("""Step 2: Party A: Submits a Partial Termination of some notional amount  via MQ with fields:
                                        Effective Date, Agreement Date, Post-Trade Payment:
                                        Post-Trade Payment Amount ,Post-Trade Payment Currency ,Post-Trade Payment Date ,Post-Trade Payment Payer ,Post-Trade Payment Receiver
                                        Affected Amount 1, Affected Currency 1, Affected Amount 2, Affected Currency 2,
                                        Outstanding Amount 1, Outstanding Currency 1, Outstanding Amount 2, Outstanding Currency 2
        								Validation = Affected Amount + Outstanding Amount= Initial trade notional amount """)
        notional = self.Get_Value_From_Message(t1, 'Put Currency Amount')
        product = self.Get_Value_From_Message(t1, 'Product Type')
        t3 = self.Submit_PTE_Termination_Trade_To_MQ(trade=self._load_trade_message(c1), product=product)
        self.log.info('Expected Result: Trade Submitted and validated')

        self.log.info('Step 3: Party A : Receives an unconfirmed termination message notification')
        response_data = {'status': 'Unconfirmed',
                         'trade_type': 'term',
                         'sendTo': self.Get_Value_From_Message(t1, 'SentBy'),
                         'assertedEvent_tradeId_TradeRefNbr': self.Get_Value_From_Message(t1, 'tradeId_TradeRefNbr')}
        r1 = self.Get_Response_Message_From_MQ(**response_data)
        self.log.info('Expected Result: Received')

        self.log.info('Step 4: Party B: Receives a Termination alleged message notification')
        response_data = {'status': 'Alleged',
                         'trade_type': 'term',
                         'sendTo': self.Get_Value_From_Message(t2, 'SentBy'),
                         'allegedEvent_tradeId_TradeRefNbr': self.Get_Value_From_Message(t1, 'tradeId_TradeRefNbr')}
        r2 = self.Get_Response_Message_From_MQ(**response_data)
        self.log.info('Expected Result: Received')

        self.log.info('Step 5: Party A : Submits a modify termination trade '
                      '-Validation = Affected Amount + Outstanding Amount= Initial trade notional amount')
        modifications = {'Currency': 'GBP'}
        t4 = self.Submit_Modified_Trade_To_MQ(t3, modifications)
        self.log.info('Expected Result: Submitted')

        self.log.info('Step 6: Party A : Receives an unconfirmed message for modified trade')
        response_data = {'status': 'Unconfirmed',
                         'trade_type': 'term',
                         'sendTo': self.Get_Value_From_Message(t1, 'SentBy'),
                         'assertedEvent_tradeId_TradeRefNbr': self.Get_Value_From_Message(t1, 'tradeId_TradeRefNbr')}
        r3 = self.Get_Response_Message_From_MQ(**response_data)
        self.log.info('Expected Result : Received')

        self.log.info('Step 7: Party B : Receives an alleged message for modified trade')
        response_data = {'status': 'Alleged',
                         'trade_type': 'term',
                         'sendTo': self.Get_Value_From_Message(t2, 'SentBy'),
                         'allegedEvent_tradeId_TradeRefNbr': self.Get_Value_From_Message(t1, 'tradeId_TradeRefNbr')}
        r4 = self.Get_Response_Message_From_MQ(**response_data)
        self.log.info('Expected Result : Received')

        self.log.info('Step 5: Party A: Submits a cancel trade for full termination submitted')
        cancel1 = self.Submit_Cancelled_Trade_To_MQ(t4)
        self.log.info('Expected Result :Cancel trade submitted')

        self.log.info('Step 6: Party A : Check a cancelled confirmed message is received by party A')
        response_data = {'status': 'Cancelled',
                         'trade_type': 'term',
                         'sendTo': self.Get_Value_From_Message(t1, 'SentBy'),
                         'assertedEvent_tradeId_TradeRefNbr': self.Get_Value_From_Message(t1, 'tradeId_TradeRefNbr')}
        r4 = self.Get_Response_Message_From_MQ(**response_data)
        self.log.info('Cancelled notification sent to Party A')

        self.log.info('Step 7: Party B :Check a cancel-alleged message is received by Party B')
        response_data = {'status': 'Cancel-Alleged',
                         'trade_type': 'term',
                         'sendTo': self.Get_Value_From_Message(t2, 'SentBy'),
                         'allegedEvent_tradeId_TradeRefNbr': self.Get_Value_From_Message(t1, 'tradeId_TradeRefNbr')}
        r5 = self.Get_Response_Message_From_MQ(**response_data)
        self.log.info('Cancel alleged message received')

    @istest
    @test_level('Functional')
    @epic(['MCPD-556'])
    @story(['MCPD-557'])
    @system_function('PTE: Termination (Full/Partial)')
    @responses(['SubmitterVendor'], ['Counterparty'])
    @submission('MQ')
    @log_per_test
    @timed
    @data(*combined_.combinations)
    def PTE_FullTerminationWithoutFee_Confirmed_D2D_MQ(self, data_):
        """
        To Submit a full termination without fee over a confirmed trade via MQ which matches and gives termination confirmed as end status

        Pre-Requisites:
        1. A Confirmed trade is available for termination
        2. A New Post trade for termination without fee is available to be submitted via MQ
        3. Underlying trade is in confirmed status and not pending status-No Pending PTE in queue

        """
        self.log.info('Step 1: Party A - A base confirmed trade  is available with Party A ')
        t1, t2, c1, c2 = self.Submit_Confirmed_New_Trade(data_['tradeFile'])
        self.log.info('Expected Result: Available')

        self.log.info("""Step 2: Party A: Submits a Partial Termination of some notional amount  via MQ with fields:
                                        Effective Date, Agreement Date, Post-Trade Payment:
                                        Post-Trade Payment Amount ,Post-Trade Payment Currency ,Post-Trade Payment Date ,Post-Trade Payment Payer ,Post-Trade Payment Receiver
                                        Affected Amount 1, Affected Currency 1, Affected Amount 2, Affected Currency 2,
                                        Outstanding Amount 1, Outstanding Currency 1, Outstanding Amount 2, Outstanding Currency 2
        								Validation = Affected Amount + Outstanding Amount= Initial trade notional amount """)
        notional = self.Get_Value_From_Message(t1, 'Put Currency Amount')
        product = self.Get_Value_From_Message(t1, 'Product Type')
        t3 = self.Submit_PTE_Termination_Trade_To_MQ(trade=self._load_trade_message(c1), product=product)
        self.log.info('Expected Result: Trade Submitted and validated')

        self.log.info('Step 3: Party A : Receives an unconfirmed termination message notification')
        response_data = {'status': 'Unconfirmed',
                         'trade_type': 'term',
                         'sendTo': self.Get_Value_From_Message(t1, 'SentBy'),
                         'assertedEvent_tradeId_TradeRefNbr': self.Get_Value_From_Message(t1, 'tradeId_TradeRefNbr')}
        r1 = self.Get_Response_Message_From_MQ(**response_data)
        self.log.info('Expected Result: Received')

        self.log.info('Step 4: Party B: Receives a Termination alleged message notification')
        response_data = {'status': 'Alleged',
                         'trade_type': 'term',
                         'sendTo': self.Get_Value_From_Message(t2, 'SentBy'),
                         'allegedEvent_tradeId_TradeRefNbr': self.Get_Value_From_Message(t1, 'tradeId_TradeRefNbr')}
        r2 = self.Get_Response_Message_From_MQ(**response_data)
        self.log.info('Expected Result: Received')

        self.log.info('Step 5: Party B: Submits a matching termination trade into the system')
        trade_ref_no = self.Get_Trade_Ref_Number(t2)
        t4 = self.Submit_PTE_Termination_Trade_To_MQ(self._load_trade_message(t3, product=product), trade_ref_no,
                                                     switch_party=True, product=product, type='TERMWITHOUTFEE')
        self.log.info('Expected Result: Submitted')

        self.log.info('Step 6: Party A : Receives a  confirmed Termination notification')
        response_data = {'status': 'Confirmed',
                         'trade_type': 'term',
                         'sendTo': self.Get_Value_From_Message(t2, 'SentBy'),
                         'term_assertedEvent_TradeRefNbr': self.Get_Value_From_Message(t2, 'tradeId_TradeRefNbr')}
        r3 = self.Get_Response_Message_From_MQ(**response_data)
        self.log.info('Expected Result: Received')

        self.log.info('Step 7: Party B : Receives a confirmed termination notification')
        response_data = {'status': 'Confirmed',
                         'trade_type': 'term',
                         'sendTo': self.Get_Value_From_Message(t1, 'SentBy'),
                         'term_assertedEvent_TradeRefNbr': self.Get_Value_From_Message(t1, 'tradeId_TradeRefNbr')}
        r4 = self.Get_Response_Message_From_MQ(**response_data)
        self.log.info('Expected Result: Received')

        self.log.info('Step 8: Party A: submits Partial Termination over Full terminated trade')
        self.log.info('Expected Result: Partial termination should be rejected')


@istest
@matching_data
class PartialTerminations(FunctionalLevelBase):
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
         'tradeFile': os.path.join(base_dir, 'fxbarrier', 'py_FXBARRIEROPTION_TRADE_New_A_To_MarkitSERV_Submit_American.xml')},
        {'tradeIndex': 'FXBarrier_2',
         'tradeFile': os.path.join(base_dir, 'fxbarrier', 'py_FXBARRIEROPTION_TRADE_New_A_To_MarkitSERV_Submit_European.xml')},
        {'tradeIndex': 'FXNDBarrier_1',
         'tradeFile': os.path.join(base_dir, 'fxndbarrier', 'py_FXNDBARRIEROPTION_TRADE_New_A_To_MarkitSERV_Submit_American.xml')},
        {'tradeIndex': 'FXNDBarrier_2',
         'tradeFile': os.path.join(base_dir, 'fxndbarrier', 'py_FXNDBARRIEROPTION_TRADE_New_A_To_MarkitSERV_Submit_European.xml')}
        ]
    trade_updates = [
        {'dataIndex': 1, 'dataUpdates': {}}
     ]

    combined_ = DataCombinations(trade_data, trade_updates)

    def __init__(self):
        super(PartialTerminations, self).__init__()

    @istest
    @test_level('Functional')
    @epic(['MCPD-556'])
    @story(['MCPD-557'])
    @system_function('PTE: Termination (Full/Partial)')
    @responses(['SubmitterVendor'],['Counterparty'])
    @submission('MQ')
    @log_per_test
    @timed
    @data(*combined_.combinations)
    def PTE_PartialTermination_Confirmed_D2D_MQ(self, data_):
        """
        To Submit a partial termination over a confirmed trade via Mq which matches and gives termination confirmed as end status

        Pre-Requisites:
        1. A Confirmed trade is available for termination
        2. A New Post trade for termination is available to be submitted via MQ
        3. Underlying trade is in confirmed status and not pending status-No Pending PTE in queue

        """
        self.log.info('Step 1: Party A - A base confirmed trade  is available with Party A ')
        t1, t2, c1, c2 = self.Submit_Confirmed_New_Trade(data_['tradeFile'])
        self.log.info('Expected Result: Available')

        self.log.info("""Step 2: Party A: Submits a Partial Termination of some notional amount  via MQ with fields:
                                Effective Date, Agreement Date, Post-Trade Payment:
                                Post-Trade Payment Amount ,Post-Trade Payment Currency ,Post-Trade Payment Date ,Post-Trade Payment Payer ,Post-Trade Payment Receiver
                                Affected Amount 1, Affected Currency 1, Affected Amount 2, Affected Currency 2,
                                Outstanding Amount 1, Outstanding Currency 1, Outstanding Amount 2, Outstanding Currency 2
                        Validation = Affected Amount + Outstanding Amount= Initial trade notional amount """)
        notional = self.Get_Value_From_Message(t1, 'Put Currency Amount')
        product = self.Get_Value_From_Message(t1, 'Product Type')
        t3 = self.Submit_PTE_Termination_Trade_To_MQ(trade=self._load_trade_message(c1), notional=notional,
                                                     partial_term=True, partial_percentage='50', product=product)
        self.log.info('Expected Result: Trade Submitted and validated')

        self.log.info('Step 3: Party A : Receives a unconfirmed termination message notification')
        response_data = {'status': 'Unconfirmed',
                         'trade_type': 'term',
                         'sendTo': self.Get_Value_From_Message(t1, 'SentBy'),
                         'assertedEvent_tradeId_TradeRefNbr': self.Get_Value_From_Message(t1, 'tradeId_TradeRefNbr')}
        r1 = self.Get_Response_Message_From_MQ(**response_data)
        self.log.info('Expected Result: Received')

        self.log.info('Step 4: Party B: Receives a Termination alleged message notification')
        response_data = {'status': 'Alleged',
                         'trade_type': 'term',
                         'sendTo': self.Get_Value_From_Message(t2, 'SentBy'),
                         'allegedEvent_tradeId_TradeRefNbr': self.Get_Value_From_Message(t1, 'tradeId_TradeRefNbr')}
        r2 = self.Get_Response_Message_From_MQ(**response_data)
        self.log.info('Expected Result: Received')

        self.log.info('Step 5: Party B: Submits a  matching termination trade into the system')
        trade_ref_no = self.Get_Trade_Ref_Number(t2)
        t4 = self.Submit_PTE_Termination_Trade_To_MQ(self._load_trade_message(t3, product=product), trade_ref_no,
                                                     switch_party=True, product=product, notional=notional,
                                                     partial_term=True, partial_percentage='50')
        self.log.info('Expected Result: Submitted')

        self.log.info('Step 6: Party A : Receives a  confirmed Termination notification')
        response_data = {'status': 'Confirmed',
                         'trade_type': 'term',
                         'sendTo': self.Get_Value_From_Message(t2, 'SentBy'),
                         'term_assertedEvent_TradeRefNbr': self.Get_Value_From_Message(t2, 'tradeId_TradeRefNbr')}
        r3 = self.Get_Response_Message_From_MQ(**response_data)
        self.log.info('Expected Result: Received')

        self.log.info('Step 7: Party B : Receives a confirmed termination notification')
        response_data = {'status': 'Confirmed',
                         'trade_type': 'term',
                         'sendTo': self.Get_Value_From_Message(t1, 'SentBy'),
                         'term_assertedEvent_TradeRefNbr': self.Get_Value_From_Message(t1, 'tradeId_TradeRefNbr')}
        r4 = self.Get_Response_Message_From_MQ(**response_data)
        self.log.info('Expected Result: Received')

        self.log.info('Step 8: Verify Amount after perfroming partial termination is correct '
                      'Outstanding amount =  Trade notional amount of base trade on which Partial term performed- partial termination affected amount')
        self.log.info('Expected Result: Amount Reflected Correctly')

    @istest
    @test_level('Functional')
    @epic(['MCPD-556'])
    @story(['MCPD-557'])
    @system_function('PTE: Termination (Full/Partial)')
    @responses(['SubmitterVendor'],['Counterparty'])
    @submission('MQ')
    @log_per_test
    @timed
    @data(*combined_.combinations)
    def PTE_PartialTermination_UnConfirmed_D2D_MQ(self, data_):
        """
        To Submit a partial termination over a confirmed trade via MQ for which no matching trade exists and it goes into termination unconfirmed status

        Pre-Requisites:
        1. A Confirmed trade is available for termination
        2. A New Post trade for termination is available to be submitted via MQ
        3. Underlying trade is in confirmed status and not pending status-No Pending PTE in queue
        """

        self.log.info('Step 1: Party A - A base confirmed trade  is available with Party A')
        t1, t2, c1, c2 = self.Submit_Confirmed_New_Trade(data_['tradeFile'])
        self.log.info('Expected Result: Available')

        self.log.info("""Step 2: Party A: Submits a Partial Termination of some notional amount  via MQ with fields:
                Effective Date, Agreement Date, Post-Trade Payment:
                Post-Trade Payment Amount ,Post-Trade Payment Currency ,Post-Trade Payment Date ,Post-Trade Payment Payer ,Post-Trade Payment Receiver
                Affected Amount 1, Affected Currency 1, Affected Amount 2, Affected Currency 2,
                Outstanding Amount 1, Outstanding Currency 1, Outstanding Amount 2, Outstanding Currency 2
                Validation = Affected Amount + Outstanding Amount= Initial trade notional amount """)
        notional = self.Get_Value_From_Message(t1, 'Put Currency Amount')
        product = self.Get_Value_From_Message(t1, 'Product Type')
        t3 = self.Submit_PTE_Termination_Trade_To_MQ(trade=self._load_trade_message(c1), notional=notional,
                                                     partial_term=True, partial_percentage='50', product=product)
        self.log.info('Expected Result: Trade Submitted and validated')

        self.log.info('Step 3: Party A : Receives a unconfirmed termination message notification')
        response_data = {'status': 'Unconfirmed',
                         'trade_type': 'term',
                         'sendTo': self.Get_Value_From_Message(t1, 'SentBy'),
                         'assertedEvent_tradeId_TradeRefNbr': self.Get_Value_From_Message(t1, 'tradeId_TradeRefNbr')}
        r1 = self.Get_Response_Message_From_MQ(**response_data)
        self.log.info('Expected Result: Received')

        self.log.info('Step 4: Party B: Receives a Termination alleged message notification')
        response_data = {'status': 'Alleged',
                         'trade_type': 'term',
                         'sendTo': self.Get_Value_From_Message(t2, 'SentBy'),
                         'allegedEvent_tradeId_TradeRefNbr': self.Get_Value_From_Message(t1, 'tradeId_TradeRefNbr')}
        r2 = self.Get_Response_Message_From_MQ(**response_data)
        self.log.info('Expected Result: Received')

        self.log.info('Step 5: Verify Amount after perfroming partial termination is correct '
                      'Outstanding amount =  Trade notional amount of base trade on which Partial term performed- partial termination affected amount')
        self.log.info('Expected Result: Amount Reflected Correctly')

        self.log.info('Step 6: Check that no matching trade submitted by party B exists for this termination and it remains in unconfirmed until match found')
        self.log.info('Expected Result: No matching trade exists ')


    @istest
    @test_level('Functional')
    @epic(['MCPD-556'])
    @story(['MCPD-557'])
    @system_function('PTE: Termination (Full/Partial)')
    @responses(['SubmitterVendor'],['Counterparty'])
    @submission('MQ')
    @log_per_test
    @timed
    @data(*combined_.combinations)
    def PTE_PartialTermination_Cancelled_D2D_MQ(self, data_):
        """
        To Submit a partial termination over a confirmed trade via MQ for which cancel is submitted by submitter and end status becomes cancelled        Pre-Requisites:
        1. A Confirmed trade is available for termination
        2. A New Post trade for termination is available to be submitted via MQ
        3. Underlying trade is in confirmed status and not pending status-No Pending PTE in queue
        4. Cancel termination trade is available to be submitted via MQ
        """
        self.log.info('Step 1: Party A - A base confirmed trade  is available with Party A')
        t1, t2, c1, c2 = self.Submit_Confirmed_New_Trade(data_['tradeFile'])
        self.log.info('Expected Result: Available')

        self.log.info("""Step 2: Party A: Submits a Partial Termination of some notional amount  via MQ with fields:
                                        Effective Date, Agreement Date, Post-Trade Payment:
                                        Post-Trade Payment Amount ,Post-Trade Payment Currency ,Post-Trade Payment Date ,Post-Trade Payment Payer ,Post-Trade Payment Receiver
                                        Affected Amount 1, Affected Currency 1, Affected Amount 2, Affected Currency 2,
                                        Outstanding Amount 1, Outstanding Currency 1, Outstanding Amount 2, Outstanding Currency 2
                						Validation = Affected Amount + Outstanding Amount= Initial trade notional amount """)
        notional = self.Get_Value_From_Message(t1, 'Put Currency Amount')
        product = self.Get_Value_From_Message(t1, 'Product Type')
        t3 = self.Submit_PTE_Termination_Trade_To_MQ(trade=self._load_trade_message(c1), notional=notional,
                                                     partial_term=True, partial_percentage='50', product=product)
        self.log.info('Expected Result: Trade Submitted and validated')

        self.log.info('Step 3: Party A : Receives an unconfirmed termination message notification')
        response_data = {'status': 'Unconfirmed',
                         'trade_type': 'term',
                         'sendTo': self.Get_Value_From_Message(t1, 'SentBy'),
                         'assertedEvent_tradeId_TradeRefNbr': self.Get_Value_From_Message(t1, 'tradeId_TradeRefNbr')}
        r1 = self.Get_Response_Message_From_MQ(**response_data)
        self.log.info('Expected Result: Received')

        self.log.info('Step 4: Party B: Receives a Termination alleged message notification')
        response_data = {'status': 'Alleged',
                         'trade_type': 'term',
                         'sendTo': self.Get_Value_From_Message(t2, 'SentBy'),
                         'allegedEvent_tradeId_TradeRefNbr': self.Get_Value_From_Message(t1, 'tradeId_TradeRefNbr')}
        r2 = self.Get_Response_Message_From_MQ(**response_data)
        self.log.info('Expected Result: Received')

        self.log.info('Step 5: Party A: Submits a cancel trade for partial termination submitted')
        cancel1 = self.Submit_Cancelled_Trade_To_MQ(t3)
        self.log.info('Expected Result :Cancel trade submitted')

        self.log.info('Step 6: Party A : Check a cancelled confirmed message is received by party A ')
        response_data = {'status': 'Cancelled',
                         'trade_type': 'term',
                         'sendTo': self.Get_Value_From_Message(t1, 'SentBy'),
                         'assertedEvent_tradeId_TradeRefNbr': self.Get_Value_From_Message(t1, 'tradeId_TradeRefNbr')}
        r3 = self.Get_Response_Message_From_MQ(**response_data)
        self.log.info('Cancelled notification sent to Party A')

        self.log.info('Step 7: Party B :Check a cancel-alleged message is received by Party B')
        response_data = {'status': 'Cancel-Alleged',
                         'trade_type': 'term',
                         'sendTo': self.Get_Value_From_Message(t2, 'SentBy'),
                         'allegedEvent_tradeId_TradeRefNbr': self.Get_Value_From_Message(t1, 'tradeId_TradeRefNbr')}
        r4 = self.Get_Response_Message_From_MQ(**response_data)
        self.log.info('Cancel alleged message received')

    @istest
    @test_level('Functional')
    @epic(['MCPD-556'])
    @story(['MCPD-557'])
    @system_function('PTE: Termination (Full/Partial)')
    @responses(['SubmitterVendor'],['Counterparty'])
    @submission('MQ')
    @log_per_test
    @timed
    @data(*combined_.combinations)
    def PTE_PartialTermination_ModifyUnconfirmed_D2D_MQ(self, data_):
        """
        To Submit a partial termination over a confirmed trade via MQ for which modify is submitted and trade remains in unconfirmed status

        Pre-Requisites:
        1. A Confirmed trade is available for termination
        2. A New Post trade for termination is available to be submitted via MQ
        3. Underlying trade is in confirmed status and not pending status-No Pending PTE in queue
        4. Modify termination trade is available to be submitted via MQ
        5. Match doesn't exist for termination trade submitted and it's in unconfirmed status
        """

        self.log.info('Step 1: Party A - A base confirmed trade  is available with Party A')
        t1, t2, c1, c2 = self.Submit_Confirmed_New_Trade(data_['tradeFile'])
        self.log.info('Expected Result: Available')

        self.log.info("""Step 2: Party A: Submits a Partial Termination of some notional amount  via MQ with fields:
                                        Effective Date, Agreement Date, Post-Trade Payment:
                                        Post-Trade Payment Amount ,Post-Trade Payment Currency ,Post-Trade Payment Date ,Post-Trade Payment Payer ,Post-Trade Payment Receiver
                                        Affected Amount 1, Affected Currency 1, Affected Amount 2, Affected Currency 2,
                                        Outstanding Amount 1, Outstanding Currency 1, Outstanding Amount 2, Outstanding Currency 2
        								Validation = Affected Amount + Outstanding Amount= Initial trade notional amount """)
        notional = self.Get_Value_From_Message(t1, 'Put Currency Amount')
        product = self.Get_Value_From_Message(t1, 'Product Type')
        t3 = self.Submit_PTE_Termination_Trade_To_MQ(trade=self._load_trade_message(c1), notional=notional,
                                                     partial_term=True, partial_percentage='50', product=product)
        self.log.info('Expected Result: Trade Submitted and validated')

        self.log.info('Step 3: Party A : Receives a unconfirmed termination message notification')
        response_data = {'status': 'Unconfirmed',
                         'trade_type': 'term',
                         'sendTo': self.Get_Value_From_Message(t1, 'SentBy'),
                         'assertedEvent_tradeId_TradeRefNbr': self.Get_Value_From_Message(t1, 'tradeId_TradeRefNbr')}
        r1 = self.Get_Response_Message_From_MQ(**response_data)
        self.log.info('Expected Result: Received')

        self.log.info('Step 4: Party B: Receives a Termination alleged message notification')
        response_data = {'status': 'Alleged',
                         'trade_type': 'term',
                         'sendTo': self.Get_Value_From_Message(t2, 'SentBy'),
                         'allegedEvent_tradeId_TradeRefNbr': self.Get_Value_From_Message(t1, 'tradeId_TradeRefNbr')}
        r2 = self.Get_Response_Message_From_MQ(**response_data)
        self.log.info('Expected Result: Received')

        self.log.info('Step 5: Party A : Submits a modify termination trade  '
                      'Validation = Affected Amount + Outstanding Amount= Initial trade notional amount')
        modifications = {'Currency': 'GBP'}
        t4 = self.Submit_Modified_Trade_To_MQ(t3, modifications)
        self.log.info('Expected Result: Submitted')

        self.log.info('Step 6: Party A : Receives a unconfirmed message for modified trade')
        response_data = {'status': 'Unconfirmed',
                         'trade_type': 'term',
                         'sendTo': self.Get_Value_From_Message(t1, 'SentBy'),
                         'assertedEvent_tradeId_TradeRefNbr': self.Get_Value_From_Message(t1, 'tradeId_TradeRefNbr')}
        r3 = self.Get_Response_Message_From_MQ(**response_data)
        self.log.info('Expected Result : Received')

        self.log.info('Step 7: Party B : Receives a alleged message for modified trade ')
        response_data = {'status': 'Alleged',
                         'trade_type': 'term',
                         'sendTo': self.Get_Value_From_Message(t2, 'SentBy'),
                         'allegedEvent_tradeId_TradeRefNbr': self.Get_Value_From_Message(t1, 'tradeId_TradeRefNbr')}
        r4 = self.Get_Response_Message_From_MQ(**response_data)
        self.log.info('Expected Result : Received')

        self.log.info('Step 8: Verify Amount after performing partial termination is correct '
                      'Outstanding amount =  Trade notional amount of base trade on which Partial term performed- partial termination affected amount')

        self.log.info('Expected Result: Amount Reflected Correctly')


    @istest
    @test_level('Functional')
    @epic(['MCPD-556'])
    @story(['MCPD-557'])
    @system_function('PTE: Termination (Full/Partial)')
    @responses(['SubmitterVendor'],['Counterparty'])
    @submission('MQ')
    @log_per_test
    @timed
    @data(*combined_.combinations)
    def PTE_PartialTermination_ModifyConfirmed_D2D_MQ(self, data_):
        """
        To Submit a partial termination over a confirmed trade via MQ for which modify is submitted and trade remains moves into confirmed status once a matching trade is found

        Pre-Requisites:
        1. A Confirmed trade is available for termination
        2. A New Post trade for termination is available to be submitted via MQ
        3. Underlying trade is in confirmed status and not pending status-No Pending PTE in queue
        4. Modify termination trade is available to be submitted via MQ

        """

        self.log.info('Step 1: Party A - A base confirmed trade  is available with Party A')
        t1, t2, c1, c2 = self.Submit_Confirmed_New_Trade(data_['tradeFile'])
        self.log.info('Expected Result: Available')

        self.log.info("""Step 2: Party A: Submits a Partial Termination of some notional amount  via MQ with fields:
                                                    Effective Date, Agreement Date, Post-Trade Payment:
                                                    Post-Trade Payment Amount ,Post-Trade Payment Currency ,Post-Trade Payment Date ,Post-Trade Payment Payer ,Post-Trade Payment Receiver
                                                    Affected Amount 1, Affected Currency 1, Affected Amount 2, Affected Currency 2,
                                                    Outstanding Amount 1, Outstanding Currency 1, Outstanding Amount 2, Outstanding Currency 2
                    								Validation = Affected Amount + Outstanding Amount= Initial trade notional amount """)
        notional = self.Get_Value_From_Message(t1, 'Put Currency Amount')
        product = self.Get_Value_From_Message(t1, 'Product Type')
        t3 = self.Submit_PTE_Termination_Trade_To_MQ(trade=self._load_trade_message(c1), notional=notional,
                                                 partial_term=True, partial_percentage='50', product=product)
        self.log.info('Expected Result: Trade Submitted and validated')

        self.log.info('Step 3: Party A : Receives a unconfirmed termination message notification')
        response_data = {'status': 'Unconfirmed',
                         'trade_type': 'term',
                         'sendTo': self.Get_Value_From_Message(t1, 'SentBy'),
                         'assertedEvent_tradeId_TradeRefNbr': self.Get_Value_From_Message(t1, 'tradeId_TradeRefNbr')}
        r1 = self.Get_Response_Message_From_MQ(**response_data)
        self.log.info('Expected Result: Received')

        self.log.info('Step 4: Party B: Receives a Termination alleged message notification')
        response_data = {'status': 'Alleged',
                         'trade_type': 'term',
                         'sendTo': self.Get_Value_From_Message(t2, 'SentBy'),
                         'allegedEvent_tradeId_TradeRefNbr': self.Get_Value_From_Message(t1, 'tradeId_TradeRefNbr')}
        r2 = self.Get_Response_Message_From_MQ(**response_data)
        self.log.info('Expected Result: Received')

        self.log.info('Step 5: Party A : Submits a modify termination trade  '
                      'Validation = Affected Amount + Outstanding Amount= Initial trade notional amount')
        modifications = {'Currency': 'GBP'}
        t4 = self.Submit_Modified_Trade_To_MQ(t3, modifications)
        self.log.info('Expected Result: Submitted')

        self.log.info('Step 6: Party A : Receives an Unconfirmed message for modified trade')
        response_data = {'status': 'Unconfirmed',
                        'trade_type': 'term',
                        'sendTo': self.Get_Value_From_Message(t1, 'SentBy'),
                        'assertedEvent_tradeId_TradeRefNbr': self.Get_Value_From_Message(t1, 'tradeId_TradeRefNbr')}
        r3 = self.Get_Response_Message_From_MQ(**response_data)
        self.log.info('Expected Result : Received')

        self.log.info('Step 7: Party B : Receives an Alleged message for modified trade ')
        response_data = {'status': 'Alleged',
                         'trade_type': 'term',
                         'sendTo': self.Get_Value_From_Message(t2, 'SentBy'),
                         'allegedEvent_tradeId_TradeRefNbr': self.Get_Value_From_Message(t1, 'tradeId_TradeRefNbr')}
        r4 = self.Get_Response_Message_From_MQ(**response_data)
        self.log.info('Expected Result : Received')

        self.log.info('Step 8 : Party B : Submiited a matching termination trade')
        trade_ref_no = self.Get_Trade_Ref_Number(t2)
        t5 = self.Submit_PTE_Termination_Trade_To_MQ(self._load_trade_message(t4, product=product), trade_ref_no,
                                                     switch_party=True, product=product, notional=notional,
                                                     partial_term=True, partial_percentage='50')
        self.log.info(' Expected Result : Submitted')

        self.log.info('Step 9 : Trades matched and received below : '
                      'Party A - Receives a confirmed termination'
                      'Party B - Receives a confirmed termination')
        response_data = {'status': 'Confirmed',
                         'trade_type': 'term',
                         'sendTo': self.Get_Value_From_Message(t2, 'SentBy'),
                         'term_assertedEvent_TradeRefNbr': self.Get_Value_From_Message(t2, 'tradeId_TradeRefNbr')}
        r5 = self.Get_Response_Message_From_MQ(**response_data)
        response_data = {'status': 'Confirmed',
                         'trade_type': 'term',
                         'sendTo': self.Get_Value_From_Message(t1, 'SentBy'),
                         'term_assertedEvent_TradeRefNbr': self.Get_Value_From_Message(t1, 'tradeId_TradeRefNbr')}
        r4 = self.Get_Response_Message_From_MQ(**response_data)
        self.log.info('Notifications Received')

        self.log.info('Step 10: Verify Amount after perfroming partial termination is correct '
                      'Outstanding amount =  Trade notional amount of base trade on which Partial term performed- partial termination affected amount')

        self.log.info('Expected Result: Amount Reflected Correctly')

    @istest
    @test_level('Functional')
    @epic(['MCPD-556'])
    @story(['MCPD-557'])
    @system_function('PTE: Termination (Full/Partial)')
    @responses(['SubmitterVendor'],['Counterparty'])
    @submission('MQ')
    @log_per_test
    @timed
    @data(*combined_.combinations)
    def PTE_PartialTermination_Error_D2D_MQ(self, data_):
        """
        To Submit a partial termination over a confirmed trade via MQ which contains buisness errors and trade goes in Error state
        Pre-Requisites:
        1. A Confirmed trade is available for termination
        2. A New Post trade for termination is available to be submitted via MQ which contains business errors
        3. Underlying trade is in confirmed status and not pending status-No Pending PTE in queue

        """

        self.log.info('Step 1: Party A - A base confirmed trade  is available with Party A ')
        self.log.info('Expected Result: Available')


        self.log.info('''Step 2: Party A: Submits a Termination of partial notional amount  via MQ  with fields (We need to submit Submit Post Trade Payment Payer in Error that is Alphanumeric value >20 ):
                                •Effective Date
                                •Agreement Date
                                •Post-Trade Payment:
                                Post-Trade Payment Amount ,Post-Trade Payment Currency ,Post-Trade Payment Date ,Post-Trade Payment Payer ,Post-Trade Payment Receiver
                                •Affected Amount 1
                                •Affected Currency 1
                                •Affected Amount 2
                                •Affected Currency 2
                                •Outstanding Amount 1
                                •Outstanding Currency 1
                                •Outstanding Amount 2
                                •Outstanding Currency 2

                        Validation = Affected Amount + Outstanding Amount= Initial trade notional amount ''')
        self.log.info('Expected Result: Trade Submitted and validated')

        self.log.info('Step 3: Trade goes in Error state')
        self.log.info('Expected Result : Trade in Error state')


    @istest
    @test_level('Functional')
    @epic(['MCPD-556'])
    @story(['MCPD-557'])
    @system_function('PTE: Termination (Full/Partial)')
    @responses(['SubmitterVendor'],['Counterparty'])
    @submission('MQ')
    @log_per_test
    @timed
    @data(*combined_.combinations)
    def PTE_PartialTermination_ErrorModifyError_D2D_MQ(self, data_):
        """
        To Submit a Partial termination over a confirmed trade via MQ which contains buisness errors and trade goes in Error state. User again submits a modify to resolve errors but still some buisness errors are not resolved

        Pre-Requisites:
        1. A Confirmed trade is available for termination
        2. A New Post trade for termination is available to be submitted via MQ which contains business errors
        3. Underlying trade is in confirmed status and not pending status-No Pending PTE in queue
        4. Modify PTE is available

        """

        self.log.info('Step 1: Party A - A base confirmed trade  is available with Party A ')
        self.log.info('Expected Result: Available')


        self.log.info('''Step 2: Party A: Submits a Partial Termination of some notional amount  via MQ with fields (We need to submit Submit Post Trade Payment Payer in Error that is Alphanumeric value >20 ):
                                •Effective Date
                                •Agreement Date
                                •Post-Trade Payment:
                                Post-Trade Payment Amount ,Post-Trade Payment Currency ,Post-Trade Payment Date ,Post-Trade Payment Payer ,Post-Trade Payment Receiver
                                •Affected Amount 1
                                •Affected Currency 1
                                •Affected Amount 2
                                •Affected Currency 2
                                •Outstanding Amount 1
                                •Outstanding Currency 1
                                •Outstanding Amount 2
                                •Outstanding Currency 2

                        Validation = Affected Amount + Outstanding Amount= Initial trade notional amount ''')
        self.log.info('Expected Result: Trade Submitted and validated')

        self.log.info('Step 3: Trade goes in Error state')
        self.log.info('Expected Result : Trade in Error state')

        self.log.info('Step 4 :Submit a modify trade to resolve business errors but still request contains somne business errors (Submit Post Trade Payment Payer in Error that is Alphanumeric value >20 )'
                      'Validation = Affected Amount + Outstanding Amount= Initial trade notional amount')
        self.log.info('Expected Result : Trade goes in Error state')

    @istest
    @test_level('Functional')
    @epic(['MCPD-556'])
    @story(['MCPD-557'])
    @system_function('PTE: Termination (Full/Partial)')
    @responses(['SubmitterVendor'],['Counterparty'])
    @submission('MQ')
    @log_per_test
    @timed
    @data(*combined_.combinations)
    def PTE_PartialTermination_ErrorConfirmed_D2D_MQ(self, data_):
        """
        To Submit a Partial termination over a confirmed trade via MQ which contains buisness errors and trade goes in Error state. User again submits a modify to resolve and trade goes in confirmed state once matching trade is found
        Pre-Requisites:
        1. A Confirmed trade is available for termination
        2. A New Post trade for termination is available to be submitted via MQ which contains business errors
        3. Underlying trade is in confirmed status and not pending status-No Pending PTE in queue
        4. Modify PTE is available

        """

        self.log.info('Step 1: Party A - A base confirmed trade  is available with Party A ')
        self.log.info('Expected Result: Available')


        self.log.info('''Step 2: Party A: Submits a Partial Termination of some notional amount  via MQ with fields and buisness errors:
                                •Effective Date
                                •Agreement Date
                                •Post-Trade Payment:
                                Post-Trade Payment Amount ,Post-Trade Payment Currency ,Post-Trade Payment Date ,Post-Trade Payment Payer ,Post-Trade Payment Receiver
                                •Affected Amount 1
                                •Affected Currency 1
                                •Affected Amount 2
                                •Affected Currency 2
                                •Outstanding Amount 1
                                •Outstanding Currency 1
                                •Outstanding Amount 2
                                •Outstanding Currency 2

                        Validation = Affected Amount + Outstanding Amount= Initial trade notional amount ''')
        self.log.info('Expected Result: Trade Submitted and validated')

        self.log.info('Step 3: Trade goes in Error state')
        self.log.info('Expected Result : Trade in Error state')

        self.log.info('Step 4 : Submit a modify trade to resolve business errors'
                      'Validation = Affected Amount + Outstanding Amount= Initial trade notional amount')
        self.log.info('Expected Result :Modified trade submitted ')

        self.log.info('Step 5 : Party A : Receives Unconfirmed trade notification'
                                'Party B : Receives alleged termination notification')
        self.log.info('Expected Result : Notification received')

        self.log.info('Step 6 : Party B : Submits a matching trade for termination')
        self.log.info('Expected Result: Matching trade submitted')

        self.log.info('Step 7 : Party A : Receives a confirmed notification ; Party B : Receives a confirmed notification')
        self.log.info('Expected Result :Confirmed termination notification sent to both parties ')

        self.log.info('Step 10: Verify Amount after perfroming partial termination is correct '
                      'Outstanding amount =  Trade notional amount of base trade on which Partial term performed- partial termination affected amount')

        self.log.info('Expected Result: Amount Reflected Correctly')

    @istest
    @test_level('Functional')
    @epic(['MCPD-556'])
    @story(['MCPD-557'])
    @system_function('PTE: Termination (Full/Partial)')
    @responses(['SubmitterVendor'],['Counterparty'])
    @submission('MQ')
    @log_per_test
    @timed
    @data(*combined_.combinations)
    def PTE_PartialTermination_ModifyError_D2D_MQ(self, data_):
        """
        To Submit a Partial termination over a confirmed trade via MQ .User then submits a modify action on unconfirmed trade which goes in error as it contains buisness errors.
        Pre-Requisites:
        1. A Confirmed trade is available for termination
        2. A New Post trade for termination is available to be submitted via MQ which contains business errors
        3. Underlying trade is in confirmed status and not pending status-No Pending PTE in queue
        4. Modify PTE with business errors is available

        """

        self.log.info('Step 1: Party A - A base confirmed trade  is available with Party A ')
        self.log.info('Expected Result: Available')


        self.log.info('''Step 2: Party A: Submits a Partial Termination of some notional amount  via MQ with fields :
                                •Effective Date
                                •Agreement Date
                                •Post-Trade Payment:
                                Post-Trade Payment Amount ,Post-Trade Payment Currency ,Post-Trade Payment Date ,Post-Trade Payment Payer ,Post-Trade Payment Receiver
                                •Affected Amount 1
                                •Affected Currency 1
                                •Affected Amount 2
                                •Affected Currency 2
                                •Outstanding Amount 1
                                •Outstanding Currency 1
                                •Outstanding Amount 2
                                •Outstanding Currency 2

                        Validation = Affected Amount + Outstanding Amount= Initial trade notional amount ''')
        self.log.info('Expected Result: Trade Submitted and validated')

        self.log.info('Step 3 : Party A : Receives Unconfirmed trade notification'
                                'Party B : Receives alleged termination notification')
        self.log.info('Expected Result : Notification received')

        self.log.info('Step 4: Party A : Submits a modify termination trade which contains business errors (Submit Post Trade Payment Payer in Error that is Alphanumeric value >20)'
                      'Validation = Termination Affected Amount (t2)+ Termination Outstanding Amount(t2)= Initial trade notional amount(t1)')
        self.log.info('Expected Result : Modified trade submitted')

        self.log.info('Step 5 : Trade goes in Error state')
        self.log.info(' Expected Result : Trade went in Error')

    @istest
    @test_level('Functional')
    @epic(['MCPD-556'])
    @story(['MCPD-557'])
    @system_function('PTE: Termination (Full/Partial)')
    @responses(['SubmitterVendor'],['Counterparty'])
    @submission('MQ')
    @log_per_test
    @timed
    @data(*combined_.combinations)
    def PTE_PartialTermination_ErrorCancel_D2D_MQ(self, data_):
        """
        To Submit a Partial termination over a confirmed trade via MQ .Termination submitted was in error and submitter calls a  cancel on that trade

        Pre-Requisites:
        1. A Confirmed trade is available for termination
        2. A New Post trade for termination is available to be submitted via MQ which contains business errors
        3. Underlying trade is in confirmed status and not pending status-No Pending PTE in queue
        4. Cancel PTE is available

        """

        self.log.info('Step 1: Party A - A base confirmed trade  is available with Party A ')
        self.log.info('Expected Result: Available')

        self.log.info('Step 2 : Party A : Submits a Partial termination over MQ which contains business errors ( Submit Post Trade Payment Payer in Error that is Alphanumeric value >20)'
                      'Validation = Termination Affected Amount (t2)+ Termination Outstanding Amount(t2)= Initial trade notional amount(t1)')
        self.log.info('Expected Result : Submitted')

        self.log.info('Step 3 :Trade goes in Error state ')
        self.log.info('Expected Result :Trade in Error state')

        self.log.info('Step 4: Party A : Submits a cancel for trade in Error')
        self.log.info('Expected Result: Cancel trade submitted')

        self.log.info('Step 5: Party A : Receives a cancelled trade ; Party B : Receives a cancel -allege')
        self.log.info('Expected Result : Cancelled and cancel-allege messages received')

    @istest
    @test_level('Functional')
    @epic(['MCPD-556'])
    @story(['MCPD-557'])
    @system_function('PTE: Termination (Full/Partial)')
    @responses(['SubmitterVendor'],['Counterparty'])
    @submission('MQ')
    @log_per_test
    @timed
    @data(*combined_.combinations)
    def PTE_MultiplePartialTermination_Confirmed_D2D_MQ(self, data_):
        """
        To Submit multiple partial terminations over a confirmed trade via Mq which matches and gives termination confirmed as end status

        Pre-Requisites:
        1. A Confirmed trade is available for termination
        2. A New Post trade for termination is available to be submitted via MQ
        3. Underlying trade is in confirmed status and not pending status-No Pending PTE in queue

        """
        self.log.info('Step 1: Party A - A base confirmed trade  is available with Party A ')
        t1, t2, c1, c2 = self.Submit_Confirmed_New_Trade(data_['tradeFile'])
        self.log.info('Expected Result: Available')

        self.log.info("""Step 2: Party A: Submits a Partial Termination of some notional amount  via MQ with fields:
                                                Effective Date, Agreement Date, Post-Trade Payment:
                                                Post-Trade Payment Amount ,Post-Trade Payment Currency ,Post-Trade Payment Date ,Post-Trade Payment Payer ,Post-Trade Payment Receiver
                                                Affected Amount 1, Affected Currency 1, Affected Amount 2, Affected Currency 2,
                                                Outstanding Amount 1, Outstanding Currency 1, Outstanding Amount 2, Outstanding Currency 2
                								Validation = Affected Amount + Outstanding Amount= Initial trade notional amount """)
        notional = self.Get_Value_From_Message(t1, 'Put Currency Amount')
        product = self.Get_Value_From_Message(t1, 'Product Type')
        t3 = self.Submit_PTE_Termination_Trade_To_MQ(trade=self._load_trade_message(c1), notional=notional,
                                                     partial_term=True, partial_percentage='50', product=product)
        self.log.info('Expected Result: Trade Submitted and validated')

        self.log.info('Step 3: Party A : Receives a unconfirmed termination message notification')
        response_data = {'status': 'Unconfirmed',
                         'trade_type': 'term',
                         'sendTo': self.Get_Value_From_Message(t1, 'SentBy'),
                         'assertedEvent_tradeId_TradeRefNbr': self.Get_Value_From_Message(t1, 'tradeId_TradeRefNbr')}
        r1 = self.Get_Response_Message_From_MQ(**response_data)
        self.log.info('Expected Result: Received')

        self.log.info('Step 4: Party B: Receives a Termination alleged message notification')
        response_data = {'status': 'Alleged',
                         'trade_type': 'term',
                         'sendTo': self.Get_Value_From_Message(t2, 'SentBy'),
                         'allegedEvent_tradeId_TradeRefNbr': self.Get_Value_From_Message(t1, 'tradeId_TradeRefNbr')}
        r2 = self.Get_Response_Message_From_MQ(**response_data)
        self.log.info('Expected Result: Received')

        self.log.info('Step 5: Party B: Submits a  matching termination trade into the system')
        trade_ref_no = self.Get_Trade_Ref_Number(t2)
        t4 = self.Submit_PTE_Termination_Trade_To_MQ(self._load_trade_message(t3, product=product), trade_ref_no,
                                                     switch_party=True, product=product, notional=notional,
                                                     partial_term=True, partial_percentage='50')
        self.log.info('Expected Result: Submitted')

        self.log.info('Step 6: Party A : Receives a  confirmed Termination notification')
        response_data = {'status': 'Confirmed',
                         'trade_type': 'term',
                         'sendTo': self.Get_Value_From_Message(t2, 'SentBy'),
                         'term_assertedEvent_TradeRefNbr': self.Get_Value_From_Message(t2, 'tradeId_TradeRefNbr')}
        r3 = self.Get_Response_Message_From_MQ(**response_data)
        self.log.info('Expected Result: Received')

        self.log.info('Step 7: Party B : Receives a confirmed termination notification')
        response_data = {'status': 'Confirmed',
                         'trade_type': 'term',
                         'sendTo': self.Get_Value_From_Message(t1, 'SentBy'),
                         'term_assertedEvent_TradeRefNbr': self.Get_Value_From_Message(t1, 'tradeId_TradeRefNbr')}
        r4 = self.Get_Response_Message_From_MQ(**response_data)
        self.log.info('Expected Result: Received')

        self.log.info('Step 8 : Verify Amount after performing partial termination is correct'
                    'Outstanding amount =  Trade notional amount of base trade on which Partial term performed- partial termination affected amount')
        self.log.info('Expected Result : Amount reflected correctly')

        self.log.info(' Step 9: Submit another partial termination and repeat steps 2-7 again')
        self.log.info('Expected Result : Submitted and validated with notifications received correctly')

        self.log.info('Step 10 : Verify Amount after performing partial termination is correct'
                      'Outstanding amount =  Trade notional amount of base trade on which Partial term performed- partial termination affected amount')

        self.log.info('Expected Result : Amount reflected correctly')

    @istest
    @test_level('Functional')
    @epic(['MCPD-556'])
    @story(['MCPD-557'])
    @system_function('PTE: Termination (Full/Partial)')
    @responses(['SubmitterVendor'], ['Counterparty'])
    @submission('MQ')
    @log_per_test
    @timed
    @data(*combined_.combinations)
    def PTE_PartialTermination_ModifyToFullTermination_D2D_MQ(self, data_):
        """
        To Submit a Partial termination over a confirmed trade via MQ .Termination submitted is then modified to Partial Termination

        Pre-Requisites:
        1. A Confirmed trade is available for termination
        2. A New Post trade for termination is available to be submitted via MQ
        3. Underlying trade is in confirmed status and not pending status-No Pending PTE in queue

        """

        self.log.info('Step 1: Party A - A base confirmed trade  is available with Party A ')
        self.log.info('Expected Result: Available')

        self.log.info('Step 2 : Party A : Submits a Partial termination over MQ '
                      'Validation = Affected Amount + Outstanding Amount= Initial trade notional amount')
        self.log.info('Expected Result : Submitted')

        self.log.info('Step 3 : Party A : Submit a modify trade with Full termination of whole notional amount'
                      'Validation = Affected Amount + Outstanding Amount= Initial trade notional amount')
        self.log.info('Expected Result: Modified Trade Submitted')

        self.log.info('Step 4 : Party A : Receives Unconfirmed trade notification'
                      'Party B : Receives alleged termination notification')
        self.log.info('Expected Result : Notification received')

        self.log.info('Step 5 : Party B : Submits a matching trade for termination')
        self.log.info('Expected Result: Matching trade submitted')

        self.log.info(
            'Step 6 : Party A : Receives a confirmed notification ; Party B : Receives a confirmed notification')
        self.log.info('Expected Result :Confirmed termination notification sent to both parties ')


    @istest
    @test_level('Functional')
    @epic(['MCPD-556'])
    @story(['MCPD-557'])
    @system_function('PTE: Termination (Full/Partial)')
    @responses(['SubmitterVendor'], ['Counterparty'])
    @submission('MQ')
    @log_per_test
    @timed
    @data(*combined_.combinations)
    def PTE_PartialTermination_MultipleModify_D2D_MQ(self, data_):
        """
        To Submit a partial termination over a confirmed trade via MQ for which multiple modify is submitted

        Pre-Requisites:
        1. A Confirmed trade is available for termination
        2. A New Post trade for termination is available to be submitted via MQ
        3. Underlying trade is in confirmed status and not pending status-No Pending PTE in queue
        4. Modify termination trade is available to be submitted via MQ

        """

        self.log.info('Step 1: Party A - A base confirmed trade  is available with Party A ')
        self.log.info('Expected Result: Available')

        self.log.info('''Step 2: Party A: Submits a partial Termination of some notional amount  via MQ with fields:
                                    •Effective Date
                                    •Agreement Date
                                    •Post-Trade Payment:
                                    Post-Trade Payment Amount ,Post-Trade Payment Currency ,Post-Trade Payment Date ,Post-Trade Payment Payer ,Post-Trade Payment Receiver
                                    •Affected Amount 1
                                    •Affected Currency 1
                                    •Affected Amount 2
                                    •Affected Currency 2
                                    •Outstanding Amount 1
                                    •Outstanding Currency 1
                                    •Outstanding Amount 2
                                    •Outstanding Currency 2

                            Validation = Affected Amount + Outstanding Amount= Initial trade notional amount ''')

        self.log.info('Expected Result: Trade Submitted and validated')

        self.log.info('Step 3: Party A : Receives a unconfirmed termination message notification')
        self.log.info('Expected Result: Received')

        self.log.info('Step 4: Party B: Receives a Termination alleged message notification')
        self.log.info('Expected Result: Received')

        self.log.info('Step 5: Party A : Submits a modify termination trade '
                      '-Validation = Affected Amount + Outstanding Amount= Initial trade notional amount  ')
        self.log.info('Expected Result: Submitted')

        self.log.info('Step 6: Party A : Receives a unconfirmed message for modified trade ')
        self.log.info('Expected Result : Received')

        self.log.info('Step 7: Party B : Receives a alleged message for modified trade ')
        self.log.info('Expected Result : Received')

        self.log.info('Step 8 : Repeat Steps 5-7 again for the trade')
        self.log.info('Expected Result : Trade Modified successfully')

    @istest
    @test_level('Functional')
    @epic(['MCPD-556'])
    @story(['MCPD-557'])
    @system_function('PTE: Termination (Full/Partial)')
    @responses(['SubmitterVendor'], ['Counterparty'])
    @submission('MQ')
    @log_per_test
    @timed
    @data(*combined_.combinations)
    def PTE_PartialTermination_CancelOverModify_D2D_MQ(self, data_):
        """
        To Submit a partial termination over a confirmed trade via MQ for which modify is submitted . Once trade is modified cancel is submitted on that trade

        Pre-Requisites:
        1. A Confirmed trade is available for termination
        2. A New Post trade for termination is available to be submitted via MQ
        3. Underlying trade is in confirmed status and not pending status-No Pending PTE in queue
        4. Modify termination trade is available to be submitted via MQ
        5. Cancel termination trade is available to be submitted by MQ

        """

        self.log.info('Step 1: Party A - A base confirmed trade  is available with Party A ')
        self.log.info('Expected Result: Available')

        self.log.info('''Step 2: Party A: Submits a Full Termination of whole notional amount  via MQ with fields:
                                        •Effective Date
                                        •Agreement Date
                                        •Post-Trade Payment:
                                        Post-Trade Payment Amount ,Post-Trade Payment Currency ,Post-Trade Payment Date ,Post-Trade Payment Payer ,Post-Trade Payment Receiver
                                        •Affected Amount 1
                                        •Affected Currency 1
                                        •Affected Amount 2
                                        •Affected Currency 2
                                        •Outstanding Amount 1
                                        •Outstanding Currency 1
                                        •Outstanding Amount 2
                                        •Outstanding Currency 2

                                Validation = Affected Amount + Outstanding Amount= Initial trade notional amount ''')

        self.log.info('Expected Result: Trade Submitted and validated')

        self.log.info('Step 3: Party A : Receives a unconfirmed termination message notification')
        self.log.info('Expected Result: Received')

        self.log.info('Step 4: Party B: Receives a Termination alleged message notification')
        self.log.info('Expected Result: Received')

        self.log.info('Step 5: Party A : Submits a modify termination trade '
                      '-Validation = Affected Amount + Outstanding Amount= Initial trade notional amount  ')
        self.log.info('Expected Result: Submitted')

        self.log.info('Step 6: Party A : Receives a unconfirmed message for modified trade ')
        self.log.info('Expected Result : Received')

        self.log.info('Step 7: Party B : Receives a alleged message for modified trade ')
        self.log.info('Expected Result : Received')

        self.log.info('Step 5: Party A: Submits a cancel trade for full termination submitted')
        self.log.info('Expected Result :Cancel trade submitted')

        self.log.info('Step 6: Party A : Check a cancelled confirmed message is received by party A ')
        self.log.info('Cancelled notification sent to Party A')

        self.log.info('Step 7: Party B :Check a cancel-alleged message is received by Party B')
        self.log.info('Cancel alleged message received')

    @istest
    @test_level('Functional')
    @epic(['MCPD-556'])
    @story(['MCPD-557'])
    @system_function('PTE: Termination (Full/Partial)')
    @responses(['SubmitterVendor'], ['Counterparty'])
    @submission('MQ')
    @log_per_test
    @timed
    @data(*combined_.combinations)
    def PTE_PartialTerminationWithoutFee_Confirmed_D2D_MQ(self, data_):
        """
        To Submit a partial termination without fee over a confirmed trade via Mq which matches and gives termination confirmed as end status

        Pre-Requisites:
        1. A Confirmed trade is available for termination
        2. A New Post trade for termination is available to be submitted via MQ
        3. Underlying trade is in confirmed status and not pending status-No Pending PTE in queue

        """
        self.log.info('Step 1: Party A - A base confirmed trade  is available with Party A ')
        self.log.info('Expected Result: Available')

        self.log.info('''Step 2: Party A: Submits a Partial Termination of some notional amount  via MQ with fields:
                                   •Effective Date
                                   •Agreement Date
                                   •Affected Amount 1
                                   •Affected Currency 1
                                   •Affected Amount 2
                                   •Affected Currency 2
                                   •Outstanding Amount 1
                                   •Outstanding Currency 1
                                   •Outstanding Amount 2
                                   •Outstanding Currency 2

                           Validation = Affected Amount + Outstanding Amount= Initial trade notional amount ''')
        self.log.info('Expected Result: Trade Submitted and validated')

        self.log.info('Step 3: Party A : Receives a unconfirmed termination message notification')
        self.log.info('Expected Result: Received')

        self.log.info('Step 4: Party B: Receives a Termination alleged message notification')
        self.log.info('Expected Result: Received')

        self.log.info('Step 5: Party B: Submits a  matching termination trade into the system')
        self.log.info('Expected Result: Submitted')

        self.log.info('Step 6: Party A : Receives a  confirmed Termination notification')
        self.log.info('Expected Result: Received')

        self.log.info('Step 7: Party B : Receives a confirmed termination notification')
        self.log.info('Expected Result: Received')

        self.log.info('Step 8: Verify Amount after perfroming partial termination is correct '
                      'Outstanding amount =  Trade notional amount of base trade on which Partial term performed- partial termination affected amount')
        self.log.info('Expected Result: Amount Reflected Correctly')


@istest
@matching_data
class PositionPartialTerminations(FunctionalLevelBase):
    trade_data = [
        {'tradeIndex': '1',
         'tradeFile': os.path.join(base_dir, 'fxoption', 'py_FXOPTION_TRADE_New_A_To_MarkitSERV_Submit_European.xml')}]
    trade_updates = [
        {'dataIndex': 1, 'dataUpdates': {}}
     ]

    combined_ = DataCombinations(trade_data, trade_updates)

    def __init__(self):
        super(PositionPartialTerminations, self).__init__()

    @istest
    @test_level('Functional')
    @epic(['MCPD-556'])
    @story(['MCPD-557'])
    @system_function('PTE: Termination (Full/Partial)')
    @responses(['SubmitterVendor'],['Counterparty'])
    @submission('MQ')
    @log_per_test
    @timed
    @data(*combined_.combinations)
    def PTE_PartialTermination_PendingConfirmed_D2D_MQ(self, data_):
        """
        To Submit a partial termination over a unconfirmed trade via Mq which matches and gives termination confirmed as end status

        Pre-Requisites:
        1. A UnConfirmed trade is available for termination
        2. A New Post trade for termination is available to be submitted via MQ
        3. Underlying trade is in unconfirmed status as a  result PTE goes in Pending state

        """

        self.log.info('Step 1:Party A :A base unconfirmed trade is available with Party A with x notional amount  ')
        self.log.info('Expected Result : Available')

        self.log.info('''Step 2: Party A: Submits a partial Termination of some Y notional amount  via MQ with fields:
                                •Effective Date
                                •Agreement Date
                                •Post-Trade Payment:
                                Post-Trade Payment Amount ,Post-Trade Payment Currency ,Post-Trade Payment Date ,Post-Trade Payment Payer ,Post-Trade Payment Receiver
                                •Affected Amount 1
                                •Affected Currency 1
                                •Affected Amount 2
                                •Affected Currency 2
                                •Outstanding Amount 1
                                •Outstanding Currency 1
                                •Outstanding Amount 2
                                •Outstanding Currency 2

                        Validation = Affected Amount + Outstanding Amount= Initial trade notional amount ''')
        self.log.info('Expected Result: Trade Submitted and validated')

        self.log.info('Step 3: Party A :Receives a Pending notification since underlying trade is unconfirmed ')
        self.log.info('Expected Result: Received')

        self.log.info('Step 4 :Party B : Receives a pending-alleged notification ')
        self.log.info('Expected Result : Received')

        self.log.info('Step 5: Party B : Submits a matching trade for confirming base trade with x notional')
        self.log.info('Expected Result : Received')

        self.log.info('Step 6:Party A : Receives confirmed trade notification ; Party B : receives confirmed trade notification ')
        self.log.info('Expected Result: Notifications Received')

        self.log.info('''Step 7 : Partial Termination becomes active and below notifications are sent :
                                  Party A : Receives Unconfirmed partial termination notification of y amount
                                  Party B : Receives alleged partial termination notification of y amount''')
        self.log.info('Notifications received')

        self.log.info('Step 8 : Party B : Submits a  matching partial termination trade')
        self.log.info('Submitted')

        self.log.info('''Step 9 : Party A : Receives Confirmed termination notification
                         Party B : Receives confirmed termination notification''')
        self.log.info('Received')

        self.log.info(' Step 10: Verify Amount after performing partial termination is correct '
                        'Outstanding amount =  Trade notional amount of base trade on which Partial term performed- partial termination affected amount')
        self.log .info('Expected Result : Amount Reflected Correctly')

    @istest
    @test_level('Functional')
    @epic(['MCPD-556'])
    @story(['MCPD-557'])
    @system_function('PTE: Termination (Full/Partial)')
    @responses(['SubmitterVendor'],['Counterparty'])
    @submission('MQ')
    @log_per_test
    @timed
    @data(*combined_.combinations)
    def PTE_PartialTermination_Pending_D2D_MQ(self, data_):
        """
        To Submit a partial termination over a unconfirmed trade via Mq which moves termination request into pending state as underlying trade is unconfirmed

        Pre-Requisites:
        1. A UnConfirmed trade is available for termination
        2. A New Post trade for termination is available to be submitted via MQ
        3. Underlying trade is in unconfirmed status as a  result PTE goes in Pending state

        """

        self.log.info('Step 1:Party A :A base unconfirmed trade is available with Party A with x notional amount  ')
        self.log.info('Expected Result : Available')

        self.log.info('''Step 2: Party A: Submits a partial Termination of some Y notional amount  via MQ with fields:
                                •Effective Date
                                •Agreement Date
                                •Post-Trade Payment:
                                Post-Trade Payment Amount ,Post-Trade Payment Currency ,Post-Trade Payment Date ,Post-Trade Payment Payer ,Post-Trade Payment Receiver
                                •Affected Amount 1
                                •Affected Currency 1
                                •Affected Amount 2
                                •Affected Currency 2
                                •Outstanding Amount 1
                                •Outstanding Currency 1
                                •Outstanding Amount 2
                                •Outstanding Currency 2

                        Validation = Affected Amount + Outstanding Amount= Initial trade notional amount ''')
        self.log.info('Expected Result: Trade Submitted and validated')

        self.log.info('Step 3: Party A :Receives a Pending notification since underlying trade is unconfirmed ')
        self.log.info('Expected Result: Received')

        self.log.info('Step 4 :Party B : Receives a pending-alleged notification ')
        self.log.info('Expected Result : Received')

    @istest
    @test_level('Functional')
    @epic(['MCPD-556'])
    @story(['MCPD-557'])
    @system_function('PTE: Termination (Full/Partial)')
    @responses(['SubmitterVendor'],['Counterparty'])
    @submission('MQ')
    @log_per_test
    @timed
    @data(*combined_.combinations)
    def PTE_PartialTermination_PendingUnConfirmed_D2D_MQ(self, data_):
        """
        To Submit a partial termination over a unconfirmed trade via Mq .Underlying trade matches and Unconfirmed termination notification is sent to Party A

        Pre-Requisites:
        1. A UnConfirmed trade is available for termination
        2. A New Post trade for termination is available to be submitted via MQ
        3. Underlying trade is in unconfirmed status as a  result PTE goes in Pending state

        """

        self.log.info('Step 1:Party A :A base unconfirmed trade is available with Party A with x notional amount  ')
        self.log.info('Expected Result : Available')

        self.log.info('''Step 2: Party A: Submits a partial Termination of some Y notional amount  via MQ with fields:
                                •Effective Date
                                •Agreement Date
                                •Post-Trade Payment:
                                Post-Trade Payment Amount ,Post-Trade Payment Currency ,Post-Trade Payment Date ,Post-Trade Payment Payer ,Post-Trade Payment Receiver
                                •Affected Amount 1
                                •Affected Currency 1
                                •Affected Amount 2
                                •Affected Currency 2
                                •Outstanding Amount 1
                                •Outstanding Currency 1
                                •Outstanding Amount 2
                                •Outstanding Currency 2

                        Validation = Affected Amount + Outstanding Amount= Initial trade notional amount ''')
        self.log.info('Expected Result: Trade Submitted and validated')

        self.log.info('Step 3: Party A :Receives a Pending notification since underlying trade is unconfirmed ')
        self.log.info('Expected Result: Received')

        self.log.info('Step 4 :Party B : Receives a pending-alleged notification ')
        self.log.info('Expected Result : Received')

        self.log.info('Step 5: Party B : Submits a matching trade for confirming base trade with x notional')
        self.log.info('Expected Result : Received')

        self.log.info('Step 6:Party A : Receives confirmed trade notification ; Party B : receives confirmed trade notification ')
        self.log.info('Expected Result: Notifications Received')

        self.log.info('''Step 7 : Partial Termination becomes active and below notifications are sent :
                                  Party A : Receives Unconfirmed partial termination notification of y amount
                                  Party B : Receives alleged partial termination notification of y amount''')
        self.log.info('Notifications received')

        self.log.info(' Step 8: Verify Amount after performing partial termination is correct '
                      'Outstanding amount =  Trade notional amount of base trade on which Partial term performed- partial termination affected amount')
        self.log.info('Expected Result : Amount Reflected Correctly')

        self.log.info('Step 9 : Check No match exists for partial terminated trade and it remains unconfirmed')
        self.log.info('Expected Result :No Match exists and it remains unconfirmed ')

    @istest
    @test_level('Functional')
    @epic(['MCPD-556'])
    @story(['MCPD-557'])
    @system_function('PTE: Termination (Full/Partial)')
    @responses(['SubmitterVendor'],['Counterparty'])
    @submission('MQ')
    @log_per_test
    @timed
    @data(*combined_.combinations)
    def PTE_PartialTermination_PendingError_D2D_MQ(self, data_):
        """
        To Submit a modification on partial termination over a unconfirmed trade via Mq .Underlying trade matches and Error notification sent to Party A since modify termination request contains buisness errors

        Pre-Requisites:
        1. A UnConfirmed trade is available for termination
        2. A New Post trade for termination is available to be submitted via MQ
        3. Underlying trade is in unconfirmed status as a  result PTE goes in Pending state

        """

        self.log.info('Step 1:Party A :A base unconfirmed trade is available with Party A with x notional amount  ')
        self.log.info('Expected Result : Available')

        self.log.info('''Step 2: Party A: Submits a partial Termination of some Y notional amount  via MQ with fields:
                                •Effective Date
                                •Agreement Date
                                •Post-Trade Payment:
                                Post-Trade Payment Amount ,Post-Trade Payment Currency ,Post-Trade Payment Date ,Post-Trade Payment Payer ,Post-Trade Payment Receiver
                                •Affected Amount 1
                                •Affected Currency 1
                                •Affected Amount 2
                                •Affected Currency 2
                                •Outstanding Amount 1
                                •Outstanding Currency 1
                                •Outstanding Amount 2
                                •Outstanding Currency 2

                        Validation = Affected Amount + Outstanding Amount= Initial trade notional amount ''')
        self.log.info('Expected Result: Trade Submitted and validated')

        self.log.info('Step 3: Party A :Receives a Pending notification since underlying trade is unconfirmed ')
        self.log.info('Expected Result: Received')

        self.log.info('Step 4 :Party B : Receives a pending-alleged notification ')
        self.log.info('Expected Result : Received')

        self.log.info('Step 5: Party B : Submits a matching trade for confirming base trade with x notional')
        self.log.info('Expected Result : Received')

        self.log.info('Step 6:Party A : Receives confirmed trade notification ; Party B : receives confirmed trade notification ')
        self.log.info('Expected Result: Notifications Received')

        self.log.info('''Step 7 : Partial Termination becomes active and below notifications are sent :
                                  Party A : Receives Unconfirmed partial termination notification of y amount
                                  Party B : Receives alleged partial termination notification of y amount''')
        self.log.info('Notifications received')

        self.log.info('Step 8 : Party A: Modifies termination submitted but with some buisness errors (Submit Post Trade Payment Payer in Error that is Alphanumeric value >20 )'
                      'Validation = Affected Amount + Outstanding Amount= Initial trade notional amount')
        self.log.info('Expected Result : Modified termination submitted')

        self.log.info('Step 9 : Trade goes in error state')
        self.log.info('Expected Result : Error trade notification sent')

    @istest
    @test_level('Functional')
    @epic(['MCPD-556'])
    @story(['MCPD-557'])
    @system_function('PTE: Termination (Full/Partial)')
    @responses(['SubmitterVendor'],['Counterparty'])
    @submission('MQ')
    @log_per_test
    @timed
    @data(*combined_.combinations)
    def PTE_PartialTermination_ErrorPending_D2D_MQ(self, data_):
        """
         Underlying trade matches and Error notification sent to Party A since termination request contains buisness errors which is then modified

        Pre-Requisites:
        1. A UnConfirmed trade is available for termination
        2. A New Post trade for termination is available to be submitted via MQ
        3. Underlying trade is in unconfirmed status as a  result PTE goes in Pending state

        """

        self.log.info('Step 1:Party A :A base unconfirmed trade is available with Party A with x notional amount  ')
        self.log.info('Expected Result : Available')

        self.log.info('''Step 2: Party A: Submits a partial Termination of some Y notional amount  via MQ with fields Submit Post Trade Payment Payer in Error that is Alphanumeric value >20 :
                                •Effective Date
                                •Agreement Date
                                •Post-Trade Payment:
                                Post-Trade Payment Amount ,Post-Trade Payment Currency ,Post-Trade Payment Date ,Post-Trade Payment Payer ,Post-Trade Payment Receiver
                                •Affected Amount 1
                                •Affected Currency 1
                                •Affected Amount 2
                                •Affected Currency 2
                                •Outstanding Amount 1
                                •Outstanding Currency 1
                                •Outstanding Amount 2
                                •Outstanding Currency 2

                        Validation = Affected Amount + Outstanding Amount= Initial trade notional amount ''')
        self.log.info('Expected Result: Trade Submitted and validated')

        self.log.info(' Step 3 : Error notification sent as trade contains buisness errors')
        self.log.info(' Expected Result : Notification Received')

        self.log.info(' Step 4 :Party A: Modifies termination submitted to correct buisness errors ')
        self.log.info('Expected Result : Modified Termination Submitted')

        self.log.info(' Step 5 : Termination trade goes in Pending state')
        self.log.info('Expected Result : Party A : Receives Pending message ; Party B : Receives Pending Allege message ')

    @istest
    @test_level('Functional')
    @epic(['MCPD-556'])
    @story(['MCPD-557'])
    @system_function('PTE: Termination (Full/Partial)')
    @responses(['SubmitterVendor'],['Counterparty'])
    @submission('MQ')
    @log_per_test
    @timed
    @data(*combined_.combinations)
    def PTE_PartialTermination_Pendingcancelled_D2D_MQ(self, data_):
        """
        Underlying trade is unconfirmed and Party A submits cancel to withdraw pending termination

        Pre-Requisites:
        1. A UnConfirmed trade is available for termination
        2. A New Post trade for termination is available to be submitted via MQ
        3. Underlying trade is in unconfirmed status as a  result PTE goes in Pending state

        """

        self.log.info('Step 1:Party A :A base unconfirmed trade is available with Party A with x notional amount  ')
        self.log.info('Expected Result : Available')

        self.log.info('''Step 2: Party A: Submits a partial Termination of some Y notional amount  via MQ with fields :
                                •Effective Date
                                •Agreement Date
                                •Post-Trade Payment:
                                Post-Trade Payment Amount ,Post-Trade Payment Currency ,Post-Trade Payment Date ,Post-Trade Payment Payer ,Post-Trade Payment Receiver
                                •Affected Amount 1
                                •Affected Currency 1
                                •Affected Amount 2
                                •Affected Currency 2
                                •Outstanding Amount 1
                                •Outstanding Currency 1
                                •Outstanding Amount 2
                                •Outstanding Currency 2

                        Validation = Affected Amount + Outstanding Amount= Initial trade notional amount ''')
        self.log.info('Expected Result: Trade Submitted and validated')

        self.log.info('Step 3: Party A :Receives a Pending notification since underlying trade is unconfirmed ')
        self.log.info('Expected Result: Received')

        self.log.info('Step 4 :Party B : Receives a pending-alleged notification ')
        self.log.info('Expected Result : Received')

        self.log.info('Step 5: Party B : Submits a matching trade for confirming base trade with x notional')
        self.log.info('Expected Result : Received')

        self.log.info('Step 6:Party A : Receives confirmed trade notification ; Party B : receives confirmed trade notification ')
        self.log.info('Expected Result: Notifications Received')

        self.log.info('''Step 7 : Partial Termination becomes active and below notifications are sent :
                                  Party A : Receives Unconfirmed partial termination notification of y amount
                                  Party B : Receives alleged partial termination notification of y amount''')
        self.log.info('Notifications received')

        self.log.info('Step 8 : Party A : Submits a cancel trade to cancel unconfirmed termination')
        self.log.info('Expected Result : Cancel trade Submitted')

        self.log.info('Step 9: Party A : receives cancel notification ; Party B: Receives cancel alleged notification')
        self.log.info('Expected Result :Notifications received')

    @istest
    @test_level('Functional')
    @epic(['MCPD-556'])
    @story(['MCPD-557'])
    @system_function('PTE: Termination (Full/Partial)')
    @responses(['SubmitterVendor'],['Counterparty'])
    @submission('MQ')
    @log_per_test
    @timed
    @data(*combined_.combinations)
    def PTE_MultiplePartialTermination_Pending_D2D_MQ(self, data_):
        """
         Underlying trade is unconfirmed and Party A submits Multiple partial termination PTE's which goes into pending state

        Pre-Requisites:
        1. A UnConfirmed trade is available for termination
        2. A New Post trade for termination is available to be submitted via MQ
        3. Underlying trade is in unconfirmed status as a  result PTE goes in Pending state

        """

        self.log.info('Step 1:Party A :A base unconfirmed trade is available with Party A with x notional amount  ')
        self.log.info('Expected Result : Available')

        self.log.info('''Step 2: Party A: Submits a partial Termination of some Y notional amount  via MQ with fields :
                                •Effective Date
                                •Agreement Date
                                •Post-Trade Payment:
                                Post-Trade Payment Amount ,Post-Trade Payment Currency ,Post-Trade Payment Date ,Post-Trade Payment Payer ,Post-Trade Payment Receiver
                                •Affected Amount 1
                                •Affected Currency 1
                                •Affected Amount 2
                                •Affected Currency 2
                                •Outstanding Amount 1
                                •Outstanding Currency 1
                                •Outstanding Amount 2
                                •Outstanding Currency 2

                        Validation = Affected Amount + Outstanding Amount= Initial trade notional amount ''')
        self.log.info('Expected Result: Trade Submitted and validated')

        self.log.info('Step 3: Party A :Receives a Pending notification since underlying trade is unconfirmed ')
        self.log.info('Expected Result: Received')

        self.log.info('Step 4 :Party B : Receives a pending-alleged notification ')
        self.log.info('Expected Result : Received')

        self.log.info('Step 5 :Party A : Again submits another partial termination which is validated for Affected amount+outstanding amount=Outstanding amount ')
        self.log.info(' Expected Result : Submitted')

        self.log.info('Step 6 : Party A: Receives a Pending notification since underlying trade is unconfirmed')
        self.log.info(' Expected Result : Received')

        self.log.info('Step 7 : Party B : Receives a pending-alleged notification')
        self.log.info(' Expected Result : Received')

        self.log.info('Step 8 : Party B: Submits a  matching trade to confirm base trade with x notional amount ')
        self.log.info(' Expected Result : Submitted')

        self.log.info('Step 9 : Party A receives Confirmed notification')
        self.log.info(' Expected Result : Received')

        self.log.info('Step 10 : Party B receives Confirmed notification')
        self.log.info(' Expected Result : Received')

        self.log.info(''' Step 11: First partial termination becomes active
                            Party A : Receives Unconfirmed termination
                            Party B : Receives Alleged notification''')
        self.log.info(' Expected Result : Received')


        self.log.info('Step 12 : Party B : Submits matching partial termination')
        self.log.info(' Expected Result : Submitted')

        self.log.info('Step 13 :Party A: Confirmed termination message received ; Party B : Confirmed termination message received ')
        self.log.info(' Expected Result : Received')

        self.log.info('''Step 14 :Now second termination becomes active from Pending state
                            Check :
                                    Party A : Receives Unconf Termination
                                    Party B : Receives Alleged Termination ''')
        self.log.info('Expected Result : Received')

        self.log.info('Step 15 : Party B : Submits a matching trade for termination')
        self.log.info(' Expected Result : Submitted')

        self.log.info('Step 16 : Party A : Receives Confirmed termination notification ; Party B : Receives confirmed termination notification')
        self.log.info(' Expected Result : Received')

        self.log.info(' Step 17: Verify Amount after performing partial termination is correct '
                      'Outstanding amount =  Trade notional amount of base trade on which Partial term performed- partial termination affected amount')

        self.log.info('Expected Result : Amount Reflected Correctly')



@istest
@matching_data
class ErrorFieldsTerminations(FunctionalLevelBase):
    trade_data = [
        {'tradeIndex': '1',
         'tradeFile': os.path.join(base_dir, 'fxoption', 'py_FXOPTION_TRADE_New_A_To_MarkitSERV_Submit_European.xml')}]
    trade_updates = [
        {'dataIndex': 1, 'dataUpdates': {}}
     ]

    combined_ = DataCombinations(trade_data, trade_updates)

    def __init__(self):
        super(ErrorFieldsTerminations, self).__init__()

    @istest
    @test_level('Functional')
    @epic(['MCPD-556'])
    @story(['MCPD-557'])
    @system_function('PTE: Termination (Full/Partial)')
    @responses(['SubmitterVendor'],['Counterparty'])
    @submission('MQ')
    @log_per_test
    @timed
    @data(*combined_.combinations)
    def PTE_Termination_NotionalValidation_D2D_MQ(self, data_):
        """
        Initiate Termination with Affected Notional Amount greater than base trade notional amount used as reference

        Pre-Requisites:
        1. A Confirmed trade is available for termination

        """
        self.log.info('Step 1: Party A : Submit Termination (Full or Partial) on a   confirmed trade with Notional Amount >base notional amount'
                       'E.g Notional amount available for termination is 80M and partial Termination amount is >80M ')
        self.log.info('Expected Result: Termination should fail with error')

    @istest
    @test_level('Functional')
    @epic(['MCPD-556'])
    @story(['MCPD-557'])
    @system_function('PTE: Termination (Full/Partial)')
    @responses(['SubmitterVendor'], ['Counterparty'])
    @submission('MQ')
    @log_per_test
    @timed
    @data(*combined_.combinations)
    def PTE_Termination_EffectiveDateValidationType_D2D_MQ(self, data_):
        """
        Initiate Termination with incorrect value in Effective Date Field(not of Date data type)

        Pre-Requisites:
        1. A Confirmed trade is available for termination

        """
        self.log.info('Step 1: Party A : Submit Termination on a  confirmed Trade(Full or Partial) with Effective date field value not of Date Type')
        self.log.info('Expected Result: Termination should fail with error')

    @istest
    @test_level('Functional')
    @epic(['MCPD-556'])
    @story(['MCPD-557'])
    @system_function('PTE: Termination (Full/Partial)')
    @responses(['SubmitterVendor'], ['Counterparty'])
    @submission('MQ')
    @log_per_test
    @timed
    @data(*combined_.combinations)
    def PTE_Termination_AgreementDateValidationType_D2D_MQ(self, data_):
        """
        Initiate Termination with incorrect value in Agreement Date Field(not of Date data type)

        Pre-Requisites:
        1. A Confirmed trade is available for termination

        """
        self.log.info('Step 1: Party A : Submit Termination on a  confirmed Trade(Full or Partial) with Agreemnent date field value not of Date Type ')
        self.log.info('Expected Result: Termination should fail with error')

    @istest
    @test_level('Functional')
    @epic(['MCPD-556'])
    @story(['MCPD-557'])
    @system_function('PTE: Termination (Full/Partial)')
    @responses(['SubmitterVendor'], ['Counterparty'])
    @submission('MQ')
    @log_per_test
    @timed
    @data(*combined_.combinations)
    def PTE_Termination_PostTradePaymentAmountValidation_D2D_MQ(self, data_):
        """
        Initiate Termination with incorrect value in PostTradePaymentAmount Field

        Pre-Requisites:
        1. A Confirmed trade is available for termination

        """
        self.log.info(
            'Step 1: Party A : Submit Termination on a  confirmed Trade(Full or Partial) with PostTradePaymentAmount Field containing a  negative number ')
        self.log.info('Expected Result: Termination should fail with error')

        self.log.info(
            'Step 2: Party A : Submit Termination on a  confirmed Trade(Full or Partial) with PostTradePaymentAmount Field containing whole numbers >15 ')
        self.log.info('Expected Result: Termination should fail with error')

        self.log.info(
            'Step 3: Party A : Submit Termination on a  confirmed Trade(Full or Partial) with PostTradePaymentAmount Field containing whole numbers =15 ')
        self.log.info('Expected Result: Trade should be submitted')

        self.log.info(
            'Step 4: Party A : Submit Termination on a  confirmed Trade(Full or Partial) with PostTradePaymentAmount Field containing Decimal numbers >5')
        self.log.info('Expected Result: Error should be thrown')

        self.log.info(
            'Step 5: Party A : Submit Termination on a  confirmed Trade(Full or Partial) with PostTradePaymentAmount Field containing Decimal numbers =5')
        self.log.info('Expected Result: Trade should be submitted')

        self.log.info(
            'Step 6: Party A : Submit Termination on a  confirmed Trade(Full or Partial) with PostTradePaymentAmount Field containing value 0')
        self.log.info('Expected Result: Trade should be submitted')

    @istest
    @test_level('Functional')
    @epic(['MCPD-556'])
    @story(['MCPD-557'])
    @system_function('PTE: Termination (Full/Partial)')
    @responses(['SubmitterVendor'], ['Counterparty'])
    @submission('MQ')
    @log_per_test
    @timed
    @data(*combined_.combinations)
    def PTE_Termination_PostTradePaymentCurrencyValidation_D2D_MQ(self, data_):
        """
        Initiate Termination with incorrect value in Post Trade Payment Currency field

        Pre-Requisites:
        1. A Confirmed trade is available for termination

        """
        self.log.info(
            'Step 1: Party A : Submit Termination on a  confirmed Trade(Full or Partial) with Post Trade Payment Currency field containing integers like EU9 ')
        self.log.info('Expected Result: Termination should fail with error')

        self.log.info(
            'Step 2: Party A : Submit Termination on a  confirmed Trade(Full or Partial) with Post Trade Payment Currency field containing currency code characters >3 characters like EURY ')
        self.log.info('Expected Result: Termination should fail with error')

    @istest
    @test_level('Functional')
    @epic(['MCPD-556'])
    @story(['MCPD-557'])
    @system_function('PTE: Termination (Full/Partial)')
    @responses(['SubmitterVendor'], ['Counterparty'])
    @submission('MQ')
    @log_per_test
    @timed
    @data(*combined_.combinations)
    def PTE_Termination_PostTradePaymentDate_D2D_MQ(self, data_):
        """
        Initiate Termination with incorrect value in Post Trade Payment Date field

        Pre-Requisites:
        1. A Confirmed trade is available for termination

        """
        self.log.info(
            'Step 1: Party A : Submit Termination on a  confirmed Trade(Full or Partial) with Post Trade Payment Date field value not of Date Type ')
        self.log.info('Expected Result: Termination should fail with error')

    @istest
    @test_level('Functional')
    @epic(['MCPD-556'])
    @story(['MCPD-557'])
    @system_function('PTE: Termination (Full/Partial)')
    @responses(['SubmitterVendor'], ['Counterparty'])
    @submission('MQ')
    @log_per_test
    @timed
    @data(*combined_.combinations)
    def PTE_Termination_PostTradePaymentPayer_D2D_MQ(self, data_):
        """
        Initiate Termination with incorrect value in Post Trade Payment Payer field

        Pre-Requisites:
        1. A Confirmed trade is available for termination

        """
        self.log.info(
            'Step 1: Party A : Submit Termination on a  confirmed Trade(Full or Partial) with Post Trade Payment Payer field containing alphanumeric data')
        self.log.info('Expected Result: Termination should fail with error')

        self.log.info('Step 2: Submit value in this field with length >20 characters')
        self.log.info('Expected Result : Error should be thrown')

        self.log.info('Step 3: Submit value in this field with length=20 characters')
        self.log.info('Expected Result :Trade should be submitted')

    @istest
    @test_level('Functional')
    @epic(['MCPD-556'])
    @story(['MCPD-557'])
    @system_function('PTE: Termination (Full/Partial)')
    @responses(['SubmitterVendor'], ['Counterparty'])
    @submission('MQ')
    @log_per_test
    @timed
    @data(*combined_.combinations)
    def PTE_Termination_PostTradePaymentReceiver_D2D_MQ(self, data_):
        """
        Initiate Termination with incorrect value in Post Trade Payment Receiver field

        Pre-Requisites:
        1. A Confirmed trade is available for termination

        """
        self.log.info(
            'Step 1: Party A : Submit Termination on a  confirmed Trade(Full or Partial) with Post Trade Payment Receiver field containing alphanumeric data ')
        self.log.info('Expected Result: Trade should be submitted')

        self.log.info('Step 2: Submit value in this field with length >20 characters')
        self.log.info('Expected Result : Error should be thrown')

        self.log.info('Step 3: Submit value in this field with length=20 characters')
        self.log.info('Expected Result :Trade should be submitted')

    @istest
    @test_level('Functional')
    @epic(['MCPD-556'])
    @story(['MCPD-557'])
    @system_function('PTE: Termination (Full/Partial)')
    @responses(['SubmitterVendor'], ['Counterparty'])
    @submission('MQ')
    @log_per_test
    @timed
    @data(*combined_.combinations)
    def PTE_Termination_AffectedNotionalAmount1Validation_D2D_MQ(self, data_):
        """
        Initiate Termination with incorrect value in Affected Notional Amount 1 Field

        Pre-Requisites:
        1. A Confirmed trade is available for termination

        """
        self.log.info(
            'Step 1: Party A : Submit Termination on a  confirmed Trade(Full or Partial) with Affected Notional Amount 1 Field containing a  negative number ')
        self.log.info('Expected Result: Termination should fail with error')

        self.log.info(
            'Step 2: Party A : Submit Termination on a  confirmed Trade(Full or Partial) with Affected Notional Amount 1  Field containing whole numbers >15 ')
        self.log.info('Expected Result: Termination should fail with error')

        self.log.info(
            'Step 3: Party A : Submit Termination on a  confirmed Trade(Full or Partial) with Affected Notional Amount 1  Field containing whole numbers =15 ')
        self.log.info('Expected Result: Trade should be submitted')

        self.log.info(
            'Step 4: Party A : Submit Termination on a  confirmed Trade(Full or Partial) with Affected Notional Amount 1  Field containing Decimal numbers >5')
        self.log.info('Expected Result: Error should be thrown')

        self.log.info(
            'Step 5: Party A : Submit Termination on a  confirmed Trade(Full or Partial) with Affected Notional Amount 1  containing Decimal numbers =5')
        self.log.info('Expected Result: Trade should be submitted')

        self.log.info(
            'Step 6: Party A : Submit Termination on a  confirmed Trade(Full or Partial) with Affected Notional Amount 1  Field containing value 0')
        self.log.info('Expected Result: Trade should be submitted')

    @istest
    @test_level('Functional')
    @epic(['MCPD-556'])
    @story(['MCPD-557'])
    @system_function('PTE: Termination (Full/Partial)')
    @responses(['SubmitterVendor'], ['Counterparty'])
    @submission('MQ')
    @log_per_test
    @timed
    @data(*combined_.combinations)
    def PTE_Termination_AffectedNotionalCurrency1Validation_D2D_MQ(self, data_):
        """
        Initiate Termination with incorrect value in Affected Notional Currency 1 field

        Pre-Requisites:
        1. A Confirmed trade is available for termination

        """
        self.log.info(
            'Step 1: Party A : Submit Termination on a  confirmed Trade(Full or Partial) with Affected Notional Currency 1 field containing integers like EU9 ')
        self.log.info('Expected Result: Termination should fail with error')

        self.log.info(
            'Step 2: Party A : Submit Termination on a  confirmed Trade(Full or Partial) with Affected Notional Currency 1 field containing currency code characters >3 characters like EURY ')
        self.log.info('Expected Result: Termination should fail with error')

    @istest
    @test_level('Functional')
    @epic(['MCPD-556'])
    @story(['MCPD-557'])
    @system_function('PTE: Termination (Full/Partial)')
    @responses(['SubmitterVendor'], ['Counterparty'])
    @submission('MQ')
    @log_per_test
    @timed
    @data(*combined_.combinations)
    def PTE_Termination_AffectedNotionalAmount2Validation_D2D_MQ(self, data_):
        """
        Initiate Termination with incorrect value in Affected Notional Amount 2 Field

        Pre-Requisites:
        1. A Confirmed trade is available for termination

        """
        self.log.info(
            'Step 1: Party A : Submit Termination on a  confirmed Trade(Full or Partial) with Affected Notional Amount 2  Field containing a  negative number ')
        self.log.info('Expected Result: Termination should fail with error')

        self.log.info(
            'Step 2: Party A : Submit Termination on a  confirmed Trade(Full or Partial) with Affected Notional Amount 2  Field containing whole numbers >15 ')
        self.log.info('Expected Result: Termination should fail with error')

        self.log.info(
            'Step 3: Party A : Submit Termination on a  confirmed Trade(Full or Partial) with Affected Notional Amount 2  Field containing whole numbers =15 ')
        self.log.info('Expected Result: Trade should be submitted')

        self.log.info(
            'Step 4: Party A : Submit Termination on a  confirmed Trade(Full or Partial) with Affected Notional Amount 2  Field containing Decimal numbers >5')
        self.log.info('Expected Result: Error should be thrown')

        self.log.info(
            'Step 5: Party A : Submit Termination on a  confirmed Trade(Full or Partial) with Affected Notional Amount 2  containing Decimal numbers =5')
        self.log.info('Expected Result: Trade should be submitted')

        self.log.info(
            'Step 6: Party A : Submit Termination on a  confirmed Trade(Full or Partial) with Affected Notional Amount 2  Field containing value 0')
        self.log.info('Expected Result: Trade should be submitted')

    @istest
    @test_level('Functional')
    @epic(['MCPD-556'])
    @story(['MCPD-557'])
    @system_function('PTE: Termination (Full/Partial)')
    @responses(['SubmitterVendor'], ['Counterparty'])
    @submission('MQ')
    @log_per_test
    @timed
    @data(*combined_.combinations)
    def PTE_Termination_AffectedNotionalCurrency2Validation_D2D_MQ(self, data_):
        """
        Initiate Termination with incorrect value in Affected Notional Currency 2 field

        Pre-Requisites:
        1. A Confirmed trade is available for termination

        """
        self.log.info(
            'Step 1: Party A : Submit Termination on a  confirmed Trade(Full or Partial) with Affected Notional Currency 2 field containing integers like EU9 ')
        self.log.info('Expected Result: Termination should fail with error')

        self.log.info(
            'Step 2: Party A : Submit Termination on a  confirmed Trade(Full or Partial) with Affected Notional Currency 2 field containing currency code characters >3 characters like EURY ')
        self.log.info('Expected Result: Termination should fail with error')

    @istest
    @test_level('Functional')
    @epic(['MCPD-556'])
    @story(['MCPD-557'])
    @system_function('PTE: Termination (Full/Partial)')
    @responses(['SubmitterVendor'], ['Counterparty'])
    @submission('MQ')
    @log_per_test
    @timed
    @data(*combined_.combinations)
    def PTE_Termination_OutstandingNotionalAmount1Validation_D2D_MQ(self, data_):
        """
        Initiate Termination with incorrect value in Outstanding Notional Amount 1  Field

        Pre-Requisites:
        1. A Confirmed trade is available for termination

        """
        self.log.info(
            'Step 1: Party A : Submit Termination on a  confirmed Trade(Full or Partial) with Outstanding Notional Amount 1  Field containing a  negative number ')
        self.log.info('Expected Result: Termination should fail with error')

        self.log.info(
            'Step 2: Party A : Submit Termination on a  confirmed Trade(Full or Partial) with Outstanding Notional Amount 1   Field containing whole numbers >15 ')
        self.log.info('Expected Result: Termination should fail with error')

        self.log.info(
            'Step 3: Party A : Submit Termination on a  confirmed Trade(Full or Partial) with Outstanding Notional Amount 1   Field containing whole numbers =15 ')
        self.log.info('Expected Result: Trade should be submitted')

        self.log.info(
            'Step 4: Party A : Submit Termination on a  confirmed Trade(Full or Partial) with Outstanding Notional Amount 1   Field containing Decimal numbers >5')
        self.log.info('Expected Result: Error should be thrown')

        self.log.info(
            'Step 5: Party A : Submit Termination on a  confirmed Trade(Full or Partial) with Outstanding Notional Amount 1  containing Decimal numbers =5')
        self.log.info('Expected Result: Trade should be submitted')

        self.log.info(
            'Step 6: Party A : Submit Termination on a  confirmed Trade(Full or Partial) with Outstanding Notional Amount 1   Field containing value 0')
        self.log.info('Expected Result: Trade should be submitted')

    @istest
    @test_level('Functional')
    @epic(['MCPD-556'])
    @story(['MCPD-557'])
    @system_function('PTE: Termination (Full/Partial)')
    @responses(['SubmitterVendor'], ['Counterparty'])
    @submission('MQ')
    @log_per_test
    @timed
    @data(*combined_.combinations)
    def PTE_Termination_OutstandingNotionalCurrency1Validation_D2D_MQ(self, data_):
        """
        Initiate Termination with incorrect value in Outstanding Notional Currency 1 field

        Pre-Requisites:
        1. A Confirmed trade is available for termination

        """
        self.log.info(
            'Step 1: Party A : Submit Termination on a  confirmed Trade(Full or Partial) with Outstanding Notional Currency 1 field containing integers like EU9 ')
        self.log.info('Expected Result: Termination should fail with error')

        self.log.info(
            'Step 2: Party A : Submit Termination on a  confirmed Trade(Full or Partial) with Outstanding Notional Currency 1 field containing currency code characters >3 characters like EURY ')
        self.log.info('Expected Result: Termination should fail with error')

    @istest
    @test_level('Functional')
    @epic(['MCPD-556'])
    @story(['MCPD-557'])
    @system_function('PTE: Termination (Full/Partial)')
    @responses(['SubmitterVendor'], ['Counterparty'])
    @submission('MQ')
    @log_per_test
    @timed
    @data(*combined_.combinations)
    def PTE_Termination_OutstandingNotionalAmount2Validation_D2D_MQ(self, data_):
        """
        Initiate Termination with incorrect value in Affected Notional Amount 2 Field

        Pre-Requisites:
        1. A Confirmed trade is available for termination

        """
        self.log.info(
            'Step 1: Party A : Submit Termination on a  confirmed Trade(Full or Partial) with Outstanding Notional Amount 2  Field containing a  negative number ')
        self.log.info('Expected Result: Termination should fail with error')

        self.log.info(
            'Step 2: Party A : Submit Termination on a  confirmed Trade(Full or Partial) with Outstanding Notional Amount 2  Field containing whole numbers >15 ')
        self.log.info('Expected Result: Termination should fail with error')

        self.log.info(
            'Step 3: Party A : Submit Termination on a  confirmed Trade(Full or Partial) with Outstanding Notional Amount 2  Field containing whole numbers =15 ')
        self.log.info('Expected Result: Trade should be submitted')

        self.log.info(
            'Step 4: Party A : Submit Termination on a  confirmed Trade(Full or Partial) with Outstanding Notional Amount 2  Field containing Decimal numbers >5')
        self.log.info('Expected Result: Error should be thrown')

        self.log.info(
            'Step 5: Party A : Submit Termination on a  confirmed Trade(Full or Partial) with Outstanding Notional Amount 2  containing Decimal numbers =5')
        self.log.info('Expected Result: Trade should be submitted')

        self.log.info(
            'Step 6: Party A : Submit Termination on a  confirmed Trade(Full or Partial) with Outstanding Notional Amount 2  Field containing value 0')
        self.log.info('Expected Result: Trade should be submitted')

    @istest
    @test_level('Functional')
    @epic(['MCPD-556'])
    @story(['MCPD-557'])
    @system_function('PTE: Termination (Full/Partial)')
    @responses(['SubmitterVendor'], ['Counterparty'])
    @submission('MQ')
    @log_per_test
    @timed
    @data(*combined_.combinations)
    def PTE_Termination_OutstandingNotionalCurrency2Validation_D2D_MQ(self, data_):
        """
        Initiate Termination with incorrect value in Affected Notional Currency 2 field

        Pre-Requisites:
        1. A Confirmed trade is available for termination

        """
        self.log.info(
            'Step 1: Party A : Submit Termination on a  confirmed Trade(Full or Partial) with Outstanding Notional Currency 2 field containing integers like EU9 ')
        self.log.info('Expected Result: Termination should fail with error')

        self.log.info(
            'Step 2: Party A : Submit Termination on a  confirmed Trade(Full or Partial) with Outstanding Notional Currency 2 field containing currency code characters >3 characters like EURY ')
        self.log.info('Expected Result: Termination should fail with error')

