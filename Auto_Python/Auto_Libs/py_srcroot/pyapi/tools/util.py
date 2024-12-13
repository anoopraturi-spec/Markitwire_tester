from itertools import chain
import json
import re
from pyapi.swxml import Parse, Print, GetNodes


# Used by dev/tools/apiclient/rapid.py
def parse_pythontype(s):
    try:
        if s.startswith('[') or s.startswith('{'):
            # allow only \" escapes
            return json.loads(s.replace('\\', '\\\\').replace('\\\\"', '\\"'))
    except (ValueError, AttributeError):
        pass

    return s


# Used by dev/tools/apiclient/generator.py
def parseQDResult(xml):
    tree = Parse(xml)
    value = []
    if tree.tag == 'SinkQueryRes':
        rows = tree.xpath('//QueryRow')
        for i, row in enumerate(rows):
            value.append({'id': row.find('tradeId').text})
            dvh_tags = row.xpath('swTemplatedField[@id="DVH"]')
            if dvh_tags:
                value[-1]['dvh'] = dvh_tags[0].text
    else:  # DealStateInfo
        rows = tree.xpath('//Deal')
        for i, row in enumerate(rows):
            value.append({'id': row.find('tradeId').text,
                          'dvh': row.find('DealVersionHandle').text})
    return value


def LoopFunctionOver(function, *args):
    """
    <p>Calls the given function multiple times. One of arguments must be
    a list to loop over - the function will be called for each element of
    the list with respective argument set to the element, other arguments
    fixed between calls.</p>

    <p>Example: ("lambda args: *args" is a function returning its arguments)</p>
    <pre>
    >>> LoopFunctionOver((lambda *args: args), 1, 2, ['x','y','z'], 4)
    [(1,2,'x',4),
     (1,2,'y',4),
     (1,2,'z',4)]
    </pre>
    """
    for i, arg in enumerate(args):
        if isinstance(arg, list):
            ret = []
            for v in arg:
                try:
                    ret.append(function(*args[:i]+(v,)+args[i+1:]))
                except Exception, e:
                    ret.append(e)
            return ret


REPLACE_CASESENSITIVE = 0
REPLACE_CASEINSENSITIVE = 1
REPLACE_XPATH = 2
def ReplaceStrings(mode, input, search, replace):
    """<p>Replaces all occurences of given search string with given
    replace string. This function has 3 modes:</p>

    <ol>
    <li>REPLACE_CASEINSENSITIVE - replaces search string, matching it
    case insensitively.</li>
    <li>REPLACE_CASESENSITIVE - replaces search string, only if lowercase
    and uppercase characters match exactly.</li>
    <li>REPLACE_XPATH - replaces contents of given element specified by
    xpath expression with text. <strong>NOTE</strong>: xpath expression
    must contain namespace references (swml/fpml/mwp/dtccp), for example,
    "//fpml:currency".</li>
    </ol>"""

    if mode == REPLACE_CASESENSITIVE:
        input = str(input)
        return input.replace(search, replace)
    elif mode == REPLACE_CASEINSENSITIVE:
        input = str(input)
        return re.sub(re.escape(search), replace, input, flags=re.IGNORECASE)
    elif mode == REPLACE_XPATH:
        xml = Parse(input)
        for node in GetNodes(xml, search):
            for child in node.getchildren():
                node.remove(child)
            node.text = replace
        return Print(xml)