"""
As part of the equities GTR work this script is designed to trawl through
the spreadsheet that DTCC have provided and generate a post-processing stylesheet
to filter elements in the message depending on the transaction type.

Why is it being done like this? Well, originally the plan was for our BAs to
look at the dtcc spreadsheet and from it produce a set of documents describing
how to transform our swml into what the dtcc wanted, which was fine except that
it was assumed that any unwanted elements would simply be ignored and we found
out at the last minute that that was not the case. I was therefore left with
the problem of going through the spreadsheet one element at a time and modifying
the stylesheets to suppress elements, which I decided against in favour of this
fix.
"""

import csv
import sys

import xpath

from lxml import etree

# There be typos
known_typos = [
    ('relativeDates/periodMultipler', 'relativeDate/periodMultiplier'),
    ]
# All of these things are really the same thing
allowed_headers = (
    'Envelope/Body',
    '/Envelope/Body',
    '//Envelope/Body',
    )
# Because the spreadsheet is just a hand-typed document, there are
# some things in there that are valid xpaths but are not meant literally.
# They can be supressed here
suppress_xpaths = (
    '/Envelope/Body/SDR_Body/nonpublicExecutionReport/party/partyId',
    '/Envelope/Body/SDR_Body/nonpublicExecutionReport/trade/equityOptionTransactionSupplement/equityPremium/paymentAmount/amount',
    '/Envelope/Body/SDR_Body/nonpublicExecutionReport/trade/equityOptionTransactionSupplement/equityPremium/paymentAmount/currency',
    '/Envelope/Body/SDR_Body/nonpublicExecutionReport/trade/equityOptionTransactionSupplement/equityPremium/paymentDate/unadjustedDate',
    )
def correctXpath(s, include_ats):
    if s in suppress_xpaths:
        return ''
    for header in allowed_headers:
        if s.startswith(header):
            for typo, correction in known_typos:
                s = s.replace(typo, correction)
            nper = '/nonpublicExecutionReport'
            fpml_loc = s.find(nper)
            if fpml_loc > 0:
                remains = s[len(header):fpml_loc]
                fpml = s[fpml_loc:]
            else:
                remains = s[len(header):]
                fpml = ''
            s = '/env:Envelope/env:Body' + remains.replace('/', '/sdrb:') + fpml.replace('/', '/fpml:')
            if '@' in s and not include_ats:
                return '' # HACK: TODO: something else
            return s
    return ''

def demunge_xpaths(xpaths, include_ats=False):
    xpaths = xpaths.split()
    def norm_xpath(xpath):
        xpath = xpath.strip()
        if xpath.endswith('/'):
            xpath = xpath[:-1]
        return xpath
    xpaths = [norm_xpath(x) for x in xpaths]
    def is_xpath(candidate):
        try:
            xpath.XPath(candidate)
            return True
        except Exception, e:
            return False
    xpaths = [x for x in xpaths if is_xpath(x)]
    xpaths = [correctXpath(x, include_ats) for x in xpaths if is_xpath(x)]
    while '' in xpaths:
        xpaths.remove('')
    return xpaths

def get_paths_to_transaction_types(filename):
    paths_to_transaction_types = []
    with open(filename) as f:
        reader = csv.reader(f, dialect='excel')
        for transaction_types, xpaths in reader:
            if len(transaction_types) > 0:

                # Create a 'normalised' list of transcation types
                transaction_types = transaction_types.split(',')
                transaction_types = [x.strip() for x in transaction_types]
                while '' in transaction_types:
                    transaction_types.remove('')

                # Create a 'normalised' list of xpaths
                xpaths = demunge_xpaths(xpaths)

                paths_to_transaction_types.append((xpaths, transaction_types))
    return paths_to_transaction_types

def get_exit_not_allowed_xpaths(filename):
    retval = []
    with open(filename) as f:
        reader = csv.reader(f, dialect='excel')
        seen_titles = False
        for name, xpaths, allowedness in reader:
            if name:
                if not seen_titles:
                    seen_titles = True
                else:
                    if allowedness.strip() == 'Not Allowed':
                        retval.extend(demunge_xpaths(xpaths, include_ats=True))
                    else:
                        if allowedness.strip() != 'Required':
                            raise Exception("strange value for allowedness, \"{}\"".format(allowedness))
    return retval

if __name__ == "__main__":

    # Generate a stylesheet that operates on SDR message documents and
    # suppresses elements depending on whether the transaction type is
    # in the list for that xpath

    XSL_NAMESPACE = "http://www.w3.org/1999/XSL/Transform"
    XSL = "{%s}" % XSL_NAMESPACE

    namespaces = {
        'fpml': 'http://www.fpml.org/FpML-5/recordkeeping',
        'sdrb': 'SDR_Body_1-0',
        'env': 'http://schemas.xmlsoap.org/soap/envelope/',
        }

    # Sprinkle this comment liberally in the generated stylesheet
    auto_generated_comment = "Auto-generated by {} - do not edit manually".format(sys.argv[0])

    # root stylesheet with identity transform
    root = etree.Element(XSL + "stylesheet", version="1.0", nsmap=namespaces)
    root.append(etree.Comment(auto_generated_comment))

    # identity
    x = etree.SubElement(root, XSL+"template", match="@*|node()")
    x = etree.SubElement(x, XSL+"copy")
    x = etree.SubElement(x, XSL+"apply-templates", select="@*|node()")

    # Extract transaction type into a variable
    tt = etree.SubElement(root, XSL+"variable", name="transactionType")
    etree.SubElement(tt, XSL+"value-of", select="/env:Envelope/env:Body/sdrb:SDR_Body/fpml:nonpublicExecutionReport/fpml:originatingEvent")

    # Filter on ContractSubType
    cstKey = etree.SubElement(root, XSL+"key", name="contractSubType", match="/env:Envelope/env:Body/sdrb:SDR_Body/sdrb:ContractSubType", use=".")

    for csv_filename, matches in (
        ('eqd-post-process-opt.csv', ('OptionIndex', 'OptionShare')),
        ('eqd-post-process-vs.csv', ('VarianceIndexSwap', 'VarianceShareSwap')),
        ):
        paths_to_transaction_types = get_paths_to_transaction_types('py_srcroot/codegen/{}'.format(csv_filename))

        # Remove things not allowed for exits
        exit_not_allowed_xpaths = get_exit_not_allowed_xpaths('py_srcroot/codegen/eqd-post-process-exit.csv')
        
        # For each xpath entry create a template to match that xpath which either
        # copies verbatim or emits nothing, depending on transaction type
        for xpaths, transaction_types in paths_to_transaction_types:
            for xpath_ in xpaths:
                if xpath_ in exit_not_allowed_xpaths:
                    if 'Exit' in transaction_types:
                        raise Exception("{} is not allowed for Exit and has tt:{}".format(xpath_, transaction_types))
                while xpath_ in exit_not_allowed_xpaths:
                    exit_not_allowed_xpaths.remove(xpath_)
                qualifier = '[' + ' or '.join(["/env:Envelope/env:Body/sdrb:SDR_Body/sdrb:ContractSubType='{}'".format(x) for x in matches]) + ']'
                xpath_ += qualifier
                x = etree.SubElement(root, XSL+"template", match=xpath_)
                x.append(etree.Comment(auto_generated_comment))
                x = etree.SubElement(x, XSL+"if", test=' or '.join(['$transactionType = "{}"'.format(tt) for tt in transaction_types]))
                x = etree.SubElement(x, XSL+"copy")
                x = etree.SubElement(x, XSL+"apply-templates", select="@*|node()")

        for xpath_ in exit_not_allowed_xpaths:
            x = etree.SubElement(root, XSL+"template", match=xpath_)
            x.append(etree.Comment(auto_generated_comment))
            x = etree.SubElement(x, XSL+"if", test='$transactionType != "Exit"')
            x = etree.SubElement(x, XSL+"copy")
            x = etree.SubElement(x, XSL+"apply-templates", select="@* | node()")

    print(etree.tostring(root, pretty_print=True))
