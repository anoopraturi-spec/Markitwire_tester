import sys
import os
import shutil
from socket  import gethostname
from time import sleep
from subprocess import check_output
from datetime import datetime
import redis
from com_mw.logs import Logger
from com_mw.utils import load_csv_as_dictionary
from redis_queue.client import RedisQueueClient

VM_Mapping_File = os.path.join(r"M:\MarkitWire_QTP\SupportFiles", "VM_Mappings", "queues.csv")


class ExecuteMWTests(object):

    def __init__(self, queue_name):
        self.log = Logger().get_logger()
        self.queue_name = queue_name
        self.redis_queue = RedisQueueClient(queue_name=self.queue_name)
        self.timestamp = datetime.utcnow().isoformat().replace("T", "_").replace(":", ".")

    def get_debug_log_file_path(self, timestamp):
        output_dir = r"\\lnp6fas001dv01-cifs2\robots\Logs\{sPCName}\AutoPythonLogs".format(sPCName=gethostname())
        dbg_filename = timestamp + '_KeywordTest_DebugLog.txt'
        return output_dir + "\\" + dbg_filename

    def get_executionrequest(self):
        while True:
            self.log.debug("Getting test set from Redis queue: {q}".format(q=self.queue_name))
            msg = self.redis_queue.get_msg_from_queue()
            self.log.info("Got testset: {m}".format(m=msg))
            if msg:
                return msg
            else:
                self.log.info("sleeping for 5 sec ... ")
                sleep(5)

    def run_tests(self):
        while True:
            try:
                self.redis_queue.make_connection()
                test_set = self.get_executionrequest()
                os.environ["TEST_RUN_ID"] = test_set["testrun_id"]
                os.environ["LABELS_ORIGINATOR"] = test_set["labels_originator"] if "labels_originator" in test_set else ""
                os.environ["LABELS_TYPE"] = test_set["labels_type"] if "labels_type" in test_set else ""
                os.environ["QUEUE"] = test_set["queue"] if "queue" in test_set else ""
                os.environ["PYTHONPATH"] = "M:\MarkitWire_QTP\Auto_Python\KeywordTest;M:\dev\py_srcroot;{p}".format(p=os.environ["PYTHONPATH"])
                self.log.info("*****************************************************************")
                self.log.info("Executing Test Suite: {t}".format(t=test_set))
                #Trigger the test execution
                script_file = r"M:\MarkitWire_QTP\Auto_Python\KeywordTest\run_test.py"
                timestamp = datetime.utcnow().isoformat().replace("T", "_").replace(":", ".")
                args_list = ['C:\Python27\Python.exe', script_file,
                             '--Platform', test_set["platform"],
                             '--TMSServerVersion', test_set["tmsServerVersion"],
                             '--TestArea', test_set["testArea"],
                             '--TestSuite', test_set["testsuite"],
                             '--APIClientVersion', test_set["apiClientVersion"],
                             '--APIStyle', test_set["apiStyle"],
                             '--DebugLog', self.get_debug_log_file_path(timestamp),
                             '--timestamp', timestamp,
                             '--Legacy', test_set["legacy_value"] if "legacy_value" in test_set else "False"]
                check_output(args_list, shell=True)
            except:
                self.log.debug("Swallowing exception")
                self.log.error(sys.exc_info())


if __name__ == "__main__":

    os.environ["QA_LOCAL_EXECUTION"] = "True"
    os.environ["KUBERNETES_NAMESPACE"] = "qa-infra"

    queues_mapping = load_csv_as_dictionary(VM_Mapping_File)

    hostname = gethostname()

    if hostname not in queues_mapping.keys():
        raise Exception("Hostname {h} not present in queues.csv file, please add the entry.".format(h=hostname))

    runner = ExecuteMWTests(queue_name=queues_mapping[hostname])
    runner.run_tests()
