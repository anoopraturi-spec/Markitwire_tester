import os
from nose.tools import istest
from core.test_decorators import test_level
from platform_unification.common.base import IntegrityLevelBase
from platform_unification.common.env_config import env_config
from platform_unification.trade_messages.message_key.message_key import MessageKey
from platform_unification.common.pu_test_decorators import fw_functionality


@istest
class TestMessageKey(IntegrityLevelBase):
    def __init__(self):
        super(TestMessageKey, self).__init__()
        self.msg_basepath = os.path.join(env_config.trade_msg_base_path, 'message_key', 'tests', 'messages')

    def setup(self):
        self.mk = MessageKey()
        self.queue = 'A0.working.OUT.1'

    @istest
    @test_level('Integrity')
    @fw_functionality('messagekey')
    def confirmationstatus_trade_unconfirmed(self):
        msg = os.path.join(self.msg_basepath, 'Trade', 'FXOPTION_TRADE_New_MarkitSERV_to_A_Unconfirmed.xml')
        key = self.mk.get_message_description(msg, queue=self.queue)
        expected = 'A0.working.OUT.1::confirmationstatus::trade::unconfirmed::FXMSG123::MarkitSERV::MSERV_PARTYA::TW9236::*'
        assert key == expected

    @istest
    @test_level('Integrity')
    @fw_functionality('messagekey')
    def confirmationstatus_trade_alleged(self):
        msg = os.path.join(self.msg_basepath, 'Trade', 'FXOPTION_TRADE_New_MarkitSERV_to_B_Alleged.xml')
        key = self.mk.get_message_description(msg, queue=self.queue)
        expected = 'A0.working.OUT.1::confirmationstatus::trade::alleged::FXMSG123::MarkitSERV::MSERV_PARTYB::TW9236::*'
        assert key == expected

    @istest
    @test_level('Integrity')
    @fw_functionality('messagekey')
    def confirmationstatus_trade_confirmed(self):
        msg = os.path.join(self.msg_basepath, 'Trade', 'FXOPTION_TRADE_New_MarkitSERV_to_A_Confirmed_NoPB.xml')
        key = self.mk.get_message_description(msg, queue=self.queue)
        expected = 'A0.working.OUT.1::confirmationstatus::trade::confirmed::FXMSG123::MarkitSERV::MSERV_PARTYA::TW9236::TRADE_12345'
        assert key == expected

    @istest
    @test_level('Integrity')
    @fw_functionality('messagekey')
    def confirmationstatus_trade_cancelled(self):
        msg = os.path.join(self.msg_basepath, 'Trade', 'FXOPTION_TRADE_Cancel_MarkitSERV_to_A_Cancelled.xml')
        key = self.mk.get_message_description(msg, queue=self.queue)
        expected = 'A0.working.OUT.1::confirmationstatus::trade::cancelled::FXMSG123::MarkitSERV::MSERV_PARTYA::TW9236::*'
        assert key == expected

    @istest
    @test_level('Integrity')
    @fw_functionality('messagekey')
    def confirmationstatus_trade_cancelalleged(self):
        msg = os.path.join(self.msg_basepath, 'Trade', 'FXOPTION_TRADE_Cancel_MarkitSERV_to_B_Cancel-Alleged.xml')
        key = self.mk.get_message_description(msg, queue=self.queue)
        expected = 'A0.working.OUT.1::confirmationstatus::trade::cancel-alleged::FXMSG123::MarkitSERV::MSERV_PARTYB::TW9236::*'
        assert key == expected

    @istest
    @test_level('Integrity')
    @fw_functionality('messagekey')
    def confirmationstatus_amendment_unconfirmed(self):
        msg = os.path.join(self.msg_basepath, 'Amendment', '2a FXOPTION_AMENDMENT_MarkitSERV_to_A_Unconfirmed.xml')
        key = self.mk.get_message_description(msg, queue=self.queue)
        expected = 'A0.working.OUT.1::confirmationstatus::amendment::unconfirmed::FXMSG123::MarkitSERV::MSERV_PARTYA::TW9236::*'
        assert key == expected

    @istest
    @test_level('Integrity')
    @fw_functionality('messagekey')
    def confirmationstatus_amendment_alleged(self):
        msg = os.path.join(self.msg_basepath, 'Amendment', '2b FXOPTION_AMENDMENT_MarkitSERV_to_B_Alleged.xml')
        key = self.mk.get_message_description(msg, queue=self.queue)
        expected = 'A0.working.OUT.1::confirmationstatus::amendment::alleged::FXMSG123::MarkitSERV::MSERV_PARTYB::TW9237::*'
        assert key == expected

    @istest
    @test_level('Integrity')
    @fw_functionality('messagekey')
    def confirmationstatus_amendment_confirmed(self):
        msg = os.path.join(self.msg_basepath, 'Amendment', '3a FXOPTION_AMENDMENT_MarkitSERV_to_A_Confirmed.xml')
        key = self.mk.get_message_description(msg, queue=self.queue)
        expected = 'A0.working.OUT.1::confirmationstatus::amendment::confirmed::FXMSG123::MarkitSERV::MSERV_PARTYA::TW9236::TW9237'
        assert key == expected

    @istest
    @test_level('Integrity')
    @fw_functionality('messagekey')
    def confirmationstatus_amendment_cancelled(self):
        msg = os.path.join(self.msg_basepath, 'Amendment', '2c FXOPTION_AMENDMENT_MarkitSERV_to_A_Cancelled.xml')
        key = self.mk.get_message_description(msg, queue=self.queue)
        expected = 'A0.working.OUT.1::confirmationstatus::amendment::cancelled::FXMSG123::MarkitSERV::MSERV_PARTYA::TW9236::*'
        assert key == expected

    @istest
    @test_level('Integrity')
    @fw_functionality('messagekey')
    def confirmationstatus_amendment_cancelalleged(self):
        msg = os.path.join(self.msg_basepath, 'Amendment', '2d FXOPTION_AMENDMENT_MarkitSERV_to_B_Cancel-Alleged.xml')
        key = self.mk.get_message_description(msg, queue=self.queue)
        expected = 'A0.working.OUT.1::confirmationstatus::amendment::cancel-alleged::FXMSG123::MarkitSERV::MSERV_PARTYB::TW9236::*'
        assert key == expected

    @istest
    @test_level('Integrity')
    @fw_functionality('messagekey')
    def confirmationstatus_amendment_pending(self):
        msg = os.path.join(self.msg_basepath, 'Amendment', 'FXOPTION_AMENDMENT_MarkitSERV_to_A_Pending.xml')
        key = self.mk.get_message_description(msg, queue=self.queue)
        expected = 'A0.working.OUT.1::confirmationstatus::amendment::pending::FXMSG123::MarkitSERV::MSERV_PARTYA::*::*'
        assert key == expected

    @istest
    @test_level('Integrity')
    @fw_functionality('messagekey')
    def confirmationstatus_amendment_pendingalleged(self):
        msg = os.path.join(self.msg_basepath, 'Amendment', 'FXOPTION_AMENDMENT_MarkitSERV_to_B_Pending-Alleged.xml')
        key = self.mk.get_message_description(msg, queue=self.queue)
        expected = 'A0.working.OUT.1::confirmationstatus::amendment::pending-alleged::FXMSG123::MarkitSERV::MSERV_PARTYB::*::*'
        assert key == expected

    @istest
    @test_level('Integrity')
    @fw_functionality('messagekey')
    def confirmationstatus_cancellation_unconfirmed(self):
        msg = os.path.join(self.msg_basepath, 'Cancellation', '2a Cancellation_New_MarkitSERV_to_A_Unconfirmed.xml')
        key = self.mk.get_message_description(msg, queue=self.queue)
        expected = 'A0.working.OUT.1::confirmationstatus::cancel::unconfirmed::FXMSG129::MarkitSERV::MSERV_PARTYA::MSERV234FX1231::*'
        assert key == expected

    @istest
    @test_level('Integrity')
    @fw_functionality('messagekey')
    def confirmationstatus_cancellation_alleged(self):
        msg = os.path.join(self.msg_basepath, 'Cancellation', '2b Cancellation_New_MarkitSERV_to_B_Alleged.xml')
        key = self.mk.get_message_description(msg, queue=self.queue)
        expected = 'A0.working.OUT.1::confirmationstatus::cancel::alleged::FXMSG129::MarkitSERV::MSERV_PARTYB::MSERV234FX1231::*'
        assert key == expected

    @istest
    @test_level('Integrity')
    @fw_functionality('messagekey')
    def confirmationstatus_cancellation_confirmed(self):
        msg = os.path.join(self.msg_basepath, 'Cancellation', '4a Cancellation_New_MarkitSERV_to_A_Confirmed.xml')
        key = self.mk.get_message_description(msg, queue=self.queue)
        expected = 'A0.working.OUT.1::confirmationstatus::cancel::confirmed::FXMSG129::MarkitSERV::MSERV_PARTYA::MSERV234FX1231::TW678'
        assert key == expected

    @istest
    @test_level('Integrity')
    @fw_functionality('messagekey')
    def confirmationstatus_cancellation_cancelled(self):
        msg = os.path.join(self.msg_basepath, 'Cancellation', '3a Cancellation_Cancel_MarkitSERV_to_B_Cancelled.xml')
        key = self.mk.get_message_description(msg, queue=self.queue)
        expected = 'A0.working.OUT.1::confirmationstatus::cancel::cancelled::FXMSG128::MarkitSERV::MSERV_PARTYB::TW678::*'
        assert key == expected

    @istest
    @test_level('Integrity')
    @fw_functionality('messagekey')
    def confirmationstatus_cancellation_cancelalleged(self):
        msg = os.path.join(self.msg_basepath, 'Cancellation', '3b Cancellation_Cancel_MarkitSERV_to_A_Cancel-Alleged.xml')
        key = self.mk.get_message_description(msg, queue=self.queue)
        expected = 'A0.working.OUT.1::confirmationstatus::cancel::cancel-alleged::FXMSG128::MarkitSERV::MSERV_PARTYA::TW678::*'
        assert key == expected

    @istest
    @test_level('Integrity')
    @fw_functionality('messagekey')
    def confirmationstatus_cancellation_pending(self):
        msg = os.path.join(self.msg_basepath, 'Cancellation', 'Cancellation_New_MarkitSERV_to_A_Pending.xml')
        key = self.mk.get_message_description(msg, queue=self.queue)
        expected = 'A0.working.OUT.1::confirmationstatus::cancel::pending::FXMSG129::MarkitSERV::MSERV_PARTYA::*::*'
        assert key == expected

    @istest
    @test_level('Integrity')
    @fw_functionality('messagekey')
    def confirmationstatus_cancellation_pendingalleged(self):
        msg = os.path.join(self.msg_basepath, 'Cancellation', 'Cancellation_New_MarkitSERV_to_B_Pending-Alleged.xml')
        key = self.mk.get_message_description(msg, queue=self.queue)
        expected = 'A0.working.OUT.1::confirmationstatus::cancel::pending-alleged::FXMSG129::MarkitSERV::MSERV_PARTYB::*::*'
        assert key == expected

    @istest
    @test_level('Integrity')
    @fw_functionality('messagekey')
    def confirmationstatus_termination_unconfirmed(self):
        msg = os.path.join(self.msg_basepath, 'Termination', 'Termination_New_MarkitSERV_To_A_Unconfirmed.xml')
        key = self.mk.get_message_description(msg, queue=self.queue)
        expected = 'A0.working.OUT.1::confirmationstatus::term::unconfirmed::FXMSG123::MarkitSERV::MSERV_PARTYA::TW9236::*'
        assert key == expected

    @istest
    @test_level('Integrity')
    @fw_functionality('messagekey')
    def confirmationstatus_termination_alleged(self):
        msg = os.path.join(self.msg_basepath, 'Termination', 'Termination_New_MarkitSERV_To_B_Alleged.xml')
        key = self.mk.get_message_description(msg, queue=self.queue)
        expected = 'A0.working.OUT.1::confirmationstatus::term::alleged::FXMSG123::MarkitSERV::MSERV_PARTYB::TW9236::*'
        assert key == expected

    @istest
    @test_level('Integrity')
    @fw_functionality('messagekey')
    def confirmationstatus_termination_confirmed(self):
        msg = os.path.join(self.msg_basepath, 'Termination', 'Termination_New_MarkitSERV_To_A_Confirmed.xml')
        key = self.mk.get_message_description(msg, queue=self.queue)
        expected = 'A0.working.OUT.1::confirmationstatus::term::confirmed::FXMSG123::MarkitSERV::MSERV_PARTYA::TW9236::TW9235'
        assert key == expected

    @istest
    @test_level('Integrity')
    @fw_functionality('messagekey')
    def confirmationstatus_termination_cancelled(self):
        msg = os.path.join(self.msg_basepath, 'Termination', 'Termination_Cancel_MarkitSERV_To_A_Cancelled.xml')
        key = self.mk.get_message_description(msg, queue=self.queue)
        expected = 'A0.working.OUT.1::confirmationstatus::term::cancelled::FXMSG123::MarkitSERV::MSERV_PARTYA::TW9236::*'
        assert key == expected

    @istest
    @test_level('Integrity')
    @fw_functionality('messagekey')
    def confirmationstatus_termination_cancelalleged(self):
        msg = os.path.join(self.msg_basepath, 'Termination', 'Termination_Cancel_MarkitSERV_To_B_Cancel-Alleged.xml')
        key = self.mk.get_message_description(msg, queue=self.queue)
        expected = 'A0.working.OUT.1::confirmationstatus::term::cancel-alleged::FXMSG123::MarkitSERV::MSERV_PARTYB::TW9236::*'
        assert key == expected

    @istest
    @test_level('Integrity')
    @fw_functionality('messagekey')
    def confirmationstatus_termination_pending(self):
        msg = os.path.join(self.msg_basepath, 'Termination', 'Termination_New_MarkitSERV_To_A_Pending.xml')
        key = self.mk.get_message_description(msg, queue=self.queue)
        expected = 'A0.working.OUT.1::confirmationstatus::term::pending::FXMSG123::MarkitSERV::MSERV_PARTYA::TW9236::*'
        assert key == expected

    @istest
    @test_level('Integrity')
    @fw_functionality('messagekey')
    def confirmationstatus_termination_pendingalleged(self):
        msg = os.path.join(self.msg_basepath, 'Termination', 'Termination_New_MarkitSERV_To_B_Pending-Alleged.xml')
        key = self.mk.get_message_description(msg, queue=self.queue)
        expected = 'A0.working.OUT.1::confirmationstatus::term::pending-alleged::FXMSG123::MarkitSERV::MSERV_PARTYB::TW9236::*'
        assert key == expected

    @istest
    @test_level('Integrity')
    @fw_functionality('messagekey')
    def confirmationstatus_exercise_requestconsent(self):
        msg = os.path.join(self.msg_basepath, 'Exercise', 'EXERCISE_New_MarkitSERV_to_B_RequestConsent.xml')
        key = self.mk.get_message_description(msg, queue=self.queue)
        expected = 'A0.working.OUT.1::requestconsent::exercise::MarkitSERV::MSERV_PARTYB::TW9236::SUPP1'
        assert key == expected

    @istest
    @test_level('Integrity')
    @fw_functionality('messagekey')
    def confirmationstatus_exercise_requested(self):
        msg = os.path.join(self.msg_basepath, 'Exercise', 'EXERCISE_New_MarkitSERV_To_A_Requested.xml')
        key = self.mk.get_message_description(msg, queue=self.queue)
        expected = 'A0.working.OUT.1::confirmationstatus::exercise::requested::FXMSG123::MarkitSERV::MSERV_PARTYA::*::*'
        assert key == expected

    @istest
    @test_level('Integrity')
    @fw_functionality('messagekey')
    def confirmationstatus_exercise_pending(self):
        msg = os.path.join(self.msg_basepath, 'Exercise', 'EXERCISE_New_MarkitSERV_To_A_Pending.xml')
        key = self.mk.get_message_description(msg, queue=self.queue)
        expected = 'A0.working.OUT.1::confirmationstatus::exercise::pending::FXMSG123::MarkitSERV::MSERV_PARTYA::*::*'
        assert key == expected

    @istest
    @test_level('Integrity')
    @fw_functionality('messagekey')
    def confirmationstatus_exercise_pendingalleged(self):
        msg = os.path.join(self.msg_basepath, 'Exercise', 'EXERCISE_New_MarkitSERV_To_B_Pending-Alleged.xml')
        key = self.mk.get_message_description(msg, queue=self.queue)
        expected = 'A0.working.OUT.1::confirmationstatus::exercise::pending-alleged::FXMSG123::MarkitSERV::MSERV_PARTYB::*::*'
        assert key == expected

    @istest
    @test_level('Integrity')
    @fw_functionality('messagekey')
    def confirmationstatus_exercise_cancelled(self):
        msg = os.path.join(self.msg_basepath, 'Exercise', 'EXERCISE_Cancel_MarkitSERV_to_A_Cancelled.xml')
        key = self.mk.get_message_description(msg, queue=self.queue)
        expected = 'A0.working.OUT.1::confirmationstatus::exercise::cancelled::FXMSG123::MarkitSERV::MSERV_PARTYA::*::*'
        assert key == expected

    @istest
    @test_level('Integrity')
    @fw_functionality('messagekey')
    def confirmationstatus_exercise_cancelalleged(self):
        msg = os.path.join(self.msg_basepath, 'Exercise', 'EXERCISE_Cancel_MarkitSERV_to_B_Cancel-Alleged.xml')
        key = self.mk.get_message_description(msg, queue=self.queue)
        expected = 'A0.working.OUT.1::confirmationstatus::exercise::cancel-alleged::FXMSG123::MarkitSERV::MSERV_PARTYB::*::*'
        assert key == expected

    @istest
    @test_level('Integrity')
    @fw_functionality('messagekey')
    def confirmationstatus_exercise_exercised(self):
        msg = os.path.join(self.msg_basepath, 'Exercise', 'EXERCISE_New_MarkitSERV_To_A_Exercised.xml')
        key = self.mk.get_message_description(msg, queue=self.queue)
        expected = 'A0.working.OUT.1::confirmationstatus::exercise::confirmed::FXMSG123::MarkitSERV::MSERV_PARTYA::*::*'
        assert key == expected

    @istest
    @test_level('Integrity')
    @fw_functionality('messagekey')
    def confirmationstatus_exercise_rejected(self):
        msg = os.path.join(self.msg_basepath, 'Exercise', 'EXERCISE_New_MarkitSERV_To_A_Rejected.xml')
        key = self.mk.get_message_description(msg, queue=self.queue)
        expected = 'A0.working.OUT.1::confirmationstatus::exercise::rejected::FXMSG123::MarkitSERV::MSERV_PARTYA::*::*'
        assert key == expected

    @istest
    @test_level('Integrity')
    @fw_functionality('messagekey')
    def confirmationstatus_expiry_cancelled(self):
        msg = os.path.join(self.msg_basepath, 'Expiry', 'EXPIRY_Cancel_MarkitSERV_to_A_Cancelled.xml')
        key = self.mk.get_message_description(msg, queue=self.queue)
        expected = 'A0.working.OUT.1::confirmationstatus::expiry::cancelled::FXMSG123::MarkitSERV::MSERV_PARTYA::*::*'
        assert key == expected

    @istest
    @test_level('Integrity')
    @fw_functionality('messagekey')
    def confirmationstatus_expiry_cancelalleged(self):
        msg = os.path.join(self.msg_basepath, 'Expiry', 'EXPIRY_Cancel_MarkitSERV_to_B_Cancel-Alleged.xml')
        key = self.mk.get_message_description(msg, queue=self.queue)
        expected = 'A0.working.OUT.1::confirmationstatus::expiry::cancel-alleged::FXMSG123::MarkitSERV::MSERV_PARTYB::*::*'
        assert key == expected

    @istest
    @test_level('Integrity')
    @fw_functionality('messagekey')
    def confirmationstatus_expiry_expired(self):
        msg = os.path.join(self.msg_basepath, 'Expiry', 'EXPIRY_New_MarkitSERV_to_A_Expired.xml')
        key = self.mk.get_message_description(msg, queue=self.queue)
        expected = 'A0.working.OUT.1::confirmationstatus::expiry::confirmed::FXMSG123::MarkitSERV::MSERV_PARTYA::*::*'
        assert key == expected

    @istest
    @test_level('Integrity')
    @fw_functionality('messagekey')
    def confirmationstatus_expiry_pending(self):
        msg = os.path.join(self.msg_basepath, 'Expiry', 'EXPIRY_New_MarkitSERV_to_A_Pending.xml')
        key = self.mk.get_message_description(msg, queue=self.queue)
        expected = 'A0.working.OUT.1::confirmationstatus::expiry::pending::FXMSG123::MarkitSERV::MSERV_PARTYA::*::*'
        assert key == expected

    @istest
    @test_level('Integrity')
    @fw_functionality('messagekey')
    def confirmationstatus_expiry_pendingalleged(self):
        msg = os.path.join(self.msg_basepath, 'Expiry', 'EXPIRY_New_MarkitSERV_to_B_Pending-Alleged.xml')
        key = self.mk.get_message_description(msg, queue=self.queue)
        expected = 'A0.working.OUT.1::confirmationstatus::expiry::pending-alleged::FXMSG123::MarkitSERV::MSERV_PARTYB::*::*'
        assert key == expected

    @istest
    @test_level('Integrity')
    @fw_functionality('messagekey')
    def confirmationexception_cdata_xml(self):
        msg = os.path.join(self.msg_basepath, 'Exception', 'ConfirmationException-CDATA-XML.xml')
        key = self.mk.get_message_description(msg, queue=self.queue)
        expected = 'A0.working.OUT.1::confirmationexception::eb1fde97120b4d7982eb9b3dc70231::MarkitSERV::None::90fa83ccddb74fbe92fed573c7c6e73714640223::2A003::BusinessValidationError'
        assert key == expected

    @istest
    @test_level('Integrity')
    @fw_functionality('messagekey')
    def confirmationexception_cdata_json(self):
        msg = os.path.join(self.msg_basepath, 'Exception', 'ConfirmationException-CDATA-JSON.xml')
        key = self.mk.get_message_description(msg, queue=self.queue)
        expected = 'A0.working.OUT.1::confirmationexception::19cd58a077344a55a03f8830279ef4::MarkitSERV::None::something123::3A002::Unable to handle the request Trade Event : Amendment with ID : something123'
        assert key == expected

    @istest
    @test_level('Integrity')
    @fw_functionality('messagekey')
    def confirmationstatus_regexp_minimal(self):
        criteria = {'message_type': 'confirmationStatus'}
        key = self.mk.get_message_description_regexp(queue=self.queue, **criteria)
        expected = 'A0.working.OUT.1::confirmationstatus::(.*)::(.*)::(.*)::(.*)::(.*)::(.*)::(.*)'
        assert key == expected

    @istest
    @test_level('Integrity')
    @fw_functionality('messagekey')
    def confirmationstatus_trade_unconfirmed_regexp_maximum(self):
        criteria = {
            'message_type':        'confirmationStatus',
            'trade_type':          'trade',
            'status':              'Unconfirmed',
            'inreplyto':           '0001',
            'sentby':              'MarkitServ',
            'sendto':              'partyA1',
            'tradeid_traderefnbr': 'A1B2C3D4'
        }
        key = self.mk.get_message_description_regexp(queue=self.queue, **criteria)
        expected = 'A0.working.OUT.1::confirmationstatus::trade::Unconfirmed::0001::MarkitServ::partyA1::A1B2C3D4::(.*)'
        assert key == expected

    @istest
    @test_level('Integrity')
    @fw_functionality('messagekey')
    def confirmationstatus_trade_confirmed_regexp_maximum(self):
        criteria = {
            'message_type':                      'confirmationStatus',
            'trade_type':                        'trade',
            'status':                            'Confirmed',
            'inreplyto':                         '0001',
            'sentby':                            'MarkitServ',
            'sendto':                            'partyA1',
            'assertedevent_tradeid_traderefnbr': 'A1B2C3D4',
            'proposedmatch_tradeid_traderefnbr': 'X1Y2Z3'
        }
        key = self.mk.get_message_description_regexp(queue=self.queue, **criteria)
        expected = 'A0.working.OUT.1::confirmationstatus::trade::Confirmed::0001::MarkitServ::partyA1::A1B2C3D4::X1Y2Z3'
        assert key == expected

    @istest
    @test_level('Integrity')
    @fw_functionality('messagekey')
    def confirmationstatus_amendment_unconfirmed_regexp_maximum(self):
        criteria = {
            'message_type':                                'confirmationStatus',
            'trade_type':                                  'amendment',
            'status':                                      'Unconfirmed',
            'inreplyto':                                   '0001',
            'sentby':                                      'MarkitServ',
            'sendto':                                      'partyA1',
            'amendment_assertedevent_tradeid_traderefnbr': 'A1B2C3D4'
        }
        key = self.mk.get_message_description_regexp(queue=self.queue, **criteria)
        expected = 'A0.working.OUT.1::confirmationstatus::amendment::Unconfirmed::0001::MarkitServ::partyA1::A1B2C3D4::(.*)'
        assert key == expected

    @istest
    @test_level('Integrity')
    @fw_functionality('messagekey')
    def confirmationstatus_amendment_confirmed_regexp_maximum(self):
        criteria = {
            'message_type':                                'confirmationStatus',
            'trade_type':                                  'trade',
            'status':                                      'Confirmed',
            'inreplyto':                                   '0001',
            'sentby':                                      'MarkitServ',
            'sendto':                                      'partyA1',
            'amendment_assertedevent_tradeid_traderefnbr': 'A1B2C3D4',
            'amendment_proposedmatch_tradeid_traderefnbr': 'X1Y2Z3'
        }
        key = self.mk.get_message_description_regexp(queue=self.queue, **criteria)
        expected = 'A0.working.OUT.1::confirmationstatus::trade::Confirmed::0001::MarkitServ::partyA1::A1B2C3D4::X1Y2Z3'
        assert key == expected

    @istest
    @test_level('Integrity')
    @fw_functionality('messagekey')
    def confirmationstatus_cancellation_unconfirmed_regexp_maximum(self):
        criteria = {
            'message_type':                                   'confirmationStatus',
            'trade_type':                                     'cancel',
            'status':                                         'Unconfirmed',
            'inreplyto':                                      '0001',
            'sentby':                                         'MarkitServ',
            'sendto':                                         'partyA1',
            'cancellation_assertedevent_tradeid_traderefnbr': 'A1B2C3D4'
        }
        key = self.mk.get_message_description_regexp(queue=self.queue, **criteria)
        expected = 'A0.working.OUT.1::confirmationstatus::cancel::Unconfirmed::0001::MarkitServ::partyA1::A1B2C3D4::(.*)'
        assert key == expected

    @istest
    @test_level('Integrity')
    @fw_functionality('messagekey')
    def confirmationstatus_cancellation_confirmed_regexp_maximum(self):
        criteria = {
            'message_type':                                   'confirmationStatus',
            'trade_type':                                     'cancel',
            'status':                                         'Confirmed',
            'inreplyto':                                      '0001',
            'sentby':                                         'MarkitServ',
            'sendto':                                         'partyA1',
            'cancellation_assertedevent_tradeid_traderefnbr': 'A1B2C3D4',
            'cancellation_proposedmatch_tradeid_traderefnbr': 'X1Y2Z3'
        }
        key = self.mk.get_message_description_regexp(queue=self.queue, **criteria)
        expected = 'A0.working.OUT.1::confirmationstatus::cancel::Confirmed::0001::MarkitServ::partyA1::A1B2C3D4::X1Y2Z3'
        assert key == expected

    @istest
    @test_level('Integrity')
    @fw_functionality('messagekey')
    def confirmationstatus_termination_unconfirmed_regexp_maximum(self):
        criteria = {
            'message_type':                   'confirmationStatus',
            'trade_type':                     'term',
            'status':                         'Unconfirmed',
            'inreplyto':                      '0001',
            'sentby':                         'MarkitServ',
            'sendto':                         'partyA1',
            'term_assertedevent_traderefnbr': 'A1B2C3D4'
        }
        key = self.mk.get_message_description_regexp(queue=self.queue, **criteria)
        expected = 'A0.working.OUT.1::confirmationstatus::term::Unconfirmed::0001::MarkitServ::partyA1::A1B2C3D4::(.*)'
        assert key == expected

    @istest
    @test_level('Integrity')
    @fw_functionality('messagekey')
    def confirmationstatus_termination_confirmed_regexp_maximum(self):
        criteria = {
            'message_type':                   'confirmationStatus',
            'trade_type':                     'term',
            'status':                         'Confirmed',
            'inreplyto':                      '0001',
            'sentby':                         'MarkitServ',
            'sendto':                         'partyA1',
            'term_assertedevent_traderefnbr': 'A1B2C3D4',
            'term_proposedMatch_traderefnbr': 'X1Y2Z3'
        }
        key = self.mk.get_message_description_regexp(queue=self.queue, **criteria)
        expected = 'A0.working.OUT.1::confirmationstatus::term::Confirmed::0001::MarkitServ::partyA1::A1B2C3D4::X1Y2Z3'
        assert key == expected

    @istest
    @test_level('Integrity')
    @fw_functionality('messagekey')
    def confirmationexception_regexp_minimal(self):
        criteria = {'message_type': 'confirmationException'}
        key = self.mk.get_message_description_regexp(queue=self.queue, **criteria)
        expected = 'A0.working.OUT.1::confirmationexception::(.*)::(.*)::(.*)::(.*)::(.*)::(.*)'
        assert key == expected

    @istest
    @test_level('Integrity')
    @fw_functionality('messagekey')
    def confirmationexception_regexp_maximum(self):
        criteria = {
            'message_type':              'confirmationException',
            'cdata message id':          '0002',
            'sentby':                    'MarkitSERV',
            'sendto':                    'partyA1',
            'cdata tradeid_traderefnbr': '0001',
            'reason code':               '2A001',
            'description':               'Error Detected',
        }
        key = self.mk.get_message_description_regexp(queue=self.queue, **criteria)
        expected = 'A0.working.OUT.1::confirmationexception::0002::MarkitSERV::partyA1::0001::2A001::Error Detected'
        assert key == expected

    @istest
    @test_level('Integrity')
    @fw_functionality('messagekey')
    def confirmationexception_smoke_errortransition(self):
        criteria = {
            'Reason Code': 'RespGen01',
            'inReplyTo': 'b0221f2d058245f99793b31767bcca',
            'message_type': 'confirmationexception',
            'Description': "ResponseGenerator recieved an Unknown State : 'ERROR'; expecting one of UNCONFIRMED, CONFIRMED, CANCELLED, "
        }
        key = self.mk.get_message_description_regexp(queue=self.queue, **criteria)
        expected = "A0.working.OUT.1::confirmationexception::b0221f2d058245f99793b31767bcca::(.*)::(.*)::(.*)::RespGen01::ResponseGenerator recieved an Unknown State : 'ERROR'; expecting one of UNCONFIRMED, CONFIRMED, CANCELLED, "
        assert key == expected

    @istest
    @test_level('Integrity')
    @fw_functionality('messagekey')
    def requestconsent_regexp_minimal(self):
        criteria = {'message_type': 'requestConsent'}
        key = self.mk.get_message_description_regexp(queue=self.queue, **criteria)
        expected = 'A0.working.OUT.1::requestconsent::(.*)::(.*)::(.*)::(.*)::(.*)'
        assert key == expected

    @istest
    @test_level('Integrity')
    @fw_functionality('messagekey')
    def requestconsent_regexp_maximum(self):
        criteria = {
            'message_type':                                 'requestConsent',
            'trade_type':                                   'exercise',
            'sentby':                                       'MarkitSERV',
            'sendto':                                       'PartyB1',
            'optionExercise_tradeId_TradeRefNbr':           'Trade001',
            'optionExercise_tradeId_TradeRefNbrSupplement': 'SUP999'
        }
        key = self.mk.get_message_description_regexp(queue=self.queue, **criteria)
        expected = 'A0.working.OUT.1::requestconsent::exercise::MarkitSERV::PartyB1::Trade001::SUP999'
        assert key == expected

    @istest
    @test_level('Integrity')
    @fw_functionality('messagekey')
    def invalid_message_type_regexp(self):
        criteria = {
            'message_type':                                 'invalid'
        }
        key = self.mk.get_message_description_regexp(queue=self.queue, **criteria)
        expected = 'A0.working.OUT.1::'
        assert key == expected


