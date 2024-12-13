from __future__ import print_function
import os
import argparse
import ConfigParser
import subprocess
import sys
import time
import socket
from core.msxml import XML


class SetupEnvironment():
    """
    The setupEnvironment class provides a configured environment for executing a KeyWord python test
    Given the arguments passed to this script, the script performs the following steps:
    1. Update Configuration ini file C:\MSTestConfig\MWQTPConf.ini
        If provided the following arguments to this script are written to the ini file.
            platform
            tmsserverversion
            testarea
            testsuite
            apiclientversion
            apistyle
            debuglog
    2. Launch EnvSetup
        The EnvSetup executable is launched. This performs several operations:
            i) Additional configuration details are populated.
            ii) The RigStatus script will check the status of key components
            iii) Allow user intervention on configuration details.
    3. Configure SWAPI Client.
        The script Auto_Python\Auto_Utils\GetClientVersion.py will execute. This script:
            i) Extracts SWAPI Client files from build directory on the filer to C:\Clients
            ii) Configures a junction from these files to C:\AutoPythonSWAPI
    4. Configure Environment Variables.
        Updates the environment variables to include
            AUTOPYTHON_TEST_BASEPATH - Contains the base path for all files
            AUTOPYTHON_LOG - Contains the full path to the debug log
            SW_UNIT_TEST_CLIENT - Contains the junction directory for SWAPI Client files
            SW_UNIT_TEST_AUTOLIBS - Contains the full path to the location of our python libraries
            PYTHONPATH - Updated to remove PyCOM references and add SW_UNIT_TEST_AUTOLIBS
            PATH - Updated to remove PyCOM references and add SWAPI Client libraries
    5. Test Execution.
        The file Auto_Python\KeywordTest\test.py is then executed in order to execute a test using
        the defined configuration. The return code of test.py captured, dealt with and then test_config.py
        will exit with same return code in order for ALM script to update test status accordingly.
    """
    def __init__(self, args):
        # Check M drive is mapped
        if not os.path.exists('M:'):
            raise Exception('M: must be mapped to Release directory.')
        self.args = args

        self.config_file, self.config = self.write_new_config_file(args)
        #self.config = ConfigParser.SafeConfigParser()
        # This option makes sure case is preserved when it writes back to the ini file
        self.run_test = True
        self.timestamp = args.timestamp
        #self._update_config(args)
        #self._launch_env_setup()
        self.debug_log = self._get_ini_key('Logging', 'DebugLog')
        self._configure_api_client()
        self._setup_environment_variables(args.TMSServerVersion)

    def get_config_xml_value(self, server, key):

        master_config = XML("M:\MarkitWire_QTP\\EnvSetup\\bin\\Release\\config.xml")

        mappings = {
            "Database": "//database[../description='{s}']".format(s=server),
            "DBVer": "//databaseVersion[../description='{s}']".format(s=server),
            "TMSServer": "//tmsServer[../description='{s}']".format(s=server),
            "TMSServerPort": "//tmsServerPort[../description='{s}']".format(s=server),
            "ThinApiServer": "//thinApiServer[../description='{s}']".format(s=server),
            "ThinApiServerPort": "//thinApiServerPort[../description='{s}']".format(s=server),
            "WebServer": "//webServer[../description='{s}']".format(s=server),
            "OpsServer": "//opsServer[../description='{s}']".format(s=server),
            "DTCCServer": "//dtccServer[../description='{s}']".format(s=server),
            "DSMServer": "//dsmServer[../description='{s}']".format(s=server),
            "NCMServer": "//ncmServer[../description='{s}']".format(s=server),
            "MtmServer": "//mtmServer[../description='{s}']".format(s=server),
            "TCWebServer": "//tcwebServer[../description='{s}']".format(s=server),
            "TMSTunnelServer": "//tmsTunnelServer[../description='{s}']".format(s=server),
            "TunnelCert": "//tunnelCert[../description='{s}']".format(s=server),
            "TMSTunnelCertIniFile": "//tunnelCertIni[../description='{s}']".format(s=server),
            "PerforceBranch": "//perforceBranch[../description='{s}']".format(s=server),
            "IsCustomerFacing": "//isCustomerFacing[../description='{s}']".format(s=server),
            "gateway": "//gateway[../description='{s}']".format(s=server),
            "gatewayEquity": "//gatewayEquity[../description='{s}']".format(s=server),
            "PasswordResetURL": "//passwordReset[../description='{s}']".format(s=server),
            "RigMgrID": "//rigMgrID[../description='{s}']".format(s=server)
        }

        value = master_config.get_value(mappings[key])

        if value and value.lower() == 'true':
            return '1'
        elif value and value.lower() == 'false':
            return '0'
        else:
            return value

    def write_new_config_file(self, args):
        """
            returns the mapping dictionary of the xpaths for config update
        """

        config_filepath = os.path.join(os.environ["TEMP"], "config_" + str(time.time()).replace('.', '_') + '.ini')

        host_name = socket.gethostname()

        #cfgfile = open(config_filepath, 'w')

        Config = ConfigParser.ConfigParser()

        Config.add_section('Logging')
        Config.set('Logging', 'DbgLogFilename', "{s}_QTPDebugLog.txt".format(s=host_name))
        Config.set('Logging', 'DbgLogPath', "\\\\lon7netappdv01-cifs2\\robots\\Logs\\{s}\\QTPLogs\\".format(s=host_name))
        Config.set('Logging', 'DBGWriteMethod', "append")
        Config.set('Logging', 'timestamp', args.timestamp)
        Config.set('Logging', 'DebugLog', args.DebugLog)

        Config.add_section('Server')
        Config.set("Server", "Platform", args.Platform)
        Config.set("Server", "TMSServerVersion", args.TMSServerVersion)
        Config.set("Server", "Database", self.get_config_xml_value(args.Platform, "Database"))
        Config.set("Server", "DBVer", self.get_config_xml_value(args.Platform, "DBVer"))
        Config.set("Server", "TMSServer", self.get_config_xml_value(args.Platform, "TMSServer"))
        Config.set("Server", "TMSServerPort", self.get_config_xml_value(args.Platform, "TMSServerPort"))
        Config.set("Server", "WebServer", self.get_config_xml_value(args.Platform, "WebServer"))
        Config.set("Server", "TMSTunnelServer", self.get_config_xml_value(args.Platform, "TMSTunnelServer"))
        Config.set("Server", "TunnelCert", self.get_config_xml_value(args.Platform, "TunnelCert"))
        Config.set("Server", "PerforceBranch", self.get_config_xml_value(args.Platform, "PerforceBranch"))
        Config.set("Server", "TMSTunnelCertIniFile", self.get_config_xml_value(args.Platform, "TMSTunnelCertIniFile"))
        Config.set("Server", "IsCustomerFacing", self.get_config_xml_value(args.Platform, "IsCustomerFacing"))
        Config.set("Server", "gateway", self.get_config_xml_value(args.Platform, "gateway"))
        Config.set("Server", "gatewayEquity", self.get_config_xml_value(args.Platform, "gatewayEquity"))
        Config.set("Server", "MtmServer", self.get_config_xml_value(args.Platform, "MtmServer"))
        Config.set("Server", "DSMServer", self.get_config_xml_value(args.Platform, "DSMServer"))
        Config.set("Server", "NCMServer", self.get_config_xml_value(args.Platform, "NCMServer"))
        Config.set("Server", "DTCCServer", self.get_config_xml_value(args.Platform, "DTCCServer"))
        Config.set("Server", "PasswordResetURL", self.get_config_xml_value(args.Platform, "PasswordResetURL"))
        Config.set("Server", "ThinApiServer", self.get_config_xml_value(args.Platform, "ThinApiServer"))
        Config.set("Server", "ThinApiServerPort", self.get_config_xml_value(args.Platform, "ThinApiServerPort"))
        Config.set("Server", "TCWebServer", self.get_config_xml_value(args.Platform, "TCWebServer"))
        Config.set("Server", "OpsServer", self.get_config_xml_value(args.Platform, "OpsServer"))
        Config.set("Server", "RigMgrID", self.get_config_xml_value(args.Platform, "RigMgrID"))


        Config.add_section('Client')
        Config.set("Client", "APIClientVersion", args.APIClientVersion)
        Config.set("Client", "APIStyle", args.APIStyle)
        Config.set("Client", "APIClientBasePath", "C:\Clients")
        Config.set("Client", "APIClientBits", "32")
        Config.set("Client", "ForcePyCOMRefresh", '0')

        Config.add_section('TestData')
        Config.set("TestData", "TestArea", args.TestArea)
        Config.set("TestData", "BasePath", "M:\\MarkitWire_QTP\\" if args.TestArea == "Release" else "N:\\perforce\\testing\\MarkitWire_QTP\\")
        Config.set("TestData", "TestSuite", args.TestSuite)
        Config.set("TestData", "PCName", host_name)

        Config.add_section("Options")
        Config.set("Options", "TestNotifications", '1')
        Config.set("Options", "ValidateSWXML", '1')
        Config.set("Options", "ForceKillClients", '1')
        Config.set("Options", "RunTest", '1')
        Config.set("Options", "CompareSWXML", '1')
        Config.set("Options", "SetPermissions", '0')
        Config.set("Options", "PurgeDeals", '0')
        Config.set("Options", "BreakOnException", '0')
        Config.set("Options", "Legacy", args.Legacy)

        class EqualsSpaceRemover:
            """ Override the write method of the file object returned by open so it doesn't have spaces around "=". """

            def __init__(self, new_output_file):
                self.output_file = new_output_file

            def write(self, text):
                self.output_file.write(text.replace(" = ", "=").replace('\n', '\r\n').replace("None", ""))

        with open(config_filepath, 'wb') as config_f:
            Config.write(EqualsSpaceRemover(config_f))
        self.config = Config

        return config_filepath, Config

    def _get_ini_key(self, section, key):
        self.config.read(self.config_file)
        return self.config.get(section, key)


    def _setup_environment_variables(self, tms_server_version):
        """
        Configure key environment variables
        """


        if not self.run_test:
            return

        self.base_path = self._get_ini_key('TestData', 'BasePath')
        os.environ['AUTOPYTHON_TEST_BASEPATH'] = self.base_path

        os.environ['AUTOPYTHON_LOG'] = self.debug_log
        os.environ['AUTOPYTHON_TIMESTAMP'] = self.timestamp

        # Client area variables
        os.environ['SW_UNIT_TEST_CLIENT'] = r'C:\PyCOM'

        # Directory to our python libraries
        os.environ['SW_UNIT_TEST_AUTOLIBS'] = os.path.join(self.base_path,
                                                           'Auto_Python',
                                                           'KeywordTest')

        # Directory to dev python libraries
        os.environ['SW_UNIT_TEST_SRCROOT'] = os.path.join(self.base_path,
                                                          'Auto_Python',
                                                          'Auto_Libs')
        os.environ['SW_UNIT_TEST_INIROOT'] = os.path.join(self.base_path,
                                                          'Auto_Python',
                                                          'Auto_Utils')
        dev_branches = {
            '13.2.3': 'dev132cpatch',
            '13.2.4': 'dev132dpatch',
            '13.2.5': 'dev132epatch',
            '14.0': 'dev140patch',
            '14.0.1': 'dev140apatch',
            '14.1': 'dev',
            '14.1.1': 'dev141apatch',
            '14.1.2':'dev',
            '14.1.3':'dev141cpatch',
            '14.2':'dev142patch',
            '14.2.1':'dev142apatch',
            '14.2.2':'dev142bpatch',
            '15.0':'dev150patch',
            '15.1':'dev151patch',
            '15.0.1':'dev150apatch',
            '15.2':'dev',
            '15.1.1':'dev151apatch',
			'15.2.1':'dev152apatch',
			'15.2.2':'dev152bpatch',
			'16.0':'dev160patch',
			'16.0.1':'dev160apatch',
			'16.0.2':'dev160bpatch',
			'16.1':'dev161patch',
			'16.2':'dev',
			'16.1.1':'dev161apatch',
			'17.0':'dev170patch',
			'16.2':'dev162patch',
			'16.2.1':'dev162apatch',
			'16.2.2':'dev162bpatch',
			'17.1':'dev171patch',
			'17.0.2':'dev170bpatch',
			'17.2':'dev',
			'17.1.1':'dev171apatch',
            '17.2.1':'dev',
			'18.0':'dev180patch',
            '18.0.1':'dev',
            '18.1':'dev181patch',
            '18.1.1':'dev',           
            '18.0.2':'dev',
            '18.2':'dev',  
            '19.0':'dev',            
            '18.2.1':'dev',
            '18.2.2':'dev',
            '19.1':'dev', 
            '19.0.1':'dev'            


			
			
        }
        assert tms_server_version in dev_branches, 'tms_server_version not found: ' + tms_server_version
        py_srcroot_path = os.path.join('M:\\', dev_branches[tms_server_version], 'py_srcroot')
        print(py_srcroot_path)

        # Add directories to PYTHONPATH
        os.environ['PYTHONPATH'] = self._remove_pycom_paths(os.environ['PYTHONPATH'])
        os.environ['PYTHONPATH'] = os.pathsep.join([os.getenv('PYTHONPATH'),
                                                    os.environ['SW_UNIT_TEST_AUTOLIBS'],
                                                    os.path.join(os.environ['SW_UNIT_TEST_SRCROOT'],
                                                                 'py_srcroot'),
                                                    os.path.join(os.environ['SW_UNIT_TEST_CLIENT'],
                                                                 'bin'),
                                                    py_srcroot_path])

        # Add Directories to PATH
        os.environ['PATH'] = self._remove_pycom_paths(os.environ['PATH'])
        os.environ['PATH'] = os.pathsep.join([os.getenv('PATH'),
                                              os.path.join(os.environ['SW_UNIT_TEST_CLIENT'],
                                                           'lib')])
        os.environ['SW_PYREST_VERBOSE'] = "2"

    def _remove_pycom_paths(self, path):
        """
        Removes PyCOM references from specified path list.
        This is so python doesnt use libraries under PyCOM.
        """
        result = ''
        for x in path.split(';'):
            if not 'PYCOM' in x.upper():
                result = os.pathsep.join([result, x])
        return ''.join(result)

    def _configure_api_client(self):
        """
        Call the GetClientVersion.py script to collate SWAPI Client files in local directory
        and setup junction to C:\AutoPythonSWAPI
        """
        if not self.run_test:
            return

        api_version = self._get_ini_key('Client', 'APIClientVersion')
        api_style = self._get_ini_key('Client', 'APIStyle')
        api_style = 'FAT' if api_style == 'Standard' else 'THIN'
        if self._get_ini_key('Client', 'ForcePyCOMRefresh') == '1':
            force_refresh = 'True'
        else:
            force_refresh = 'False'
        script_file = os.path.join(r'M:\MarkitWire_QTP', 'SupportApps', 'GetClientFiles', 'GetClientVersion.py')
        args_list = ['C:\Python27\Python.exe', script_file,
                     '--sw_version', api_version,
                     '--bits', '32',
                     '--loc', 'C:\Clients',
                     '--type', 'API',
                     '--redo', force_refresh,
                     '--logFile', self.debug_log,
                     '--style', api_style]
        try:
            subprocess.check_output(args_list)
        except Exception as e:
            import requests, json
            test_info = self.args.TestSuite.split("#")
            test_name = test_info[0].replace("[QCProcess]", "")
            process_sheet = test_info[1]
            testrun_id = os.getenv("TEST_RUN_ID", "NotKnown")
            debug_log = self.args.DebugLog
            test_result = {"testresult":{"testrun_id": testrun_id, "test_path": process_sheet, "test_name": test_name,
                                         "test_log_file": debug_log, "result": "Failed", "hostname": socket.gethostname(),
                                         "reason": "GetClientVersion.py failed: {er}".format(er=str(e))}
                            }
            response = requests.post("https://esqa07.mdevlab.com/mw_qa_test_result/_doc/",
                                     data=json.dumps(test_result))
            raise

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        pass


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--Platform', default=None, help='Value for [Server]platform')
    parser.add_argument('--TMSServerVersion', default=None, help='Value for [Server]tmsserverversion')
    parser.add_argument('--TestArea', default=None, choices=['LocalC', 'LocalN', 'Release'],
                        help='Value for [TestData]testarea')
    parser.add_argument('--TestSuite', default=None, help='Value for [TestData]testsuite')
    parser.add_argument('--APIClientVersion', default=None, help='Value for [Client]apiclientversion')
    parser.add_argument('--APIStyle', default='Standard', help='Value for [Client]apistyle')
    parser.add_argument('--DebugLog', default=r'C:\MSTestConfig\test_config.log', help='Full path to the debug log')
    parser.add_argument('--timestamp', default=None, help='timestamp_for_logs')
    parser.add_argument('--Legacy', default=False)

    args = parser.parse_args()

    with SetupEnvironment(args) as se:
        try:
            if not se.run_test:
                raise Exception('Runtest = 0. Not running the test.')

            ret = 0  # if test passes it returns nothing so set to pass
            os.environ["CONFIG_FILE"] = se.config_file
            sp_args = (r'C:\Python27\python.exe', os.path.join(se.base_path,
                                                               'Auto_Python',
                                                               'KeywordTest',
                                                               'markitwire',
                                                               'mw_test.py'))
            subprocess.check_output(sp_args, shell=True)
        except subprocess.CalledProcessError as e:
            ret = e.returncode
        except Exception, e:
            with open(se.debug_log, 'a') as f:
                print(str(e), file=f)
            ret = 101
        finally:
            with open(se.debug_log, 'a') as f:
                print('Test return code: {}'.format(ret), file=f)
            sys.exit(ret)

