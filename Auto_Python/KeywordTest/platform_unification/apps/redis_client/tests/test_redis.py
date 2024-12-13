import time
from random import randint
from nose.tools import istest
from platform_unification.apps.redis_client.redis_client import RedisClient, KeyNotFoundInCache
from platform_unification.common.base import IntegrityLevelBase
from platform_unification.common.pu_test_decorators import fw_functionality
from core.test_decorators import test_level, timed


@istest
class RedisIntegrationChecks(IntegrityLevelBase):
    def __init__(self):
        super(RedisIntegrationChecks, self).__init__()

    @classmethod
    def setUpClass(cls):
        cls.redis_cli = RedisClient()
        cls.redis_cli.set_entry(key='hello', value='world')

    @test_level('Integrity')
    @fw_functionality('redis')
    @timed
    @istest
    def test_get_all_keys(self):
        assert 'hello' in self.redis_cli.get_all_keys()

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
        assert 'world' == self.redis_cli.get_entry('hello')

    @test_level('Integrity')
    @fw_functionality('redis')
    @timed
    @istest
    def test_get_entry_matching_1(self):
        self.redis_cli.set_entry('A1.qamaster.OUT.1::confirmationstatus::trade::alleged::1113d365f47845669a2ccf78f53fef::MarkitSERV::MSERV_PARTYB_08::1113d365f47845669a2ccf78f53fef1465479368::*', 'alleged')

        match = self.redis_cli.get_entry_matching('A1.qamaster.OUT.1::confirmationstatus::trade::alleged::(.*)')
        assert 'alleged' == match

    @test_level('Integrity')
    @fw_functionality('redis')
    @timed
    @istest
    def test_get_entry_matching_2(self):
        self.redis_cli.set_entry('A1.qamaster.OUT.1::confirmationstatus::trade::unconfirmed::1113d365f47845669a2ccf78f53fef::MarkitSERV::MSERV_PARTYB_08::1113d365f47845669a2ccf78f53fef1465479368::*', 'unconfirmed')

        match = self.redis_cli.get_entry_matching('A1.qamaster.OUT.1::confirmationstatus::(.*)::unconfirmed::(.*)')
        assert 'unconfirmed' == match

    @test_level('Integrity')
    @fw_functionality('redis')
    @timed
    @istest
    def test_get_entry_matching_3(self):
        self.redis_cli.set_entry('A1.qamaster.OUT.1::confirmationstatus::trade::pending::1113d365f47845669a2ccf78f53fef::MarkitSERV::MSERV_PARTYB_08::1113d365f47845669a2ccf78f53fef1465479368::*', 'pending')

        match = self.redis_cli.get_entry_matching('A1.qamaster.OUT.1::confirmationstatus::(.*)::pending::(.*)::(.*)::MSERV_PARTYB_08::1113d365f47845669a2ccf78f53fef1465479368::(.*)')
        assert 'pending' == match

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
