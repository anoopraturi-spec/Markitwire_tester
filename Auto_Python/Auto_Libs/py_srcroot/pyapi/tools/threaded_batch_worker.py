import Queue
import threading
import csv
import copy
import operator
import itertools
import argparse
import logging
import importlib
import sys
import uuid
import traceback
from lxml import etree

from pyapi.util import APIError
from swig_pyapi import *
from pyapi.swxml import *
from pyapi.deal import *
from pyapi.session import DealState

try:
    from pyapi.session import APISession
except ImportError:
    from pyapi.session import APISessionBase as APISession


import logging
logging.basicConfig(
        format="%(levelname)s|%(asctime)s|%(threadName)s|%(filename)s[%(lineno)d] - %(message)s",
        datefmt="%H:%M:%S",
        stream=sys.stdout)
logger = logging.getLogger("pyapi_scripts")
logger.setLevel(logging.DEBUG)


class ThreadedBatchWorker(object):

    def __init__(self):
        self._in_queue = Queue.Queue()
        self._out_queue = Queue.Queue()
        self._num_worker_threads = 20

        self._num_items_in = 0
        self._num_items_error = 0
        self._num_items_skipped = 0
        self._num_items_out = 0

    def run(self):
        self.logger.info("%s: Starting." % self.__class__.__name__)
        for i in range(self._num_worker_threads):
            t = threading.Thread(target=self._produce_wrapper)
            t.daemon = True
            t.start()

        consumer_thread = threading.Thread(target=self._consume_wrapper)
        consumer_thread.daemon = True
        consumer_thread.start()

        self.load_in_queue()

        # in_queue is fully populated now, so only gets shorter. After
        # this join we know in_queue is done.
        self._in_queue.join()
        # Before in_queue is finished the size of out_queue can go both
        # ways, but after out_queue can only get shorter.
        self._out_queue.join()
        # Now we know that both queues are done. The main thread exits,
        # and all daemon threads are killed.

        self.done()
        self.logger.info(self.get_statistics())

    def _produce_wrapper(self):
        while True:
            item = self._in_queue.get()
            try:
                self.produce(item)
            except Exception, e:
                self.logger.error("Uncaught error in produce(): %s" % e)
                self.logger.error(traceback.format_exc())
                self._num_items_error += 1
            finally:
                self._in_queue.task_done()

    def _consume_wrapper(self):
        while True:
            item = self._out_queue.get()
            try:
                self.consume(item)
            except Exception, e:
                self.logger.error("Uncaught error in consume(): %s" % e)
                self.logger.error(traceback.format_exc())
                self._num_items_error += 1
            finally:
                self._out_queue.task_done()

    def load_in_queue(self):
        raise NotImplementedError


    def produce(self, item):
        raise NotImplementedError

    def consume(self, item):
        raise NotImplementedError

    def done(self):
        pass

    def get_statistics(self):
        return "%s: %s read, %s skipped, %s errors, %s successes" % \
                (self.__class__.__name__,
                 self._num_items_in, self._num_items_skipped,
                 self._num_items_error, self._num_items_out)

ThreadedBatchWorker.logger = logger

class CSVBatchWorker(ThreadedBatchWorker):

    # You need at least these fields in your subclass!
    _in_fields = ["user_id", "password", "superuser", "server",]
    _out_fields = ["user_id", "password", "superuser", "server",]


    def __init__(self, in_file, out_file):
        ThreadedBatchWorker.__init__(self)

        self._in_file = in_file
        self._out_file = out_file

        self._out_writer = csv.DictWriter(self._out_file, self._out_fields)
        header = {field: field for field in self._out_fields}
        self._out_writer.writerow(header)

        self._session_pool = {}
        self._session_pool_lock = threading.RLock()

        self.iniFile = None


    def _parse_csv(self, csv_file, fields):
        rows = []

        parsed = csv.DictReader(csv_file, fieldnames=fields)
        header = parsed.next()

        for field_in_script, field_in_csv in header.items():
            assert field_in_script == field_in_csv, \
                    "Field mismatch: expecting %s, found %s" % (field_in_script, field_in_csv)

        for row in parsed:
            if row not in rows:
                rows.append(row)

        csv_file.close()
        return rows


    def load_in_queue(self):
        rows = self._parse_csv(self._in_file, self._in_fields)

        users = {row['user_id']: row for row in rows}
        for user_id, row in users.items():
            self._create_session(user_id, row)
        for row in rows:
            self._in_queue.put(row)
            self._num_items_in += 1


    def _create_session(self, user_id, row):

        password = row["password"]
        if not password:
            password = user_id
        server = row["server"]
        superuser = row["superuser"]

        try:
            try:
                session = APISession(iniFile=self.iniFile)
                session.Connect(server, 40, None)
            except TypeError:
                session = APISession(host=server, iniFile=self.iniFile)

            if superuser:
                self.logger.info("Logging in user %s with superuser %s"
                                 % (user_id, superuser))
                session.LoginOnBehalf(superuser, password, user_id)
            else:
                self.logger.info("Logging in user %s" % user_id)
                session.Login(user_id, password)
            with self._session_pool_lock:
                self._session_pool[user_id] = session
        except APIError as e:
            self.logger.error("Could not log in user %s: %s"
                              % (user_id, e))



    def process_row(self, session, row):
        raise NotImplementedError


    def produce(self, row):
        user_id = row["user_id"]
        msg = ""
        self.logger.debug('Getting session for %s, %s', user_id, row['tradeId'])
        try:
            with self._session_pool_lock:
                session = self._session_pool[user_id]
        except KeyError as e:
            msg = "Session for user %s has died - " % user_id
            self._handle_error(row, e, msg)
            return
        self.logger.debug('Got session for %s, %s', user_id, row['tradeId'])

        try:
            for result in self.process_row(session, row):
                self._out_queue.put(result)
            self.logger.debug('Finished with session %s, %s', user_id, row['tradeId'])
        except APIError as e:
            if e.return_code in [SWERR_NotLoggedIn, SWERR_Timeout]:
                msg = "Killing session for %s - " % user_id
                with self._session_pool_lock:
                    if user_id in self._session_pool:
                        self._session_pool[user_id].Logout()
                        del self._session_pool[user_id]
            self._handle_error(row, e, msg)

        except Exception as e:
            self._handle_error(row, e)


    def _handle_error(self, row, e, msg=""):
        msg += "%s: %s" % (e.__class__.__name__, unicode(e))

        self.logger.error(msg)
        self.logger.error(traceback.format_exc())
        self._num_items_error += 1
        result = {}
        for field in self._out_fields:
            result[field] = row.get(field, "")
        result["exception"] = msg
        self._out_queue.put(result)


    def consume(self, row):
        self._out_writer.writerow(row)


    def done(self):
        self.logger.info('Results written to %s' % self._out_file.name)
        self._out_file.close()
        for session in self._session_pool.values():
            self.logger.info("Logging out user %s" % session.userId)
            session.Logout()



class QueryToCSV(CSVBatchWorker):

    _in_fields = ["user_id", "password", "superuser", "server",]

    _out_fields = ["user_id", "password", "superuser", "server",
                   "action", "result", "exception",
                   "tradeId",
                   "productName",
                   "swTradeVersionId",
                   "swPrivateDataVersionId",
                   "swContractState",
                   "swTradeStatus",
                   "BrokeredDeal",
                   "DealVersionHandle",
                   "DealState",
                   ]

    def process_row(self, session, row):
        self.logger.info("Getting deals for user %s" % session.userId)

        deals = []
        deal_info = session.QueryDeals('<DealInfoQuery><tradeId>4030000</tradeId></DealInfoQuery>')
        deal_info = etree.fromstring(deal_info)
        deal_nodes = deal_info.findall("Deal")

        num_items_out_this_row = 0
        for deal_node in deal_nodes:
            deal = {}
            for child in deal_node.getchildren():
                if child.text:
                    if child.tag == "DealState":
                        deal[child.tag] = DealState(child.text)
                    else:
                        deal[child.tag] = child.text

            action = self.get_action(session, row, deal)
            if not action:
                action = "None"
                self._num_items_skipped += 1
            else:
                self._num_items_out += 1
                num_items_out_this_row += 1
                deals.append((deal, action))

        results = []
        for deal, action in deals:
            # Could have many deals for a row.
            new_row = copy.copy(row)
            for field in self._in_fields:
                if field not in self._out_fields:
                    del new_row[field]
            new_row["action"] = action
            new_row.update(deal)
            results.append(new_row)

        self.logger.info("Found %s deals out of %s for user %s"
                         % (num_items_out_this_row, len(deal_nodes), session.userId))

        return results



class BatchCSV(CSVBatchWorker):

    _in_fields = ["user_id", "password", "superuser", "server", "book",
                  "action", "result", "exception",
                  "tradeId",
                  "productName",
                  "swTradeVersionId",
                  "swPrivateDataVersionId",
                  "swContractState",
                  "swTradeStatus",
                  "BrokeredDeal",
                  "DealVersionHandle",
                  "DealState",
                  ]

    _out_fields = _in_fields


    def is_dvh(self, string):
        return len(string) == 64


    def process_row(self, session, row):
        dvh = row["DealVersionHandle"]
        deal_id = int(row["tradeId"])
        if not self.is_dvh(dvh):
            dvh = session.DealGetVersionHandle(deal_id,
                                               SWS_LATESTVERSION,
                                               SWS_LATESTVERSION,
                                               SWS_MYSIDE)
        action = row["action"]
        evaled_action = eval(action)
        if evaled_action is None:
            self._num_items_skipped += 1
            return []

        self.logger.info("Running %s for user %s and deal %s..."
                         % (action, session.userId, deal_id))
        row["result"] = evaled_action(session, dvh)
        self._num_items_out += 1
        return [row]


class CleanupQuery(QueryToCSV):

    def get_action(self, session, row, deal):
        if deal["swTradeStatus"] in ["New", "New-Match"]:
            deal_state = int(deal["DealState"])
            if deal_state in [SWDS_AwaitingCptyAction,
                              SWDS_AwaitingMyAction,
                              SWDS_PendingDirectDealWithCpty,
                              SWDS_NovationFeeAgreedWithCounterparty,
                              SWDS_NovationFeeAgreementPending,
                              SWDS_IncomingRemainingAgreementPending,
                              SWDS_PendingMatchWithCpty,
                              SWDS_PendingDirectDealWithMe,
                              SWDS_PendingDirectDealWithCptyPulled,]:
                if session.type == 'PI':
                    return "lambda session, dvh: session.DealWithdraw(dvh)"
                else:
                    return "lambda session, dvh: session.MatchDelete(dvh)"
            elif deal_state in [SWDS_AffirmedDeal]:
                # pass empty private data
                return "lambda session, dvh: session.DealRelease(dvh, '<PrivateData/>')"
            elif deal_state in [SWDS_AwaitingAcknowledgement,
                                SWDS_Terminated,]:
                if session.type == 'PI':
                    return "lambda session, dvh: session.DealAcknowledge(dvh)"
                else:
                    return None
            elif deal_state in [SWDS_IncomingTransfer,]:
                return "lambda session, dvh: session.DealWithdraw(session.DealPickup(dvh, '<PrivateData/>'))"
            elif deal_state in [SWDS_Released,
                                SWDS_TerminatedByMatch]:
                return None
            raise ValueError('Unknown deal state: %s' % DealState(deal_state))
        # deal doesn't get actioned
        return None

class MatchSubmit(CSVBatchWorker):

    _in_fields = ["user_id", "password", "superuser", "server",]
    _out_fields = ["user_id", "deal_id", "dvh", "exception"]

    trade_xml = ""

    def __init__(self, in_file, out_file):
        CSVBatchWorker.__init__(self, in_file, out_file)

        server = "devapp07:3990"
        self.trader_a = "bug45377_ai_os"
        self.trader_b = "bug45377_ai_rs"

        for user_id in [self.trader_a, self.trader_b]:
            session = APITestSession(server, timeout=40)
            self.logger.info("Logging in user %s" % user_id)
            session.Login(user_id, user_id)
            self._session_pool[user_id] = session


    def load_in_queue(self):
        rows = []

        session_a = self._session_pool[self.trader_a]
        session_b = self._session_pool[self.trader_b]

        swdml = open("/export/home/rshi/develop/dev/py_srcroot/pyapi/tools/deal.xml").read()
        swdml_a = ReaddressDirectDeal(swdml, session_a, session_b)
        swdml_b = ReaddressDirectDeal(swdml, session_b, session_a)
        swdml_b = ReverseDeal(swdml_b)

        pd = PrivateData(swBrokerTradeId=str(uuid.uuid4()))

        for i in range(0, 10):
            self._in_queue.put({"user_id": self.trader_a, "receiver": self.trader_b, "swdml": swdml_a, "pd": pd})
            self._in_queue.put({"user_id": self.trader_b, "receiver": self.trader_a, "swdml": swdml_b, "pd": pd})
            self._num_items_in += 2


    def process_row(self, session, row):
        receiver = self._session_pool[row["receiver"]]
        dvh = session.SubmitNewMatchDeal(row["swdml"], row["pd"], receiver, "")
        deal_id, _, _, _ = session.DealGetIDVersionsAndSide(dvh)
        self._num_items_out += 1
        return [{"user_id": row["user_id"], "deal_id": deal_id, "dvh": dvh,}]



if __name__ == "__main__":
    args = argparse.ArgumentParser()
    args.add_argument("action", type=str,
                      choices=["query_to_csv",
                               "batch_csv",
                               "match_submit"],
                      help="which action to run")
    args.add_argument("in_file", type=open)
    args.add_argument("out_file", type=argparse.FileType("w"))
    args.add_argument("-v", "--verbose", action="store_true", default=False)
    args.add_argument("--logfile", type=str, default=None)
    args = args.parse_args(sys.argv[1:])

    if args.action == "query_to_csv":
        worker = CleanupQuery(args.in_file, args.out_file)
    elif args.action == "batch_csv":
        worker = BatchCSV(args.in_file, args.out_file)
    elif args.action == "match_submit":
        worker = MatchSubmit(args.in_file, args.out_file)

    if args.verbose:
        worker.logger.setLevel(logging.INFO)
    if args.logfile:
        handler = logging.FileHandler(args.logfile)
        handler.setFormatter(worker.logger.parent.handlers[0].formatter)
        worker.logger.addHandler(handler)

    worker.run()
