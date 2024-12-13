from threaded_batch_worker import *

import time
import os

class MockSession(object):

    def __init__(self, user_id):
        self.userId = user_id

    def Login(self, *args, **kwargs):
        return

    def Logout(self, *args, **kwargs):
        return

class PimcoStandardDefaultQuery(CSVBatchWorker):

    _in_fields = ['tradeId',]
    _out_fields = ['user_id', 'password', 'superuser', 'server', 'book',
                   'action', 'result', 'exception',
                   'tradeId',
                   'productName',
                   'swTradeVersionId',
                   'swPrivateDataVersionId',
                   'swContractState',
                   'swTradeStatus',
                   'BrokeredDeal',
                   'DealVersionHandle',
                   'DealState',
                   ]
    _users_fields = ['user_id', 'password', 'superuser', 'server', 'book',]


    def __init__(self, in_file, out_file, users_file):
        CSVBatchWorker.__init__(self, in_file, out_file)
        self._users_file = users_file

    def _create_session(self, user_id, row):
        with self._session_pool_lock:
            self._session_pool[user_id] = MockSession(user_id)

    def load_in_queue(self):
        rows = self._parse_csv(self._in_file, self._in_fields)
        users = self._parse_csv(self._users_file, self._users_fields)

        users_queue = Queue.Queue()
        for user in users:
            self._create_session(user['user_id'], user)
            users_queue.put(user)

        for row in rows:
            # Round robin
            user = users_queue.get()
            row.update(user)
            self._in_queue.put(row)
            self._num_items_in += 1
            users_queue.put(user)


    def process_row(self, session, row):
        row['action'] = 'lambda session, dvh: session.QueryDefaultMisMatch(dvh)'
        self._num_items_out += 1
        return [row]


class PimcoStandardDefaultQueryParser(CSVBatchWorker):

    _in_fields = ['user_id', 'password', 'superuser', 'server', 'book',
                  'action', 'result', 'exception',
                  'tradeId',
                  'productName',
                  'swTradeVersionId',
                  'swPrivateDataVersionId',
                  'swContractState',
                  'swTradeStatus',
                  'BrokeredDeal',
                  'DealVersionHandle',
                  'DealState',
                  ]

    _out_fields = ['tradeId',
                   'swTemplateFieldName',
                   'swTemplateFieldDefault',
                   'swTemplateFieldSubmission',
                   'exception',
                  ]

    def _create_session(self, user_id, row):
        with self._session_pool_lock:
            self._session_pool[user_id] = MockSession(user_id)

    def process_row(self, session, row):
        row = row.copy()
        xml = row['result']
        for field in ['user_id', 'password', 'superuser', 'server', 'book',
                      'action', 'result',
                      'productName',
                      'swTradeVersionId',
                      'swPrivateDataVersionId',
                      'swContractState',
                      'swTradeStatus',
                      'BrokeredDeal',
                      'DealVersionHandle',
                      'DealState',
                      ]:
            del row[field]

        if row['exception']:
            self._num_items_error += 1
            yield row
            return

        xml = Parse(xml)
        for misMatchRow in GetNodes(xml, 'misMatchRow'):
            new_row = row.copy()
            for field in ['swTemplateFieldName', 'swTemplateFieldDefault',
                          'swTemplateFieldSubmission']:
                new_row[field] = GetValue(misMatchRow, field)
            self._num_items_out += 1
            yield new_row

if __name__ == '__main__':
    import argparse

    parser = argparse.ArgumentParser()
    parser.add_argument('in_file', type=str)
    parser.add_argument('users_file', type=str)
    parser.add_argument('--outdir', default='.')
    args = parser.parse_args()

    timestamp = str(int(time.time()))

    deals = os.path.join(args.outdir, 'deals.csv')
    queries = os.path.join(args.outdir, 'queries.csv')
    results = os.path.join(args.outdir, 'results.csv')
    log_file = os.path.join(args.outdir, 'log.log')


    def run(worker_class, in_filename, out_filename, *args):
        with open(in_filename, 'r') as in_file, \
             open(out_filename, 'w') as out_file:
            worker = worker_class(in_file, out_file, *args)
            if not worker.logger.handlers:
                handler = logging.FileHandler(log_file)
                handler.setFormatter(worker.logger.parent.handlers[0].formatter)
                worker.logger.addHandler(handler)
            worker.logger.setLevel(logging.INFO)
            worker.run()


    with open(args.users_file, 'r') as users_file:
        run(PimcoStandardDefaultQuery, args.in_file, deals, users_file)
    PimcoStandardDefaultQuery.logger.info('Sleeping for 60 seconds...')
    time.sleep(60)
    run(BatchCSV, deals, queries)
    PimcoStandardDefaultQuery.logger.info('Sleeping for 60 seconds...')
    time.sleep(60)
    run(PimcoStandardDefaultQueryParser, queries, results)
