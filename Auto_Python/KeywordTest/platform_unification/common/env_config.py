import os
import platform
from core.logs import Logger, logged
from core.utils import convert_str_to_bool


log = Logger().get_logger()

QA_XML_VALIDATION_ON = 'True'
QA_DB_RAW_PERSISTENCE_ON = 'True'
QA_COMPARE_XML_ON = 'True'


@logged()
def get_env_var(key_, default_=None):
    value = os.getenv(key_)
    if value:
        log.debug('EnvVar {0} = {1}'.format(key_, value))
    bamboo_value = os.getenv('bamboo_{}'.format(key_))
    if bamboo_value:
        value = bamboo_value
        log.debug('EnvVar bamboo_{0} = {1}'.format(key_, value))
    if not value:
        if default_:
            value = default_
        else:
            raise Exception('Failed to get EnvVar {0}. Check your environment variable settings'.format(key_))
    return value

class EnvConfig(object):
    def __init__(self):
        self.log = Logger().get_logger()
        self.base_path = self.get_base_dir_path()
        self.pu_base_path = os.path.join(self.base_path, 'platform_unification')
        self.trade_msg_base_path = os.path.join(self.pu_base_path, 'trade_messages')
        self.schema_base_path = os.path.join(self.pu_base_path, 'schema')
        self.kubernetes_namespace = self.get_kubernetes_namespace()
        self.aws_cluster_id = self.get_aws_cluster_id()
        self.default_in_queue = '{}.{}.IN.1'.format(self.aws_cluster_id.upper(), self.kubernetes_namespace)
        self.default_out_queue = '{}.{}.OUT.1'.format(self.aws_cluster_id.upper(), self.kubernetes_namespace)
        self.kie_server_url = "http://kie-server.{env}.{id}.mdevlab.com/services/rest/server/containers".format(
            env=self.kubernetes_namespace, id=self.aws_cluster_id)
        self.xml_validation_enabled = convert_str_to_bool(get_env_var(key_='QA_XML_VALIDATION_ON',
                                                                      default_=QA_XML_VALIDATION_ON))

        self.raw_persistence_db_enabled = convert_str_to_bool(get_env_var(key_='QA_DB_RAW_PERSISTENCE_ON',
                                                                          default_=QA_DB_RAW_PERSISTENCE_ON))

        self.xml_comparision_enabled = convert_str_to_bool(get_env_var(key_='QA_COMPARE_XML_ON',
                                                                          default_=QA_COMPARE_XML_ON))

        self.matching_db_enabled = True
        self.ref_data_db_enabled = True

        self.log.info('List Of Available Env Configs ={0}'.format(self.__dict__))

    @logged()
    def get_kubernetes_namespace(self):
        """ Get Kubernetes namespace from environment variable """
        return get_env_var(key_='KUBERNETES_NAMESPACE')

    @logged()
    def get_aws_cluster_id(self):
        """ Get AWs Cluster ID from environment variable (A1=NJ, A2=Ireland)"""
        return get_env_var(key_='AWS_CLUSTER_ID', default_='a1')

    @logged()
    def get_db_details_for_cluster(self):
        if self.aws_cluster_id == 'a1':
            hostname = 'osedevdb1.c43o7kg25r99.us-east-1.rds.amazonaws.com'
            port = '1521'
            sid = 'MCPDEV01'
        return hostname, port, sid

    @logged()
    def get_wmq_details_for_cluster(self):
        if self.aws_cluster_id == 'a1':
            queue_manager='QMA'
            channel='A1.QA'
            host='10.35.224.72'
            port=1414
        if self.aws_cluster_id == 'a2':
            queue_manager='QMA'
            channel='A2.QA'
            host='10.35.197.98'
            port=1414
        return queue_manager, channel, host, port

    @logged()
    def get_base_dir_path(self):
        """ Get the base directory path based upon test execution environment - Local Machine/local Agent/bamboo"""
        if platform.system() == 'Windows':
            path = os.path.join(os.getenv('USERPROFILE'), r'Perforce\testing\MarkitWire_QTP\Auto_Python\KeywordTest')
            self.log.info('Test is running in the User local machine. Base Path={path}'.format(path=path))
        else:
            path = os.getenv('QA_TEST_SRC', r'/opt/project')
            self.log.info('Test is running in the local agent OR from bamboo. Base Path={path}'.format(path=path))
        return path

env_config = EnvConfig()
