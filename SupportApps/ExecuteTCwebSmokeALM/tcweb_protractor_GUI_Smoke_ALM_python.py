# Python script to run Protractor GUI Smoke
import win32com.client
import pythoncom
import os
import subprocess
import socket
import traceback
from time import gmtime, strftime
import time
import unittest

def connect_to_alm():
    alm = win32com.client.Dispatch("TDApiOle80.TDConnection")
    alm.InitConnectionEx("http://alm:8080/qcbin")
    alm.Login("apurv.gupta", "")
    alm.Connect("MARKITSERV", "MarkitWire")
    return alm


def tc_web_url_from_alias(alias):
    urls = {
        'DR': 'https://mw.dr.markit.com',
        'DR2': 'https://mw.dr.markit.com',
        'UAT1': 'https://mw.uat.markit.com',
        'Pre-Prod': 'https://mw.dr.markit.com',
        'TestProd1': 'https://mw.dr.markit.com/',
        'Training': 'https://mw.training.markit.com',
        'T&H Rig 1': 'https://tcwebvip01.mserv.local',
        'T&H Rig 2': 'https://tcwebvip02.mserv.local',
        'T&H Rig 5': 'https://tcwebvip05.mserv.local',
        'T&H Rig 6': 'https://tcwebvip06.mserv.local',
        'T&H Rig 4': 'https://tcwebvip04.mserv.local',
        'T&H Rig 11': 'https://tcwebvip11.mserv.local',
        'T&H Rig 3': 'https://tcwebvip03.mserv.local',
        'T&H Rig 9': 'https://tcwebvip09.mserv.local',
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
        'Release': 'M:\\'
    }
    assert qtp_area in paths, 'MWQTPArea value "{q}" was not recognised'.format(q=qtp_area)
    return paths[qtp_area]


def branch_from_server_version(server_version):
    branches = {
        #'13.1.1': 'dev131bpatch',
        #'13.1.2': 'dev',
       # '13.2': 'dev',
        #'13.2.4': 'dev',
        #'13.3': 'dev',
        #'13.2.3': 'dev132dpatch',
        #'14.0.1': 'dev140apatch',
    }
    #assert server_version in branches, 'MWMajorVersion "{v}" was not recognised'.format(v=server_version)
    return 'dev'

def Test_Main(Debug, CurrentTestSet, CurrentTSTest, CurrentRun):
  CurrentTestSet.AutoPost = True
  try:
   # Create a log file for the test and add the log file name to the test log
       host = socket.gethostname()
       timestamp = strftime("%d-%m-%Y_%I.%M.%S", gmtime())
       log_path = r'\\lnp6fas001dv01-cifs2\robots\Logs\{0}\AutoPythonLogs'.format(host)
       log_file = r'{timestamp}_{host}_TCWebTest_UI.log'.format(timestamp=timestamp, host=host)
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

       # Fetching branch and URL
       branch = branch_from_server_version(mw_version)
       url = tc_web_url_from_alias(mw_environment)

       # Checking above conditions are passing
       TDHelper.AddStepToRun("Environment", mw_environment, 0, 0, "Passed")
       TDHelper.AddStepToRun("Version", mw_version, 0, 0, "Passed")
       TDHelper.AddStepToRun("Branch", branch, 0, 0, "Passed")
       TDHelper.AddStepToRun("URL", url, 0, 0, "Passed")



       qtp_area = CurrentTSTest.Field("TC_USER_11")
       filepath = path_from_qtp_area(qtp_area)
       filename = CurrentTSTest.Field("TC_USER_19")
       TDHelper.AddStepToRun("file path", filepath, 0, 0, "Passed")
       test_file = os.path.join(filepath, branch, 'tcweb_test', filename)

       tcweb_path = os.path.join(filepath, branch, 'tcweb_test', filename)

       TDHelper.AddStepToRun("Full test path", test_file, 0, 0, "Passed")
       TDHelper.AddStepToRun("Full tcweb path", tcweb_path, 0, 0, "Passed")

       # Asserting a smoke conf file
       assert os.path.isfile(test_file), 'TC-web Smoke Test {t} does not exist'.format(t=test_file)
       # Sleep time to start the Selenium Webdriver Server
       time.sleep(5)
       try:
           url=str(url)
           paramsUrl= '--params.url='+url
           TDOutput.Print(paramsUrl)
           TDOutput.Print("Starting Protractor GUI Automation")
           command = ['protractor', test_file, paramsUrl]
           #exceute Protractor test
           # If running the subprocess results in an error, capture the exception and put it in the log
           result = subprocess.check_output(command,shell=True,stderr=subprocess.STDOUT)

           #asserting there are no failures, otherwise fail the smoke
           assert '0 failures' in result
           assert 'passed'in result

           # assert if no specs are provided
           nospecs = "No specs found"
           assert nospecs not in result
           # Adding the step in GUI Automation Check after assertions
           TDHelper.AddStepToRun("GUI Automation", "Run Protractor", 0, 0, "Passed")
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
      with open(log_file, 'wt') as f:
           f.write(e)