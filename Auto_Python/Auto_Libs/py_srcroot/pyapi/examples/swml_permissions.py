"""Script settings permissions for new deal extractor tests"""

import db_ops
from db_ops import change_db, GrantPermissions

def main():
    change_db('dev_s')

    users = []
    for sr in ['send', 'recv', 'rcv', 'ds']:
        for tp in ['', '_full_nov', '_full_nov_backload', '_pb', '_otc_summary']:
            for i in range(1, 17):
                u = 'onb_swdml_%s%s_%s' % (sr, tp, i)
                users.append(u)

    users.append('swbml_test')
    for sr in ['test_%s', 'recv_%sA', 'recv_%sB']:
        for i in range(1, 13):
            u = ('swbml_'+sr) % i
            users.append(u)

    for u in users:
        try:
            GrantPermissions([u], ['UserExtractDeals', 'Trades.AmendUnilateralData'])
        except:
            pass
        else:
            print u, 'ok'

    db_ops.database.cursor().execute('commit')


if __name__ == '__main__':
    main()

