from parse_api import parse
import inspect
import pprint
import sys
import re

lid    = 'SW_LoginID'
dvh    = 'SW_DealVersionHandle'
dvhOut = 'SW_DealVersionHandle\*'
xml    = 'SW_XML'
xmlOut = 'SW_XML\*'

def getrules(g):
    #      0, 1,   2, 3,      4, 5,     6, 7,       8, 9,     10,11,     12,13,     14,15,     16
    return [
        ([ 0, 0, lid, 0, xmlOut                                                                  ], g.userGet0),
        ([ 0, 0, lid, 0,    xml, 0, xmlOut                                                       ], g.userGet1),
        ([ 0, 0, lid, 0,    dvh, 0, xmlOut                                                       ], g.dealGet),
        ([ 0, 0, lid, 0,      0, 0,    dvh, 0, xmlOut                                            ], g.dealXML_v_h),
        ([ 0, 0, lid, 0,    dvh, 0,      0, 0, xmlOut                                            ], g.dealXML_h_v),
        ([ 0, 0, lid, 0,    dvh, 0,    xml                                                       ], g.dealUpdate),
        ([ 0, 0, lid, 0,    dvh, 0, dvhOut                                                       ], g.actionN(0)),
        ([ 0, 0, lid, 0,    dvh, 0,      0, 0, dvhOut                                            ], g.actionN(1)),
        ([ 0, 0, lid, 0,    dvh, 0,      0, 0,      0, 0, dvhOut                                 ], g.actionN(2)),   # There are no actions taking 2 params.
        ([ 0, 0, lid, 0,    dvh, 0,      0, 0,      0, 0,      0, 0, dvhOut                      ], g.actionN(3)),
        ([ 0, 0, lid, 0,    dvh, 0,      0, 0,      0, 0,      0, 0,      0, 0, dvhOut           ], g.actionN(4)),
        ([ 0, 0, lid, 0,    dvh, 0,      0, 0,      0, 0,      0, 0,      0, 0,      0, 0, dvhOut], g.actionN(5)),
        ([ 0, 0, lid, 0,    xml, 0,      0, 0, dvhOut                                            ], g.submitN(2)),
        ([ 0, 0, lid, 0,    xml, 0,      0, 0,      0, 0, dvhOut                                 ], g.submitN(3)),
        ([ 0, 0, lid, 0,    xml, 0,      0, 0,      0, 0,      0, 0, dvhOut                      ], g.submitN(4)),
    ]

def compileRules(generator):
    for pats, t in getrules(generator):
        yield ([re.compile('^' + p + '$').match if p else lambda x: True
                for p in pats], t)

def match(pats, fun):
    if len(pats) != len(fun):
        return False
    for regexp, string in zip(pats, fun):
        if not regexp(string):
            return False
    return True

apiArgs  = dict()

def flattenApi(funcs):
    for f in funcs:
        result = [ f.name ]
        for a in f.arguments:
            apiArgs[a.name] = a.type
            result.extend([ a.name, a.type ])
        yield result

def generate(api_headers, generator):
    #
    # The API parser gives back a list of tuples of tuples
    # structure. To simply the pattern processing we want to flattern
    # this to a list of lists stripping out the documentation.  Note
    # at some time in the future it might be cool to put the docs back
    # and make the http api self documenting.
    #
    for f in flattenApi(parse(api_headers)):
        for p, t in compileRules(generator):
            #
            # Pattern, template.
            #
            if match(p, f):
                yield f, t

