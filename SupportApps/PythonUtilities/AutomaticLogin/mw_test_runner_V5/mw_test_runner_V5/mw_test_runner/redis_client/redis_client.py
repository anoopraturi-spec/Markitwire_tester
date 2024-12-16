import redis
import os
import platform
import subprocess
import re
import time
from functools import wraps
try:
    from redis_collections import List as RedisList
except ImportError:
    # temporary catch until everything is updated with latest qa-python-base image
    pass
from com_mw.logs import Logger, logged
from env.env_config import env_config
#from platform_unification.common.pu_test_decorators import retry


redis_connection = None

def retry(ExceptionToCheck, tries=10, delay=0.5, backoff=2, logger=None):
    """Retry calling the decorated function using an exponential backoff.

    http://www.saltycrane.com/blog/2009/11/trying-out-retry-decorator-python/
    original from: http://wiki.python.org/moin/PythonDecoratorLibrary#Retry

    :param ExceptionToCheck: the exception to check. may be a tuple of
        exceptions to check
    :type ExceptionToCheck: Exception or tuple
    :param tries: number of times to try (not retry) before giving up
    :type tries: int
    :param delay: initial delay between retries in seconds
    :type delay: float
    :param backoff: backoff multiplier e.g. value of 2 will double the delay
        each retry
    :type backoff: int
    :param logger: logger to use. If None, print
    :type logger: logging.Logger instance
    """
    def deco_retry(f):

        @wraps(f)
        def f_retry(*args, **kwargs):
            mtries, mdelay = tries, delay
            while mtries > 1:
                try:
                    return f(*args, **kwargs)
                except ExceptionToCheck, e:
                    logger = Logger().get_logger()
                    msg = "{s} -> Retrying in {r:.2f} seconds...".format(s=str(e), r=mdelay)
                    logger.warning(msg)
                    time.sleep(mdelay)
                    mtries -= 1
                    mdelay *= backoff
            return f(*args, **kwargs)

        return f_retry  # true decorator

    return deco_retry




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
        return r"M:\MarkitWire_QTP\SupportFiles\redis_port_forwarding\redis-portforward.bat"
        """
        cluster_id = env_config.is_onprem_aws(cluster_id=env_config.get_aws_cluster_id())
        platform_ = platform.system()
        if platform_ == 'Windows':
            if cluster_id:
                script = 'redis-portforward_{}.bat'.format(cluster_id)
            else:
                script = 'redis-portforward.bat'
        else:
            if cluster_id:
                script = 'redis-portforward_{}.sh'.format(cluster_id)
            else:
                script = 'redis-portforward.sh'

        script_path = os.path.join(env_config.pu_base_path, 'apps', 'redis_client', script)
        self.log.debug('OC Port Forwarding script path: {}'.format(script_path))
        return script_path
        """

    @logged()
    def setup_port_forwarding(self):
        """
        Executes port-forwarding script and returns the local port being used
        """
        script = self.get_port_forwarding_script()
        assert os.path.isfile(script)
        self.log.debug('Executing OC Port Forwarding script')
        self.proc = subprocess.Popen([script, env_config.get_qa_infra_clusterid(), env_config.get_aws_cluster_domain()],
                                     stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        while True:
            line = self.proc.stderr.readline()
            out_line = self.proc.stdout.readline()
            self.log.debug('SCRIPT OUT: {}'.format(out_line))
            self.log.debug('SCRIPT ERR: {}'.format(line))
            search = re.search("Forwarding from 127.0.0.1:(.+?) ->", line)
            if search:
                port = search.group(1)
                self.log.debug('Parsed port forwarding output for port: {}'.format(port))
                return port
            for err in ["\|ERR\|(.*)", "error:(.*)"]:
                err_search = re.search(err, line)
                if err_search:
                    self.log.error(err_search.group(1).strip())
                    raise Exception(err_search.group(1).strip())


class RedisClient(object):
    """
    Client to connect to the redis server
    """
    def __init__(self, host='qa-redis', port=6379):
        """
        Client initialisation
        """
        self.log = Logger().get_logger()
        self.host = host
        self.port = port
        self.keep_for = 600

        self.make_connection()

    def make_connection(self):
        """
        make connection to redis server
        """
        self.connect_time = time.time()
        self.control_port_forwarder()
        self.log.info('Connecting to Redis on {host}:{port}'.format(host=self.host, port=self.port))
        self.redis = redis.StrictRedis(host=self.host, port=self.port, db=0)

    def check_connection(self):
        """
        check if connection needs to be remade
        """
        try:
            resp = self.redis.ping()
            return resp
        except redis.exceptions.ConnectionError:
            self.make_connection()
            resp = self.redis.ping()
            return resp

    def check_local_timeout(self, oldepoch):
        """
        is time difference greater than 55 minutes
        """
        return

    def running_locally(self):
        """
        Are the tests being run locally or through test-runner?
        """
        return env_config.get_local_execution()

    def control_port_forwarder(self):
        """
        If running a test locally (e.g. from desktop) need to setup port forwarding
        """
        if self.running_locally():
            self.log.debug('Local Test Execution Set: Running Redis Port Forwarder')
            self.port_forward = RedisPortForwarder()
            self.port = self.port_forward.port
            self.host = 'localhost'

    def set_entry(self, key, value, expires_in='default'):
        """
        Sets the specified key and value in redis
        """
        self.log.info('set_entry({k})'.format(k=key))
        if expires_in == 'default':
            expires_in = self.keep_for
        self.check_connection()
        assert key is not None
        self.redis.setex(name=key, value=value, time=expires_in)

    def set_notimeout_entry(self, key, value):
        """
        Sets the specified key and value in redis
        """
        self.log.info('set_notimeout_entry({k})'.format(k=key))
        self.check_connection()
        assert key is not None
        self.redis.set(name=key, value=value)

    def get_nodelete_entry(self, key):
        """
        Gets the specified key from redis but dont delete it
        """
        self.log.info('get_nodelete_entry({k})'.format(k=key))
        assert key is not None
        self.check_connection()
        return self.redis.get(key)

    @retry(KeyNotFoundInCache)
    def get_entry(self, key):
        """
        Gets the specified key from redis
        """
        self.log.info('get_entry({k})'.format(k=key))
        assert key is not None
        self.check_connection()
        v = self.redis.get(key)
        if v:
            self.delete_entry(key)
            return v
        raise KeyNotFoundInCache(key)

    @retry(NoResultsMatchingKeyPattern, tries=20, delay=1, backoff=1.2)
    def get_entry_matching(self, pattern):
        """
        return list of values whose key's match specified pattern
        """
        self.check_connection()
        all_keys = self.redis.keys()
        if all_keys:
            check = re.compile(pattern)
            for possible_ in all_keys:
                if check.match(possible_):
                    match = self.get_entry(possible_)
                    self.delete_entry(possible_)
                    return match
        raise NoResultsMatchingKeyPattern(pattern)

    def add_to_list(self, list_name, value):
        """
        appends the value to the end of the redis list list_name
        """
        self.log.debug('Adding message to list: {l}'.format(l=list_name))
        RedisList(key=list_name, redis=self.redis).append(value)

    def delay_if_empty_list(self, list_name, delay=5):
        """
        configurable sleep time if redis list is empty
        """
        list_ = RedisList(key=list_name, redis=self.redis)
        if not len(list_):
            self.log.debug('Sleeping for {d} seconds as message list {l} is empty.'.format(d=delay, l=list_name))
            time.sleep(delay)

    def get_first_item_from_list(self, list_name):
        """
        remove the first item in the redis list and return it
        """
        list_ = RedisList(key=list_name, redis=self.redis)
        if len(list_):
            item = list_.pop(0)
            return item
        return None

    def get_all_keys(self):
        """
        return list of all keys in redis
        """
        return self.redis.keys()

    def delete_entry(self, key):
        """
        delete the specified entry
        """
        self.log.info('delete_entry({k})'.format(k=key))
        try:
            self.redis.delete(key)
        except Exception as exc:
            print exc
            raise exc

    def set_entry_if_not_exist(self, key, value, expires_in='default'):
        """ Sets the entry only if it doesnt already exist in cache
        """
        self.log.info('set_entry_if_not_exist({k})'.format(k=key))
        if expires_in == 'default':
            expires_in = self.keep_for
        if self.get_nodelete_entry(key) is None:
            self.set_entry(key, value, expires_in)


def init_redis_global_connection():
    global redis_connection
    if not redis_connection:
        redis_connection = RedisClient()
    return redis_connection


if __name__ == '__main__':
    os.environ['QA_LOCAL_EXECUTION'] = 'True'
    os.environ['AWS_CLUSTER_ID'] = 'a1'
    os.environ['KUBERNETES_NAMESPACE'] = 's1confirms'
    rc = RedisClient()
    k = rc.get_all_keys()
    print k