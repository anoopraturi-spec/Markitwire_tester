__author__ = 'Stephen.Swannell'

# TODO: env details specified by EnvVars

import json
import urlparse
import os
from core.logs import Logger, logged
from core.base_rest_api import BaseRestAPISession
from core.utils import AutoAssertionError, assertEqual


class OpenShiftRest(BaseRestAPISession):
    """
    Openshift REST API Interface
    """
    def __init__(self, openshift_host, openshift_oauth_url='oauth/authorize',
                 username=None, password=None):
        """
        set QA_OPENSHIFT_HOST=https://a1.mdevlab.com:8443
        """
        self.log = Logger().get_logger()
        self.namespace = None

        self._os_host = openshift_host if openshift_host else os.getenv('QA_OPENSHIFT_HOST')
        self._os_oauth_url = '/{auth}'.format(auth=openshift_oauth_url)

        # auth stuff
        self._username = username
        self._password = password

        super(OpenShiftRest, self).__init__(host=self._os_host, encoding='ISO-8859-1')

    @logged()
    def check_error(self, response, check_error):
        pass

    @logged()
    def get_oauth_token(self):
        """
        Mimics web page loading
        """
        params = {'client_id':     'openshift-web-console',
                  'response_type': 'token',
                  'state':         '/',
                  'redirect_uri':  self._make_url('/console/oauth')}

        # Get the CSRF cookie and re-direct url
        response1 = self.request(url=self._os_oauth_url, method='get', params=params, headers=None)
        redir_url = response1.history[0].request.path_url

        # Perform login using redirect and csrf cookie to get OAuth token
        params = {'then':     redir_url,
                  'csrf':     self.session.cookies.get_dict()['csrf'],
                  'username': self._username,
                  'password': self._password}
        auth_response = self.request(url='/login', method='post', data=params, headers=None)

        # Extract OAuth token from url
        the_rest, fragment = urlparse.urldefrag(auth_response.url)
        parsed_fragment = urlparse.parse_qs(fragment)
        self._token = parsed_fragment[b'access_token'][0]

    @logged()
    def get_oauth_token2(self):
        """
        Request access token directly
        """
        # Request token
        r1 = self._get(url='/oauth/token/request', with_auth=False)
        redir_url = r1.history[1].request.path_url

        # Authorize
        query_params = {'client_id': 'openshift-browser-client',
                        'redirect_uri': self._build_url('/oauth/token/display'),
                        'response_type': 'code'}
        url = self._build_url('/oauth/authorize', **query_params)
        r2 = self._get(url=url, build_url=False, with_auth=False)

        # Get Login
        query_params = {'then':     redir_url}
        url = self._build_url('/login', **query_params)
        r3 = self._get(url=url, build_url=False, with_auth=False)

        # Post Login
        params = {'then':     redir_url,
                  'csrf':     self.session.cookies.get_dict()['csrf'],
                  'username': self._username,
                  'password': self._password}
        r4 = self._post('/login', data=params, with_auth=False)

        # Extract OAuth token from url
        self._token = urlparse.parse_qs(urlparse.urlparse(r4.url).query)['code'][0]

    @logged()
    def logout(self):
        """ Logout user """
        return self._get(url='/console/logout')

    #
    #   Project Section
    #
    @logged()
    def get_project_requests(self):
        """ get list of projects on the system """
        return self._get(url='/oapi/v1/projectrequests')

    @logged()
    def get_projects(self):
        """ gets the projects in the system """
        return self._get(url='/oapi/v1/projects')

    @logged()
    def set_current_namespace(self, namespace):
        """ sets the defined namesapce to be the current one """
        self.namespace = namespace

    @logged()
    def _apply_current_namespace(self, namespace):
        """
        if supplied project name is None then the instance value of project_name is used.
        This is so functions don't have to keep passing around the same project name
        """
        if namespace:
            return namespace
        else:
            return self.namespace

    @logged()
    def _assert_project_exists(self, namespace=None):
        """
        verifies required project exists in system
        """
        namespace = self._apply_current_namespace(namespace)
        for projects in json.loads(self.get_projects().text)['items']:
            if namespace == projects['metadata']['name']:
                return True
        raise AutoAssertionError(a=namespace, b=None, msg='Project Name not found in list of projects')

    @logged()
    def get_project_details(self, namespace=None):
        """ gets project details """
        namespace = self._apply_current_namespace(namespace)

        # Verify project exists
        self._assert_project_exists(namespace)

        return self._get(url='/oapi/v1/projects/{ns}'.format(ns=namespace))

    #
    #   Replication Controller Section
    #
    def get_replicationcontrollers(self, namespace=None):
        """ list or watch objects of kind ReplicationController """
        namespace = self._apply_current_namespace(namespace)
        return self._get(url='/api/v1/namespaces/{ns}/replicationcontrollers'.format(ns=namespace))

    def get_replication_controller_names(self, namespace=None):
        """
        get the names of the replication controllers within a project
        """
        names = []
        repl_controllers = self.get_replicationcontrollers(namespace)
        for item in json.loads(repl_controllers)['items']:
            names.append(item['metadata']['name'])
        return names

    def delete_replicationcontroller(self, namespace, repl_controller_name):
        """ delete the specified replication controller from the project """
        return self._delete(url='/api/v1/namespaces/{ns}/replicationcontrollers/{rc}'.format(ns=namespace,
                                                                                             rc=repl_controller_name))

    #
    #   Pod Section
    #
    def get_pods(self, namespace=None):
        """ Get all pod details in project """
        namespace = self._apply_current_namespace(namespace)
        return self._get(url='/api/v1/namespaces/{ns}/pods'.format(ns=namespace))

    def pod_names(self, namespace=None):
        """
        Get all the pod names from project
        """
        names = []
        for item in json.loads(self.get_pods(namespace).text)['items']:
            names.append(item['metadata']['name'])
        return names

    def get_pod_details(self, pod_name, namespace=None):
        """ Get the details for a specific pod in the project """
        namespace = self._apply_current_namespace(namespace)
        return self._get(url='/api/v1/namespaces/{ns}/pods/{pd}'.format(ns=namespace, pd=pod_name))

    def filter_running_pods_by_name(self, name_filter, namespace=None):
        """
        Gets the names of any running pod whose name contains the text in the name_filter
        """
        namespace = self._apply_current_namespace(namespace)
        pod_names = []
        for pod_name in self.pod_names(namespace):
            if name_filter in pod_name:
                # Ensure pod is running
                assertEqual('Running', self.pod_status(pod_name, namespace=namespace))
                pod_names.append(pod_name)
        return pod_names

    def pod_status(self, pod_name, namespace=None):
        """
        Get the status for the specified pod
        """
        pod_status = json.loads(self.get_pod_details(pod_name, namespace).text)
        return pod_status['status']['phase']

    def pod_env_vars(self, pod_name, namespace=None):
        """
        Get the environment variables configured for the specified pod
        """
        pod_details = json.loads(self.get_pod_details(namespace=namespace, pod_name=pod_name).text)
        return pod_details['spec']['containers'][0]['env']

    def get_pod_environment_variable(self, pod_name, var_name, namespace=None):
        """
        Gets the value of the specified environment variable for a pod
        """
        for env_ in self.pod_env_vars(pod_name, namespace):
            if 'name' not in env_:
                continue
            if env_['name'] == var_name:
                return env_['value']

    def get_pod_logs(self, pod_name, namespace=None):
        """
        Gets the logs for the specified pod
        """
        namespace = self._apply_current_namespace(namespace)
        return self._get(url='/api/v1/namespaces/{ns}/pods/{pd}/log'.format(ns=namespace, pd=pod_name))

    def delete_pod(self, pod_name, namespace=None):
        """ Deletes the specified pod """
        namespace = self._apply_current_namespace(namespace)
        return self._delete(url='/api/v1/namespaces/{ns}/pods/{pd}'.format(ns=namespace, pd=pod_name))

    #
    #   Container Section
    #
    def get_container_status(self, pod_name, namespace=None):
        """
        Gets the status of the container running the specified pod
        """
        namespace = self._apply_current_namespace(namespace)
        pod_status = self.pod_status(pod_name, namespace).text
        return pod_status['status']['containerStatuses']['state'].keys()[0]

    #
    #   ImageStream section
    #
    def get_imagestreams(self, namespace=None):
        """ Gets all the image stream details from specified project """
        namespace = self._apply_current_namespace(namespace)
        return self._get(url='/oapi/v1/namespaces/{ns}/imagestreams'.format(ns=namespace))

    def get_imagestream_name(self, namespace=None):
        """
        Gets all the image stream names for a project
        """
        names = []
        for item in json.loads(self.get_imagestreams(namespace).text)['items']:
            names.append(item['metadata']['name'])
        return names

    def delete_imagestream(self, imagestream_name, namespace=None):
        """ Delete the specified image stream from the project """
        namespace = self._apply_current_namespace(namespace)
        return self._delete(url='/oapi/v1/namespaces/{ns}/imagestreams/{im}'.format(ns=namespace,
                                                                                    im=imagestream_name))

    #
    #   Services Section
    #
    def get_services(self, namespace=None):
        """ Get all the service details for project """
        namespace = self._apply_current_namespace(namespace)
        return self.request(url='/api/v1/namespaces/{ns}/services'.format(ns=namespace))

    def get_services_names(self, namespace=None):
        """
        Gets all the service names from project
        """
        names = []
        for item in json.loads(self.get_services(namespace).text)['items']:
            names.append(item['metadata']['name'])
        return names

    def delete_service_name(self, service_name, namespace=None):
        """ Delete the specified service from the project """
        namespace = self._apply_current_namespace(namespace)
        return self._delete(url='/api/v1/namespaces/{ns}/services/{sn}'.format(ns=namespace, sn=service_name))

    #
    #   Build Configuration Section
    #
    def get_buildconfigs(self, namespace=None):
        """ Get all build configurations from project """
        namespace = self._apply_current_namespace(namespace)
        return self._get(url='/oapi/v1/namespaces/{ns}/buildconfigs'.format(ns=namespace))

    def get_buildconfig_names(self, namespace=None):
        """
        Get all build configuration names from project
        """
        names = []
        for item in json.loads(self.get_buildconfigs(namespace).text)['items']:
            names.append(item['metadata']['name'])
        return names

    def delete_buildconfig(self, buildconfig_name, namespace=None):
        """ Delete the specified build configuration from project """
        return self._delete(url='/oapi/v1/namespaces/{ns}/buildconfigs/{bc}'.format(ns=namespace,
                                                                                    bc=buildconfig_name))

    #
    #   Build Section
    #
    def get_builds(self, namespace=None):
        """ Get all the builds from the project """
        namespace = self._apply_current_namespace(namespace)
        return self._get(url='/oapi/v1/namespaces/{ns}/builds'.format(ns=namespace))

    def get_build_names(self, namespace=None):
        """
        Get the names of all the Builds from the project
        """
        names = []
        for item in json.loads(self.get_builds(namespace).text)['items']:
            names.append(item['metadata']['name'])
        return names

    def get_build_logs(self, build_name, namespace=None):
        """ Get the log for the specified build name """
        namespace = self._apply_current_namespace(namespace)
        return self._get(url='/oapi/v1/namespaces/{ns}/builds/{bn}/log'.format(ns=namespace, bn=build_name))

    def delete_build(self, build_name, namespace=None):
        """ Delete the specified build from the project """
        namespace = self._apply_current_namespace(namespace)
        return self._delete(url='/oapi/v1/namespaces/{ns}/builds/{bn}'.format(ns=namespace, bn=build_name))

    #
    #   Deployment Configuration Section
    def get_deploymentconfigs(self, namespace=None):
        """ Get all the deployment configurations from project """
        namespace = self._apply_current_namespace(namespace)
        return self._get(url='/oapi/v1/namespaces/{ns}/deploymentconfigs'.format(ns=namespace))

    def get_deploymentconfig_names(self, namespace=None):
        """ Get the names of all the deployment configurations from project """
        names = []
        for item in json.loads(self.get_deploymentconfigs(namespace).text)['items']:
            names.append(item['metadata']['name'])
        return names

    def delete_deploymentconfig(self, deploymentconfig_name, namespace=None):
        """ Delete the specified deployment configuration """
        namespace = self._apply_current_namespace(namespace)
        return self._delete(url='/oapi/v1/namespaces/{ns}/builds/{dc}'.format(ns=namespace,
                                                                              dc=deploymentconfig_name))
