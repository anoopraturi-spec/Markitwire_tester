import os
import platform
import uuid

from socket import gethostname
from com_mw.logs import Logger, logged
from com_mw.utils import assertIsNotNone, convert_str_to_bool


"""
Summary of Environment Variables:
+-----------------------------+------------------------------------+-----------------------------------------------+
|   Key                       | Default Value                      | Notes                                         |
+-----------------------------+------------------------------------+-----------------------------------------------|
| QA_TEST_SRC                 | "False"                            | Where to get test_fw src                      |
| QA_TEST_RESULTS             | "/test-results"                    | Where to store result json file               |
| KUBERNETES_NAMESPACE        | None                               | Required Environment                          |
| QA_INFRA_NAMESPACE          | qa-infra                           | OC Namespace where QA Infra pods exist        |
| QA_INFRA_CLUSTERID          | a1                                 | AWS Cluster Id of QA Infra namespace          |
| AWS_CLUSTER_ID              | a2                                 | Cluster Id                                    |
| AWS_CLUSTER_DOMAIN          | mdevlab.com                        | Cluster Domain                                |
| QA_WMQ_QUEUE_MANAGER_NAME   | QMA                                | WMQ Queue Manager Name                        |
| QA_WMQ_CHANNEL              | depends                            | Channel worked out from cluster and env       |
| QA_WMQ_HOST                 | 10.35.197.98                       | IP of WMQ Host                                |
| QA_WMQ_PORT                 | 1414                               | Port Number for WMQ Host                      |
| QA_WMQ_DEFAULT_IN_QUEUE     | depends                            | Default IN queue worked from cluster and env  |
| QA_WMQ_DEFAULT_OUT_QUEUE    | depends                            | Default OUT queue worked from cluster and env |
| QA_USE_MQPROXY              | "False"                            | Flag to enable MQ submission via MQProxy      |
| MCP_DB_URL                  | osedevdb1...                       | DB Connection URL                             |
| QA_KIE_SERVER               | depends                            | KIE Server URL                                |
| QA_XML_VALIDATION_ON        | "True"                             | On/Off Validation of XML Messages             |
| QA_COMPARE_XML_ON           | "True"                             | On/Off Comparison of XML Messages             |
| QA_LOCAL_EXECUTION          | None                               | Test being executed locally on desktop        |
| QA_DB_RAW_PERSISTENCE_ON    | False                              | Flag to check db raw msg persist table        |
| ADMINCONSOLE_SERVICE_PORT   | 4567                               | Service port number for AdminConsole pod      |
| TEST_DATA_ELASTIC_NAMESPACE | qa-results                         | OC Namespace for Elastic Search test results  |
| TEST_DATA_ELASTIC_HOST      | elasticsearch.{ns}.svc             | Hostname of ElasticSearch instance            |
| TEST_DATA_ELASTIC_INDEX     | None                               | Index name for publishing to ElasticSearch    |
| QA_VALIDATE_ES_JSON         | "True"                             | Validate JSON doc prior to post to ES         |
| TEST_RUN_ID                 | uid                                | Unique Test Run ID                            |
| HOSTNAME                    | depends                            | Returns name of current pod                   |
| PORTAL_URL                  | https://unification.a2.mdevlab.com | Unification UI portal URL                     |
+-----------------------------+------------------------+-----------------------------------------------------------+
"""


log = Logger().get_logger()


def get_env_var(key_, default_=None):
    value = os.getenv(key_, default_)
    log.debug('EnvVar {0} = {1}'.format(key_, value))
    return value


def set_env_var(key_, value_=''):
    log.debug('Setting EnvVar {0} = {1}'.format(key_, value_))
    os.environ[key_] = str(value_)


def replace_cluster_name(str_in):
    return str_in.replace('${CLUSTER_NAME}', env_config.get_aws_cluster_id().upper())


def replace_kubernetes_namespace(str_in, env=None):
    if not env:
        env = env_config.get_kubernetes_namespace()
    return str_in.replace('${KUBERNETES_NAMESPACE}', env)


def get_ws_mq_config(namespace, key):
    ws_mq_config = {
        'mcp-t1-confirms': {
            'qmgr':         'MSMCPT01',
            'channel':      'TST1.MCPFX.C1',
            'host':         '10.29.167.135',
            'port':         '1400',
            'ccpclone_in':  'TST1.MCPFX.CCPCLONE.IN.QL.01',
            'ccpclone_out': 'TST1.MCPFX.CCPCLONE.OUT.QL.01',
            'def_in_q':     'TST1.MCPFX.CLIENT01.IN.QL.01',
            'def_out_q':    'TST1.MCPFX.CLIENT01.OUT.QL.01'
        },
        'mcp-u2-confirms': {
            'qmgr':         'MSMCPU01',
            'channel':      'UAT.MCPFX.C1',
            'host':         '10.28.145.184',
            'port':         '1502',
            'ccpclone_in':  '',
            'ccpclone_out': '',
            'def_in_q':     'UAT.MCPFX.TEST02.IN.QL.01',
            'def_out_q':    'UAT.MCPFX.TEST02.OUT.QL.01'
        },
        'mcpp1confirms': {
            'qmgr': 'MSMCPP01',
            'channel': 'PRD.MCPFX.C1',
            'host': '10.21.144.14',
            'port': '1512',
            'ccpclone_in': '',
            'ccpclone_out': '',
            'def_in_q': 'PRD.MCPFX.TESTCLIENT01.IN.QL.01',
            'def_out_q': 'PRD.MCPFX.TESTCLIENT01.OUT.QL.01'
        },
        # 'mcpp1confirms': {
        #     'qmgr': 'QMA',
        #     'channel': 'MCP4.mcpp1confirms',
        #     'host': '10.35.197.98',
        #     'port': '1414',
        #     'ccpclone_in': '',
        #     'ccpclone_out': '',
        #     'def_in_q': 'MCP4.mcpp1confirms.IN.1',
        #     'def_out_q': 'MCP4.mcpp1confirms.OUT.1'
        # },
        # 'mcp-u2-confirms': {
        #     'qmgr': 'MSMCPU01',
        #     'channel': 'UAT.MCPFX.C1',
        #     'host': '10.28.145.184',
        #     'port': '1502',
        #     'ccpclone_in': '',
        #     'ccpclone_out': '',
        #     'def_in_q': 'UAT.MCPFX.TEST10.IN.QL.01',
        #     'def_out_q': 'UAT.MCPFX.TEST10.OUT.QL.01'
        # }
    }
    try:
        return ws_mq_config[namespace][key]
    except KeyError:
        return None


class EnvConfig(object):
    def __init__(self):
        self.log = Logger().get_logger()

        # Load paths first
        self.base_path = self.get_base_dir_path()
        self.pu_base_path = os.path.join(self.base_path, 'platform_unification')
        self.trade_msg_base_path = os.path.join(self.pu_base_path, 'trade_messages')
        self.schema_base_path = os.path.join(self.pu_base_path, 'schema')
        self.set_cluster_domain()

    def set_cluster_domain(self, cluster_id=None):
        """
        """
        if not cluster_id:
            cluster_id = self.get_aws_cluster_id()
        self.log.debug('set_cluster_domain is - {}'.format(cluster_id))
        on_prem = self.is_onprem_aws(cluster_id)
        is_mcp = self.is_mcp(cluster_id)
        if on_prem:
            self.log.info('Updating EnvVars for OnPrem')
            set_env_var('AWS_CLUSTER_DOMAIN', 'markit.partners')
            set_env_var('QA_INFRA_CLUSTERID', cluster_id)
            if 'osedev' in cluster_id.lower():
                set_env_var('QA_INFRA_NAMESPACE', 'mcp-t1-qainfra')
            if 'oseqa' in cluster_id.lower():
                set_env_var('QA_INFRA_NAMESPACE', 'mcp-u1-qainfra')
            if 'ose-lon6' in cluster_id.lower():
                set_env_var('QA_INFRA_NAMESPACE', 'mcp-p1-qainfra')
        if is_mcp:
            self.log.debug('Updating EnvVars for AWS Prod')
            set_env_var('AWS_CLUSTER_DOMAIN', 'ihsmhosting.com')
            set_env_var('QA_INFRA_CLUSTERID', cluster_id)
            set_env_var('QA_INFRA_NAMESPACE', 'qa-infra')


    def load_environment_values(self):
        """
        These are environment specific setup steps
        """
        self.aws_cluster_id = self.get_aws_cluster_id()
        self.kubernetes_namespace = self.get_kubernetes_namespace()

    def get_portal_url(self):
        """
        Gets the application url to run the UI tests based on environment variable
        """
        return get_env_var('PORTAL_URL', "https://unification.a2.mdevlab.com/")

    def get_test_resources_url(self):
        """
        Gets the URL of Test Resources server
        :return: Test Resources URL
        """
        return "http://test-resources.{n}.{i}.{d}".format(n=self.get_qa_infra_namespace(),
                                                          i=self.get_qa_infra_clusterid(),
                                                          d=self.get_aws_cluster_domain())

    def get_test_control_url(self):
        """
        Gets the URL of Test Control server
        :return: Test Control URL
        """
        return "http://test-control.{n}.{i}.{d}".format(n=self.get_qa_infra_namespace(),
                                                        i=self.get_qa_infra_clusterid(),
                                                        d=self.get_aws_cluster_domain())

    def get_adminconsole_url(self):
        """
        Gets the URL of AdminConsole service
        :return: Test Control URL
        """
        return "http://adminconsole.{n}.{i}.{d}".format(n=self.get_kubernetes_namespace(),
                                                        i=self.get_aws_cluster_id(),
                                                        d=self.get_aws_cluster_domain())

    def get_qa_readiness_url(self):
        """
        Gets the URL of qa-readiness server
        :return: qa-Readiness service URL
        """
        return "http://qa-readiness.{n}.{i}.{d}".format(n=self.get_qa_infra_namespace(),
                                                        i=self.get_qa_infra_clusterid(),
                                                        d=self.get_aws_cluster_domain())

    @logged()
    def get_base_dir_path(self):
        """
        Get the base directory path based upon test execution environment - TestRunner Pod/Local Machine/Local Agent
        """
        base_path = get_env_var('QA_TEST_SRC', "False")
        if base_path == "False":
            # No env var set so get default
            if platform.system().lower() == "linux":
                base_path = "/opt/test_fw"
            elif platform.system().lower() == "windows":
                base_path = os.path.join(os.environ["USERPROFILE"], "Projects", "Unification", "qa", "test_fw")

        self.log.debug('Base Path determined to be: {bp}'.format(bp=base_path))
        return base_path

    @logged()
    def get_pv_base_dir_path(self):
        """
        Get the base directory path based upon test execution environment - TestRunner Pod/Local Machine/Local Agent
        """
        pv_base_path = get_env_var('QA_TEST_DATA', "")
        self.log.debug('Test - Data PV Base Path determined to be: {bp}'.format(bp=pv_base_path))
        return pv_base_path

    @logged()
    def get_testresults_path(self):
        """
        Get the directory for storing test results
        """
        return get_env_var('QA_TEST_RESULTS', '/test-results')

    @logged()
    def get_kubernetes_namespace(self):
        """
        Get Kubernetes namespace from environment variable
        """
        k_ns = get_env_var('KUBERNETES_NAMESPACE')
        assertIsNotNone(k_ns, msg='Env Var [KUBERNETES_NAMESPACE] not set')
        return k_ns

    @logged()
    def convert_kubernetesnamespace_to_iam(self, ns=None):
        """convert kubernetes namespace to point IAM namespace"""
        if ns == None:
            ns = self.get_kubernetes_namespace()
        if ns in ['mcp-p1-confirms']:
            return ns
        return ns.replace("confirms", "iam")

    @logged()
    def get_qa_infra_namespace(self):
        """
        Get Kubernetes namespace from environment variable
        """
        return get_env_var('QA_INFRA_NAMESPACE', 'qa-infra')

    @logged()
    def get_qa_infra_clusterid(self):
        """
        Get Kubernetes namespace from environment variable
        """
        return get_env_var('QA_INFRA_CLUSTERID', 'a3')

    @logged()
    def get_aws_cluster_id(self):
        """
        Get AWS Cluster ID from environment variable (A1=NJ, A2=Ireland)
        """
        return get_env_var('AWS_CLUSTER_ID', 'a3').lower()

    @logged()
    def get_aws_cluster_domain(self):
        """
        Get AWS Cluster domain from environment variable
        """
        self.set_cluster_domain()
        return get_env_var('AWS_CLUSTER_DOMAIN', 'mdevlab.com')

    def get_adminconsole_service_port(self):
        """
        Get Service port number for AdminConsole pod
        """
        return get_env_var('ADMINCONSOLE_SERVICE_PORT', '4567')

    @logged()
    def get_wmq_queue_manager_name(self, namespace=None):
        """
        Get the WMQ queue manager name value based on clusterid and openshift namespace
        """
        if not namespace:
            namespace = self.get_kubernetes_namespace()
        q_mgr = get_ws_mq_config(namespace, 'qmgr')
        if not q_mgr:
            q_mgr = 'QMA'
        return get_env_var('QA_WMQ_QUEUE_MANAGER_NAME', q_mgr)

    @logged()
    def get_wmq_channel(self, env=None, cluster_id=None, on_prem=False):
        """
        Get the WMQ channel value based on clusterid and openshift namespace
        """
        if not env:
            env = self.get_kubernetes_namespace()
        if not cluster_id:
            cluster_id = self.get_aws_cluster_id()
        channel = get_ws_mq_config(env, 'channel')
        if not channel:
            channel = '{ci}.{kn}'.format(ci=cluster_id.upper(), kn=env)
        return get_env_var('QA_WMQ_CHANNEL', channel)

    @logged()
    def get_wmq_host(self, namespace=None):
        """
        Get the WMQ host value based on clusterid and openshift namespace
        """
        if not namespace:
            namespace = self.get_kubernetes_namespace()
        host = get_ws_mq_config(namespace, 'host')
        if not host:
            host = '10.35.197.98'
        return get_env_var('QA_WMQ_HOST', host)

    @logged()
    def get_wmq_port(self, namespace=None):
        """
        Get the WMQ port value based on clusterid and openshift namespace
        """
        if not namespace:
            namespace = self.get_kubernetes_namespace()
        port = get_ws_mq_config(namespace, 'port')
        if not port:
            port = '1414'
        return get_env_var('QA_WMQ_PORT', port)

    @logged()
    def get_wmq_default_in_queue(self, namespace=None):
        """
        Get the WMQ default IN queue name
        """
        if not namespace:
            namespace = self.get_kubernetes_namespace()
        def_in_q = get_ws_mq_config(namespace, 'def_in_q')
        if not def_in_q:
            def_in_q = '{c}.{n}.IN.1'.format(c=self.get_aws_cluster_id().upper(), n=namespace)
        return get_env_var('QA_WMQ_DEFAULT_IN_QUEUE', def_in_q)

    @logged()
    def get_wmq_default_out_queue(self, namespace=None):
        """
        Get the WMQ default OUT queue name
        """
        if not namespace:
            namespace = self.get_kubernetes_namespace()
        def_out_q = get_ws_mq_config(namespace, 'def_out_q')
        if not def_out_q:
            def_out_q = '{c}.{n}.OUT.1'.format(c=self.get_aws_cluster_id().upper(), n=namespace)
        return get_env_var('QA_WMQ_DEFAULT_OUT_QUEUE', def_out_q)

    @logged()
    def get_wmq_ccp_message_clone_in_queue(self, replace=False, env=None):
        """
        Get the WMQ message IN clone queue. Used by CCP Simulator to duplicate all IN messages
        """
        if not env:
            env = env_config.get_kubernetes_namespace()
        queue_name = get_ws_mq_config(env, 'ccpclone_in')
        if not queue_name:
            queue_name = '${CLUSTER_NAME}.${KUBERNETES_NAMESPACE}.IN.CCP.CLONE'
        if replace:
            queue_name = replace_cluster_name(queue_name)
            queue_name = replace_kubernetes_namespace(queue_name, env=env)
        return queue_name

    @logged()
    def get_wmq_ccp_message_clone_out_queue(self, replace=False, env=None):
        """
        Get the WMQ message OUT clone queue. Used by CCP Simulator to duplicate all OUT messages
        """
        if not env:
            env = env_config.get_kubernetes_namespace()
        queue_name = get_ws_mq_config(env, 'ccpclone_out')
        if not queue_name:
            queue_name = '${CLUSTER_NAME}.${KUBERNETES_NAMESPACE}.OUT.CCP.CLONE'
        if replace:
            queue_name = replace_cluster_name(queue_name)
            queue_name = replace_kubernetes_namespace(queue_name, env=env)
        return queue_name

    @logged()
    def get_wmq_ccp_message_clone_queues(self, env=None):
        """
        Get the WMQ LCH message clone queues. Used by LCH Simulator to duplicate all messages
        """
        return [self.get_wmq_ccp_message_clone_in_queue(env=env),
                self.get_wmq_ccp_message_clone_out_queue(env=env)]

    def get_use_mqproxy(self):
        """
        Determine whether to use the MQProxy for MQ submissions or not
        """
        return get_env_var('QA_USE_MQPROXY', 'False')

    @logged()
    def get_wmq_details_for_cluster(self):
        """
        Get all WMQ details in one go
        """
        wmq_queue_manager = self.get_wmq_queue_manager_name()
        wmq_channel = self.get_wmq_channel()
        wmq_host = self.get_wmq_host()
        wmq_port = self.get_wmq_port()
        return wmq_queue_manager, wmq_channel, wmq_host, wmq_port

    @logged()
    def get_db_url(self, ns=None, cluster_id=None):
        """
        Get the DB Connection URL
        """
        if not cluster_id:
            cluster_id = self.get_aws_cluster_id()
        on_prem = self.is_onprem_aws(cluster_id)
        is_mcp = self.is_mcp(cluster_id)

        if is_mcp == 'mcp4':
            set_env_var('MCP_DB_URL',
                        'jdbc:oracle:thin:@(DESCRIPTION=(ENABLE=BROKEN)(ADDRESS_LIST=(ADDRESS=(PROTOCOL=TCP)(PORT=1521)(HOST=a2pdmcporaee02.chyentdk13oa.eu-west-1.rds.amazonaws.com)))(CONNECT_DATA=(SERVICE_NAME=MCPPROD1)))')
        if is_mcp == 'mcp2':
            set_env_var('MCP_DB_URL',
                        'jdbc:oracle:thin:@(DESCRIPTION=(ENABLE=BROKEN)(ADDRESS_LIST=(ADDRESS=(PROTOCOL=TCP)(PORT=1521)(HOST=a2uatmcporaee01.chyentdk13oa.eu-west-1.rds.amazonaws.com)))(CONNECT_DATA=(SERVICE_NAME=MCP01UT)))')
        if on_prem == 'osedev':
            set_env_var('MCP_DB_URL',
                        'jdbc:oracle:thin:@(DESCRIPTION=(ENABLE=BROKEN)(ADDRESS_LIST=(ADDRESS=(PROTOCOL=TCP)(PORT=1521)(HOST=dev01mcp.markit.partners)))(CONNECT_DATA=(SERVICE_NAME=dev01mcp.markit.partners)))')
        if on_prem == 'oseqa':
            set_env_var('MCP_DB_URL',
                        'jdbc:oracle:thin:@(DESCRIPTION=(ENABLE=BROKEN)(ADDRESS_LIST=(ADDRESS=(PROTOCOL=TCP)(PORT=1521)(HOST=MCP01UT.markit.partners)))(CONNECT_DATA=(SERVICE_NAME=MCP01UT.markit.partners)))')
        if on_prem == 'ose-lon6':
            set_env_var('MCP_DB_URL',
                        'jdbc:oracle:thin:@(DESCRIPTION=(ENABLE=BROKEN)(ADDRESS_LIST=(ADDRESS=(PROTOCOL=TCP)(PORT=1521)(HOST=mcp01pd.markit.partners)))(CONNECT_DATA=(SERVICE_NAME=MCP01PD_APP.MARKIT.PARTNERS)))')
        db_url = get_env_var('MCP_DB_URL',
                             'jdbc:oracle:thin:@(DESCRIPTION=(ENABLE=BROKEN)(ADDRESS_LIST=(ADDRESS=(PROTOCOL=TCP)(PORT=1521)(HOST=osedevdb3.cl19fspdhrve.eu-west-1.rds.amazonaws.com)))(CONNECT_DATA=(SERVICE_NAME=MCPDEV01)))')
        if ns == 'migration':
            db_url = get_env_var('MCP_DB_URL',
                                 'jdbc:oracle:thin:@(DESCRIPTION=(ENABLE=BROKEN)(ADDRESS_LIST=(ADDRESS=(PROTOCOL=TCP)(PORT=1521)(HOST=osedevdb4.cl19fspdhrve.eu-west-1.rds.amazonaws.com)))(CONNECT_DATA=(SERVICE_NAME=MCPDEV02)))')
        if db_url.startswith('jdbc:oracle:thin:@'):
            db_url = db_url[len('jdbc:oracle:thin:@'):]
        return db_url

    @logged()
    def get_db_user_credentials(self, db_type, ns=None):
        """
        Get the DB User Credentials
        """
        db_credentials = {
            'mcp-t1-confirms': {
                'im':    ('TST01_MCP_IM_OWNER',    'Vltb5mBTyogAoopDhF28'),
                'cs':    ('TST01_MCP_CS_OWNER',    'BwYxpSaH4MY6Et2uld22'),
                'rf':    ('TST01_MCP_RF_OWNER',    'IdNpzdoaWknMTs3gU447'),
                'nt':    ('TST01_MCP_NT_OWNER',    'lVecc0eRK7i8Ic2aap13'),
                'ts':    ('TST01_MCP_TS_OWNER',    'AoysimhRZtPdAcxiHQ26'),
                'rs':    ('TST01_MCP_RS_OWNER',    'bdncyZtQRIdVxXrxkm24'),
                'at':    ('TST01_MCP_AT_OWNER',    'VXDvPQ7moksbwq310L11'),
                'um':    ('TST01_MCP_UM_OWNER',    'Lx76FnynuNzwAtksVE49'),
                'utils': ('TST01_MCP_UTILS_OWNER', 'tCvQoMygIga8BJomTh43')
            },
            'mcp-u1-confirms': {
                'utils': ('UAT01_MCP_UTILS_OWNER', 'vgi7Ma7iqVaN6DW4yU22'),
                'ts':    ('UAT01_MCP_TS_OWNER',    'oeDX2hjNY0Jesa3owA41'),
                'rs':    ('UAT01_MCP_RS_OWNER',    'Y5mNpelBcGbPf5qdnM01'),
                'at':    ('UAT01_MCP_AT_OWNER',    'xPty1tnnhhgn1DfswI43'),
                'um':    ('UAT01_MCP_UM_OWNER',    'hQthH2FHirh75bwLwz34'),
                'im':    ('UAT01_MCP_IM_OWNER',    'ZnxS2cvExdJWlOtups10'),
                'nt':    ('UAT01_MCP_NT_OWNER',    'IO7nrurb4NobuhB0qm37'),
                'rf':    ('UAT01_MCP_RF_OWNER',    'dRZQOVqNSEyO3nqi1r11'),
                'cs':    ('UAT01_MCP_CS_OWNER',    'AEQfgj2iwEGGMKmzkSu43')
            },
            'migration': {
                'pse2': ('pse2_stg_etl_owner', 'BdKbyoxGz7uZzOWyBp15'),
            },
            'mcp-p1-confirms': {
                'utils': ('MCP_UTILS_OWNER', 'E8mMgzgvW55CQsubzq24'),
                'ts': ('MCP_TS_OWNER', 'cF1akzFazvKALO83yp57'),
                'rs': ('MCP_RS_OWNER', 'mzasNwnNLmyokdJa1y00'),
                'at': ('MCP_AT_OWNER', 'HCmoquJhqdqfiznDSc58'),
                'um': ('MCP_UM_OWNER', 'VIHpbqeITUssAqUgQl13'),
                'im': ('MCP_IM_OWNER', 'REIPSquura9inf0eDG58'),
                'nt': ('MCP_NT_OWNER', 'G79TbhIobJmvCQP65t59'),
                'rf': ('MCP_RF_OWNER', 'zCZutbFGNAtolnujDp59'),
                'cs': ('MCP_CS_OWNER', 'ifwet4KIIlxf87ZSPV59')
            },
            'mcpp1confirms': {
                'utils': ('MCP_UTILS_OWNER', 'a1I51QT7cw18'),
                'ts': ('MCP_TS_OWNER', 'z1Z56DP6ty64'),
                'rs': ('MCP_RS_OWNER', 'd3GN8O13ni1H'),
                'at': ('MCP_AT_OWNER', 'l15N1P24dn58'),
                'um': ('MCP_UM_OWNER', 'b2HO82C6xe1X'),
                'im': ('MCP_IM_OWNER', 'n5GX37U7yk4W'),
                'nt': ('MCP_NT_OWNER', 'k8PD8DE1hm8E'),
                'rf': ('MCP_RF_OWNER', 'f9KC3TP6mj56'),
                'cs': ('MCP_CS_OWNER', 'f6O23KE4xs5H'),
                'qa': ('qa_read', 'qa_read')
            },
            'mcp-u2-confirms': {
                'utils': ('MCP_UTILS_OWNER', 'vgi7Ma7iqVaN6DW4yU22'),
                'ts': ('MCP_TS_OWNER', 'oeDX2hjNY0Jesa3owA41'),
                'rs': ('MCP_RS_OWNER', 'Y5mNpelBcGbPf5qdnM01'),
                'at': ('MCP_AT_OWNER', 'xPty1tnnhhgn1DfswI43'),
                'um': ('MCP_UM_OWNER', 'hQthH2FHirh75bwLwz34'),
                'im': ('MCP_IM_OWNER', 'ZnxS2cvExdJWlOtups10'),
                'nt': ('MCP_NT_OWNER', 'IO7nrurb4NobuhB0qm37'),
                'rf': ('MCP_RF_OWNER', 'dRZQOVqNSEyO3nqi1r11'),
                'cs': ('MCP_CS_OWNER', 'AEQfgj2iwEGGMKmzkSu43')
            }
        }
        try:
            if not ns:
                ns = self.get_kubernetes_namespace()
                if ns is None:
                    return ['', '']
            return db_credentials[ns][db_type]
        except KeyError:
            return ['', '']

    @logged()
    def get_staging_db_url(self):
        """
        Get the DB Connection URL
        """
        db_url = get_env_var('STAGING_DB_URL',
                             'jdbc:oracle:thin:@(DESCRIPTION=(CONNECT_DATA=(SERVICE_NAME=dev02mcp_app.markit.partners))(ADDRESS=(PROTOCOL=TCP)(HOST=10.59.128.20)(PORT=1521))(ADDRESS=(PROTOCOL=TCP)(HOST=10.59.128.19)(PORT=1521))(ADDRESS=(PROTOCOL=TCP)(HOST=10.59.128.21)(PORT=1521)))')
        if db_url.startswith('jdbc:oracle:thin:@'):
            db_url = db_url[len('jdbc:oracle:thin:@'):]
        return db_url

    @logged()
    def get_kie_server_url(self):
        """
        Get the KIE Server URL
        """
        return get_env_var('QA_KIE_SERVER',
                           'http://kie-server.{ci}.{kn}.{dm}/services/rest/server/containers'.format(
                               ci=self.get_aws_cluster_id(),
                               kn=self.get_kubernetes_namespace(),
                               dm=self.get_aws_cluster_domain()))

    @logged()
    def get_xml_validation_enabled(self):
        """
        Get the decision for if XML Validation is enabled
        """
        return get_env_var('QA_XML_VALIDATION_ON', 'True')

    @logged()
    def get_xml_comparison_enabled(self):
        """
        Get the decision for if XML Comparison is enabled
        """
        return get_env_var('QA_COMPARE_XML_ON', 'True')

    def get_elasticsearch_namespace(self):
        """
        Get the hostname for the ElasticSearch pod
        """
        return get_env_var('TEST_DATA_ELASTIC_NAMESPACE', 'qa-results')

    def get_elasticsearch_hostname(self, cluster_id=None):
        """
        Get the hostname for the ElasticSearch pod
        """
        if not cluster_id:
            cluster_id = self.get_aws_cluster_id()
        on_prem = self.is_onprem_aws(cluster_id)
        if on_prem == 'osedev':
            set_env_var('TEST_DATA_ELASTIC_HOST', 'http://lnp6fmkdvess001:9200')
        if on_prem == 'oseqa':
            set_env_var('TEST_DATA_ELASTIC_HOST', 'http://lnp6fmkutess001:9200')
        if on_prem == 'ose-lon6':
            set_env_var('TEST_DATA_ELASTIC_HOST', 'http://lon6fmkpdess001:9200')
        return get_env_var('TEST_DATA_ELASTIC_HOST',
                           'https://search-mcp-qa-results.mdevlab.com')

    def get_elasticsearch_port(self, cluster_id=None):
        """
        Get the port number for the ElasticSearch pod
        """
        if not cluster_id:
            cluster_id = self.get_aws_cluster_id()
        on_prem = self.is_onprem_aws(cluster_id)
        if on_prem:
            set_env_var('TEST_DATA_ELASTIC_PORT', '9200')
        return get_env_var('TEST_DATA_ELASTIC_PORT', '443')

    def get_elasticsearch_index(self):
        """
        Get the index for publishing to ElasticSearch
        """
        return get_env_var('TEST_DATA_ELASTIC_INDEX', 'test_results')

    def get_validate_json_to_es(self):
        """
        Get the flag denoting whether to validate the json going to ES or not
        """
        return get_env_var('QA_VALIDATE_ES_JSON', 'True')

    def get_local_execution(self):
        """
        Are we executing locally perhaps via PyCharm
        """
        return convert_str_to_bool(get_env_var('QA_LOCAL_EXECUTION', 'False'))

    def get_raw_msg_persistence_enabled(self):
        """
        Should we check Raw Message Persistence Table in DB
        """
        return convert_str_to_bool(get_env_var('QA_DB_RAW_PERSISTENCE_ON', 'False'))

    def get_test_run_id(self):
        """
        Get the unique test run id
        """
        return get_env_var('TEST_RUN_ID', str(uuid.uuid4()))

    def get_hostname(self):
        """
        Get the hostname
        """
        return gethostname()

    def is_onprem_aws(self, cluster_id):
        """
        Return True if we determine we are running in an on-prem AWS
        """
        if cluster_id.lower() in ['osedev', 'oseqa', 'ose-lon6']:
            return cluster_id
        return False

    def is_mcp(self, cluster_id):
        """
            Return True if we determine we are running in AWS Prod
        """
        if cluster_id.lower() in ['mcp4', 'mcp2']:
            return cluster_id
        return False

env_config = EnvConfig()
