from threaded_batch_worker import *

import time
import os



def _is_brokered_credit_trade(deal):
    return (deal["productName"] in ["CDS Index",
                                    "CDS Matrix",
                                    ]
            and deal["BrokeredDeal"] == "true"
            and deal["swContractState"] in ["New"])


class MorganStanleyAutoAffirmQuery(QueryToCSV):
    
    _in_fields = ["user_id", "password", "superuser", "server", "book",]

    def get_action(self, session, row, deal):
        pd = PrivateData(swTradingBookId=row["book"])
        if _is_brokered_credit_trade(deal):
            deal_state = int(deal["DealState"])

            if deal_state in [SWDS_PendingBrokeredDeal,
                              SWDS_AwaitingMyAction,]:
                return "lambda session, dvh: session.DealAcceptAffirm(session.DealPickup(dvh, '%s'), '%s')" % (pd, pd)
            elif deal_state in [SWDS_BrokeredPickedUp,]:
                return "lambda session, dvh: session.DealAcceptAffirm(dvh, '%s')" % pd
            elif deal_state in [SWDS_AffirmedDeal,]:
                return "lambda session, dvh: session.DealRelease(dvh, '%s')" % pd
            elif deal_state in [SWDS_AwaitingAcknowledgement,]:
                return "lambda session, dvh: session.DealAcknowledge(dvh)"
            elif deal_state in [SWDS_AwaitingCptyAction,
                                SWDS_AwaitingCptyAccept,
                                SWDS_AwaitingBrokerAction,]:
                return None
            else:
                raise ValueError("Unhandled deal state: %s" % deal_state)
        return None


class MorganStanleyPendingQuery(MorganStanleyAutoAffirmQuery):

    _in_fields = ["user_id", "password", "superuser", "server", "book",]

    _out_fields = [
                   "productName",
                   "brokerName",
                   "brokerTradeId",
                   "markitwireTradeId",
                   "DealState",
                   "swTradeVersionId",
                   "swPrivateDataVersionId",
                   "swContractState",
                   "swTradeStatus",
                   "BrokeredDeal",
                   "DealVersionHandle",
                   "exception",
                  ]

    def process_row(self, session, row):
        results = QueryToCSV.process_row(self, session, row)
        for result in results:
            if not _is_brokered_credit_trade(result):
                continue

            deal_id = result["tradeId"]
            dvh = result["DealVersionHandle"]

            swml = session.DealGetSWML(SWML_RECOMMENDED, dvh)
            swml = etree.fromstring(swml)
            nss = XPathNamespaces(swml)
            broker_code = swml.xpath('string(//swml:swPrivateData/swml:swBrokerPartyId)', namespaces=nss)
            broker_trade_id = swml.xpath('string(//swml:swPrivateData/swml:swBrokerTradeId)', namespaces=nss)
            result["brokerName"] = broker_code
            result["brokerTradeId"] = broker_trade_id
            result["markitwireTradeId"] = deal_id
            for key in ["action", "tradeId"]:
                del result[key]
            yield result


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser()
    parser.add_argument("in_file", type=str)
    parser.add_argument('--outdir', default='.')
    parser.add_argument('--action',
                        choices=['affirm_release', 'release', 'report'],
                        required=True)
    args = parser.parse_args()

    timestamp = str(int(time.time()))
    
    deals = os.path.join(args.outdir, "deals.csv")
    results = os.path.join(args.outdir, "results.csv")
    pending = os.path.join(args.outdir, "pending.csv")
    log_file = os.path.join(args.outdir, "log.log")

    def run(worker_class, in_filename, out_filename):
        with open(in_filename, 'r') as in_file, \
             open(out_filename, 'w') as out_file:
            worker = worker_class(in_file, out_file)
            worker.logger.setLevel(logging.INFO)
            handler = logging.FileHandler(log_file)
            handler.setFormatter(worker.logger.parent.handlers[0].formatter)
            worker.logger.addHandler(handler)
            worker.run()

    if args.action == 'affirm_release':
        run(MorganStanleyAutoAffirmQuery, args.in_file, deals)
        run(BatchCSV, deals, results)
        print "Results written to " + results + " ."
    elif args.action == 'report':
        run(MorganStanleyPendingQuery, args.in_file, pending)
        print "Pending deals written to " + pending + " ."
