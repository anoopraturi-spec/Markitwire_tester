# //depot/testing/MarkitWire_QTP/SupportApps/ExecutePyAPITest/ExecutePyrestTestUsingPythonScript.py
import win32com.client
import pythoncom
import os
import subprocess
import socket
import traceback
from time import gmtime, strftime


def connect_to_alm():
    alm = win32com.client.Dispatch("TDApiOle80.TDConnection")
    alm.InitConnectionEx("http://alm:8080/qcbin")
    alm.Login("peter.lockwood2", "")
    alm.Connect("MARKITSERV", "MarkitWire")
    return alm


def tc_web_url_from_alias(alias):
    urls = {
        'UAT1': 'https://mw.uat.markit.com',
        'T&H Rig 1': 'https://tcwebvip01',
        'T&H Rig 2': 'https://tcwebvip02',
        'T&H Rig 5': 'https://tcwebvip05',
        'T&H Rig 4': 'https://tcwebvip04',
        'T&H Rig 6': 'https://tcwebvip06',
        'T&H Rig 3': 'https://tcwebvip03',
        'T&H Rig 11': 'https://tcwebvip11',
        'T&H Rig 9': 'https://tcwebvip09',
        'Training': 'https://mw.training.markit.com',
        'DR2': 'https://mw.dr.markit.com',
        'Pre-Prod': 'https://mw.dr.markit.com',
        'TestProd1': 'https://mw.dr.markit.com/',
        'Dev Overnight Build': 'http://ms00663.mserv.local:9050',
        'Production': 'https://mw.markit.com',
        'Production TC Web External 1': 'https://mw.ext1.markit.com',
        'Production TC Web External 2': 'https://mw.ext2.markit.com',
        'Production TC Web External 3': 'https://mw.ext3.markit.com'

    }
    assert alias in urls, 'MWEnvironment {a} was not recognised'.format(a=alias)
    return urls[alias]


def path_from_qtp_area(qtp_area):
    paths = {
        'LocalC': r'C:\Perforce',
        'LocalN': r'N:\Perforce',
        'Release': r'\\filerc-hbx\ukrobot\testing\DevelopmentTests',
    }
    assert qtp_area in paths, 'MWQTPArea value "{q}" was not recognised'.format(q=qtp_area)
    return paths[qtp_area]


def branch_from_server_version(server_version):
    branches = {
        '13.1.1': 'dev',
        '13.1.2': 'dev132bpatch',
        '13.2': 'dev',
        '13.2.4': 'dev',
        '13.3': 'dev',
        '13.2.3': 'dev132dpatch',
        '14.0.1': 'dev140apatch',
        '14.1': 'dev141patch',
        '14.1.1': 'dev141apatch',
        '14.2': 'dev'
        '14.1.3': 'dev'

    }
    assert server_version in branches, 'MWMajorVersion "{v}" was not recognised'.format(v=server_version)
    return branches[server_version]


def Test_Main(Debug, CurrentTestSet, CurrentTSTest, CurrentRun):
  CurrentTestSet.AutoPost = True
  try:
    # Create a log file for the test and add the log file name to the test log
    host = socket.gethostname()
    timestamp = strftime("%d-%m-%Y_%I.%M.%S", gmtime())
    log_path = r'\\lon7netappdv01-cifs2\\robots\Logs\{0}\AutoPythonLogs'.format(host)
    log_file = r'{timestamp}_{host}_TCWebTest.log'.format(timestamp=timestamp, host=host)
    log_file = os.path.join(log_path, log_file)

    TDHelper.AddStepToRun("Log", log_file, 0, 0, "Passed")

    cy_assign_rcyc = CurrentTestSet.Field("CY_ASSIGN_RCYC").ID

    alm = connect_to_alm()

    release_folder_factory = alm.ReleaseFolderFactory.Item(cy_assign_rcyc)
    release_factory = release_folder_factory.ReleaseFactory

    cycle = alm.CycleFactory.Item(cy_assign_rcyc)
    cycle_parent_id = cycle.Field("RCYC_PARENT_ID")

    mw_environment = release_factory.Item(cycle_parent_id).Field("REL_USER_02")
    mw_version = release_factory.Item(cycle_parent_id).Field("REL_USER_01")
    branch = branch_from_server_version(mw_version)
    url = tc_web_url_from_alias(mw_environment)

    TDHelper.AddStepToRun("Environment", mw_environment, 0, 0, "Passed")
    TDHelper.AddStepToRun("Version", mw_version, 0, 0, "Passed")
    TDHelper.AddStepToRun("Branch", branch, 0, 0, "Passed")
    TDHelper.AddStepToRun("URL", url, 0, 0, "Passed")

    os.environ['SW_PYREST_SERVER'] = url
    os.environ['SW_PYREST_VERBOSE'] = '2'

    qtp_area = CurrentTSTest.Field("TC_USER_11")
    filepath = path_from_qtp_area(qtp_area)
    filename = CurrentTSTest.Field("TC_USER_19")
    test_file = os.path.join(filepath, branch, filename)

    py_srcroot_path = os.path.join(filepath, branch, 'py_srcroot')

    if py_srcroot_path not in os.environ['PYTHONPATH']:
        os.environ['PYTHONPATH'] += ';{p}'.format(p=py_srcroot_path)

    TDHelper.AddStepToRun("PYTHONPATH", os.environ['PYTHONPATH'], 0, 0, "Passed")
    TDHelper.AddStepToRun("Full test path", test_file, 0, 0, "Passed")

    assert os.path.isfile(test_file), 'MWPythonTest {t} does not exist'.format(t=test_file)

    try:
        result = subprocess.check_output([r'C:\Python27\Python.exe', test_file],
                                         shell=True,
                                         stderr=subprocess.STDOUT)
    # If running the subprocess results in an error, capture the exception and put it in the log
    except subprocess.CalledProcessError as e:
        with open(log_file, 'wt') as f:
             f.write(e.output)
        raise
    # Otherwise put the output of the subprocess in the log
    with open(log_file, 'wt') as f:
        f.write(result)

  # catch any unhandled exceptions and print them in the log
  except Exception as e:
      TDHelper.AddStepToRun("Exception", traceback.format_exc(), 0, 0, "Failed")
      CurrentRun.Status = "Failed"
      CurrentTSTest.Status = "Failed"