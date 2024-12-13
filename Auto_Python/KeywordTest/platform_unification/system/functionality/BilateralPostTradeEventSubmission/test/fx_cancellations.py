import os
from ddt import data
from core.test_decorators import test_level, timed, log_per_test
from nose.tools import istest
from platform_unification.common.base import FunctionalLevelBase
from platform_unification.common.matching_tools import matching_data, DataCombinations, generate_deal_rate
from platform_unification.common.pu_test_decorators import (story, epic, system_type, system_function, submission,
                                                            system_workflow, transaction_lifecycle, disabled)
from platform_unification.common.env_config import env_config
from core.utils import assertEqual

base_dir = os.path.join(env_config.trade_msg_base_path, 'fx')


@istest
@matching_data
class BilateralCancellations(FunctionalLevelBase):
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

    trade_updates = [
        {'dataIndex': 1, 'dataUpdates': {}},
    ]

    combined_ = DataCombinations(trade_data, trade_updates)

    def __init__(self):
        super(BilateralCancellations, self).__init__()

    @istest
    @test_level('Functional')
    @epic(['MCPD-556'])
    @story(['MCPD-560'])
    @system_function('PTE: Cancellation')
    @system_type('Matching')
    @system_workflow('Matching')
    @transaction_lifecycle('New')
    @submission('MQ')
    @log_per_test
    @timed
    @data(*combined_.combinations)
    def PTE_Cancellation_NEWConfirmed_D2D_MQ(self, data_):
        """
        NEW Cancellation PTE trades with  effective date , Participant TRI, TRI Supplement, Account ID and Transaction Type as input

        Pre-Requisites:
        a) User should be able to access MQ
        b) User should have MQ details for submission
        c) Initial trade FpML required for submission is available
        d) Confirmed FX  trade should be available
        """
        t1, t2, c1, c2 = self.Submit_Confirmed_New_Trade(data_['tradeFile'])

        self.log.info('Step 1: PartyA : Submits Cancellation on Confirmed FX  trade with an effective Date')
        self.log.info('Expected Result : Trade status should be Unconfirmed')
        cancel1 = self.Submit_Cancellation_PTE_To_MQ(t1, c1)
        response_data = {'status': 'Unconfirmed',
                         'sendTo': self.Get_Value_From_Message(cancel1, 'SentBy'),
                         'cancellation_assertedEvent_tradeId_TradeRefNbr': self.Get_Value_From_Message(cancel1,'cancellation_tradeId_TradeRefNbr'),
                         'trade_type': 'cancel'}

        r1 = self.Get_Response_Message_From_MQ(**response_data)
        r1.validate_xml_message()

        self.log.info('Step 2 : Check that an Alleged message is created to be sent to Party B')
        self.log.info('Expected Result : Alleged message generated')

        response_data = {'status': 'Alleged',
                         'sendTo': self.Get_Value_From_Message(cancel1, 'SendTo'),
                         'cancellation_allegedEvent_tradeId_TradeRefNbr': self.Get_Value_From_Message(cancel1,
                                                                                                   'cancellation_tradeId_TradeRefNbr'),
                         'trade_type': 'cancel'}

        r2 = self.Get_Response_Message_From_MQ(**response_data)
        r2.validate_xml_message()

        self.log.info('Step 3 : PartyB : Submits Cancellation on FX trade with the same effective date  details matching to PTE trade submitted by PartyA')
        self.log.info(' Expected Result : PTE Trade  should be submitted successfully')
        cancel2 = self.Submit_Cancellation_PTE_To_MQ(t2, c2 )

        self.log.info('Step 4 : PartyA : Verify that trade is in Confirmed state.')
        self.log.info('Expected Result : Trades should be in Confirmed state and trade is bilaterally cancelled')
        response_data = {'status': 'Confirmed',
                         'sendTo': self.Get_Value_From_Message(cancel1, 'SentBy'),
                         'cancellation_assertedEvent_tradeId_TradeRefNbr': self.Get_Value_From_Message(cancel1,
                                                                                                    'cancellation_tradeId_TradeRefNbr'),
                         'cancellation_proposedMatch_tradeId_TradeRefNbr': self.Get_Value_From_Message(cancel2,
                                                                                                    'cancellation_tradeId_TradeRefNbr'),
                         'trade_type': 'cancel'}

        r3 = self.Get_Response_Message_From_MQ(**response_data)
        r3.validate_xml_message()

        self.log.info(' Step 5 : PartyB : Verify that trade is in Confirmed state.')
        self.log.info('Expected Result : Trade should be in confirmed state')
        response_data = {'status': 'Confirmed',
                         'sendTo': self.Get_Value_From_Message(cancel2, 'SentBy'),
                         'cancellation_assertedEvent_tradeId_TradeRefNbr': self.Get_Value_From_Message(cancel2,
                                                                                                       'cancellation_tradeId_TradeRefNbr'),
                         'cancellation_proposedMatch_tradeId_TradeRefNbr': self.Get_Value_From_Message(cancel1,
                                                                                                       'cancellation_tradeId_TradeRefNbr'),
                         'trade_type': 'cancel'}

        r4 = self.Get_Response_Message_From_MQ(**response_data)
        r4.validate_xml_message()

    @istest
    @test_level('Functional')
    @epic(['MCPD-556'])
    @story(['MCPD-5600'])
    @system_function('PTE: Cancellation')
    @transaction_lifecycle('Modify')
    @submission('MQ')
    @log_per_test
    @timed
    @data(*combined_.combinations)
    def PTE_Cancellation_MODIFYConfirmed_D2D_MQ(self, data_):
        """
        MODIFY PTE trades with same effective date with  Participant TRI, TRI Supplement, Account ID and Transaction Type as input

        Pre-Requisites:
        a) User should be able to access MQ
        b) User should have MQ details for submission
        c) Initial trade FpML required for submission is available
        d) Confirmed FX  trade should be available
        """
        self.log.info('Step 1: PartyA : Submits Cancellation on Confirmed FX  trade with an effective Date')
        t1, t2, c1, c2 = self.Submit_Confirmed_New_Trade(data_['tradeFile'])
        cancel1 = self.Submit_Cancellation_PTE_To_MQ(t1, c1)

        self.log.info('Expected Result : Trade status should be  Unconfirmed')
        response_data = {'status': 'Unconfirmed',
                         'sendTo': self.Get_Value_From_Message(cancel1, 'SentBy'),
                         'cancellation_assertedEvent_tradeId_TradeRefNbr': self.Get_Value_From_Message(cancel1,
                                                                                                       'cancellation_tradeId_TradeRefNbr'),
                         'trade_type': 'cancel'}

        r1 = self.Get_Response_Message_From_MQ(**response_data)

        self.log.info('Step 2 : Check that an Alleged message is created to be sent to Party B')
        self.log.info('Expected Result : Alleged message generated')
        response_data = {'status': 'Alleged',
                         'sendTo': self.Get_Value_From_Message(cancel1, 'SendTo'),
                         'cancellation_allegedEvent_tradeId_TradeRefNbr': self.Get_Value_From_Message(cancel1,
                                                                                                      'cancellation_tradeId_TradeRefNbr'),
                         'trade_type': 'cancel'}

        r2 = self.Get_Response_Message_From_MQ(**response_data)

        self.log.info('Step 3 : Party A : Submit Modify request action with a new effective date to the unconfirmed trade')
        self.log.info(' Expected Result : Trade should be modified with the new effective date')
        modifications={'Post Trade Effective Date':'2016-05-31'}
        cancel2=self.Submit_Modified_Trade_To_MQ(cancel1,modifications)



        self.log.info('Step 4 : Party A: Receives Unconfirmed message with modified effective date'
                                'Party B : Receives Alleged message with modified Effective date')
        self.log.info('Expected Result : Trade Received')

        response_data = {'status': 'Unconfirmed',
                         'sendTo': self.Get_Value_From_Message(cancel2, 'SentBy'),
                         'cancellation_assertedEvent_tradeId_TradeRefNbr': self.Get_Value_From_Message(cancel2,
                                                                                                       'cancellation_tradeId_TradeRefNbr'),
                         'trade_type': 'cancel'}

        r3 = self.Get_Response_Message_From_MQ(**response_data)
        r3.validate_xml_message()

        assertEqual(modifications['Post Trade Effective Date'], self.Get_Value_From_Message(r3, 'Post Trade Effective Date'))

        response_data = {'status': 'Alleged',
                     'sendTo': self.Get_Value_From_Message(cancel2, 'SendTo'),
                     'cancellation_allegedEvent_tradeId_TradeRefNbr': self.Get_Value_From_Message(cancel2,
                                                                                                  'cancellation_tradeId_TradeRefNbr'),
                     'trade_type': 'cancel'}

        r4 = self.Get_Response_Message_From_MQ(**response_data)
        r4.validate_xml_message()

        assertEqual(modifications['Post Trade Effective Date'], self.Get_Value_From_Message(r4, 'Post Trade Effective Date'))

        self.log.info(' Step 5 : PartyB : Submits Cancellation on FX trade with the same effective date  details matching to PTE trade submitted by PartyA')
        self.log.info('Expected Result : PTE Trade status should be submitted successfully')
        cancel3 = self.Submit_Cancellation_PTE_To_MQ(t2,c2,modifications)

        self.log.info('Step 6 : PartyA : Verify that trade is in Confirmed state.')
        self.log.info(' Expected Result : Trades should be in Confirmed state and trade  is bilaterally cancelled')
        response_data = {'status': 'Confirmed',
                         'sendTo': self.Get_Value_From_Message(cancel2, 'SentBy'),
                         'cancellation_assertedEvent_tradeId_TradeRefNbr': self.Get_Value_From_Message(cancel2,
                                                                                                       'cancellation_tradeId_TradeRefNbr'),
                         'cancellation_proposedMatch_tradeId_TradeRefNbr': self.Get_Value_From_Message(cancel3,
                                                                                                       'cancellation_tradeId_TradeRefNbr'),
                         'trade_type': 'cancel'}

        r5 = self.Get_Response_Message_From_MQ(**response_data)

        self.log.info('Step 7 : PartyB : Verify that trade is in Confirmed state.')
        self.log.info(' Expected Result : Trades should be in Confirmed state and trade  is bilaterally cancelled')

        response_data = {'status': 'Confirmed',
                         'sendTo': self.Get_Value_From_Message(cancel3, 'SentBy'),
                         'cancellation_assertedEvent_tradeId_TradeRefNbr': self.Get_Value_From_Message(cancel3,
                                                                                                       'cancellation_tradeId_TradeRefNbr'),
                         'cancellation_proposedMatch_tradeId_TradeRefNbr': self.Get_Value_From_Message(cancel2,
                                                                                                       'cancellation_tradeId_TradeRefNbr'),
                         'trade_type': 'cancel'}

        r6 = self.Get_Response_Message_From_MQ(**response_data)

# TODO : Once MCPC-519 fixed
    @istest
    @disabled
    @test_level('Functional')
    @epic(['MCPD-556'])
    @story(['MCPD-560'])
    @system_function('PTE: Cancellation')
    @transaction_lifecycle('Cancel')
    @submission('MQ')
    @log_per_test
    @timed
    @data(*combined_.combinations)
    def PTE_Cancellation_CANCELConfirmed_D2D_MQ(self, data_):
        """
        CANCEL the existing unconfirmed PTE trades with same effective date with  Participant TRI, TRI Supplement, Account ID and Transaction Type as input

        Pre-Requisites:
        a) User should be able to access MQ
        b) User should have MQ details for submission
        c) Initial trade FpML required for submission is available
        d) Confirmed FX  trade should be available
        """
        self.log.info('Step 1: PartyA : Submits Cancellation on Confirmed FX  trade')
        t1, t2, c1, c2 = self.Submit_Confirmed_New_Trade(data_['tradeFile'])
        cancel1 = self.Submit_Cancellation_PTE_To_MQ(t1, c1)

        self.log.info('Expected Result : Trade status should be  Unconfirmed')
        response_data = {'status': 'Unconfirmed',
                         'sendTo': self.Get_Value_From_Message(cancel1, 'SentBy'),
                         'cancellation_assertedEvent_tradeId_TradeRefNbr': self.Get_Value_From_Message(cancel1,
                                                                                                       'cancellation_tradeId_TradeRefNbr'),
                         'trade_type': 'cancel'}

        r1 = self.Get_Response_Message_From_MQ(**response_data)

        self.log.info('Step 2 : PartyA : Submits CANCEL  action on an unconfirmed Cancellation FX  trade')
        cancel2=self.Submit_Cancelled_Trade_To_MQ(cancel1)
        self.log.info('Expected Result : Trade should be cancelled successfully.')
        response_data = {'status': 'Cancelled',
                         'sendTo': self.Get_Value_From_Message(cancel2, 'SentBy'),
                         'cancellation_assertedEvent_tradeId_TradeRefNbr': self.Get_Value_From_Message(cancel2,
                                                                                                    'cancellation_tradeId_TradeRefNbr'),
                         'trade_type': 'cancel'}

        r2 = self.Get_Response_Message_From_MQ(**response_data)
        r2.validate_xml_message()

        self.log.info('Step 3 : Party B : Should receive cancel-alleged message')
        self.log.info(' Expected Result : Cancel-alleged message sent to Party B')
        response_data = {'status': 'Cancel-Alleged',
                         'sendTo': self.Get_Value_From_Message(cancel2, 'SentTo'),
                         'cancellation_allegedEvent_tradeId_TradeRefNbr': self.Get_Value_From_Message(cancel2, 'cancellation_tradeId_TradeRefNbr'),
                         'trade_type': 'cancel'}

        r3 = self.Get_Response_Message_From_MQ(**response_data)
        r3.validate_xml_message()

#TODO: Once DK Functionality implemented in Future Sprints
    @istest
    @disabled
    @test_level('Functional')
    @epic(['MCPD-556'])
    @story(['MCPD-560'])
    @system_function('PTE: Cancellation')
    @transaction_lifecycle('DK')
    @submission('MQ')
    @log_per_test
    @timed
    @data(*combined_.combinations)
    def PTE_Cancellation_ClearDKFlag_D2D_MQ(self, data_):
        """
        Party should be able to clear the DK flag of a Dked trade by the counterparty during the PTE Cancellation

        Pre-Requisites:
        a) User should be able to access MQ
        b) User should have MQ details for submission
        c) Initial trade FpML required for submission is available
        d) Confirmed FX  trade should be available
        """
        self.log.info('Step 1: PartyA : Submits Cancellation on Confirmed FX  trade')
        self.log.info('Expected Result : Trade status should be  Unconfirmed')

        self.log.info('Step 2 : PartyA : Verify that trade is in Uncnfirmed state.')
        self.log.info('Expected Result : Trades should be in Unconfirmed state.')

        self.log.info('Step 3 : PartyB : Mark DK, the alleged trade submitted by PartyA.')
        self.log.info(' Expected Result : PTE Trade should be marked as DK and PartyA gets the DK notification.')

        self.log.info('Step 4 : PartyA : Verify that trade status of the DKed trade is DK')
        self.log.info(' Expected Result : Trade status should be DK')

        self.log.info('Step 5 : PartyA : Submit the PTE same trade again after making some changes in the trade details')
        self.log.info(' Expected Result : PTE trade should be submitted again by PartyA with some modification')

        self.log.info( 'Step 6 : PartyA : Verify that DK flag is removed and trade is in Unconfirmed state.')
        self.log.info(' Expected Result : Trades should be in Unconfirmed state.')

# TODO : Fix for Pending and pending-alleged messages MCPC-328
    @istest
    @disabled
    @test_level('Functional')
    @epic(['MCPD-556'])
    @story(['MCPD-560'])
    @system_function('PTE: Cancellation')
    @transaction_lifecycle('New')
    @submission('MQ')
    @log_per_test
    @timed
    @data(*combined_.combinations)
    def PTE_Cancellation_MatchingPTEonUnconfirmedUnderlyer_D2D_MQ(self, data_):
        """
        Matching cancellation trades should not be confirmed unless underlying trades are confirmed.

        Pre-Requisites:
        a) User should be able to access MQ
        b) User should have MQ details for submission
        c) Initial trade FpML required for submission is available
        """
        self.log.info('Step 1: PartyA : Submits FX  trade to PartyB')
        self.log.info('Expected Result : Trade should be submitted successfully')


        self.log.info('Step 2 : PartyA : Verify that new trade is in Unconfirmed state.')
        self.log.info(' Expected Result : New trade should be in Unconfirmed state.')


        self.log.info('Step 3 : PartyA : Submits cancellation on Unconfirmed FX trade(submitted above) .')
        self.log.info(' Expected Result : Cancellation should be submitted successfully and cancelled trade should remain in unconfimed state')

        self.log.info('Step 6 : Party A : Receives Pending Cancellation '
                                'Party B: Receives Pending alleged for cancellation')
        self.log.info(' Expected Result : Pending and Pending Alleged messages received')

        self.log.info('Step 7 : PartyB : Submit matching new trade to match submission from Party A')
        self.log.info(' Expected Result : Trade should be submitted and unconfirmed new trades should be matched successfully')

        self.log.info('Step 8 : PartyA : Verify that new trade is in confirmed state.')
        self.log.info(' Expected Result : New trade should be in confirmed state.')

        self.log.info('Step 9 : PartyB : Verify that new trade is in confirmed state.')
        self.log.info(' Expected Result : New trade should be in confirmed state.')

        self.log.info('Step 10: PartyA : Once new trade is in confirmed state verify that cancellation  trade is in UnConfirmed state ')
        self.log.info('Expected Result :Cancelled trade should be in UnConfirmed state. ')

        self.log.info('Step 11: PartyB : Once new trade is in confirmed state verify that cancellation Alleged is received.')
        self.log.info('Expected Result : Cancellation Alleged message should be received')

        self.log.info('Step 12: Party B : Submits a matching trade for cancellation to Party A ')
        self.log.info('Expected Result: Submitted')

        self.log.info('Step 13 : Party A : Receives Confirmed cancellation trade'
                        'Party B: Receives Confirmed cancellation trade')
        self.log.info('Expected Result: Confirmed cancellation trades received')

#TODO : Fix for Pending and pending-alleged messages MCPC-328
    @istest
    @disabled
    @test_level('Functional')
    @epic(['MCPD-556'])
    @story(['MCPD-560'])
    @system_function('PTE: Cancellation')
    @transaction_lifecycle('New')
    @submission('MQ')
    @log_per_test
    @timed
    @data(*combined_.combinations)
    def PTE_Cancellation_NonmatchingPTEonUnconfirmedUnderlyer_D2D_MQ(self, data_):
        """
        Non matching cancellation trades should not be confirmed even after underlying trades are confirmed.

        Pre-Requisites:
        a) User should be able to access MQ
        b) User should have MQ details for submission
        c) Initial trade FpML required for submission is available
        """
        self.log.info('Step 1: PartyA : Submits FX  trade to PartyB')
        t1, t2, c1, c2 = self.Submit_Confirmed_New_Trade(data_['tradeFile'])
        cancel1 = self.Submit_Cancellation_PTE_To_MQ(t1, c1)
        self.log.info('Expected Result : Trade should be submitted successfully')


        self.log.info('Step 2 : PartyA : Verify that new trade is in Unconfirmed state.')
        self.log.info(' Expected Result : New trade should be in Unconfirmed state.')

        self.log.info('Step 4 : PartyB : Verify that new trade is in Alleged state.')
        self.log.info(' Expected Result : New trade should be in Alleged state.')

        self.log.info(
            'Step 5 : PartyA : Submits cancellation PTE on Unconfirmed FX trade(submitted above) ')
        self.log.info(
            ' Expected Result : Cancellation should be submitted successfully ')

        self.log.info('Step 6 : Party A : Receives Pending Cancellation '
                      'Party B: Receives Pending alleged for cancellation')
        self.log.info(' Expected Result : Pending and Pending Alleged messages received')

        self.log.info(
            'Step 7 : PartyB : Submita matching new trade to match submission from Party A')
        self.log.info(
            ' Expected Result : Trade should be submitted and unconfirmed new trades should be matched successfully')

        self.log.info('Step 8 : PartyA : Verify that new trade is in confirmed state.')
        self.log.info(' Expected Result : New trade should be in confirmed state.')

        self.log.info('Step 9 : PartyB : Verify that new trade is in confirmed state.')
        self.log.info(' Expected Result : New trade should be in confirmed state.')

        self.log.info(
            'Step 10: PartyA : Once new trade is in confirmed state verify that cancellation  trade is in UnConfirmed state ')
        self.log.info('Expected Result :Cancelled trade should be in UnConfirmed state. ')

        self.log.info(
            'Step 11: PartyB : Once new trade is in confirmed state verify that cancellation  trade is in Alleged state.')
        self.log.info('Expected Result : Cancellation trade should be in Alleged state.')

        self.log.info('Step 12: Party B : Submits a nonmatching trade for cancellation to Party A with some modifications ')
        self.log.info('Expected Result: Submitted')

        self.log.info('Step 13 : Party A : Receives UnConfirmed cancellation trade'
                      'Party B: Receives UnConfirmed cancellation trade')
        self.log.info('Expected Result: UnConfirmed cancellation trades received')

    @istest
    @test_level('Functional')
    @epic(['MCPD-556'])
    @story(['MCPD-560'])
    @system_function('PTE: Cancellation')
    @transaction_lifecycle('New')
    @submission('MQ')
    @log_per_test
    @timed
    @data(*combined_.combinations)
    def PTE_Cancellation_Error_D2D_MQ(self, data_):
        """
        Error PTE trades with  effective date , Participant TRI, TRI Supplement, Account ID and Transaction Type as input

        Pre-Requisites:
        a) User should be able to access MQ
        b) User should have MQ details for submission
        c) Initial trade FpML required for submission is available
        d) Confirmed FX  trade should be available
        """
        self.log.info('Step 1: PartyA : Submits Cancellation on Confirmed FX  trade with error that is incorrect value in Effective Date')

        t1, t2, c1, c2 = self.Submit_Confirmed_New_Trade(data_['tradeFile'])
        modifications = {'dataUpdates': {'Post Trade Effective Date': '11-04-2016'},
                         'response_data': {
                             'Reason Code': '2A001',
                             'Description': 'InvalidXmlError',
                             'CDATA Message Id': ''}}
        cancel1 = self.Submit_Cancellation_PTE_To_MQ(t1, c1, modifications['dataUpdates'])

        self.log.info('Expected Result : Trade should go in Error state')
        m_id = self.Get_Value_From_Message(cancel1, 'Message Id')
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
    @story(['MCPD-560'])
    @system_function('PTE: Cancellation')
    @transaction_lifecycle('New')
    @submission('MQ')
    @log_per_test
    @timed
    @data(*combined_.combinations)
    def PTE_Cancellation_ModifyAndErrorD2D_MQ(self, data_):
        """
        MODIFY PTE trades with same effective date with  Participant TRI, TRI Supplement, Account ID and Transaction Type as input but contains errors

        Pre-Requisites:
        a) User should be able to access MQ
        b) User should have MQ details for submission
        c) Initial trade FpML required for submission is available
        d) Confirmed FX  trade should be available
        """
        self.log.info('Step 1: PartyA : Submits Cancellation on Confirmed FX  trade  ')
        t1, t2, c1, c2 = self.Submit_Confirmed_New_Trade(data_['tradeFile'])
        cancel1 = self.Submit_Cancellation_PTE_To_MQ(t1, c1)

        self.log.info('Expected Result : Trade status should be Unconfirmed')
        response_data = {'status': 'Unconfirmed',
                         'sendTo': self.Get_Value_From_Message(cancel1, 'SentBy'),
                         'cancellation_assertedEvent_tradeId_TradeRefNbr': self.Get_Value_From_Message(cancel1,
                                                                                                       'cancellation_tradeId_TradeRefNbr'),
                         'trade_type': 'cancel'}

        r1 = self.Get_Response_Message_From_MQ(**response_data)

        self.log.info('Step 2: Check that an Alleged message is created to be sent to Party B')
        self.log.info('Expected Result : Alleged message generated')
        response_data = {'status': 'Alleged',
                         'sendTo': self.Get_Value_From_Message(cancel1, 'SendTo'),
                         'cancellation_allegedEvent_tradeId_TradeRefNbr': self.Get_Value_From_Message(cancel1,
                                                                                                      'cancellation_tradeId_TradeRefNbr'),
                         'trade_type': 'cancel'}

        r2 = self.Get_Response_Message_From_MQ(**response_data)

        self.log.info('Step 3: Party A : Submit Modify request action with incorrect value in Effective Date ')
        modifications = {'dataUpdates': {'Post Trade Effective Date': '11-04-2016'},
                         'response_data': {
                             'Reason Code': '2A001',
                             'Description': 'InvalidXmlError',
                             'CDATA Message Id': ''}}

        cancel2 = self.Submit_Modified_Trade_To_MQ(cancel1, modifications['dataUpdates'])

        self.log.info('Expected Result: Trade should be modified and goes to Error state')

        m_id = self.Get_Value_From_Message(cancel2, 'Message Id')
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
    @story(['MCPD-560'])
    @system_function('PTE: Cancellation')
    @transaction_lifecycle('New')
    @submission('MQ')
    @log_per_test
    @timed
    @data(*combined_.combinations)
    def PTE_Cancellation_ErrorAndModify_D2D_MQ(self, data_):
        """
         PTE trades with  effective date with  Participant TRI, TRI Supplement, Account ID and Transaction Type as input but contains errors which is the modified to resolve errors
        Pre-Requisites:
        a) User should be able to access MQ
        b) User should have MQ details for submission
        c) Initial trade FpML required for submission is available
        d) Confirmed FX  trade should be available
        """
        self.log.info('Step 1: PartyA : Submits Cancellation on Confirmed FX trades with incorrect value in Effective Date ')
        t1, t2, c1, c2 = self.Submit_Confirmed_New_Trade(data_['tradeFile'])
        modifications = {'dataUpdates': {'Post Trade Effective Date': '11-04-2016'},
                         'response_data': {
                             'Reason Code': '2A001',
                             'Description': 'InvalidXmlError',
                             'CDATA Message Id': ''}}
        cancel1 = self.Submit_Cancellation_PTE_To_MQ(t1, c1, modifications['dataUpdates'])

        self.log.info('Expected Result : Trade should go in Error state')
        m_id = self.Get_Value_From_Message(cancel1, 'Message Id')
        if 'response_data' in modifications:
            if 'CDATA Message Id' in modifications['response_data']:
                modifications['response_data']['CDATA Message Id'] = m_id
            response_data = modifications['response_data']
        else:
            response_data = {'Reason Code': '3A002',
                             'Description': 'Unable to handle the request Trade Event : Trade with ID : {0}'.format(
                                 m_id)}

        r1 = self.Get_Error_Response_From_MQ(**response_data)

        self.log.info('Step 2: Party A : Submit Modify request action to correct errors')
        modifications = {'Post Trade Effective Date': '2016-05-31'}
        cancel2 = self.Submit_Modified_Trade_To_MQ(cancel1, modifications)


        self.log.info('Expected Result : Trade should be modified and  Party A receives unconfirmed trade notification as errors resolved')
        response_data = {'status': 'Unconfirmed',
                         'sendTo': self.Get_Value_From_Message(cancel2, 'SentBy'),
                         'cancellation_assertedEvent_tradeId_TradeRefNbr': self.Get_Value_From_Message(cancel2,
                                                                                                       'cancellation_tradeId_TradeRefNbr'),
                         'trade_type': 'cancel'}

        r2 = self.Get_Response_Message_From_MQ(**response_data)
        r2.validate_xml_message()
        assertEqual(modifications['Post Trade Effective Date'],self.Get_Value_From_Message(r2, 'Post Trade Effective Date'))

        self.log.info('Step 3: Party B : Submits a matching trade for cancellation ')
        self.log.info('Expected Result: Matching trade submitted')
        cancel3 = self.Submit_Cancellation_PTE_To_MQ(t2,c2,modifications)

        self.log.info('Step 4:Party A : Receives a confirmed notification'
                        'Party B : Receives a confirmed notification ')
        self.log.info('Expected Result :Confirmed cancellation notification sent to both parties')
        response_data = {'status': 'Confirmed',
                         'sendTo': self.Get_Value_From_Message(cancel2, 'SentBy'),
                         'cancellation_assertedEvent_tradeId_TradeRefNbr': self.Get_Value_From_Message(cancel2,
                                                                                                       'cancellation_tradeId_TradeRefNbr'),
                         'cancellation_proposedMatch_tradeId_TradeRefNbr': self.Get_Value_From_Message(cancel3,
                                                                                                       'cancellation_tradeId_TradeRefNbr'),
                         'trade_type': 'cancel'}

        r3 = self.Get_Response_Message_From_MQ(**response_data)
        r3.validate_xml_message()

        response_data = {'status': 'Confirmed',
                         'sendTo': self.Get_Value_From_Message(cancel3, 'SentBy'),
                         'cancellation_assertedEvent_tradeId_TradeRefNbr': self.Get_Value_From_Message(cancel3,
                                                                                                       'cancellation_tradeId_TradeRefNbr'),
                         'cancellation_proposedMatch_tradeId_TradeRefNbr': self.Get_Value_From_Message(cancel2,
                                                                                                       'cancellation_tradeId_TradeRefNbr'),
                         'trade_type': 'cancel'}

        r4 = self.Get_Response_Message_From_MQ(**response_data)
        r4.validate_xml_message()

#TODO : Once MCPC-519 fixed
    @istest
    @disabled
    @test_level('Functional')
    @epic(['MCPD-556'])
    @story(['MCPD-560'])
    @system_function('PTE: Cancellation')
    @transaction_lifecycle('New')
    @submission('MQ')
    @log_per_test
    @timed
    @data(*combined_.combinations)
    def PTE_Cancellation_ErrorAndCancel_D2D_MQ(self, data_):
        """
          PTE trades with same effective date with  Participant TRI, TRI Supplement, Account ID and Transaction Type as input but contains errors which is then cancelled
        Pre-Requisites:
        a) User should be able to access MQ
        b) User should have MQ details for submission
        c) Initial trade FpML required for submission is available
        d) Confirmed FX  trade should be available
        """
        self.log.info('Step 1: PartyA : Submits Cancellation on Confirmed FX trades with incorrect value in Effective Date field  ')
        t1, t2, c1, c2 = self.Submit_Confirmed_New_Trade(data_['tradeFile'])
        modifications = {'dataUpdates': {'Post Trade Effective Date': '11-04-2016'},
                         'response_data': {
                             'Reason Code': '2A001',
                             'Description': 'InvalidXmlError',
                             'CDATA Message Id': ''}}
        cancel1 = self.Submit_Cancellation_PTE_To_MQ(t1, c1,modifications['dataUpdates'])

        self.log.info('Expected Result : Trade should go in Error state')

        m_id = self.Get_Value_From_Message(cancel1, 'Message Id')
        if 'response_data' in modifications:
            if 'CDATA Message Id' in modifications['response_data']:
                modifications['response_data']['CDATA Message Id'] = m_id
            response_data = modifications['response_data']
        else:
            response_data = {'Reason Code': '3A002',
                             'Description': 'Unable to handle the request Trade Event : Trade with ID : {0}'.format(
                                 m_id)}

        r1 = self.Get_Error_Response_From_MQ(**response_data)

        self.log.info('Step 2 : Party A : Submits a cancel for trade in Error')
        self.log.info('Expected Result : Cancel trade submitted')
        cancel2=self.Submit_Cancelled_Trade_To_MQ(cancel1)

        self.log.info('Step 3 : Party A : Receives a cancelled trade'
                        'Party B : Receives a cancel -allege')
        self.log.info('Expected Result : Cancelled and cancel-allege messages received')

        response_data = {'status': 'Cancelled',
                         'sendTo': self.Get_Value_From_Message(cancel2, 'SentBy'),
                         'cancellation_assertedEvent_tradeId_TradeRefNbr': self.Get_Value_From_Message(cancel2,
                                                                                                       'cancellation_tradeId_TradeRefNbr'),
                         'trade_type': 'cancel'}

        r2 = self.Get_Response_Message_From_MQ(**response_data)
        r2.validate_xml_message()

        self.log.info('Step 3 : Party B : Should receive cancel-alleged message')
        self.log.info(' Expected Result : Cancel-alleged message sent to Party B')
        response_data = {'status': 'Cancel-Alleged',
                     'sendTo': self.Get_Value_From_Message(cancel2, 'SentTo'),
                     'cancellation_assertedEvent_tradeId_TradeRefNbr': self.Get_Value_From_Message(cancel2,
                                                                                                   'cancellation_tradeId_TradeRefNbr'),
                      'trade_type': 'cancel'}

        r3 = self.Get_Response_Message_From_MQ(**response_data)
        r3.validate_xml_message()

# TODO : Once MCPC-519 fixed
    @istest
    @disabled
    @test_level('Functional')
    @epic(['MCPD-556'])
    @story(['MCPD-560'])
    @system_function('PTE: Cancellation')
    @transaction_lifecycle('New')
    @submission('MQ')
    @log_per_test
    @timed
    @data(*combined_.combinations)
    def PTE_Cancellation_ModifyAndCancel_D2D_MQ(self, data_):
        """
        MODIFY PTE trades with  effective date with  Participant TRI, TRI Supplement, Account ID and Transaction Type as input and then submit cancel on modified trade
        Pre-Requisites:
        a) User should be able to access MQ
        b) User should have MQ details for submission
        c) Initial trade FpML required for submission is available
        d) Confirmed FX  trade should be available
        """
        self.log.info(
            'Step 1: PartyA : Submits Cancellation on Confirmed FX trades  ')

        t1, t2, c1, c2 = self.Submit_Confirmed_New_Trade(data_['tradeFile'])
        cancel1 = self.Submit_Cancellation_PTE_To_MQ(t1, c1)

        self.log.info('Expected Result : Trade status should be Unconfirmed')
        response_data = {'status': 'Unconfirmed',
                         'sendTo': self.Get_Value_From_Message(cancel1, 'SentBy'),
                         'cancellation_assertedEvent_tradeId_TradeRefNbr': self.Get_Value_From_Message(cancel1,
                                                                                                       'cancellation_tradeId_TradeRefNbr'),
                         'trade_type': 'cancel'}

        r1 = self.Get_Response_Message_From_MQ(**response_data)

        self.log.info('Step 2 : Party A : Check that an Alleged message is created to be sent to Party B')
        self.log.info('Expected Result : Alleged message generated')
        response_data = {'status': 'Alleged',
                         'sendTo': self.Get_Value_From_Message(cancel1, 'SendTo'),
                         'cancellation_allegedEvent_tradeId_TradeRefNbr': self.Get_Value_From_Message(cancel1,
                                                                                                      'cancellation_tradeId_TradeRefNbr'),
                         'trade_type': 'cancel'}

        r2 = self.Get_Response_Message_From_MQ(**response_data)

        self.log.info('Step 3 : Party A : Submit Modify request action with a new effective date to the unconfirmed trade')
        self.log.info('Expected Result : Trade should be modified with the new effective date')
        modifications = {'Post Trade Effective Date': '2016-05-31'}
        cancel2 = self.Submit_Modified_Trade_To_MQ(cancel1, modifications)

        self.log.info('Step 4:Party A: Receives Unconfirmed message with modified effective date'
                        'Party B : Receives Alleged message with modified Effective date ')
        self.log.info('Expected Result:Trade Received ')
        response_data = {'status': 'Unconfirmed',
                         'sendTo': self.Get_Value_From_Message(cancel2, 'SentBy'),
                         'cancellation_assertedEvent_tradeId_TradeRefNbr': self.Get_Value_From_Message(cancel2,
                                                                                                       'cancellation_tradeId_TradeRefNbr'),
                         'trade_type': 'cancel'}

        r3 = self.Get_Response_Message_From_MQ(**response_data)

        assertEqual(modifications['Post Trade Effective Date'],self.Get_Value_From_Message(r3, 'Post Trade Effective Date'))

        response_data = {'status': 'Alleged',
                     'sendTo': self.Get_Value_From_Message(cancel2, 'SendTo'),
                     'cancellation_allegedEvent_tradeId_TradeRefNbr': self.Get_Value_From_Message(cancel2,
                                                                                                  'cancellation_tradeId_TradeRefNbr'),
                     'trade_type': 'cancel'}

        r4 = self.Get_Response_Message_From_MQ(**response_data)

        assertEqual(modifications['Post Trade Effective Date'], self.Get_Value_From_Message(r4, 'Post Trade Effective Date'))

        self.log.info('Step 5:Party A: Submits a cancel trade for modified cancelled PTE trade submitted ')
        self.log.info('Expected Result: Cancel trade submitted')
        cancel3=self.Submit_Cancelled_Trade_To_MQ(cancel2)

        self.log.info('Step 6: Party A : Check a cancelled confirmed message is received by party A')
        self.log.info('Expected Result : Cancelled notification sent to Party A')
        response_data = {'status': 'Cancelled',
                         'sendTo': self.Get_Value_From_Message(cancel3, 'SentBy'),
                         'cancellation_assertedEvent_tradeId_TradeRefNbr': self.Get_Value_From_Message(cancel3,
                                                                                                       'cancellation_tradeId_TradeRefNbr'),
                         'trade_type': 'cancel'}

        r5 = self.Get_Response_Message_From_MQ(**response_data)

        self.log.info('Step 7: Party B :Check a cancel-alleged message is received by Party B')
        self.log.info('Expected Result :Cancel alleged message received to Party B ')
        response_data = {'status': 'Cancel-Alleged',
                         'sendTo': self.Get_Value_From_Message(cancel3, 'SentTo'),
                         'cancellation_allegedEvent_tradeId_TradeRefNbr': self.Get_Value_From_Message(cancel3,
                                                                                                       'cancellation_tradeId_TradeRefNbr'),
                         'trade_type': 'cancel'}

        r6 = self.Get_Response_Message_From_MQ(**response_data)

#TODO : Responses are not getting generated MCPC-519
    @istest
    @disabled
    @test_level('Functional')
    @epic(['MCPD-556'])
    @story(['MCPD-560'])
    @system_function('PTE: Cancellation')
    @system_type('Matching')
    @system_workflow('Matching')
    @transaction_lifecycle('New')
    @submission('MQ')
    @log_per_test
    @timed
    @data(*combined_.combinations)
    def PTE_Cancellation_AmendmentAfterCancellation_D2D_MQ(self, data_):
        """
        Performing any other PTE after Bilateral cancellation should through Error

        Pre-Requisites:
        a) User should be able to access MQ
        b) User should have MQ details for submission
        c) Initial trade FpML required for submission is available
        d) Confirmed FX  trade should be available
        """
        t1, t2, c1, c2 = self.Submit_Confirmed_New_Trade(data_['tradeFile'])

        self.log.info('Step 1: PartyA : Submits Cancellation on Confirmed FX  trade with an effective Date')
        self.log.info('Expected Result : Trade status should be Unconfirmed')
        cancel1 = self.Submit_Cancellation_PTE_To_MQ(t1, c1)
        response_data = {'status': 'Unconfirmed',
                         'sendTo': self.Get_Value_From_Message(cancel1, 'SentBy'),
                         'cancellation_assertedEvent_tradeId_TradeRefNbr': self.Get_Value_From_Message(cancel1,
                                                                                                       'cancellation_tradeId_TradeRefNbr'),
                         'trade_type': 'cancel'}

        r1 = self.Get_Response_Message_From_MQ(**response_data)
        r1.validate_xml_message()

        self.log.info('Step 2 : Check that an Alleged message is created to be sent to Party B')
        self.log.info('Expected Result : Alleged message generated')

        response_data = {'status': 'Alleged',
                         'sendTo': self.Get_Value_From_Message(cancel1, 'SendTo'),
                         'cancellation_allegedEvent_tradeId_TradeRefNbr': self.Get_Value_From_Message(cancel1,
                                                                                                      'cancellation_tradeId_TradeRefNbr'),
                         'trade_type': 'cancel'}

        r2 = self.Get_Response_Message_From_MQ(**response_data)
        r2.validate_xml_message()

        self.log.info(
            'Step 3 : PartyB : Submits Cancellation on FX trade with the same effective date  details matching to PTE trade submitted by PartyA')
        self.log.info(' Expected Result : PTE Trade  should be submitted successfully')
        cancel2 = self.Submit_Cancellation_PTE_To_MQ(t2, c2)

        self.log.info('Step 4 : PartyA : Verify that trade is in Confirmed state.')
        self.log.info('Expected Result : Trades should be in Confirmed state and trade is bilaterally cancelled')
        response_data = {'status': 'Confirmed',
                         'sendTo': self.Get_Value_From_Message(cancel1, 'SentBy'),
                         'cancellation_assertedEvent_tradeId_TradeRefNbr': self.Get_Value_From_Message(cancel1,
                                                                                                       'cancellation_tradeId_TradeRefNbr'),
                         'cancellation_proposedMatch_tradeId_TradeRefNbr': self.Get_Value_From_Message(cancel2,
                                                                                                       'cancellation_tradeId_TradeRefNbr'),
                         'trade_type': 'cancel'}

        r3 = self.Get_Response_Message_From_MQ(**response_data)
        r3.validate_xml_message()

        self.log.info(' Step 5 : PartyB : Verify that trade is in Confirmed state.')
        self.log.info('Expected Result : Trade should be in confirmed state')
        response_data = {'status': 'Confirmed',
                         'sendTo': self.Get_Value_From_Message(cancel2, 'SentBy'),
                         'cancellation_assertedEvent_tradeId_TradeRefNbr': self.Get_Value_From_Message(cancel2,
                                                                                                       'cancellation_tradeId_TradeRefNbr'),
                         'cancellation_proposedMatch_tradeId_TradeRefNbr': self.Get_Value_From_Message(cancel1,
                                                                                                       'cancellation_tradeId_TradeRefNbr'),
                         'trade_type': 'cancel'}

        r4 = self.Get_Response_Message_From_MQ(**response_data)
        r4.validate_xml_message()

        self.log.info('Step 6 : Party A : Submits amendment on bilaterally cancelled trade')
        a1 = self.Submit_Amendment_Trade_To_MQ(t1, self.Get_Trade_Ref_Number(c1), self.Get_Match_id(c1))

        self.log.info('Expected Result : User should not be able to do so and error thrown')
 #Error thrown but no response generated - LogTradeInElasticSearch        - Event : Reject for Trade : d05dde08d7484fc285d6ed2fca32621465484377 has been logged in ElasticSearch with index : fxspot/rejected/MSERV_PARTYA_09$$d05dde08d7484fc285d6ed2fca326214654843775f8baceae104743

# CamelHttpMethod = POST, CamelJmsDeliveryMode = 2, CONTAINER_NAME = mcpdirectflow, Content - Type = application / json, eventBusName = WORKFLOW.PREMATCH.AMENDMENT.REJECT.FX, INDEX_ID = MSERV_PARTYA_09$$Amendment$$d05dde08d7484fc285d6ed2fca32621465484377$$5
#f8baceae104743, INDEX_NAME = fxspot, INDEX_TYPE = pending, JMSCorrelationID = null, JMSCorrelationIDAsBytes = null, JMSDeliveryMode = 2, JMSDestination = topic: // VirtualTopic.WORKFLOW.PREMATCH.AMENDMENT.REJECT.FX, JMSExpiration = 0, JMSMessageID = ID:workflowprematch - 3 - v1q21 - 55719 - 1465459593449 - 1:2:48862:1:1, JMSPriority = 4, JMSRedelivered = false, JMSReplyTo = null, JMSTimestamp = 1465484443292, JMSType = null, JMSXGroupID = A1.qamaster.IN
#.1, JMSXGroupSeq = 0, JMSXUserID = null, KIESESSION_ID = ksession1, MCP_BODY_CONTENT_TYPE = MCPErrorEnvelope, MCP_BODY_CONTENT_VERSION = 1.0, MCP_COMPONENT_NAME = WORKFLOW.PREMATCH, MCP_GATEWAY_SESSION = TEST_IN, MCP_MQ_ENTRY_LABEL = A1.qamaster.IN
#.1, MCP_ORIGINAL_ID = ID:414
#d5120514d4120202020202020202057af555739601020, MCP_RAW_PERSISTENCE_ID = 21491, MCP_RECTIME = 1465484442551, MCP_ROUTE = 0102,







