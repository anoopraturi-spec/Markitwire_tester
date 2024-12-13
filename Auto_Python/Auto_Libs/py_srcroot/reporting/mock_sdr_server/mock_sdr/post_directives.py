#!/opt/python-2.7/bin/python

import json
import urllib
import urllib2


def test():
#    url = 'http://localhost:8000/reports/new'
    url = 'http://devapp06:32767/reports/new'
    test_cases =  [
        # {
        #     'trade_id': 3165962,
        #     'action': 'A',
        # },

        # {
        #     'trade_id': 3166765,
        #     'action': 'E',
        #     'eval_func': 'always_reject',
        #     'eval_data': json.dumps({'reasonCode': 'TRT0036',
        #                              'location': 'Business Exception',
        #                              'description': 'Both Party1 and Party2 cannot be Private Clients',}),
        #     },

        # {
        #     'trade_id': 3165975,
        #     'action': 'E',
        #     'eval_func': 'always_accept',
        #     'eval_data': '{}',
        # },


        # {
        #     'trade_id': 3657520,
        #     'action': 'A',
        # },

        # {
        #     'trade_id': 3657521,
        #     'action': 'R',
        # },

        {
            'trade_id': 3657545,
            'action': 'D',
        },

        {
            'trade_id': 3657545,
            'action': 'A',
        },

        {
            'trade_id': 3657543,
            'action': 'R',
            'reason_code': 'TRT0036',
            'location': 'Business Exception',
            'description': 'Both Party1 and Party2 cannot be Private Clients',
        },

        {
            'trade_id': 3657544,
            'action': 'E',
            'eval_func': 'always_reject',
            'eval_data': json.dumps({'reasonCode': 'TRT0036',
                                     'location': 'Business Exception',
                                     'description': 'Both Party1 and Party2 cannot be Private Clients',}),
        },

        ]
    for data in test_cases[:]:

        req = urllib2.Request(url, urllib.urlencode(data))
        try:
            response = urllib2.urlopen(req)
            print response.read()
        except urllib2.HTTPError as e:
            for l in e.readlines():
                print l,



if __name__ == '__main__':
    test()
