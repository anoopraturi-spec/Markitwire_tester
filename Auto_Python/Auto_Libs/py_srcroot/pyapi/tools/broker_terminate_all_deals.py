from threaded_batch_worker import *

import time
import os
import os.path
import argparse
from collections import defaultdict


class BrokerDealQuery(QueryToCSV):

    _in_fields = ["user_id", "password", "superuser", "server",]
    _out_fields = ["user_id", "password", "superuser", "server",
                   'tradeId',
                   'DealState',
                   'RecipientState1',
                   'RecipientState2',
                   'RecipientState3',
                   'RecipientState4',
                   'DealVersionHandle',
                   'action',
                   'exception',]

    def process_row(self, session, row):
        self.logger.info("Getting deals for user %s" % session.userId)

        deals = []
        deal_info = session.GetActiveDealInfo()
        deal_info = etree.fromstring(deal_info)
        deal_nodes = deal_info.findall("Deal")

        num_items_out_this_row = 0
        for deal_node in deal_nodes:
            deal = {}
            recip_id = 1
            for child in deal_node.getchildren():
                if child.text:
                    deal[child.tag] = child.text
                elif child.tag == 'Recipient':
                    deal['RecipientState%s' % recip_id] = child.find('RecipientState').text
                    recip_id += 1
            # pretend broker ids are dvhs
            deal['DealVersionHandle'] = deal['BrokerTradeId']
            deal['tradeId'] = deal['SwapsWireTradeId']
            del deal['BrokerTradeId']
            del deal['SwapsWireTradeId']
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
            new_row["action"] = action
            new_row.update(deal)
            new_row = {k: v for k, v in new_row.items() if k in self._out_fields}
            results.append(new_row)

        self.logger.info("Found %s deals out of %s for user %s"
                         % (num_items_out_this_row, len(deal_nodes), session.userId))
        return results


class BrokerDealQueryToWithdraw(BrokerDealQuery):

    def get_action(self, session, row, deal):
        if all(value == 'Not picked up' for field, value in deal.items()
               if field.startswith('RecipientState')):
            if deal['DealState'] == 'Active':
                return 'lambda session, brokerId: session.DealWithdraw(brokerId)'
        return None


class BrokerDealQueryToTerminate(BrokerDealQuery):

    def get_action(self, session, row, deal):
        if all(value == 'Not picked up' for field, value in deal.items()
               if field.startswith('RecipientState')):
            if deal['DealState'] == 'Withdrawn':
                return 'lambda session, brokerId: session.DealTerminate(brokerId)'
        return None


class BrokerDealAction(BatchCSV):

    _in_fields = BrokerDealQuery._out_fields
    _out_fields = _in_fields + ['result']

    def is_dvh(self, dvh):
        # pretend broker ids are dvhs
        return True


if __name__ == '__main__':

    parser = argparse.ArgumentParser()
    parser.add_argument('in_file', type=str)
    parser.add_argument('--outdir', default='.')
    parser.add_argument('--action', required=True,
                        choices=['query_to_withdraw',
                                 'withdraw',
                                 'query_to_terminate',
                                 'terminate',])
    args = parser.parse_args()

    if not os.path.exists(args.outdir):
        os.makedirs(args.outdir)

    log = os.path.join(args.outdir, 'log')
    to_withdraw = os.path.join(args.outdir, 'to_withdraw.csv')
    withdrawn = os.path.join(args.outdir, 'withdrawn.csv')
    to_terminate = os.path.join(args.outdir, 'to_terminate.csv')
    terminated = os.path.join(args.outdir, 'terminated.csv')

    def run(worker_class, in_filename, out_filename):
        with open(in_filename, 'r') as in_file, \
             open(out_filename, 'w') as out_file:
            worker = worker_class(in_file, out_file)
            worker.logger.setLevel(logging.INFO)
            handler = logging.FileHandler(log)
            handler.setFormatter(worker.logger.parent.handlers[0].formatter)
            worker.logger.addHandler(handler)
            worker.run()

    if args.action == 'query_to_withdraw':
        run(BrokerDealQueryToWithdraw,  args.in_file, to_withdraw)
    elif args.action == 'withdraw':
        run(BrokerDealAction,           to_withdraw,  withdrawn)
    elif args.action == 'query_to_terminate':
        run(BrokerDealQueryToTerminate, args.in_file, to_terminate)
    elif args.action == 'terminate':
        run(BrokerDealAction,           to_terminate, terminated)
