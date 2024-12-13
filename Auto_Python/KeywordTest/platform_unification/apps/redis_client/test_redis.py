import time
from random import randint
from nose.tools import istest
from redis_client import RedisClient, KeyNotFoundInCache
from platform_unification.common.base import IntegrityLevelBase
from platform_unification.common.pu_test_decorators import fw_functionality
from core.test_decorators import test_level, timed


class RedisIntegrationChecks(IntegrityLevelBase):
    def __init__(self):
        super(RedisIntegrationChecks, self).__init__()
        self.redis_cli = RedisClient()
        self.redis_cli.set_entry(key='hello', value='world')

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
    def test_get_entry_matching(self):
        match = self.redis_cli.get_entry_matching('h*')
        assert ['world'] == match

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


if __name__ == '__main__':
    c = RedisIntegrationChecks()
    print c.redis_cli.get_all_keys()
    #c.test_get_all_keys()
    #c.test_set_entry()
    #c.test_get_entry()
    #c.test_get_entry_matching()
    #c.test_expired_entry()