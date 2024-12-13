import sys
import json
import requests
import os
from core.base_rest_api import BaseRestAPISession
from logs import Logger, logged
from core.utils import assertNotEmpty, assertInList, assertEqual, AutoAssertionError
from requests.auth import HTTPBasicAuth

SUPPORTED_DOC_TYPES = ['_doc', 'test_log', 'test_execution', 'builds', 'system_def']


class ESCommunicationException(Exception):
    pass


class ElasticSearchClient(BaseRestAPISession):
    """
    Client to connect to the elastic search
    """
    def __init__(self, index=None, doc_type=None, host=None):
        """
        Client initialisation
        """
        try:
            self.log = Logger().get_logger()
            if not host:
                host = "https://esqa07.mdevlab.com:443/"
            assertNotEmpty(host, msg='ES Host cannot be empty')
            
            self.headers = {'Content-Type': 'application/json',                                
                                'Accept': 'application/json, text/plain, */*',                                
                                'Authorization': 'Basic bXdfbWFya2l0d2lyZV9hcHA6SXVxMDhINGpXUWs1SzM0ZnVELmhXNX4xaiNTUURw'
                            }           
                                
            
            super(ElasticSearchClient, self).__init__(host='{host}'.format(host=host))

            self.log.debug('ElasticSearch host set to {host}'.format(host=self.host))

            self.index = "mw_qa_test_result" if not index else index
            assertNotEmpty(self.index, msg='ES Index cannot be empty')
            self.log.debug('ElasticSearch Index set to: {ix}'.format(ix=self.index))

            self.log_doc_type = '_doc' if not doc_type else doc_type
            self.log.debug('ElasticSearch TestLog Docs Type set to: {dt}'.format(dt=self.log_doc_type))
            self.result_limit = 10000
        except Exception as e:
            self.log.error(sys.exc_info())
            raise e

    def check_error(self, response, check_error):
        pass

    def check_doc_type(self, doc_type):
        if not doc_type:
            doc_type = self.log_doc_type
        assertInList(doc_type, SUPPORTED_DOC_TYPES, msg='Provided doc_type is not supported')
        return doc_type

    def publish(self, body, index=None, doc_type=None, expected_status_code=None):
        """
        Publish data to Elastic Search
        data - must be in JSON format
        """
        doc_type = self.check_doc_type(doc_type)
        index = self.index if not index else index
        self.log.debug('Publishing to index [{ix}]: {bd}'.format(ix=index, bd=body))
        #validate_json(doc_type=doc_type, json_data=body)
        if not expected_status_code:
            expected_status_code = [201, 400]
        
        response = self.post(url='{ix}/{dt}/'.format(ix=index, dt=doc_type), data=json.dumps(body), headers={'Content-Type': 'application/json',                                
                                'Accept': 'application/json, text/plain, */*',                                
                                'Authorization': 'Basic bXdfbWFya2l0d2lyZV9hcHA6SXVxMDhINGpXUWs1SzM0ZnVELmhXNX4xaiNTUURw'
                            },expected_status_code=expected_status_code)
        if not response.ok:
            raise ESCommunicationException('[{}]: {}'.format(response.status_code, response.text))
        return response

    @staticmethod
    def get_hits_from_result(result):
        hits = []
        result = json.loads(result.text)
        if 'hits' in result:
            for hit_ in result['hits']['hits']:
                hits.append(hit_['_source'])
        if '_source' in result:
            hits.append(result['_source'])
        return hits

    @staticmethod
    def get_hits_from_multiresult(result):
        results = []
        for response in result:
            hits = []
            try:
                for hit_ in response['hits']['hits']:
                    hits.append(hit_['_source'])
            except KeyError:
                pass
            finally:
                results.append(hits)
        return results

    def get_hits_from_multisearch(self, result):
        all_hits = []
        result = json.loads(result.text)
        for d in result['responses']:
            hits = []
            for hit_ in d['hits']['hits']:
                hits.append(hit_['_source'])

            all_hits.append(hits)
        return all_hits

    def scroll(self, scroll_id, collated_hits=None, result_limit=None, headers=None):
        """
        Perform scroll POST request to get next batch of results
        """
        if not collated_hits:
            collated_hits = []
        if not result_limit:
            # enforce good limit
            result_limit = self.result_limit
        params = {
            'scroll_id': '{s}'.format(s=scroll_id),
            'scroll': '20m'
        }
        if not headers:
            headers = self.headers
        url = '/_search/scroll'
        response = self.post(url=url, params=params, headers=headers)
        collated_hits.extend(self.get_hits_from_result(response))
        resp_data = response.json()
        hit_count = len(resp_data['hits']['hits'])
        if 0 < hit_count >= result_limit:
            # get next scroll data
            scroll_id = resp_data['_scroll_id']
            self.scroll(scroll_id, collated_hits)
        return response

    def search(self, query, result_limit=None, index=None, doc_type=None, only_hits=True, headers=None):
        """
        perform a query against elastic search and return results
        # Note: If more than result_limit hits are returned then function will automatically call
        scroll in order to get all the results. But if only_hits is False then only initial response
        is returned as its not easy to merge multiple responses.
        """
        if not result_limit:
            # enforce good limit
            result_limit = self.result_limit
        if not index:
            index = 'mw_qa_test_result'
        if doc_type:
            doc_type = '/{}'.format(doc_type)
        else:
            doc_type = ''
        url = '{i}{d}/_search'.format(i=str(index), d=doc_type)
        params = {
            'size': '{l}'.format(l=result_limit),
            'scroll': '15m'
        }
        if not headers:
            headers = self.headers
            
        response = self.post(url=url, params=params, data=json.dumps(query), headers={'Content-Type': 'application/json',                                
                                'Accept': 'application/json, text/plain, */*',                                
                                'Authorization': 'Basic bXdfbWFya2l0d2lyZV9hcHA6SXVxMDhINGpXUWs1SzM0ZnVELmhXNX4xaiNTUURw'
                            })
        collated_hits = self.get_hits_from_result(response)
        hit_count = response.json()['hits']['total']
        if hit_count > result_limit:
            # need to scroll to get all data back
            scroll_id = response.json()['_scroll_id']
            self.scroll(scroll_id, collated_hits=collated_hits, result_limit=result_limit)
        if only_hits:
            return collated_hits
        else:
            return response

    def validate_query(self, query):
        url = '/test_results/testresult/_validate/query?explain'
        response = self.get(url=url, data=json.dumps(query))
        return response

    def count(self, query, index=None, doc_type=None, headers=None):
        """
        perform a query against elastic search and return count of the results
        """
        if not index:
            index = 'mw_qa_test_result'
        if doc_type:
            doc_type = '/' + self.check_doc_type(doc_type)
        url = '{i}{d}/_count'.format(i=str(index), d=doc_type if doc_type else '')
        if headers:
            headers = self.headers
        response = self.get(url=url, data=json.dumps(query), headers=headers)
        return json.loads(response.text)['count']

    def delete_doc(self, doc_id, doc_type, index=None, headers=None):
        if not index:
            index = 'mw_qa_test_result'
        if headers:
            headers = self.headers
        url = '{i}/{d}/{id}'.format(i=str(index), d=doc_type, id=doc_id)
        response = self.delete(url=url, headers=headers)
        return response

    def partial_update_to_es_document(self, doc_type, id, doc):
        """
        Update the existing es document with doc values having unique id
        :param doc_type: es document type
        :param id: unique id of es document
        :param doc: JSON data to be updated in es document
        """
        doc_type = self.check_doc_type(doc_type)
        #validate_json(doc_type=doc_type, json_data=doc)
        doc = {"doc": doc}
        self.log.debug('Updating to index [{ix}], id [{id}] with: {doc}'.format(ix=self.index, id=id, doc=doc))

        try:
            self.log.debug('partial_update_to_es_document: url={ix}/{dt}/{id}/_update'.format(ix=self.index, dt=doc_type, id=id))
            self.log.debug('partial_update_to_es_document: data={}'.format(json.dumps(doc)))
            response = self.post(url='{ix}/{dt}/{id}/_update'.format(ix=self.index, dt=doc_type, id=id), data=json.dumps(doc),
            headers={'Content-Type': 'application/json',                                
                                'Accept': 'application/json, text/plain, */*',                                
                                'Authorization': 'Basic bXdfbWFya2l0d2lyZV9hcHA6SXVxMDhINGpXUWs1SzM0ZnVELmhXNX4xaiNTUURw'})
            self.log.debug('partial_update_to_es_document: response code: {}'.format(response.status_code))
            self.log.debug('partial_update_to_es_document: response content: {}'.format(response.content))
            if not response.ok:
                #self.log.error("Error occurred while doing partial update to ES response: {c} {r}".format(c=response.status_code,
                #                                                                                          r=response.text))
                raise ESCommunicationException('[{}]: {}'.format(response.status_code, response.text))
            return response
        except AutoAssertionError as e:
            self.log.error(e)

    def get_unique_id_of_es_document(self, query, index=None):
        """
        gets the unique id of the es document after performing search
        :param query: query which returns the unique/single es document
        :return: unique id of the es document
        """
        try:
            if not index:
                index = 'mw_qa_test_result'
                
            response = self.post(url='{i}/_search'.format(i=index), params='size=10000', data=json.dumps(query), headers={'Content-Type': 'application/json',                                
                                'Accept': 'application/json, text/plain, */*',                                
                                'Authorization': 'Basic bXdfbWFya2l0d2lyZV9hcHA6SXVxMDhINGpXUWs1SzM0ZnVELmhXNX4xaiNTUURw'
                            })

            result = json.loads(response.text)
            

            if len(result['hits']['hits']) == 0:
                return None
            else:
                for item in result['hits']['hits']:
                    if "testresult"in item["_source"]:
                        if "testrun_id" in item["_source"]["testresult"]:
                            if item["_source"]["testresult"]["testrun_id"] == os.getenv("TEST_RUN_ID", ""):
                                return item['_id']
                return result['hits']['hits'][0]['_id']

        except ESCommunicationException as e:
            self.log.error(e)

    def get_doc(self, doc_id, index=None, doc_type=None, only_hits=True, headers=None):
        """
        perform a query against elastic search and return results
        # Note: If more than result_limit hits are returned then function will automatically call
        scroll in order to get all the results. But if only_hits is False then only initial response
        is returned as its not easy to merge multiple responses.
        """
        if not index:
            index = 'mw_qa_test_result'
        if doc_type:
            doc_type = '/{}'.format(doc_type)
        else:
            doc_type = ''
        url = '{i}{d}/{u}'.format(i=str(index), d=doc_type, u=doc_id)
        if headers:
            headers = self.headers
        response = self.get(url=url, headers=headers)
        collated_hits = self.get_hits_from_result(response)
        if only_hits:
            return collated_hits
        else:
            return response

    def escape_special_characters(self, data):
        """
        Escape certain characters not allowed in ES query
        """
        escape_char = chr(92)
        data.replace(escape_char, escape_char + escape_char)
        for ch in ['+', '-', '&&', '||', '!', '(', ')', '{', '}', '[', ']', '^', '"', '~', '*', '?', ':']:
            data = data.replace(ch, escape_char + ch)
        return data

    def get_indexes(self):
        """
        Get current configured indexes
        """
        url = '_cat/indices'
        response = self.get(url=url)
        return response.text

    def create_index(self, index=None, mappings=None):
        """
        Create the Index
        """
        if not index:
            index = 'mw_qa_test_result'
        url = '{i}'.format(i=str(index))
        data = {}
        if mappings:
            data = mappings
        response = self.put(url=url, data=json.dumps(data))
        if response.status_code == 200:
            return response.json()
        return response

    def delete_index(self, index):
        """
        Delete an index
        """
        url = '{i}'.format(i=str(index))
        response = self.delete(url=url)
        if response.status_code == 200:
            return response.json()
        return response

    def get_index_mapping(self, index=None):
        """
        Return mapping info for an index
        """
        if not index:
            index = 'mw_qa_test_result'
        url = '{i}/_mapping'.format(i=str(index))
        response = self.get(url=url)
        if response.status_code == 200:
            return response.json()
        return response

    def set_index_alias(self, index, alias=None):
        """
        Set the index up as an alias
        """
        if not alias:
            alias = 'mw_qa_test_result'
        url = '_aliases'
        response = self.post(url=url, data=json.dumps({
            "actions": [
                {
                    "add": {
                        "index": index, "alias": alias
                    }
                }
            ]
        }))
        return response

    def get_aliases(self):
        """
        Return response to _aliases call
        """
        url = '_aliases'
        response = self.get(url=url)
        if response.status_code == 200:
            return response.json()
        return response
