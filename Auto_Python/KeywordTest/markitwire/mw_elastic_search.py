import json
import os
import traceback
from datetime import datetime
from core.logs import Logger
from core.elastic_search import ElasticSearchClient


class ESCommunicationException(Exception):
    pass


class MWElasticSearch(object):
    """
        Class for MW elastic search operations
    """

    def __init__(self, parameters):
        self.parameters = parameters
        self.es_client = ElasticSearchClient(host="https://esqa07.mdevlab.com:443/")
        self.log = Logger().get_logger()

    def add_additional_details_and_push_to_es(self):
        """
            It adds some additional details to the results JSON and push to Elastic Search
        """
        test_end = datetime.utcnow().isoformat()
        test_start = self.parameters.get_parameter("json_result")['testresult']['test_start']
        self.parameters.get_parameter("json_result")['testresult']['test_end'] = test_end

        t1 = datetime.strptime((test_end.split('T')[1]), '%H:%M:%S.%f')
        t2 = datetime.strptime((test_start.split('T')[1]), '%H:%M:%S.%f')

        self.parameters.get_parameter("json_result")['testresult']['time_taken'] = str(t1 - t2)

        if "LABELS_ORIGINATOR" in os.environ:
            self.parameters.get_parameter("json_result")['testresult']['labels_originator'] = os.environ[
                "LABELS_ORIGINATOR"]
        else:
            self.parameters.get_parameter("json_result")['testresult']['labels_originator'] = ""

        if "LABELS_TYPE" in os.environ:
            self.parameters.get_parameter("json_result")['testresult']['labels_type'] = os.environ["LABELS_TYPE"]
        else:
            self.parameters.get_parameter("json_result")['testresult']['labels_type'] = ""
        if "QUEUE" in os.environ:
            self.parameters.get_parameter("json_result")['testresult']['queue'] = os.environ["QUEUE"]
        else:
            self.parameters.get_parameter("json_result")['testresult']['queue'] = ""
        if "APIClientVersion" in os.environ:
            self.parameters.get_parameter("json_result")['testresult']['apiClientVersion'] = os.environ[
                "APIClientVersion"]
        else:
            self.parameters.get_parameter("json_result")['testresult']['apiClientVersion'] = ""

        # the ES mappings of attributes fields have 's' at the end
        self.update_json_attribute_keys()

        debug_file_path = self.parameters.get_parameter('debuglog')

        json_file_path = debug_file_path.replace('DebugLog', 'JsonLog')

        with open(json_file_path, 'wb+') as f:

            json.dump(self.parameters.get_parameter("json_result"), f)

        self.log.info('The elastic search json result file path is:' + json_file_path)

        if self.parameters.get_parameter("ES_PUBLISH") == "TRUE":
            self.publish_result_to_es()
        else:
            self.log.info("Not publishing results to ES as global variable ES_PUBLISH is not TRUE")

    def update_json_attribute_keys(self):
        """
            Updates the keys of the attribute fields before pushing to ES
        """
        attributes = self.parameters.get_parameter("json_result")['testresult']['attributes']
        attributes = {key + "s": value for key, value in attributes.iteritems()}
        self.parameters.get_parameter("json_result")['testresult']['attributes'] = attributes

    def publish_result_to_es(self):
        """
            Responsible to publish the results JSON in elastic search instance
        """

        print
        'AR - Isnide Publish to ES'
        test_area = self.parameters.get_parameter("json_result")["testresult"]["test_area"]

        if test_area.lower() != "release":
            self.log.info("Not publishing result to elastic search as test area is {t}".format(t=test_area))
            return

        # query = self.get_es_query_for_getting_existing_test_result()

        try:
            #
            # doc_id = self.es_client.get_unique_id_of_es_document(query, index="mw_qa_test_result")
            # print "AR - DOC ID - {}".format(doc_id)
            # # If test result already exists then update it otherwise post it
            # if doc_id:
            #     self.partial_update_to_es(doc_id)
            # else:
            #     #print "raturianoop1"+self.parameters.get_parameter("json_result")
            #     self.es_client.publish(self.parameters.get_parameter("json_result"), index="mw_qa_test_result",
            #                        doc_type='test_log')
            self.es_client.publish(self.parameters.get_parameter("json_result"), index="mw_qa_test_result",
                                   doc_type='_doc')

        except Exception as e:
            self.log.error("Exception occurred while trying to publish results to ES -  {ex}".format(ex=e))
            print
            traceback.format_exc()
            return

    def get_es_query_for_getting_existing_test_result(self):
        """
            Returns the ES query to find the existing test result document in elastic search
        """
        t_name = self.parameters.get_parameter("json_result")["testresult"]["test_name"]
        # run_id = self.parameters.get_parameter("json_result")["testresult"]["testrun_id"]
        server_ver = self.parameters.get_parameter("json_result")["testresult"]["tms_server_version"]
        rig = self.parameters.get_parameter("json_result")["testresult"]["namespace"]
        # trade_data = self.parameters.get_parameter("json_result")["testresult"]["trade_data"].split("MarkitWire_QTP")[1]
        product = self.parameters.get_parameter("json_result")["testresult"]["attributes"]["products"]

        if isinstance(product, list):
            product = product[0]

        query_string = "testresult.test_name : {t_name} AND testresult.attributes.products: {p} AND " \
                       "testresult.tms_server_version: {s_v} AND testresult.namespace: {r} ".format(t_name=t_name,
                                                                                                    p=product,
                                                                                                    s_v=server_ver,
                                                                                                    r=rig)
        es_query = {
            "query": {
                "query_string": {
                    "query": query_string
                }
            }
        }
        return es_query

    def partial_update_to_es(self, doc_id):
        """
            Updates the ES result document if it is already present in ES
        """

        self.es_client.partial_update_to_es_document(doc_type="_doc", id=doc_id,
                                                     doc=self.parameters.get_parameter("json_result")
                                                     )
        return
