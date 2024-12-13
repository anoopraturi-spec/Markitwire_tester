import json
from datetime import datetime
from core.logs import Logger
from core.elastic_search import ElasticSearchClient


class ESCommunicationException(Exception):
    pass


class FXElasticSearch(object):
    """
        Class for MW elastic search operations
    """
    def __init__(self, parameters, index=None):
        self.parameters = parameters
        if index:
            self.index=index
        else:
            self.index= 'fxba_test_results'
        self.es_client = ElasticSearchClient(host="http://lon6mwwpcapp099.markit.partners:8080", index=self.index)
        self.log = Logger().get_logger()


    def add_additional_details_and_push_to_es(self):
        """
            It adds some additional details to the results JSON and push to Elastic Search
        """
        test_end = datetime.utcnow().isoformat()
        test_start = self.parameters.get_parameter("json_result")['testresult']['test_start']
        self.parameters.get_parameter("json_result")['testresult']['test_end'] = test_end

        t1 = datetime.strptime((test_end.split('T')[1]),'%H:%M:%S.%f')
        t2 = datetime.strptime((test_start.split('T')[1]),'%H:%M:%S.%f')

        self.parameters.get_parameter("json_result")['testresult']['time_taken'] = str(t1 - t2)

        debug_file_path = self.parameters.get_parameter('debuglog')

        json_file_path = debug_file_path.replace('DebugLog', 'JsonLog')

        with open(json_file_path, 'wb+') as f:

            json.dump(self.parameters.get_parameter("json_result"), f)

        self.log.info('The elastic search json result file path is:' + json_file_path)

        if self.parameters.get_parameter("ES_PUBLISH") == "TRUE":
            self.publish_result_to_es()
        else:
            self.log.info("Not publishing results to ES as global variable ES_PUBLISH is not TRUE")

    def publish_result_to_es(self):
        """
            Responsible to publish the results JSON in elastic search instance
        """
        test_area = self.parameters.get_parameter("json_result")["testresult"]["test_area"]

        if test_area.lower() != "release":
            self.log.info("Not publishing result to elastic search as test area is {t}".format(t=test_area))
            return

        query = self.get_es_query_for_getting_existing_test_result()

        try:
            doc_id = None
            #doc_id = self.es_client.get_unique_id_of_es_document(query, index=self.index)
            # If test result already exists then update it otherwise post it
            if doc_id:
                self.partial_update_to_es(doc_id)
            else:
                self.es_client.publish(self.parameters.get_parameter("json_result"), index=self.index,
                                        doc_type='test_log')
        except Exception as e:
            self.log.error("Exception occurred while trying to publish results to ES -  {ex}".format(ex=e))
            return

    def get_es_query_for_getting_existing_test_result(self):
        """
            Returns the ES query to find the existing test result document in elastic search
        """
        t_process = self.parameters.get_parameter("json_result")["testresult"]["test_path"].split("MarkitWire_QTP")[1]
        env = self.parameters.get_parameter("json_result")["testresult"]["namespace"]
        trade_data = self.parameters.get_parameter("json_result")["testresult"]["trade_data"].split("MarkitWire_QTP")[1]

        query_string = "testresult.test_path : {t_process} AND " \
                       "testresult.namespace: {e} AND testresult.trade_data: " \
                       "{t_d}".format(t_process=t_process,
                                      e=env,
                                      t_d=trade_data)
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

        self.es_client.partial_update_to_es_document(doc_type="test_log", id=doc_id,
                                                     doc=self.parameters.get_parameter("json_result"))
        return

