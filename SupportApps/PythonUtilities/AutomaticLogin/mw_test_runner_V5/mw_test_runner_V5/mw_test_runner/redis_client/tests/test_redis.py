import time
from random import randint
from nose.tools import istest
from platform_unification.apps.redis_client.redis_client import RedisClient, KeyNotFoundInCache
from platform_unification.common.base import IntegrityLevelBase
from platform_unification.common.pu_test_decorators import fw_functionality, disabled, jira_issue
from com_mw.test_decorators import test_level, timed


@istest
class RedisIntegrationChecks(IntegrityLevelBase):
    def __init__(self):
        super(RedisIntegrationChecks, self).__init__()

    @classmethod
    def setUpClass(cls):
        cls.redis_cli = RedisClient()

    @test_level('Integrity')
    @fw_functionality('redis')
    @timed
    @istest
    def test_get_all_keys(self):
        self.redis_cli.set_entry(key='test_get_all_keys', value='1')
        assert 'test_get_all_keys' in self.redis_cli.get_all_keys()

    @test_level('Integrity')
    @fw_functionality('redis')
    @timed
    @istest
    def test_set_entry(self):
        self.redis_cli.set_entry(key=randint(0, 10000000000000), value='test')

    @test_level('Integrity')
    @fw_functionality('redis')
    @timed
    @istest
    def test_get_entry(self):
        self.redis_cli.set_entry(key='test_get_entry', value='test_get_entry')
        assert 'test_get_entry' == self.redis_cli.get_entry('test_get_entry')

    @test_level('Integrity')
    @fw_functionality('redis')
    @timed
    @istest
    def test_get_entry_matching_1(self):
        self.redis_cli.set_entry('A1.local.OUT.1::confirmationstatus::trade::allegedX::1113d365f47845669a2ccf78f53fef::MarkitSERV::MSERV_PARTYB_08::1113d365f47845669a2ccf78f53fef1465479368::*', 'allegedX')

        match = self.redis_cli.get_entry_matching('A1.local.OUT.1::confirmationstatus::trade::allegedX::1113d365f47845669a2ccf78f53fef::(.*)')
        assert 'allegedX' == match

    @test_level('Integrity')
    @fw_functionality('redis')
    @timed
    @istest
    def test_get_entry_matching_2(self):
        self.redis_cli.set_entry('A1.local.OUT.1::confirmationstatus::trade::unconfirmedX::1113d365f47845669a2ccf78f53fef::MarkitSERV::MSERV_PARTYB_08::1113d365f47845669a2ccf78f53fef1465479368::*', 'unconfirmedX')

        match = self.redis_cli.get_entry_matching('A1.local.OUT.1::confirmationstatus::(.*)::unconfirmedX::1113d365f47845669a2ccf78f53fef::(.*)')
        assert 'unconfirmedX' == match

    @test_level('Integrity')
    @fw_functionality('redis')
    @timed
    @istest
    def test_get_entry_matching_3(self):
        self.redis_cli.set_entry('A1.local.OUT.1::confirmationstatus::trade::pendingX::1113d365f47845669a2ccf78f53fef::MarkitSERV::MSERV_PARTYB_08::1113d365f47845669a2ccf78f53fef1465479368::*', 'pendingX')

        match = self.redis_cli.get_entry_matching('A1.local.OUT.1::confirmationstatus::(.*)::pendingX::(.*)::(.*)::MSERV_PARTYB_08::1113d365f47845669a2ccf78f53fef1465479368::(.*)')
        assert 'pendingX' == match

    @test_level('Integrity')
    @fw_functionality('redis')
    @timed
    @istest
    def test_expired_entry(self):
        self.redis_cli.set_entry(key='short', value='test', expires_in=1)
        time.sleep(2)
        try:
            value = self.redis_cli.get_entry('short')
        except KeyNotFoundInCache:
            pass
        except Exception as e:
            raise e

    @test_level('Integrity')
    @fw_functionality('redis')
    @timed
    @istest
    @jira_issue('MCPC-1018')
    @disabled('Bug MCPC-1018')   # due to test needing to delay for 60 mins to replicate issue
    def test_delayed(self):
        time.sleep(60*60)   # 60 minutes failed - 55 minutes passed
        try:
            self.redis_cli.set_entry(key='delayed', value='test')
            value = self.redis_cli.get_entry('delayed')
        except Exception as e:
            raise e