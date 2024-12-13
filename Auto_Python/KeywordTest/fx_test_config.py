from __future__ import print_function
import os
import argparse
import ConfigParser
import subprocess
import shutil
import sys
import time

class SetupEnvironment():
    """
    The setupEnvironment class provides a configured environment for executing a KeyWord test
    """
    def __init__(self, args):
        # Check M drive is mapped
        if not os.path.exists('M:'):
            raise Exception(r'M: must be mapped to the QTPEnv directory.')

        self.config_file = os.path.join(r'C:\MSTestConfig', 'FXConf.ini')

        self.config = ConfigParser.SafeConfigParser()
        self.config.optionxform = str
        self.run_test = True

        self._update_config(args)
        self._launch_env_setup()
        self._setup_environment_variables()

    def _update_config(self, args):
        """
        Update the C:\MSTestConfig\FXConf.ini file with provided arguments.
        """
        class EqualsSpaceRemover:
            """ Override the write method of the file object returned by open so it doesn't have spaces around "=". """

            def __init__(self, new_output_file):
                self.output_file = new_output_file

            def write(self, text):
                self.output_file.write(text.replace(" = ", "="))

        #                        argument name      ini key         ini section
        config_section_names = [['platform',        'Platform',     'Server'],
                                ['fxservice',       'FXService',    'Server'],
                                ['serverversion',   'ServerVersion','Server'],
                                ['testarea',        'TestArea',     'TestData'],
                                ['testsuite',       'TestSuite',    'TestData'],
                                ['debuglog',        'debuglog',     'Logging']]

        with open(self.config_file, 'a+') as f:
            pass
        args = vars(args)
        self.config.read(self.config_file)
        for key, value in args.iteritems():
            if value is not None:
                for arg_name, ini_key, ini_section in config_section_names:
                    if arg_name == key:
                        try:
                            self.config.add_section(ini_section)
                        except ConfigParser.DuplicateSectionError:
                            pass
                        self.config.set(ini_section, ini_key, value)
                        break
        with open(self.config_file, 'w') as config_f:
            self.config.write(EqualsSpaceRemover(config_f))

    def _launch_env_setup(self):
        """
        Launch EnvSetup after copying files from P4 dir to C:\MSTestConfig.
        This will force a refresh of other values in the ini file.
        """
        #self._copy_env_setup()

        run_env_setup = os.path.join(r'M:\MarkitWire_QTP', 'FXEnvSetup', 'bin', 'Release', 'FXEnvSetup.exe')
        subprocess.call([run_env_setup])

        self.debug_log = self._get_ini_key('Logging', 'debuglog')
        if self._get_ini_key('Options', 'RunTest') == '0':
            self.run_test = False

    def _get_ini_key(self, section, key):
        self.config.read(self.config_file)
        return self.config.get(section, key)

    def _setup_environment_variables(self):
        """
        Configure key environment variables
        """
        self.base_path = self._get_ini_key('TestData', 'BasePath')
        os.environ['AUTOPYTHON_TEST_BASEPATH'] = self.base_path

        os.environ['AUTOPYTHON_LOG'] = self.debug_log

        # Directory to our python libraries
        os.environ['SW_UNIT_TEST_AUTOLIBS'] = os.path.join(self.base_path,
                                                           'Auto_Python',
                                                           'KeywordTest')

        # Add directories to PYTHONPATH
        os.environ['PYTHONPATH'] = self._remove_pycom_paths(os.environ['PYTHONPATH'])
        os.environ['PYTHONPATH'] = os.pathsep.join([os.getenv('PYTHONPATH'), os.environ['SW_UNIT_TEST_AUTOLIBS']])

        # Add Directories to PATH
        os.environ['PATH'] = self._remove_pycom_paths(os.environ['PATH'])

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

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        pass


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--platform', default=None, help='Value for [Server]platform')
    parser.add_argument('--fxservice', default=None, help='Value for [Server]fxservice')
    parser.add_argument('--serverversion', default=None, help='Value for [Server]ServerVersion')
    parser.add_argument('--testarea', default=None, choices=['LocalC', 'LocalN', 'Release'],
                        help='Value for [TestData]testarea')
    parser.add_argument('--testsuite', default=None, help='Value for [TestData]testsuite')
    parser.add_argument('--debuglog', default=r'C:\MSTestConfig\fx_test_config.log', help='Full path to the debug log')

    args = parser.parse_args()

    with SetupEnvironment(args) as se:
        try:
            if se.run_test:
                ret = 0  # if test passes it returns nothing so set to pass
                sp_args = (r'C:\Python27\python.exe', os.path.join(se.base_path, 'Auto_Python', 'KeywordTest', 'fx',
                                                                   'fx_test.py'))
                subprocess.check_output(sp_args, shell=True)
            else:
                ret = -1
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
