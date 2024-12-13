from parse_api import parse
import pprint
import sys
from string import translate

if __name__ == "__main__":
    funcs = parse(
        sys.argv[1:] or [ 'sw_api_inc/sw_api.h', 'sw_api/api_private.h' ])

    def clean(s):
        return translate(s, None, ',')

    for f in funcs:
        print '%s,%s,' % (f.name, clean(f.briefdoc)),
        for a in f.arguments:
            print '%s,%s,%s,' % (a.name, a.type, clean(a.docs)),
        print
