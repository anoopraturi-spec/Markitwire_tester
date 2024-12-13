import redis
import os
import platform
import subprocess
import re
from core.logs import Logger, logged
from platform_unification.common.env_config import env_config
from platform_unification.common.pu_test_decorators import retry


class KeyNotFoundInCache(AssertionError):
    """ User defined assertion exception. """
    def __init__(self, k):
        super(KeyNotFoundInCache, self).__init__("Key Not found in Cache: {k}".format(k=k))


class NoResultsMatchingKeyPattern(AssertionError):
    """ User defined assertion exception. """
    def __init__(self, p):
        super(NoResultsMatchingKeyPattern, self).__init__("No matching keys were found using pattern: {p}".format(p=p))


class RedisPortForwarder(object):
    """
    openshift port-forwarder for use with redis
    """
    def __init__(self):
        """
        Initialise Port Forwarder
        """
        self.log = Logger().get_logger()
        self.proc = None
        self.port = self.setup_port_forwarding()

    def __del__(self):
        """
        Terminate port-forwarding process
        """
        self.proc.terminate()

    @logged()
    def get_port_forwarding_script(self):
        """
        Returns port-forwarding script depending on platform
        """
        platform_ = platform.system()
        if platform_ == 'Windows':
            # batch file
            script = 'redis-portforward.bat'
        else:
            # shell script
            script = 'redis-portforward.sh'

        script_path = os.path.join(env_config.pu_base_path, 'apps', 'redis_client', script)
        self.log.debug('OC Port Forwarding script path: {}'.format(script_path))
        return script_path

    @logged()
    def setup_port_forwarding(self):
        """
        Executes port-forwarding script and returns the local port being used
        """
        script = self.get_port_forwarding_script()
        assert os.path.isfile(script)
        self.log.debug('Executing OC Port Forwarding script')
        self.proc = subprocess.Popen([script, env_config.aws_cluster_id], stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        while True:
            line = self.proc.stderr.readline()
            search = re.search("Forwarding from 127.0.0.1:(.+?) ->", line)
            if search:
                port = search.group(1)
                self.log.debug('Parsed port forwarding output for port: {}'.format(port))
                return port


class RedisClient(object):
    """
    Client to connect to the redis server
    """
    def __init__(self, host='localhost', port=None):
        """
        Client initialisation
        """
        self.log = Logger().get_logger()
        if not port:
            self.port_forward = RedisPortForwarder()
            port = self.port_forward.port
        self.redis = redis.StrictRedis(host=host, port=port, db=0)

    def set_entry(self, key, value, expires_in=600):
        """
        Sets the specified key and value in redis
        """
        assert key is not None
        self.redis.setex(name=key, value=value, time=expires_in)

    @retry(KeyNotFoundInCache)
    def get_entry(self, key):
        """
        Gets the specified key from redis
        """
        assert key is not None
        v = self.redis.get(key)
        if v:
            return v
        raise KeyNotFoundInCache(key)

    @retry(NoResultsMatchingKeyPattern)
    def get_entry_matching(self, pattern):
        """
        return list of values whose key's match specified pattern
        """
        all_keys = self.redis.keys()
        if all_keys:
            check = re.compile(pattern)
            for possible_ in all_keys:
                if check.match(possible_):
                    return self.get_entry(possible_)
        raise NoResultsMatchingKeyPattern(pattern)

    def get_all_keys(self):
        """
        return list of all keys in redis
        """
        return self.redis.keys()
