import os
import time
from ddt import data
from nose.tools import istest, nottest
from core.test_decorators import test_level, timed, log_per_test
from core.utils import assertFileExists, read_file_contents
from platform_unification.common.base import FunctionalLevelBase, calculate_unique_id
from platform_unification.common.pu_test_decorators import (story, epic, system_type, system_function, system_workflow,
                                                            trade_product)
from platform_unification.trade_messages.trade_messages import FXTradeMessage, XMLMessageFactory
from platform_unification.common.matching_tools import DataCombinations, matching_data

# Some examples
base_dir = os.path.join(os.getenv('QA_TEST_SRC', r'c:\Users\Stephen.Swannell\Perforce\testing\MarkitWire_QTP\Auto_Python\KeywordTest'), 'platform_unification', 'trade_messages', 'fx',
                        'fxoption')


@istest
class ExampleSubmissionTests(FunctionalLevelBase):
    def __init__(self):
        super(ExampleSubmissionTests, self).__init__()

    @istest
    @test_level('Functional')
    @epic(['MCPD-75'])
    @story(['MCPD-374'])
    @system_type('Matching')
    @system_function('Submission')
    @log_per_test
    @timed
    def test_example_submission(self):
        """
        # 1. Simple System Functional Test covering submission
        """
        sample_file = os.path.join(base_dir, 'FXOPTION_TRADE_New_A_To_MarkitSERV_Submit.xml')
        assertFileExists(sample_file)

        # Step 1: Submit message over MQ
        self.wmq.submit_message(message=read_file_contents(sample_file))


@istest
class ExampleNotificationTests(FunctionalLevelBase):
    def __init__(self):
        super(ExampleNotificationTests, self).__init__()
        self.unique_message_id = None

    def setup(self):
        """
        Pre-Requisites for test:
        - Initial Trade submitted
        """
        # Get messageId from initial trade submission
        sample_file = os.path.join(base_dir, 'FXOPTION_TRADE_New_A_To_MarkitSERV_Submit.xml')
        assertFileExists(sample_file)
        xml = FXTradeMessage(sample_file)
        self.unique_message_id = calculate_unique_id()
        xml.update({
            'tradeId_TradeRefNbr': self.unique_message_id,
            'messageId':           self.unique_message_id,
            'Trade Date':          '1976-10-18'
        })

        self.log.info('Wait for logs to catch up')
        self.message_xml = xml.print_xml()
        self.wmq.submit_message(message=self.message_xml)
        self.log.info('Wait for logs to catch up')
        # Submit expected message just so we can actually check browsing for it
        #sample_file = os.path.join(base_dir, 'FXOPTION_TRADE_New_MarkitSERV_to_A_Unconfirmed.xml')
        #assertFileExists(sample_file)
        #self.wmq.submit_message(message=read_file_contents(sample_file))

    @istest
    @test_level('Functional')
    @epic(['MCPD-75'])
    @story(['MCPD-374'])
    @system_type('Matching')
    @system_function('Notifications')
    @log_per_test
    @timed
    def test_example_notifications(self):
        # 2. Simple System Functional Test covering reading of notification
        try:
            self.log.info('Wait for logs to catch up')
            message = self.wmq.retrieve_message(status='Unconfirmed', sendto='MSERV_PARTYA',
                                                tradeId_TradeRefNbr=self.unique_message_id)

            if message:
                pass
                # do some checks maybe?
            else:
                raise Exception
        except Exception as e:
            print e
            raise e

    @istest
    @test_level('Functional')
    @epic(['MCPD-75'])
    @story(['MCPD-374'])
    @system_type('Matching')
    @system_function('Notifications')
    @log_per_test
    @timed
    def test_example_matchsuccess(self):
        # 2. Simple System Functional Test covering reading of notification
        try:
            self.log.info('Checking for partyA Unconfirmed notification')
            self.wmq.retrieve_message(status='Unconfirmed', sendto='MSERV_PARTYA',
                                      tradeId_TradeRefNbr=self.unique_message_id)

            self.log.info('Checking for partyB Alleged notification')
            message = self.wmq.retrieve_message(status='Alleged', sendto='MSERV_PARTYB',
                                                tradeId_TradeRefNbr=self.unique_message_id)

            self.log.info('partyB submits mirror trade')
            sample_file = os.path.join(base_dir, 'FXOPTION_TRADE_New_B_To_MarkitSERV_Submit.xml')
            assertFileExists(sample_file)
            xml = FXTradeMessage(sample_file)
            unique_message_id = calculate_unique_id()
            xml.update({
                'tradeId_TradeRefNbr': unique_message_id,
                'messageId':           unique_message_id,
                'Trade Date':          '1976-10-18'
            })
            self.message_xml = xml.print_xml()
            self.wmq.submit_message(message=self.message_xml)

            time.sleep(20)

            self.log.info('Checking for partyA Confirmed notification')
            self.wmq.retrieve_message(status='Confirmed', sendto='MSERV_PARTYA',
                                      assertedEvent_tradeId_TradeRefNbr=self.unique_message_id)
                                      #proposedMatch_tradeId_TradeRefNbr=unique_message_id)

            self.log.info('Checking for partyB Confirmed notification')
            self.wmq.retrieve_message(status='Confirmed', sendto='MSERV_PARTYB',
                                      proposedMatch_tradeId_TradeRefNbr=self.unique_message_id)
                                      #assertedEvent_tradeId_TradeRefNbr=unique_message_id)

            if message:
                pass
                # do some checks maybe?
            else:
                raise Exception
        except Exception as e:
            print e
            raise e

    @istest
    @test_level('Functional')
    @epic(['MCPD-75'])
    @story(['MCPD-374'])
    @system_type('Matching')
    @system_function('Notifications')
    @log_per_test
    @timed
    def test_example_cancelunconfirmed(self):
        # 2. Simple System Functional Test covering cancellation of an unconfirmed
        try:
            self.log.info('Checking for partyA Unconfirmed notification')
            self.wmq.retrieve_message(status='Unconfirmed', sendto='MSERV_PARTYA',
                                      tradeId_TradeRefNbr=self.unique_message_id)

            self.log.info('Checking for partyB Alleged notification')
            message = self.wmq.retrieve_message(status='Alleged', sendto='MSERV_PARTYB',
                                                tradeId_TradeRefNbr=self.unique_message_id)

            self.log.info('partyA submits cancellation trade')
            sample_file = os.path.join(base_dir, 'FXOPTION_TRADE_Cancel_A_To_MarkitSERV_Submit.xml')
            assertFileExists(sample_file)
            xml = FXTradeMessage(sample_file)
            xml.update({
                'tradeId_TradeRefNbr': self.unique_message_id,
                'messageId':           self.unique_message_id,
                'Trade Date':          '1976-10-18'
            })
            self.message_xml = xml.print_xml()
            self.wmq.submit_message(message=self.message_xml)

            time.sleep(5)

            self.log.info('Checking for partyA Cancel notification')
            self.wmq.retrieve_message(status='Cancelled', sendto='MSERV_PARTYA',
                                      assertedEvent_tradeId_TradeRefNbr=self.unique_message_id)

            self.log.info('Checking for partyB Cancel-Alleged notification')
            self.wmq.retrieve_message(status='Cancel-Alleged', sendto='MSERV_PARTYB',
                                      allegedEvent_tradeId_TradeRefNbr=self.unique_message_id)

            if message:
                pass
                # do some checks maybe?
            else:
                raise Exception
        except Exception as e:
            print e
            raise e


fx_options_matching_data = [
    {'dataIndex': 1, 'dataUpdates': {'Premium Payment Amount':   200000,
                                     'Premium Payment Currency': 'GBP'}},
    {'dataIndex': 2, 'dataUpdates': {'Premium Payment Amount':   1200000,
                                     'Premium Payment Currency': 'GBP'}},
    {'dataIndex': 3, 'dataUpdates': {'Put Currency Amount':      '123456789',
                                     'Put Currency Currency':    'USD'}}
]

fx_options_trade_data = [
    {'tradeIndex': '1',
     'tradeFile': os.path.join(base_dir, 'FXOPTION_TRADE_New_A_To_MarkitSERV_Submit.xml')},
    {'tradeIndex': '2',
     'tradeFile': os.path.join(base_dir, 'FXOPTION_TRADE_New_B_To_MarkitSERV_Submit.xml')},
]

@istest
@matching_data
class FXMatchingFields(FunctionalLevelBase):
    # All tests under this class test the FX Matching Fields.
    combined_ = DataCombinations(fx_options_trade_data, fx_options_matching_data)

    def __init__(self):
        super(FXMatchingFields, self).__init__()

    @istest
    @test_level('Functional')
    @epic(['MCPD-371'])
    @story(['MCPD-462'])
    @system_type('Matching')
    @system_workflow('BilateralMatching')
    @system_function('Matching')
    @trade_product('FXOption')
    @log_per_test
    @timed
    @data(*combined_.combinations)
    def fx_options_matching_data_combinations(self, data_):
        t1 = FXTradeMessage(message=data_['tradeFile'], product='FXOption')
        t1.update(data_['dataUpdates'])
        self.wmq.submit_message(message=t1.print_xml())


@istest
@matching_data
class ProductCombinations(FunctionalLevelBase):
    # All tests under this class test the FX Matching Fields.
    combined_ = DataCombinations(fx_options_trade_data, [])

    def __init__(self):
        super(ProductCombinations, self).__init__()

    @istest
    @test_level('Functional')
    @epic(['MCPD-371'])
    @story(['MCPD-462'])
    @system_type('Matching')
    @system_workflow('BilateralMatching')
    @system_function('Matching')
    @trade_product('FXOption')
    @log_per_test
    @timed
    @data(*combined_.combinations)
    def product_combinations(self, data_):
        t1 = FXTradeMessage(message=data_['tradeFile'])


fx_options_single_trade_data = [
    {'tradeIndex': '1',
     'tradeFile': os.path.join(base_dir, 'FXOPTION_TRADE_New_A_To_MarkitSERV_Submit.xml')},
]

@istest
@matching_data
class TradeDataCombinations(FunctionalLevelBase):
    # All tests under this class test the FX Matching Fields.
    combined_ = DataCombinations(fx_options_single_trade_data, fx_options_matching_data)

    def __init__(self):
        super(TradeDataCombinations, self).__init__()

    @istest
    @test_level('Functional')
    @epic(['MCPD-371'])
    @story(['MCPD-462'])
    @system_type('Matching')
    @system_workflow('BilateralMatching')
    @system_function('Matching')
    @trade_product('FXOption')
    @log_per_test
    @timed
    @data(*combined_.combinations)
    def trade_data_combinations(self, data_):
        t1 = FXTradeMessage(message=data_['tradeFile'])
        t1.update(data_['dataUpdates'])


@istest
@matching_data
class FXMessageBuilding(FunctionalLevelBase):
    # Generate a few different types of FX related messages
    combined_ = DataCombinations(fx_options_single_trade_data, fx_options_matching_data)

    @istest
    @test_level('Functional')
    @log_per_test
    @data(*combined_.combinations)
    def msgbuild_newtrade_unconfirmed(self, data_):
        # Load initial starting point message data
        t1 = XMLMessageFactory().using(data_['tradeFile'])

        # Create a New Trade message
        new = t1.make_xml_message(type_='Trade', status_='New', starting_from_=data_['tradeFile'],
                                     msg_updates_=data_['dataUpdates'])

        # Create a Cancel Trade message
        cancel = t1.make_xml_message(type_='Trade', status_='Cancel', starting_from_=new,
                                     msg_updates_=data_['dataUpdates'])

