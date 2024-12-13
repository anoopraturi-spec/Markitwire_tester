"""Read attributes and lists from PDF files without using pyscal"""
from collections import defaultdict
import os
import struct
import sys
import cx_Oracle
from os import path, getenv

PRODUCT_LIST = None


def GetProductList():
    """ Get the list of all products """
    global PRODUCT_LIST
    if PRODUCT_LIST is None:
        srcroot = getenv('SW_UNIT_TEST_SRCROOT')
        f = file(path.join(srcroot, 'templates', 'loadtemplates.pl'))
        isProduct = lambda l: 'doproduct' in l and not 'sub ' in l and not 'ARGV' in l
        PRODUCT_LIST = set([line.split('"')[1] for line in filter(isProduct, f)])
    return PRODUCT_LIST

class ListItem(object):
    def __init__(self, name):
        self.name = name
        self.description = None
        self.data = None

def replace_defines(s, defines):
    if len(s) < defines[0]:
        # line too short
        return s

    if not any(c in s for c in defines[1]):
        # no characters starting define
        return s

    if s.startswith('#define') or s.startswith('define:'):
        # don't replace in definitions
        return s

    # defines must be replaced longest-to-shortest, to avoid cases like ORIGINAL_ALLOC_AMOUNTS
    # replaced with "ORIGINAL_$ALLOC_AMOUNTS"
    for k, v in sorted(defines[2].items(), key=lambda (k, v): len(k), reverse=True):
        s = s.replace(k, v)

    return s

class AbstractPDFParser(object):
    state_transitions = {'start': 'item_parse'}
    cached_lines = {}
    use_cache = False  # used in gen_pdf_attributeconstants because it uses both parsers

    def __init__(self, filename):
        self.filename = filename
        self.state = "looking"

    def _parse(self, defines=None, paths=[]):
        if defines is None:
            defines = [0, set(), {}]  # min len, 1st chars, defines

        line_number = 1
        view_level = 0
        if not paths:
            filename = self.filename
        else:
            filename = paths[-1][0]

        # Cache lines for other parsers - needs to be cached per "traceback" (tuple of include places),
        # because files included in different places may have different defined values
        if (self.filename, tuple(paths)) in AbstractPDFParser.cached_lines:
            cached = True
            lines = AbstractPDFParser.cached_lines[(self.filename, tuple(paths))]
        else:
            cached = False
            lines = open(filename, 'r').readlines()
            if self.use_cache:
                cache = AbstractPDFParser.cached_lines[(self.filename, tuple(paths))] = []
        for line in lines:
            if cached:
                orig_line, line = line
            else:
                line = line.strip()
                orig_line = line
                if self.state != "view":
                    line = replace_defines(line, defines)
                if self.use_cache:
                    cache.append((orig_line, line))

            if self.state == "looking":
                if orig_line.startswith('#ifndef:'):
                    variable = orig_line.split(':')[1]
                    if variable in defines[2]:
                        self.state = "ifndef"
                elif line.startswith('#define:') or line.startswith('define:'):
                    k, v = line.split(':', 1)[1].strip().split('=', 1)
                    defines[2][k] = v
                    if defines[0] == 0 or defines[0] > len(k): defines[0] = len(k)
                    defines[1].add(k[0])
                elif line.startswith("view: "):
                    self.state = "view"
                elif line.startswith('derived from: '):
                    path = "templates/src/%s;1.entity_type"%line.split(':')[1].strip().replace(';1', '')
                    self._parse(defines=defines, paths=paths+[(path, line_number)])
                elif line.startswith('include: '):
                    self._parse(defines=defines, paths=paths+[("templates/"+line.split(':')[1].strip(), line_number)])
                else:
                    self.process_looking(line)
            elif self.state == "start" and line == "{":
                self.state = self.state_transitions['start']
            elif self.state == "start" and line == "{}":
                # empty item - go back to looking
                self.state = "looking"
            elif self.state == "item_parse":
                self.process_item_parse(line)
            elif self.state == "item_start":
                self.process_item_start(line)
            elif self.state == "newitem":
                self.process_newitem(line)
            elif self.state == "view" and line == "{":
                view_level += 1
            elif self.state == "view" and line == "}":
                if view_level == 1:
                    self.state = "looking"
                    view_level = 0
                else:
                    view_level -= 1
            elif self.state == "ifndef":
                if line.startswith('#endif:'):
                    self.state = "looking"
            elif self.state != "view":
                print "error:%s:%d Cannot parse attr, state='%s', line = '%s'" % (path, line_number, self.state, line)
                sys.exit(1)

            line_number += 1


class PDFAttrsParser(AbstractPDFParser):
    types = ['string','boolean','datetime','duration','numeric','money','rate','link']

    def __init__(self, filename, properties, name):
        self.properties = properties
        self.name = name
        self.result = {}
        super(PDFAttrsParser, self).__init__(filename)

    def parse(self):
        self._parse()
        return self.result

    def process_looking(self, line):
        if any(line.startswith('%s:' % tp) or line.startswith('%s : ' % tp) for tp in self.types):
            self.details = {}
            self.details['type'] = line.split(':')[0].strip()
            self.details['name'] = line.split(':')[1].strip()
            if self.details['type'] == 'money' and 'decimal places' in self.properties:
                self.details['decimal places'] = '2' # Default for money is 2
            self.state = "start"

    def process_item_parse(self, line):
        for p in self.properties:
            if line.startswith("%s:" % p):
                self.details[p] = line[len(p) + 1 :].lstrip()
        if line == "}":
            if not self.name or self.name == self.details['name']:
                if self.details['name'] not in self.result:
                    self.result[self.details['name']] = self.details
                else:
                    self.result[self.details['name']].update(self.details)
            self.state = "looking"

def ReadPDFAttrs(filename, name=None, properties=[]):
    """Read and return a list of PDF attributes without using any C++ code

    @param name: can be used to return only attributes with name equal to the given string
    @param properties: list of properties to be retrieved from attributes, in addition to name and type
    """

    return PDFAttrsParser(filename, name=name, properties=properties).parse()


def GetProductFilePath(productName):
    srcroot = getenv('SW_UNIT_TEST_SRCROOT')
    fileName = path.join(srcroot, 'templates', 'src', '%s;1.entity_type' % productName)
    if not path.isfile(fileName):
        fileName = path.join(srcroot, 'templates', '%s;1.entity_type' % productName)
        with open(fileName) as f:
            # some src files are in templates/
            firstLine = f.readline()
    return fileName

def GetProductAttributes(productName):
    return ReadPDFAttrs(GetProductFilePath(productName), properties=['unilateral']).values()

database = None

def ConnectDatabase(dbname=None):
    global database
    if not dbname:
        if len(sys.argv) > 1:
            dbname = sys.argv[1]
            sys.argv.pop(1)
        else:
            dbname = os.path.basename(os.getcwd())
    print 'Connecting to database:', '/@' + dbname
    database = cx_Oracle.connect('/@' + dbname)

class PDFListsParser(AbstractPDFParser):
    state_transitions = {'start': 'newitem'}

    def __init__(self, filename, outDict, productName, filterLists):
        self.outDict = outDict
        self.filterLists = filterLists
        self.items = []

        # temporarily disable CDS Index Swaption for MWDEV-35122
        # (also disabled in get_dblist_values)
        self.productName = productName
        if productName != 'CDS Index Swaption':
            # Fetch lists from DB:
            cursor = database.cursor()
            out = cursor.var(cx_Oracle.CURSOR)
            # 1. Find named entity type version id:
            cursor.callproc('swnetv_ops.open_products_cur', [1, out])
            products = out.getvalue().fetchall()
            netv_id = [p[7] for p in products if p[0] == productName]
            assert len(netv_id) == 1, productName
            netv_id = '%X%X' % struct.unpack('!QQ', netv_id[0])

            # 2. Fetch all lists:
            cursor.callproc('swlp_ops.open_all_for_netv_cursor', [netv_id, 1, out])
            lists = out.getvalue().fetchall()
            # list of (list id, list name, sproc name)
            self.dbLists = [('%X%X' % struct.unpack('!QQ', lst[0]), lst[1], lst[4])
                            for lst in lists if lst[3] == 'module']

        super(PDFListsParser, self).__init__(filename)

    def get_dblist_values(self, listName):
        if self.productName == 'CDS Index Swaption':
            # temporarily disable for MWDEV-35122 (also disabled in __init__)
            return {}

        # 3. fetch values:
        values = defaultdict(lambda: {})
        listId, sprocName = [(listId, sprocName) for listId, dbListName, sprocName in
                             self.dbLists if dbListName == listName][0]

        cursor = database.cursor()
        out = cursor.var(cx_Oracle.CURSOR)
        cursor.callproc(sprocName, [listId, 1, out])
        dbValues = out.getvalue().fetchall()
        for _, name, key, val in dbValues:
            if not name:
                continue
            # Is there other way to find out if data is binary?
            if listName == 'FX Sources' and key == 'data':
                val = '%X%X' % struct.unpack('!QQ', val)
            if listName == 'Participants':
                name = '%X%X' % struct.unpack('!QQ', name)
            if key:
                values[name.strip()][key] = val
            elif not name.strip() in values:
                values[name.strip()] = {}

        return values

    def parse(self):
        self._parse()

    def process_looking(self, line):
        if line.startswith('list: '):
            self.state = "start"
            self.listName = line.split(':')[1].strip()
            if self.filterLists and self.listName not in self.filterLists:
                self.state = "looking"

    def process_newitem(self, line):
        if line.startswith("value:"):
            self.items.append(ListItem(line[6:].lstrip()))
            self.state = "item_start"
        elif line.startswith("module:"):
            for k, v in self.get_dblist_values(self.listName).iteritems():
                item = ListItem(k)
                if v.get('description'):
                    item.description = v['description']
                if v.get('data'):
                    item.description = v['data']
                self.items.append(item)
        elif line == "}":
            # Finished parsing, clean up and return items
            for i in self.items:
                if i.description is None:
                    i.description = ''
                if i.data is None:
                    i.data = ''
            if self.listName not in self.outDict:
                self.outDict[self.listName] = {}
            for i in self.items:
                if i.name not in self.outDict[self.listName]:
                    self.outDict[self.listName][i.name] = i
            self.items = []
            self.state = "looking"

    def process_item_start(self, line):
        if line == "{":
            self.state = "item_parse"
        elif line == "}":
            self.state = "newitem"
        elif line == "{}":
            self.state = "newitem"

    def process_item_parse(self, line):
        if line.startswith("description:"):
            self.items[-1].description = line[12:].lstrip()
        elif line.startswith("data:"):
            self.items[-1].data = line[5:].lstrip()
        elif line == "}" or line == "{}":
            self.state = "newitem"

def ReadPDFLists(productName, outDict, filterLists=None):
    """Read PDF lists values for given product name without using any C++ code"""
    fileName = GetProductFilePath(productName)
    return PDFListsParser(fileName, outDict=outDict, productName=productName, filterLists=filterLists).parse()

if __name__ == '__main__':
    print GetProductList()

