#!/usr/bin/python
""" Generate a set of function definitions for rt_test."""

import sys
import parse_api
import textwrap

def generate(api_headers, ostream=sys.stdout):

    ostream.write('/* Auto-generated file - do not edit! */')


    # Write the implementation of each method wrapping the API
    for f in parse_api.parse(api_headers):
        if f.callback != None:
            continue

        ostream.write('FunctionT<%s' % (f.returnType))
        for arg in f.arguments:
            ostream.write(', %s' % (arg.type))
        ostream.write('>("%s"' % (f.name))
        #for arg in f.arguments:
            #ostream.write(', "%s"' % (arg.name))
        ostream.write('),\n')

if __name__ == "__main__":
    api_headers = [ 'sw_api_inc/sw_api.h' ]
    if len(sys.argv) > 1:
        api_headers = sys.argv[1:len(sys.argv)-1]
    os = sys.stdout
    if len(sys.argv) > 2:
        import dependencies
        deps = api_headers + [__file__]
        if not dependencies.IsTargetOutOfDate([sys.argv[-1]], deps):
            print 'Source files unchanged, skipping generation of %s' % sys.argv[-1]
            sys.exit(0)
        os = open(sys.argv[-1], 'w')
    generate(api_headers, os)

